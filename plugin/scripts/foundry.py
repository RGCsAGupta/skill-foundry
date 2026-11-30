#!/usr/bin/env python3
"""Skill Foundry CLI engine: config, federated registries, search, install, validate, commit, sync, contribute, index, telemetry."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_skill import (  # noqa: E402
    NAME_RE,
    collect_review_warnings,
    parse_frontmatter,
    validate_skill_path,
)

TIER_ORDER: dict[str, int] = {
    "local": 0,
    "org": 1,
    "partner": 2,
    "commercial": 3,
    "public": 4,
}
REGISTRY_TIERS = ("org", "partner", "commercial", "public")
MAX_DRY_RUN_DIFF_CHARS = 20000
FOUNDRY_VERSION = "1.3.0"

DEFAULT_CONFIG: dict[str, Any] = {
    "opt_in_contribute": False,
    "opt_in_auto_sync": False,
    "upstream_repo": "VAMFI/skill-foundry",
    "upstream_branch": "main",
    "learned_skills_dir": "~/.gemini/config/plugins/learned-skills",
    "review_nudge_threshold": 3,
    "registries": [],
}


def _validate_skill_name(skill_name: str) -> None:
    if not skill_name or not NAME_RE.match(skill_name) or len(skill_name) > 64:
        raise ValueError(f"Invalid skill name '{skill_name}': must be lowercase kebab-case (1-64 chars).")


def _validate_registry_name(name: str) -> None:
    if not name or not NAME_RE.match(name) or len(name) > 48:
        raise ValueError(f"Invalid registry name '{name}': must be lowercase kebab-case (1-48 chars).")


def get_data_dir() -> Path:
    raw = os.environ.get("PLUGIN_DATA", "").strip()
    if raw:
        return Path(os.path.expanduser(raw))
    return Path.home() / ".gemini" / "antigravity" / "plugin_data" / "skill-foundry"


def get_config_path() -> Path:
    return get_data_dir() / "config.json"


def load_config() -> dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    p = get_config_path()
    if p.is_file():
        try:
            loaded = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass
    return cfg


def save_config(cfg: dict[str, Any]) -> Path:
    p = get_config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    return p


def get_learned_dir(cfg: dict[str, Any]) -> Path:
    env_override = os.environ.get("SKILL_FOUNDRY_LEARNED_DIR", "").strip()
    raw = env_override or str(cfg.get("learned_skills_dir") or DEFAULT_CONFIG["learned_skills_dir"])
    return Path(os.path.expanduser(raw))


def get_registries(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Return configured federated registries ordered inward-to-outward by tier."""
    raw_list = cfg.get("registries")
    entries: list[dict[str, Any]] = []
    if isinstance(raw_list, list) and raw_list:
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            tier = str(item.get("tier") or "public").lower()
            if tier not in TIER_ORDER or tier == "local":
                tier = "public"
            entries.append(
                {
                    "name": str(item.get("name") or tier),
                    "tier": tier,
                    "repo": str(item.get("repo") or cfg.get("upstream_repo") or "VAMFI/skill-foundry"),
                    "branch": str(item.get("branch") or "main"),
                    "ref": str(item.get("ref") or ""),
                    "auth_env": str(item.get("auth_env") or ""),
                    "allow_contribute": bool(item.get("allow_contribute", True)),
                }
            )
    if not entries:
        entries.append(
            {
                "name": "public",
                "tier": "public",
                "repo": str(cfg.get("upstream_repo") or "VAMFI/skill-foundry"),
                "branch": str(cfg.get("upstream_branch") or "main"),
                "ref": "",
                "auth_env": "",
                "allow_contribute": True,
            }
        )
    entries.sort(key=lambda r: (TIER_ORDER.get(r["tier"], 4), r["name"]))
    return entries


def _resolve_auth_token(reg: dict[str, Any]) -> str:
    env_var = str(reg.get("auth_env") or "").strip()
    if not env_var:
        return ""
    return os.environ.get(env_var, "").strip()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _today_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _parse_bool(val: str) -> bool:
    low = val.strip().lower()
    if low in ("true", "1", "yes", "on"):
        return True
    if low in ("false", "0", "no", "off"):
        return False
    raise argparse.ArgumentTypeError(f"Expected true/false, got {val!r}")


def compute_skill_sha256(skill_dir: Path) -> str:
    """Deterministic SHA-256 over all non-hidden skill files excluding .foundry-meta.json."""
    h = hashlib.sha256()
    files: list[Path] = []
    for p in skill_dir.rglob("*"):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(skill_dir).as_posix()
        if rel == ".foundry-meta.json" or any(part.startswith(".") or part == "__pycache__" for part in p.relative_to(skill_dir).parts):
            continue
        files.append(p)
    for p in sorted(files, key=lambda x: x.relative_to(skill_dir).as_posix()):
        rel = p.relative_to(skill_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\x00")
        h.update(p.read_bytes())
        h.update(b"\x00")
    return h.hexdigest()


def build_registry_index(registry_dir: Path) -> dict[str, Any]:
    """Deterministically construct registry/index.json payload from registry/skills/*."""
    skills_root = registry_dir / "skills"
    entries: list[dict[str, Any]] = []
    if skills_root.is_dir():
        for skill_dir in sorted((d for d in skills_root.iterdir() if d.is_dir()), key=lambda d: d.name):
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.is_file():
                continue
            text = skill_md.read_text(encoding="utf-8")
            meta, _body, err = parse_frontmatter(text)
            if err or not meta:
                continue
            nested_meta = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
            tags_raw = meta.get("tags") or nested_meta.get("tags") or []
            tags = [str(t) for t in tags_raw] if isinstance(tags_raw, list) else []
            version = str(meta.get("version") or nested_meta.get("version") or "1.0.0")
            author = str(meta.get("author") or nested_meta.get("author") or "community")
            license_id = str(meta.get("license") or "MIT")
            evidence = str(meta.get("evidence") or nested_meta.get("evidence") or "").strip()
            entry: dict[str, Any] = {
                "name": str(meta.get("name") or skill_dir.name),
                "description": str(meta.get("description") or "").strip(),
                "version": version,
                "author": author,
                "license": license_id,
                "tags": tags,
                "path": f"skills/{skill_dir.name}",
                "lines": len(text.splitlines()),
                "has_references": (skill_dir / "references").is_dir(),
                "has_sources": (skill_dir / "references" / "sources.md").is_file(),
                "has_scripts": (skill_dir / "scripts").is_dir(),
                "sha256": compute_skill_sha256(skill_dir),
            }
            if evidence:
                entry["evidence"] = evidence
            entries.append(entry)
    return {"schemaVersion": 1, "skills": entries}


def build_registry_checksums(index_payload: dict[str, Any]) -> str:
    """Deterministically format registry/CHECKSUMS.sha256 in sha256sum order."""
    rows = [
        (str(entry["path"]), str(entry["sha256"]))
        for entry in index_payload.get("skills", [])
        if isinstance(entry, dict) and entry.get("path") and entry.get("sha256")
    ]
    rows.sort(key=lambda item: item[0])
    return "".join(f"{sha}  {rel_path}\n" for rel_path, sha in rows)


def cmd_build_index(args: argparse.Namespace) -> int:
    reg_dir = Path(args.registry_dir)
    index_path = reg_dir / "index.json"
    checksums_path = reg_dir / "CHECKSUMS.sha256"
    payload = build_registry_index(reg_dir)
    expected_index = json.dumps(payload, indent=2) + "\n"
    expected_checksums = build_registry_checksums(payload)
    if args.check:
        if not index_path.is_file():
            print(f"MISSING: {index_path}", file=sys.stderr)
            return 1
        actual_index = index_path.read_text(encoding="utf-8")
        if actual_index != expected_index:
            print(f"STALE: {index_path} does not match registry/skills/. Run foundry.py build-index.", file=sys.stderr)
            return 1
        if not checksums_path.is_file():
            print(f"MISSING: {checksums_path}", file=sys.stderr)
            return 1
        actual_checksums = checksums_path.read_text(encoding="utf-8")
        if actual_checksums != expected_checksums:
            print(f"STALE: {checksums_path} does not match registry/skills/. Run foundry.py build-index.", file=sys.stderr)
            return 1
        print(f"OK: {index_path} and {checksums_path} are up to date.")
        return 0
    reg_dir.mkdir(parents=True, exist_ok=True)
    index_path.write_text(expected_index, encoding="utf-8")
    checksums_path.write_text(expected_checksums, encoding="utf-8")
    print(f"Wrote {index_path} and {checksums_path} ({len(payload['skills'])} skills)")
    return 0


def cmd_config(args: argparse.Namespace) -> int:
    cfg = load_config()
    changed = False
    if args.opt_in_contribute is not None:
        cfg["opt_in_contribute"] = args.opt_in_contribute
        changed = True
    if args.opt_in_auto_sync is not None:
        cfg["opt_in_auto_sync"] = args.opt_in_auto_sync
        changed = True
    if args.upstream_repo:
        cfg["upstream_repo"] = args.upstream_repo.strip()
        changed = True
    if args.upstream_branch:
        cfg["upstream_branch"] = args.upstream_branch.strip()
        changed = True
    if args.learned_dir:
        cfg["learned_skills_dir"] = args.learned_dir.strip()
        changed = True
    if args.review_threshold is not None:
        if args.review_threshold < 1:
            print("ERROR: --review-threshold must be >= 1.", file=sys.stderr)
            return 1
        cfg["review_nudge_threshold"] = int(args.review_threshold)
        changed = True

    if changed:
        save_config(cfg)

    print(json.dumps({"configPath": str(get_config_path()), "config": cfg}, indent=2))
    return 0


def cmd_registry(args: argparse.Namespace) -> int:
    cfg = load_config()
    action = args.reg_action
    if action == "list":
        regs = get_registries(cfg)
        if args.json:
            print(json.dumps({"registries": regs}, indent=2))
            return 0
        for r in regs:
            pin = f" ref={r['ref']}" if r.get("ref") else ""
            auth = f" auth_env={r['auth_env']}" if r.get("auth_env") else ""
            print(f"[{r['tier']}] {r['name']} -> {r['repo']}@{r['branch']}{pin}{auth} (contribute={r['allow_contribute']})")
        return 0

    if action == "add":
        try:
            _validate_registry_name(args.name)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        regs = [r for r in get_registries(cfg) if r["name"] != args.name]
        regs.append(
            {
                "name": args.name,
                "tier": args.tier,
                "repo": args.repo.strip(),
                "branch": args.branch.strip(),
                "ref": (args.ref or "").strip(),
                "auth_env": (args.auth_env or "").strip(),
                "allow_contribute": bool(args.allow_contribute),
            }
        )
        regs.sort(key=lambda r: (TIER_ORDER.get(r["tier"], 4), r["name"]))
        cfg["registries"] = regs
        save_config(cfg)
        print(json.dumps({"registries": regs}, indent=2))
        return 0

    if action == "remove":
        regs = [r for r in get_registries(cfg) if r["name"] != args.name]
        cfg["registries"] = regs
        save_config(cfg)
        print(f"Removed registry '{args.name}' (remaining: {len(regs)}).")
        return 0

    return 1


def _registry_cache_path(reg_name: str) -> Path:
    safe = re.sub(r"[^a-z0-9._-]+", "-", reg_name.lower())
    return get_data_dir() / "registry-cache" / f"{safe}.json"


def _fetch_registry_index(
    reg: dict[str, Any],
    offline: bool = False,
    registry_file: Path | None = None,
) -> tuple[dict[str, Any] | None, str]:
    if registry_file is not None:
        if registry_file.is_file():
            return json.loads(registry_file.read_text(encoding="utf-8")), f"file:{registry_file}"
        return None, f"missing:{registry_file}"

    repo = str(reg.get("repo") or "VAMFI/skill-foundry")
    ref = str(reg.get("ref") or reg.get("branch") or "main")
    reg_name = str(reg.get("name") or "public")

    # Support local filesystem path or file:// registry repo cleanly (including bare git repos)
    local_candidate = Path(repo[7:]) if repo.startswith("file://") else Path(repo)
    if local_candidate.is_dir():
        idx = local_candidate / "registry" / "index.json"
        if not idx.is_file():
            idx = local_candidate / "index.json"
        if idx.is_file():
            try:
                return json.loads(idx.read_text(encoding="utf-8")), f"local:{idx}"
            except (OSError, json.JSONDecodeError):
                pass
        if (local_candidate / "HEAD").is_file():
            try:
                res = _run_git(local_candidate, ["show", f"{ref}:registry/index.json"])
                parsed = json.loads(res.stdout)
                if isinstance(parsed, dict) and isinstance(parsed.get("skills"), list):
                    return parsed, f"git:{local_candidate}@{ref}"
            except (subprocess.CalledProcessError, json.JSONDecodeError, OSError):
                pass

    cache_path = _registry_cache_path(reg_name)
    legacy_cache = get_data_dir() / "registry-cache" / "index.json"

    if not offline and "://" not in repo and not repo.startswith("/"):
        url = f"https://raw.githubusercontent.com/{repo}/{ref}/registry/index.json"
        headers = {"User-Agent": f"skill-foundry/{FOUNDRY_VERSION}"}
        token = _resolve_auth_token(reg)
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                raw = resp.read().decode("utf-8")
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and isinstance(parsed.get("skills"), list):
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                formatted = json.dumps(parsed, indent=2) + "\n"
                cache_path.write_text(formatted, encoding="utf-8")
                if reg_name == "public":
                    legacy_cache.write_text(formatted, encoding="utf-8")
                return parsed, f"remote:{url}"
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            pass

    for cp in (cache_path, legacy_cache if reg_name == "public" else None):
        if cp is not None and cp.is_file():
            try:
                return json.loads(cp.read_text(encoding="utf-8")), f"cache:{cp}"
            except (OSError, json.JSONDecodeError):
                pass

    if reg_name == "public":
        bundled = SCRIPT_DIR.parent.parent / "registry" / "index.json"
        if bundled.is_file():
            try:
                return json.loads(bundled.read_text(encoding="utf-8")), f"bundled:{bundled}"
            except (OSError, json.JSONDecodeError):
                pass

    return None, "unavailable"


def _load_disabled_antigravity_plugins() -> set[str]:
    cfg_raw = os.environ.get("ANTIGRAVITY_CONFIG_JSON", "").strip()
    cfg_path = Path(os.path.expanduser(cfg_raw)) if cfg_raw else (Path.home() / ".gemini" / "config" / "config.json")
    if not cfg_path.is_file():
        return set()
    try:
        parsed = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()
    plugins_map = parsed.get("plugins") if isinstance(parsed, dict) else None
    if not isinstance(plugins_map, dict):
        return set()
    return {
        str(name)
        for name, info in plugins_map.items()
        if isinstance(info, dict) and info.get("enabled") is False
    }


def _scan_local_skills(cfg: dict[str, Any], *, include_disabled: bool = False) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen_paths: set[Path] = set()
    learned_dir = get_learned_dir(cfg).resolve()
    disabled_plugins = set() if include_disabled else _load_disabled_antigravity_plugins()

    candidates: list[tuple[str, Path]] = [
        ("learned", learned_dir / "skills"),
        ("workspace", Path.cwd() / ".agents" / "skills"),
        ("workspace:claude", Path.cwd() / ".claude" / "skills"),
        ("workspace:cursor", Path.cwd() / ".cursor" / "skills"),
        ("global", Path.home() / ".gemini" / "config" / "skills"),
        ("claude", Path.home() / ".claude" / "skills"),
        ("codex", Path.home() / ".codex" / "skills"),
        ("cursor", Path.home() / ".cursor" / "skills"),
        ("gemini", Path.home() / ".gemini" / "skills"),
    ]
    plugins_dir = Path.home() / ".gemini" / "config" / "plugins"
    if plugins_dir.is_dir():
        for pdir in sorted(plugins_dir.iterdir(), key=lambda d: d.name):
            if not pdir.is_dir() or pdir.resolve() == learned_dir:
                continue
            if pdir.name in disabled_plugins:
                continue
            candidates.append((f"plugin:{pdir.name}", pdir / "skills"))

    for source, root in candidates:
        if not root.is_dir():
            continue
        for sdir in sorted((d for d in root.iterdir() if d.is_dir()), key=lambda d: d.name):
            sfile = sdir / "SKILL.md"
            if not sfile.is_file():
                continue
            rfile = sfile.resolve()
            if rfile in seen_paths:
                continue
            seen_paths.add(rfile)
            text = sfile.read_text(encoding="utf-8")
            meta, _body, _err = parse_frontmatter(text)
            meta = meta or {}
            nested = meta.get("metadata") if isinstance(meta.get("metadata"), dict) else {}
            tags_raw = meta.get("tags") or nested.get("tags") or []
            tags = [str(t) for t in tags_raw] if isinstance(tags_raw, list) else []
            results.append(
                {
                    "name": str(meta.get("name") or sdir.name),
                    "description": str(meta.get("description") or "").strip(),
                    "tags": tags,
                    "source": source,
                    "tier": "local",
                    "path": str(sdir),
                }
            )
    return results


def _score_entry(tokens: list[str], entry: dict[str, Any]) -> int:
    name = str(entry.get("name") or "").lower()
    desc = str(entry.get("description") or "").lower()
    tags = " ".join(str(t).lower() for t in (entry.get("tags") or []))
    score = 0
    for tok in tokens:
        if tok in name:
            score += 5
        if tok in tags:
            score += 3
        if tok in desc:
            score += 2
    return score


def cmd_search(args: argparse.Namespace) -> int:
    cfg = load_config()
    tokens = [t for t in re.split(r"\W+", args.query.lower()) if t]
    local_skills = _scan_local_skills(cfg, include_disabled=getattr(args, "include_disabled", False))
    local_sources_by_name: dict[str, list[str]] = {}
    for item in local_skills:
        local_sources_by_name.setdefault(str(item["name"]), []).append(str(item["source"]))

    reg_file = Path(args.registry_file) if args.registry_file else None
    reg_skills: list[dict[str, Any]] = []
    origins: dict[str, str] = {}

    if reg_file is not None:
        reg_data, reg_origin = _fetch_registry_index({"name": "custom", "tier": "public"}, offline=True, registry_file=reg_file)
        origins["custom"] = reg_origin
        if reg_data and isinstance(reg_data.get("skills"), list):
            for item in reg_data["skills"]:
                if isinstance(item, dict):
                    reg_skills.append(
                        {
                            "name": item.get("name", ""),
                            "description": item.get("description", ""),
                            "tags": item.get("tags", []),
                            "source": "registry:custom",
                            "registry": "custom",
                            "tier": "public",
                            "path": item.get("path", ""),
                            "version": item.get("version", "1.0.0"),
                            "sha256": item.get("sha256", ""),
                            "evidence": item.get("evidence", ""),
                        }
                    )
    else:
        for reg in get_registries(cfg):
            reg_data, reg_origin = _fetch_registry_index(reg, offline=args.offline)
            origins[reg["name"]] = reg_origin
            if reg_data and isinstance(reg_data.get("skills"), list):
                for item in reg_data["skills"]:
                    if isinstance(item, dict):
                        reg_skills.append(
                            {
                                "name": item.get("name", ""),
                                "description": item.get("description", ""),
                                "tags": item.get("tags", []),
                                "source": f"registry:{reg['name']} ({reg['tier']})",
                                "registry": reg["name"],
                                "tier": reg["tier"],
                                "path": item.get("path", ""),
                                "version": item.get("version", "1.0.0"),
                                "sha256": item.get("sha256", ""),
                                "evidence": item.get("evidence", ""),
                            }
                        )

    all_sources = bool(getattr(args, "all_sources", False))
    matches: list[dict[str, Any]] = []
    for item in local_skills + reg_skills:
        sc = _score_entry(tokens, item) if tokens else 1
        if sc <= 0:
            continue
        name = str(item.get("name") or "")
        is_reg = str(item.get("source") or "").startswith("registry:")
        if is_reg and name in local_sources_by_name and not all_sources:
            continue
        item_copy = dict(item)
        item_copy["score"] = sc
        if is_reg and name in local_sources_by_name:
            item_copy["installedVia"] = local_sources_by_name[name]
        matches.append(item_copy)

    matches.sort(key=lambda x: (-int(x["score"]), TIER_ORDER.get(str(x.get("tier") or "public"), 4), str(x["name"])))
    total_matches = len(matches)
    limit = int(getattr(args, "limit", 15) or 0)
    if limit > 0:
        matches = matches[:limit]

    if args.json:
        print(
            json.dumps(
                {
                    "query": args.query,
                    "registryOrigins": origins,
                    "totalMatches": total_matches,
                    "matches": matches,
                },
                indent=2,
            )
        )
        return 0

    if not matches:
        print(f"No matching local or federated registry skills found for {args.query!r}.")
        return 0

    for m in matches:
        ev = f" | evidence: {m['evidence']}" if m.get("evidence") else ""
        inst = f" | installedVia: {', '.join(m['installedVia'])}" if m.get("installedVia") else ""
        print(f"[{m['source']}] {m['name']} (score={m['score']}) -> {m['path']}{ev}{inst}")
        print(f"  {m['description']}")
    if total_matches > len(matches):
        print(f"... showing top {len(matches)} of {total_matches} matches (pass --limit 0 for all).")
    return 0


def _run_git(
    cwd: Path,
    git_args: list[str],
    check: bool = True,
    token: str = "",
) -> subprocess.CompletedProcess[str]:
    cmd = ["git"]
    if token:
        cmd.extend(["-c", f"http.extraheader=Authorization: Bearer {token}"])
    cmd.extend(git_args)
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=check,
    )


def _commit_learned_repo(learned_dir: Path, rel_paths: list[str], message: str) -> bool:
    if not (learned_dir / ".git").exists():
        return False
    _run_git(learned_dir, ["add", *rel_paths])
    status = _run_git(learned_dir, ["status", "--porcelain", *rel_paths])
    if not status.stdout.strip():
        return False
    _run_git(learned_dir, ["commit", "-m", message])
    return True


def _copy_skill_tree(src: Path, dst: Path, exclude_meta: bool = False) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    for root, dirs, files in os.walk(src, followlinks=False):
        rpath = Path(root)
        dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
        rel_root = rpath.relative_to(src)
        (dst / rel_root).mkdir(parents=True, exist_ok=True)
        for fname in files:
            if fname == ".DS_Store" or (exclude_meta and fname == ".foundry-meta.json"):
                continue
            fpath = rpath / fname
            if fpath.is_symlink():
                raise ValueError(f"Refusing to copy symlink: {fpath}")
            shutil.copy2(fpath, dst / rel_root / fname)


def _remote_url_for_repo(repo: str) -> str:
    return repo if ("://" in repo or repo.startswith("/")) else f"https://github.com/{repo}.git"


def _fetch_remote_skill(
    reg: dict[str, Any],
    skill_name: str,
    tmp_dir: Path,
    ref_override: str = "",
) -> tuple[Path, str, dict[str, Any] | None]:
    repo = str(reg.get("repo") or "VAMFI/skill-foundry")
    branch = str(reg.get("branch") or "main")
    pinned_ref = (ref_override or str(reg.get("ref") or "")).strip()
    token = _resolve_auth_token(reg)
    remote_url = _remote_url_for_repo(repo)
    clone_dir = tmp_dir / "upstream"

    clone_args = ["clone", "--depth", "1", "--filter=blob:none", "--sparse", remote_url, str(clone_dir)]
    if not pinned_ref:
        clone_args = ["clone", "--depth", "1", "--branch", branch, "--filter=blob:none", "--sparse", remote_url, str(clone_dir)]

    cmd = ["git"]
    if token:
        cmd.extend(["-c", f"http.extraheader=Authorization: Bearer {token}"])
    cmd.extend(clone_args)
    subprocess.run(cmd, text=True, capture_output=True, check=True)

    if pinned_ref:
        _run_git(clone_dir, ["fetch", "--depth", "1", "origin", pinned_ref], token=token)
        _run_git(clone_dir, ["checkout", "FETCH_HEAD"])

    _run_git(clone_dir, ["sparse-checkout", "set", f"registry/skills/{skill_name}"], token=token)
    commit_sha = _run_git(clone_dir, ["rev-parse", "HEAD"]).stdout.strip()
    skill_src = clone_dir / "registry" / "skills" / skill_name
    if not (skill_src / "SKILL.md").is_file():
        raise FileNotFoundError(f"Skill '{skill_name}' not found in registry '{reg.get('name')}' ({remote_url}).")

    ref_manifest_entry: dict[str, Any] | None = None
    idx_show = _run_git(clone_dir, ["show", f"{commit_sha}:registry/index.json"], check=False, token=token)
    if idx_show.returncode == 0 and idx_show.stdout.strip():
        try:
            ref_idx = json.loads(idx_show.stdout)
            ref_manifest_entry = next(
                (s for s in ref_idx.get("skills", []) if isinstance(s, dict) and s.get("name") == skill_name),
                None,
            )
        except json.JSONDecodeError:
            pass

    return skill_src, commit_sha, ref_manifest_entry


def _select_registry_for_skill(
    cfg: dict[str, Any],
    skill_name: str,
    registry_name: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    regs = get_registries(cfg)
    if registry_name:
        for r in regs:
            if r["name"] == registry_name:
                idx, _ = _fetch_registry_index(r, offline=False)
                entry = next((s for s in (idx or {}).get("skills", []) if isinstance(s, dict) and s.get("name") == skill_name), None)
                return r, entry
        raise FileNotFoundError(f"Configured registry '{registry_name}' not found.")

    for r in regs:
        idx, _ = _fetch_registry_index(r, offline=False)
        entry = next((s for s in (idx or {}).get("skills", []) if isinstance(s, dict) and s.get("name") == skill_name), None)
        if entry is not None:
            return r, entry

    return regs[0], None


def install_skill(
    skill_name: str,
    cfg: dict[str, Any],
    registry_dir: Path | None = None,
    registry_name: str | None = None,
    ref: str = "",
    expected_sha256: str = "",
    force: bool = False,
) -> Path:
    _validate_skill_name(skill_name)
    learned_dir = get_learned_dir(cfg)
    dest_dir = learned_dir / "skills" / skill_name
    if dest_dir.exists() and not force:
        raise FileExistsError(f"Skill '{skill_name}' already exists at {dest_dir}. Pass --force to overwrite.")

    reg: dict[str, Any]
    manifest_entry: dict[str, Any] | None = None
    if registry_dir is not None:
        reg = {
            "name": registry_name or "local-dir",
            "tier": "local",
            "repo": str(registry_dir),
            "branch": "main",
            "ref": ref,
            "auth_env": "",
            "allow_contribute": False,
        }
        idx_file = registry_dir / "index.json"
        if idx_file.is_file():
            try:
                idx = json.loads(idx_file.read_text(encoding="utf-8"))
                manifest_entry = next(
                    (s for s in idx.get("skills", []) if isinstance(s, dict) and s.get("name") == skill_name),
                    None,
                )
            except (OSError, json.JSONDecodeError):
                pass
    else:
        reg, manifest_entry = _select_registry_for_skill(cfg, skill_name, registry_name=registry_name)

    expected_hash = expected_sha256.strip().lower()
    upstream_commit = ""

    with tempfile.TemporaryDirectory(prefix="foundry-install-") as td:
        tmp = Path(td)
        if registry_dir is not None:
            if not expected_hash:
                expected_hash = str((manifest_entry or {}).get("sha256") or "").strip().lower()
            src_dir = registry_dir / "skills" / skill_name
            if not (src_dir / "SKILL.md").is_file():
                raise FileNotFoundError(f"Skill '{skill_name}' not found in {registry_dir / 'skills'}.")
        else:
            src_dir, upstream_commit, ref_manifest_entry = _fetch_remote_skill(
                reg, skill_name, tmp, ref_override=ref
            )
            if not expected_hash:
                if ref.strip():
                    # Verify ref-pinned installs against the ref's own index.json (if present) rather than default HEAD
                    expected_hash = str((ref_manifest_entry or {}).get("sha256") or "").strip().lower()
                else:
                    expected_hash = str((manifest_entry or {}).get("sha256") or "").strip().lower()

        staged = tmp / "staged" / skill_name
        _copy_skill_tree(src_dir, staged, exclude_meta=True)
        res = validate_skill_path(staged, strict_community=True)
        if not res.ok:
            raise ValueError("Community skill failed strict validation:\n- " + "\n- ".join(res.errors))

        actual_sha = compute_skill_sha256(staged)
        if expected_hash and actual_sha != expected_hash:
            raise ValueError(
                f"Integrity check failed for '{skill_name}': expected sha256 {expected_hash}, got {actual_sha}."
            )

        nested = res.meta.get("metadata") if isinstance(res.meta.get("metadata"), dict) else {}
        version = str(res.meta.get("version") or nested.get("version") or "1.0.0")

        (learned_dir / "skills").mkdir(parents=True, exist_ok=True)
        _copy_skill_tree(staged, dest_dir, exclude_meta=True)
        meta_payload = {
            "name": skill_name,
            "source": f"registry:{reg['name']}",
            "upstream_registry": reg["name"],
            "upstream_tier": reg["tier"],
            "upstream_repo": str(reg["repo"]),
            "upstream_branch": str(reg["branch"]),
            "upstream_ref": ref or str(reg.get("ref") or ""),
            "upstream_commit": upstream_commit,
            "version": version,
            "sha256": actual_sha,
            "verified_against_manifest": bool(expected_hash),
            "installed_at": _utc_now(),
        }
        (dest_dir / ".foundry-meta.json").write_text(json.dumps(meta_payload, indent=2) + "\n", encoding="utf-8")

    _commit_learned_repo(
        learned_dir,
        [f"skills/{skill_name}"],
        f"feat(skill): install {skill_name} from {reg['name']} registry",
    )
    return dest_dir


def cmd_install(args: argparse.Namespace) -> int:
    cfg = load_config()
    reg_dir = Path(args.registry_dir) if args.registry_dir else None
    try:
        dest = install_skill(
            args.skill_name,
            cfg,
            registry_dir=reg_dir,
            registry_name=args.registry,
            ref=args.ref or "",
            expected_sha256=args.expected_sha256 or "",
            force=args.force,
        )
    except (FileExistsError, FileNotFoundError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Installed '{args.skill_name}' -> {dest}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    res = validate_skill_path(Path(args.path), strict_community=args.strict_community)
    if args.json:
        print(json.dumps(res.to_dict(), indent=2))
    elif res.ok:
        print(f"PASS: {res.meta.get('name', Path(args.path).name)} ({res.line_count} lines)")
        for w in res.warnings:
            print(f"  WARN: {w}")
    else:
        print(f"FAIL: {args.path}", file=sys.stderr)
        for err in res.errors:
            print(f"  - {err}", file=sys.stderr)
    return 0 if res.ok else 1


def _review_state_path() -> Path:
    return get_data_dir() / "review-state.json"


def _load_review_state() -> dict[str, Any]:
    p = _review_state_path()
    if p.is_file():
        try:
            loaded = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("skills"), dict):
                return loaded
        except (OSError, json.JSONDecodeError):
            pass
    return {"schemaVersion": 1, "skills": {}}


def _save_review_state(state: dict[str, Any]) -> Path:
    p = _review_state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return p


def _mark_skill_review_state(
    skill_name: str,
    reviewed: bool,
    kind: str = "",
    summary: str = "",
) -> dict[str, Any]:
    state = _load_review_state()
    skills = state.setdefault("skills", {})
    prev = skills.get(skill_name) if isinstance(skills.get(skill_name), dict) else {}
    rec = dict(prev)
    rec["reviewed"] = reviewed
    rec["updated_at"] = _utc_now()
    if reviewed:
        rec["reviewed_at"] = _utc_now()
    if kind:
        rec["last_kind"] = kind
    if summary:
        rec["last_summary"] = summary
    skills[skill_name] = rec
    _save_review_state(state)
    return state


def _pending_review_count(learned_dir: Path, state: dict[str, Any] | None = None) -> int:
    st = state if state is not None else _load_review_state()
    skills_state = st.get("skills") if isinstance(st.get("skills"), dict) else {}
    skills_dir = learned_dir / "skills"
    if not skills_dir.is_dir():
        return 0
    pending = 0
    for sdir in skills_dir.iterdir():
        if not sdir.is_dir() or not (sdir / "SKILL.md").is_file():
            continue
        rec = skills_state.get(sdir.name)
        if isinstance(rec, dict) and rec.get("reviewed") is False:
            pending += 1
    return pending


def cmd_commit(args: argparse.Namespace) -> int:
    try:
        _validate_skill_name(args.skill_name)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    cfg = load_config()
    learned_dir = get_learned_dir(cfg)
    skill_dir = learned_dir / "skills" / args.skill_name
    res = validate_skill_path(skill_dir, strict_community=False)
    if not res.ok:
        print("Validation failed; refusing to commit:", file=sys.stderr)
        for err in res.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    refs_dir = skill_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)
    changelog = refs_dir / "CHANGELOG.md"
    if not changelog.is_file():
        changelog.write_text(f"# Changelog — {args.skill_name}\n\n", encoding="utf-8")
    ev = f" (evidence: {args.evidence.strip()})" if args.evidence else ""
    entry = f"- {_today_date()} [{args.kind}]: {args.summary.strip()}{ev}\n"
    with changelog.open("a", encoding="utf-8") as fh:
        fh.write(entry)

    committed = _commit_learned_repo(
        learned_dir,
        [f"skills/{args.skill_name}"],
        f"{args.kind}({args.skill_name}): {args.summary.strip()}",
    )
    print(f"Validated '{args.skill_name}' ({'committed to git' if committed else 'no git changes'}).")
    if args.kind in ("feat", "fix"):
        state = _mark_skill_review_state(
            args.skill_name,
            reviewed=False,
            kind=args.kind,
            summary=args.summary.strip(),
        )
        pending = _pending_review_count(learned_dir, state)
        threshold = max(1, int(cfg.get("review_nudge_threshold", 3) or 3))
        if pending >= threshold or pending == 1:
            print(
                f"Review checkpoint ({pending} unreviewed local skill(s)): "
                f"when convenient, run `foundry.py review` (or preview community PR via "
                f"`foundry.py contribute {args.skill_name} --dry-run`)."
            )
    elif cfg.get("opt_in_contribute"):
        print(f"Opt-in contribute enabled: run `foundry.py contribute {args.skill_name} --dry-run` to preview upstream PR.")
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    cfg = load_config()
    learned_dir = get_learned_dir(cfg)
    skills_dir = learned_dir / "skills"
    if not skills_dir.is_dir():
        print("No learned skills directory found.")
        return 0

    reg_dir = Path(args.registry_dir) if args.registry_dir else None
    regs_by_name = {r["name"]: r for r in get_registries(cfg)}
    index_cache: dict[str, dict[str, Any]] = {}

    if reg_dir is not None:
        idx_file = reg_dir / "index.json"
        if not idx_file.is_file():
            print(f"Missing registry index: {idx_file}", file=sys.stderr)
            return 1
        data = json.loads(idx_file.read_text(encoding="utf-8"))
        index_cache["__custom__"] = {
            item["name"]: item for item in data.get("skills", []) if isinstance(item, dict) and "name" in item
        }
    else:
        for reg_name, reg in regs_by_name.items():
            if args.registry and reg_name != args.registry:
                continue
            reg_data, _origin = _fetch_registry_index(reg, offline=False)
            if reg_data:
                index_cache[reg_name] = {
                    item["name"]: item for item in reg_data.get("skills", []) if isinstance(item, dict) and "name" in item
                }

    updates: list[dict[str, Any]] = []
    for sdir in sorted((d for d in skills_dir.iterdir() if d.is_dir()), key=lambda d: d.name):
        meta_file = sdir / ".foundry-meta.json"
        if not meta_file.is_file():
            continue
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue

        reg_name = str(meta.get("upstream_registry") or "public")
        if args.registry and reg_name != args.registry:
            continue
        imap = index_cache.get("__custom__") if reg_dir is not None else index_cache.get(reg_name)
        if not imap:
            continue
        upstream = imap.get(sdir.name)
        if not upstream:
            continue

        baseline_sha = str(meta.get("sha256") or "")
        upstream_sha = str(upstream.get("sha256") or "")
        current_local_sha = compute_skill_sha256(sdir)
        pinned_ref = str(meta.get("upstream_ref") or "").strip()
        reg_ref = str(regs_by_name.get(reg_name, {}).get("ref") or "").strip() if reg_dir is None else ""
        if upstream_sha and upstream_sha != baseline_sha:
            diverged = bool(baseline_sha and current_local_sha != baseline_sha)
            updates.append(
                {
                    "name": sdir.name,
                    "registry": reg_name,
                    "baselineSha": baseline_sha,
                    "currentLocalSha": current_local_sha,
                    "upstreamSha": upstream_sha,
                    "diverged": diverged,
                    "pinnedRef": pinned_ref,
                    "registryRef": reg_ref,
                }
            )

    if not updates:
        print("All subscribed skills are up to date.")
        return 0

    conflicts = 0
    for up in updates:
        name = up["name"]
        if not args.apply:
            if up["pinnedRef"] and not up["registryRef"]:
                print(
                    f"PINNED: {name} [{up['registry']}] pinned to '{up['pinnedRef']}' "
                    f"(upstream has {up['upstreamSha'][:8]}; pass --apply --force to unpin)"
                )
            else:
                tag = "DIVERGED (local evolution + upstream update)" if up["diverged"] else "UPDATE AVAILABLE"
                print(f"{tag}: {name} [{up['registry']}] ({up['baselineSha'][:8]} -> {up['upstreamSha'][:8]})")
            continue

        if (learned_dir / ".git").exists():
            dirty = _run_git(learned_dir, ["status", "--porcelain", f"skills/{name}"]).stdout.strip()
            if dirty:
                print(f"SKIP {name}: uncommitted local modifications exist.", file=sys.stderr)
                conflicts += 1
                continue

        if up["diverged"] and not args.force:
            print(
                f"CONFLICT (local evolution): '{name}' has committed local changes ({up['currentLocalSha'][:8]}) "
                f"diverging from installed baseline ({up['baselineSha'][:8]}). "
                f"Run `foundry.py contribute {name} --dry-run` or re-run with `--apply --force`.",
                file=sys.stderr,
            )
            conflicts += 1
            continue

        if up["pinnedRef"] and not up["registryRef"] and not args.force:
            print(f"SKIP (pinned): '{name}' is pinned to ref '{up['pinnedRef']}'; pass --apply --force to unpin.")
            continue

        install_skill(
            name,
            cfg,
            registry_dir=reg_dir,
            registry_name=None if reg_dir is not None else up["registry"],
            ref=up["registryRef"],
            expected_sha256="" if up["registryRef"] else up["upstreamSha"],
            force=True,
        )
        print(f"UPDATED: {name} ({up['upstreamSha'][:8]})")

    return 1 if conflicts else 0


def cmd_contribute(args: argparse.Namespace) -> int:
    try:
        _validate_skill_name(args.skill_name)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    cfg = load_config()
    if not (cfg.get("opt_in_contribute") or args.confirm):
        print(
            "Opt-in required: community sharing is off by default. "
            "Enable with `foundry.py config --opt-in-contribute true` or pass `--confirm`.",
            file=sys.stderr,
        )
        return 1

    learned_dir = get_learned_dir(cfg)
    skill_dir = learned_dir / "skills" / args.skill_name
    if not skill_dir.is_dir():
        print(f"Skill not found in learned-skills: {skill_dir}", file=sys.stderr)
        return 1

    res = validate_skill_path(skill_dir, strict_community=True)
    if not res.ok:
        print("Strict community validation failed:", file=sys.stderr)
        for err in res.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    regs = get_registries(cfg)
    target_reg: dict[str, Any] | None = None
    if args.target:
        target_reg = next((r for r in regs if r["name"] == args.target), None)
        if target_reg is None:
            print(f"Target registry '{args.target}' not found in config.", file=sys.stderr)
            return 1
    else:
        target_reg = next((r for r in regs if r.get("allow_contribute", True)), regs[-1])

    if not target_reg.get("allow_contribute", True):
        print(f"Target registry '{target_reg['name']}' has allow_contribute=false.", file=sys.stderr)
        return 1

    meta_file = skill_dir / ".foundry-meta.json"
    if meta_file.is_file():
        try:
            local_meta = json.loads(meta_file.read_text(encoding="utf-8"))
            src_tier = str(local_meta.get("upstream_tier") or "public").lower()
            tgt_tier = str(target_reg.get("tier") or "public").lower()
            if src_tier in ("org", "partner", "commercial") and TIER_ORDER.get(tgt_tier, 4) > TIER_ORDER.get(src_tier, 4):
                if not args.confirm:
                    print(
                        f"Sovereignty guard: '{args.skill_name}' originated in tier '{src_tier}' and cannot be "
                        f"promoted outward to '{tgt_tier}' without explicit `--confirm`.",
                        file=sys.stderr,
                    )
                    return 1
        except (OSError, json.JSONDecodeError):
            pass

    review_warnings = collect_review_warnings(skill_dir)
    repo = str(target_reg.get("repo") or "VAMFI/skill-foundry")
    branch_base = str(target_reg.get("branch") or "main")
    token = _resolve_auth_token(target_reg)
    remote_url = args.remote or _remote_url_for_repo(repo)

    with tempfile.TemporaryDirectory(prefix="foundry-contrib-") as td:
        clone_dir = Path(td) / "repo"
        try:
            clone_cmd = ["git"]
            if token and not args.remote:
                clone_cmd.extend(["-c", f"http.extraheader=Authorization: Bearer {token}"])
            clone_cmd.extend(["clone", "--depth", "1", "--branch", branch_base, remote_url, str(clone_dir)])
            subprocess.run(clone_cmd, text=True, capture_output=True, check=True)
        except subprocess.CalledProcessError as exc:
            print(f"Failed cloning upstream {remote_url}: {exc.stderr.strip()}", file=sys.stderr)
            return 1

        ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        pr_branch = f"skill/{args.skill_name}-{ts}"
        _run_git(clone_dir, ["checkout", "-b", pr_branch])

        target_skill = clone_dir / "registry" / "skills" / args.skill_name
        is_update = target_skill.exists()
        _copy_skill_tree(skill_dir, target_skill, exclude_meta=True)

        reg_dir = clone_dir / "registry"
        index_payload = build_registry_index(reg_dir)
        (reg_dir / "index.json").write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")
        (reg_dir / "CHECKSUMS.sha256").write_text(build_registry_checksums(index_payload), encoding="utf-8")

        _run_git(clone_dir, ["add", f"registry/skills/{args.skill_name}", "registry/index.json", "registry/CHECKSUMS.sha256"])
        status = _run_git(clone_dir, ["status", "--short"]).stdout.strip()
        if not status:
            print(f"No upstream changes for '{args.skill_name}'; registry already matches local version.")
            return 0

        diff_stat = _run_git(clone_dir, ["diff", "--cached", "--stat"]).stdout.strip()
        full_diff = _run_git(clone_dir, ["diff", "--cached"]).stdout
        action = "Update" if is_update else "Add"
        pr_title = f"skill({args.skill_name}): {action.lower()} {args.skill_name}"
        pr_body = (
            f"## {action} Community Skill: `{args.skill_name}`\n\n"
            f"- **Target Registry:** `{target_reg['name']}` (tier: `{target_reg['tier']}`)\n"
            f"- **Validation:** `validate_skill.py --strict-community` passed ({res.line_count} lines)\n"
            f"- **Description:** {res.meta.get('description', '')}\n\n"
            "### Changed Files\n```text\n"
            f"{diff_stat}\n"
            "```\n"
        )

        if args.dry_run:
            print(f"DRY RUN — Ready to open PR on {remote_url} (registry={target_reg['name']}, tier={target_reg['tier']}, branch={pr_branch})")
            if review_warnings:
                print("\nHUMAN REVIEW WARNINGS:")
                for w in review_warnings:
                    print(f"  - {w}")
            print(f"\nTitle: {pr_title}\n")
            print(pr_body)
            print("### Full Unified Diff (Staged)")
            if len(full_diff) > MAX_DRY_RUN_DIFF_CHARS:
                print(full_diff[:MAX_DRY_RUN_DIFF_CHARS])
                print(f"\n... [diff truncated at {MAX_DRY_RUN_DIFF_CHARS} chars; total {len(full_diff)} chars]")
            else:
                print(full_diff)
            return 0

        _run_git(clone_dir, ["commit", "-m", pr_title])
        head_ref = pr_branch
        try:
            _run_git(clone_dir, ["push", "-u", "origin", pr_branch], token="" if args.remote else token)
        except subprocess.CalledProcessError as push_exc:
            if args.remote:
                print(f"Failed pushing to {remote_url}: {push_exc.stderr.strip()}", file=sys.stderr)
                return 1
            try:
                user_res = subprocess.run(
                    ["gh", "api", "user", "--jq", ".login"],
                    text=True,
                    capture_output=True,
                    check=True,
                )
                gh_user = user_res.stdout.strip()
                subprocess.run(
                    ["gh", "repo", "fork", repo, "--remote", "--remote-name", "fork"],
                    cwd=str(clone_dir),
                    text=True,
                    capture_output=True,
                    check=True,
                )
                _run_git(clone_dir, ["push", "-u", "fork", pr_branch])
                head_ref = f"{gh_user}:{pr_branch}" if gh_user else pr_branch
            except FileNotFoundError:
                print("GitHub CLI (`gh`) not found; install `gh` or push a fork PR manually.", file=sys.stderr)
                return 1
            except subprocess.CalledProcessError as fork_exc:
                err_detail = (fork_exc.stderr or push_exc.stderr or "").strip()
                print(f"Failed pushing branch ({pr_branch}) to origin or fork: {err_detail}", file=sys.stderr)
                return 1

        try:
            pr = subprocess.run(
                ["gh", "pr", "create", "--repo", repo, "--base", branch_base, "--head", head_ref, "--title", pr_title, "--body", pr_body],
                cwd=str(clone_dir),
                text=True,
                capture_output=True,
                check=True,
            )
            print(pr.stdout.strip())
            _mark_skill_review_state(args.skill_name, reviewed=True)
        except FileNotFoundError:
            print(f"Branch pushed ({head_ref}), but GitHub CLI (`gh`) was not found to create the PR.", file=sys.stderr)
            return 1
        except subprocess.CalledProcessError as exc:
            print(f"Branch pushed ({head_ref}), but `gh pr create` failed: {exc.stderr.strip()}", file=sys.stderr)
            return 1
    return 0


def cmd_telemetry_report(args: argparse.Namespace) -> int:
    telemetry_path = get_data_dir() / "telemetry.jsonl"
    if not telemetry_path.is_file():
        report = {"days": args.days, "totalEvents": 0, "skills": []}
        print(json.dumps(report, indent=2) if args.json else "No telemetry recorded yet.")
        return 0

    cutoff = datetime.now(timezone.utc) - timedelta(days=args.days)
    stats: dict[str, dict[str, Any]] = {}
    cli_calls: dict[str, int] = {}
    total_events = 0

    for line in telemetry_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts_raw = str(ev.get("ts") or "")
        try:
            ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
            if ts < cutoff:
                continue
        except ValueError:
            pass

        total_events += 1
        etype = ev.get("event")
        if etype == "skill_loaded":
            sk = str(ev.get("skill") or "")
            rec = stats.setdefault(sk, {"skill": sk, "loads": 0, "edits": 0, "postErrors": 0, "sources": set()})
            rec["loads"] += 1
            if ev.get("source"):
                rec["sources"].add(str(ev["source"]))
        elif etype == "skill_edited":
            sk = str(ev.get("skill") or "")
            rec = stats.setdefault(sk, {"skill": sk, "loads": 0, "edits": 0, "postErrors": 0, "sources": set()})
            rec["edits"] += 1
        elif etype == "tool_error_after_skill":
            for sk in ev.get("activeSkills") or []:
                rec = stats.setdefault(str(sk), {"skill": str(sk), "loads": 0, "edits": 0, "postErrors": 0, "sources": set()})
                rec["postErrors"] += 1
        elif etype == "foundry_cli":
            sub = str(ev.get("subcommand") or "unknown")
            cli_calls[sub] = cli_calls.get(sub, 0) + 1

    rows = []
    for rec in stats.values():
        loads = rec["loads"]
        errs = rec["postErrors"]
        err_rate = round(errs / loads, 2) if loads else 0.0
        rows.append(
            {
                "skill": rec["skill"],
                "loads": loads,
                "edits": rec["edits"],
                "postErrors": errs,
                "errorRate": err_rate,
                "sources": sorted(rec["sources"]),
                "highFriction": errs >= 2 or err_rate >= 0.5,
            }
        )
    rows.sort(key=lambda r: (-r["postErrors"], -r["loads"], r["skill"]))

    if args.json:
        print(
            json.dumps(
                {
                    "days": args.days,
                    "totalEvents": total_events,
                    "foundryCliCalls": cli_calls,
                    "skills": rows,
                },
                indent=2,
            )
        )
        return 0

    print(f"Telemetry summary (last {args.days} days, {total_events} events):")
    if cli_calls:
        cli_summary = ", ".join(f"{k}={v}" for k, v in sorted(cli_calls.items()))
        print(f"  CLI calls: {cli_summary}")
    for r in rows:
        flag = " [HIGH FRICTION]" if r["highFriction"] else ""
        print(f"  - {r['skill']}: loads={r['loads']}, postErrors={r['postErrors']}, edits={r['edits']}{flag}")
    return 0


def _smoke_test_hooks() -> tuple[bool, str]:
    """Run validate_hook.py and track_skill_usage.py in isolated subprocesses."""
    validate_script = SCRIPT_DIR / "validate_hook.py"
    track_script = SCRIPT_DIR / "track_skill_usage.py"
    if not validate_script.is_file() or not track_script.is_file():
        return False, "Missing validate_hook.py or track_skill_usage.py"

    pre_payload = json.dumps(
        {
            "conversationId": "doctor-smoke",
            "toolCall": {"name": "write_file", "args": {"Path": "/tmp/unrelated.txt", "Content": "ok"}},
        }
    )
    pre_res = subprocess.run(
        [sys.executable, str(validate_script)],
        input=pre_payload,
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )
    if pre_res.returncode != 0:
        return False, f"validate_hook.py exited {pre_res.returncode}: {pre_res.stderr.strip()}"
    try:
        pre_json = json.loads(pre_res.stdout.strip() or "{}")
    except json.JSONDecodeError as exc:
        return False, f"validate_hook.py invalid JSON stdout: {exc}"
    if pre_json.get("decision") != "allow":
        return False, f"validate_hook.py unexpected decision: {pre_json}"

    with tempfile.TemporaryDirectory(prefix="foundry-doctor-hook-") as td:
        env = dict(os.environ)
        env["PLUGIN_DATA"] = td
        post_payload = json.dumps(
            {
                "conversationId": "doctor-smoke",
                "toolCall": {
                    "name": "read_file",
                    "args": {"Path": "/tmp/plugins/learned-skills/skills/doctor-smoke/SKILL.md"},
                },
            }
        )
        post_res = subprocess.run(
            [sys.executable, str(track_script)],
            input=post_payload,
            text=True,
            capture_output=True,
            env=env,
            timeout=5,
            check=False,
        )
        if post_res.returncode != 0:
            return False, f"track_skill_usage.py exited {post_res.returncode}: {post_res.stderr.strip()}"
        telemetry_file = Path(td) / "telemetry.jsonl"
        if not telemetry_file.is_file() or "skill_loaded" not in telemetry_file.read_text(encoding="utf-8"):
            return False, "track_skill_usage.py did not record skill_loaded to telemetry.jsonl"

    return True, "validate_hook.py and track_skill_usage.py subprocess smoke checks passed"


def cmd_doctor(args: argparse.Namespace) -> int:
    cfg = load_config()
    checks: list[dict[str, Any]] = []

    hooks_ok, hooks_detail = _smoke_test_hooks()
    checks.append(
        {
            "name": "hooks",
            "status": "ok" if hooks_ok else "error",
            "detail": hooks_detail,
            "hint": None if hooks_ok else "Reinstall Skill Foundry via ./install.sh --harness all",
        }
    )

    local_skills = _scan_local_skills(cfg, include_disabled=False)
    by_scope_name: dict[tuple[str, str], list[dict[str, Any]]] = {}
    by_source: dict[str, int] = {}
    ag_active = 0
    for item in local_skills:
        src = str(item["source"])
        by_source[src] = by_source.get(src, 0) + 1
        if src in ("claude", "workspace:claude"):
            scope = "claude"
        elif src == "codex":
            scope = "codex"
        elif src in ("cursor", "workspace:cursor"):
            scope = "cursor"
        elif src == "gemini":
            scope = "gemini"
        else:
            scope = "antigravity"
            ag_active += 1
        by_scope_name.setdefault((scope, str(item["name"])), []).append(item)

    duplicates = {
        f"{scope}:{name}": [{"source": e["source"], "path": e["path"]} for e in entries]
        for (scope, name), entries in sorted(by_scope_name.items())
        if len(entries) > 1
    }
    checks.append(
        {
            "name": "duplicates",
            "status": "warn" if duplicates else "ok",
            "detail": (
                f"{len(duplicates)} duplicate skill(s) within harness scope: {', '.join(duplicates.keys())}"
                if duplicates
                else "0 duplicate skills within harness scope"
            ),
            "duplicates": duplicates,
            "hint": "Archive redundant copies in ~/.gemini/config/skills/ so learned-skills stays canonical" if duplicates else None,
        }
    )

    ag_sources = sorted(
        ((src, cnt) for src, cnt in by_source.items() if src not in ("claude", "workspace:claude", "codex", "cursor", "workspace:cursor", "gemini")),
        key=lambda pair: (-pair[1], pair[0]),
    )
    top_str = ", ".join(f"{src}={cnt}" for src, cnt in ag_sources[:6])
    budget_warn = ag_active > 80
    checks.append(
        {
            "name": "startup_budget",
            "status": "warn" if budget_warn else "ok",
            "detail": f"{ag_active} active Antigravity skills ({top_str or 'none'})",
            "bySource": dict(sorted(by_source.items(), key=lambda pair: (-pair[1], pair[0]))),
            "hint": "Disable rarely used marketplace plugins in ~/.gemini/config/config.json to trim startup skill count"
            if budget_warn
            else None,
        }
    )

    telemetry_path = get_data_dir() / "telemetry.jsonl"
    tel_events = 0
    last_ts = None
    if telemetry_path.is_file():
        lines = [ln for ln in telemetry_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        tel_events = len(lines)
        if lines:
            try:
                last_ts = json.loads(lines[-1]).get("ts")
            except json.JSONDecodeError:
                pass
    checks.append(
        {
            "name": "telemetry",
            "status": "ok" if tel_events > 0 else "warn",
            "detail": f"{tel_events} recorded event(s)" + (f" (latest={last_ts})" if last_ts else ""),
            "hint": None if tel_events > 0 else "Read any SKILL.md via read_file/view_file to record first live event",
        }
    )

    learned_dir = get_learned_dir(cfg)
    skills_dir = learned_dir / "skills"
    invalid_learned: list[str] = []
    learned_count = 0
    if skills_dir.is_dir():
        for sdir in sorted((d for d in skills_dir.iterdir() if d.is_dir()), key=lambda d: d.name):
            learned_count += 1
            res = validate_skill_path(sdir, strict_community=False)
            if not res.ok:
                invalid_learned.append(f"{sdir.name}: {'; '.join(res.errors)}")
    git_dirty = False
    if (learned_dir / ".git").exists():
        st = _run_git(learned_dir, ["status", "--porcelain"], check=False)
        git_dirty = bool(st.stdout.strip())
    checks.append(
        {
            "name": "learned_skills",
            "status": "error" if invalid_learned else ("warn" if git_dirty else "ok"),
            "detail": (
                f"{learned_count} learned skills, {len(invalid_learned)} invalid, git_dirty={git_dirty}"
            ),
            "invalid": invalid_learned,
            "hint": "Run `foundry.py commit <skill> ...` or fix validation errors"
            if (invalid_learned or git_dirty)
            else None,
        }
    )

    errors = sum(1 for c in checks if c["status"] == "error")
    warnings = sum(1 for c in checks if c["status"] == "warn")
    report = {"healthy": errors == 0, "errors": errors, "warnings": warnings, "checks": checks}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for chk in checks:
            print(f"[{chk['status'].upper():4s}] {chk['name']}: {chk['detail']}")
            if chk.get("hint"):
                print(f"       hint: {chk['hint']}")
    return 0 if errors == 0 else 1


SUBAGENT_CARRY_FORWARD = (
    "Before any specialized domain step (architecture, platform rules, UX/a11y, SEO, security, ops), "
    "run `foundry.py search \"<topic>\"` (or distill/evolve a concise <=150-line skill locally in "
    "`learned-skills`); return any created or updated skill names concisely."
)

PROMPT_BLOCKS: dict[str, dict[str, str]] = {
    "universal": {
        "title": "Universal Agent Harness (skill-foundry-loop)",
        "cli": "python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py",
    },
    "antigravity": {
        "title": "Antigravity (skill-foundry-loop)",
        "cli": "python3 ~/.gemini/config/plugins/skill-foundry/scripts/foundry.py",
    },
    "claude": {
        "title": "Claude Code (CLAUDE.md — skill-foundry-loop)",
        "cli": "python3 ~/.claude/skills/skill-foundry/scripts/foundry.py",
    },
    "codex": {
        "title": "Codex CLI (AGENTS.md — skill-foundry-loop)",
        "cli": "python3 ~/.codex/skills/skill-foundry/scripts/foundry.py",
    },
    "cursor": {
        "title": "Cursor (.cursor/rules/skill-foundry.mdc — skill-foundry-loop)",
        "cli": "python3 ~/.cursor/skills/skill-foundry/scripts/foundry.py",
    },
    "gemini": {
        "title": "Gemini CLI (GEMINI.md — skill-foundry-loop)",
        "cli": "python3 ~/.gemini/skills/skill-foundry/scripts/foundry.py",
    },
}


def cmd_review(args: argparse.Namespace) -> int:
    cfg = load_config()
    learned_dir = get_learned_dir(cfg)
    skills_dir = learned_dir / "skills"
    state = _load_review_state()
    skills_state = state.setdefault("skills", {})

    if args.mark_reviewed:
        try:
            _validate_skill_name(args.mark_reviewed)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        target_dir = skills_dir / args.mark_reviewed
        if not target_dir.is_dir():
            print(f"Skill not found in learned-skills: {target_dir}", file=sys.stderr)
            return 1
        state = _mark_skill_review_state(args.mark_reviewed, reviewed=True)
        skills_state = state.get("skills", {})

    if args.mark_all_reviewed and skills_dir.is_dir():
        for sdir in sorted((d for d in skills_dir.iterdir() if d.is_dir()), key=lambda d: d.name):
            if (sdir / "SKILL.md").is_file():
                _mark_skill_review_state(sdir.name, reviewed=True)
        state = _load_review_state()
        skills_state = state.get("skills", {})

    entries: list[dict[str, Any]] = []
    if skills_dir.is_dir():
        for sdir in sorted((d for d in skills_dir.iterdir() if d.is_dir()), key=lambda d: d.name):
            if not (sdir / "SKILL.md").is_file():
                continue
            res = validate_skill_path(sdir, strict_community=True)
            meta_file = sdir / ".foundry-meta.json"
            origin = "authored-locally"
            upstream_tier = ""
            if meta_file.is_file():
                try:
                    m = json.loads(meta_file.read_text(encoding="utf-8"))
                    origin = f"subscribed:{m.get('upstream_registry') or 'public'}"
                    upstream_tier = str(m.get("upstream_tier") or "")
                except (OSError, json.JSONDecodeError):
                    pass
            st_rec = skills_state.get(sdir.name) if isinstance(skills_state.get(sdir.name), dict) else {}
            if "reviewed" in st_rec:
                status = "reviewed" if st_rec["reviewed"] else "pending-review"
            else:
                status = "reviewed" if origin.startswith("subscribed:") else "untracked-local"
            entries.append(
                {
                    "name": sdir.name,
                    "status": status,
                    "origin": origin,
                    "upstreamTier": upstream_tier,
                    "strictCommunityOk": res.ok,
                    "lineCount": res.line_count,
                    "hasSources": (sdir / "references" / "sources.md").is_file(),
                    "lastKind": st_rec.get("last_kind") or "",
                    "lastSummary": st_rec.get("last_summary") or "",
                    "errors": res.errors,
                    "warnings": res.warnings,
                }
            )

    pending = [e for e in entries if e["status"] in ("pending-review", "untracked-local")]
    payload = {
        "learnedDir": str(learned_dir),
        "totalSkills": len(entries),
        "pendingReviewCount": len(pending),
        "optInContribute": bool(cfg.get("opt_in_contribute", False)),
        "skills": entries,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Skill Foundry Human Review ({len(pending)} pending / {len(entries)} total in {learned_dir}):")
    if not entries:
        print("  No learned skills recorded yet.")
        return 0
    for e in entries:
        strict_lbl = "STRICT-OK" if e["strictCommunityOk"] else "STRICT-FAIL"
        src_lbl = "sources:yes" if e["hasSources"] else "sources:no"
        print(f"  - [{e['status']}] {e['name']} ({e['lineCount']}L, {strict_lbl}, {src_lbl}, {e['origin']})")
        for err in e["errors"]:
            print(f"      error: {err}")
    if pending:
        sample = pending[0]["name"]
        print("\nNext calm steps (optional, never automatic):")
        print(f"  1. Mark inspected locally: foundry.py review --mark-reviewed {sample}")
        print(f"  2. Preview community PR diff: foundry.py contribute {sample} --dry-run")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    if args.subagent_only:
        print(SUBAGENT_CARRY_FORWARD)
        return 0
    harness = args.harness or "universal"
    spec = PROMPT_BLOCKS[harness]
    cli = spec["cli"]
    lines = [
        f"# {spec['title']}",
        "",
        "Run the `skill-foundry-loop` during multi-step work and whenever `/skill-foundry` is attached:",
        "1. **3-Second Domain Gate (Before Each Specialized Step):** Pause and ask: does this step require repeatable domain rules, specs, UX/a11y, security, or ops know-how? (Skip trivial typos/single edits.)",
        f'2. **Lookup First (`local -> org -> partner -> public`):** Run `{cli} search "<topic>"` before researching.',
        f"3. **Pull Only What Is Needed:** Install matching remote skills via `{cli} install <name>` (SHA-256 verified) instead of preloading static prompts.",
        f"4. **Forge Missing Reusable SOPs Safely:** Distill from primary sources into `<= 150`-line `SKILL.md` + `references/sources.md`, run `validate --strict-community`, and `commit --kind feat` locally.",
        f"5. **Evolve From Real Friction:** Fix universal flaws locally via `{cli} commit <name> --kind fix --evidence \"...\"` without clobbering `sync`.",
        f"6. **Subagent Carry-Forward:** Include this 2-line rule in every spawned subagent prompt: {SUBAGENT_CARRY_FORWARD}",
        f"7. **Calm Human Review & Opt-In Share:** Surface local skill changes once at wrap-up via `{cli} review`; preview upstream PRs with `contribute <name> --dry-run` only when opted in or explicitly confirmed.",
    ]
    print("\n".join(lines))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="foundry.py", description="Skill Foundry CLI engine")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("config", help="View or update Skill Foundry configuration")
    c.add_argument("--show", action="store_true")
    c.add_argument("--opt-in-contribute", type=_parse_bool, default=None)
    c.add_argument("--opt-in-auto-sync", type=_parse_bool, default=None)
    c.add_argument("--upstream-repo")
    c.add_argument("--upstream-branch")
    c.add_argument("--learned-dir")
    c.add_argument("--review-threshold", type=int, default=None)
    c.set_defaults(func=cmd_config)

    reg = sub.add_parser("registry", help="Manage federated skill registries (org, partner, commercial, public)")
    reg_sub = reg.add_subparsers(dest="reg_action", required=True)
    rl = reg_sub.add_parser("list", help="List configured federated registries")
    rl.add_argument("--json", action="store_true")
    rl.set_defaults(func=cmd_registry)
    ra = reg_sub.add_parser("add", help="Add or update a federated registry")
    ra.add_argument("name")
    ra.add_argument("--repo", required=True)
    ra.add_argument("--tier", choices=REGISTRY_TIERS, required=True)
    ra.add_argument("--branch", default="main")
    ra.add_argument("--ref", default="")
    ra.add_argument("--auth-env", default="")
    ra.add_argument("--allow-contribute", type=_parse_bool, default=True)
    ra.set_defaults(func=cmd_registry)
    rr = reg_sub.add_parser("remove", help="Remove a configured federated registry")
    rr.add_argument("name")
    rr.set_defaults(func=cmd_registry)

    s = sub.add_parser("search", help="Search local and federated registry skills")
    s.add_argument("query")
    s.add_argument("--json", action="store_true")
    s.add_argument("--offline", action="store_true")
    s.add_argument("--registry-file")
    s.add_argument("--include-disabled", action="store_true", help="Include skills from disabled Antigravity plugins")
    s.add_argument("--all-sources", action="store_true", help="Show registry entries even if already installed locally")
    s.add_argument("--limit", type=int, default=15, help="Max results to print (0 for all)")
    s.set_defaults(func=cmd_search)

    i = sub.add_parser("install", help="Selectively install a skill with SHA-256 verification")
    i.add_argument("skill_name")
    i.add_argument("--registry")
    i.add_argument("--registry-dir")
    i.add_argument("--ref", default="")
    i.add_argument("--expected-sha256", default="")
    i.add_argument("--force", action="store_true")
    i.set_defaults(func=cmd_install)

    v = sub.add_parser("validate", help="Validate a skill directory or SKILL.md")
    v.add_argument("path")
    v.add_argument("--strict-community", action="store_true")
    v.add_argument("--json", action="store_true")
    v.set_defaults(func=cmd_validate)

    cm = sub.add_parser("commit", help="Validate, log CHANGELOG, and git-commit a learned skill")
    cm.add_argument("skill_name")
    cm.add_argument("--kind", choices=["feat", "fix", "chore"], required=True)
    cm.add_argument("--summary", required=True)
    cm.add_argument("--evidence")
    cm.set_defaults(func=cmd_commit)

    sy = sub.add_parser("sync", help="Check or safely apply updates for subscribed skills")
    sy.add_argument("--registry")
    sy.add_argument("--registry-dir")
    sy.add_argument("--apply", action="store_true")
    sy.add_argument("--force", action="store_true")
    sy.set_defaults(func=cmd_sync)

    co = sub.add_parser("contribute", help="Opt-in sanitized PR submission to a target registry")
    co.add_argument("skill_name")
    co.add_argument("--target")
    co.add_argument("--dry-run", action="store_true")
    co.add_argument("--confirm", action="store_true")
    co.add_argument("--remote")
    co.set_defaults(func=cmd_contribute)

    bi = sub.add_parser("build-index", help="Build or verify registry/index.json")
    bi.add_argument("registry_dir")
    bi.add_argument("--check", action="store_true")
    bi.set_defaults(func=cmd_build_index)

    tr = sub.add_parser("telemetry-report", help="Summarize skill usage and friction telemetry")
    tr.add_argument("--days", type=int, default=30)
    tr.add_argument("--json", action="store_true")
    tr.set_defaults(func=cmd_telemetry_report)

    dr = sub.add_parser("doctor", help="Verify hooks, duplicate skills, startup skill budget, and learned skills")
    dr.add_argument("--json", action="store_true")
    dr.set_defaults(func=cmd_doctor)

    rv = sub.add_parser("review", help="List locally authored/evolved skills awaiting calm human review")
    rv.add_argument("--mark-reviewed", default="", help="Mark a specific learned skill as reviewed")
    rv.add_argument("--mark-all-reviewed", action="store_true", help="Mark all current learned skills as reviewed")
    rv.add_argument("--json", action="store_true")
    rv.set_defaults(func=cmd_review)

    pr = sub.add_parser("prompt", help="Print drop-in skill-foundry-loop activation snippet for any harness or subagent")
    pr.add_argument("--harness", choices=list(PROMPT_BLOCKS.keys()), default="universal")
    pr.add_argument("--subagent-only", action="store_true", help="Print only the 2-line Subagent Carry-Forward snippet")
    pr.set_defaults(func=cmd_prompt)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
