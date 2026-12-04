#!/usr/bin/env python3
"""Integration tests for plugin/scripts/foundry.py."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "plugin" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import foundry  # noqa: E402


SKILL_A = """---
name: api-contract-check
description: >-
  Verify OpenAPI schemas and backward compatibility across client and server
  endpoints before deploying breaking changes.
license: MIT
metadata:
  version: "1.0.0"
  tags: [api, openapi, testing]
---

# API Contract Check

1. Compare OpenAPI diff against base branch.
2. Reject breaking field removals without a version bump.
"""


def _init_git_repo(path: Path) -> None:
    subprocess.run(["git", "init", "-b", "main"], cwd=str(path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "Test Bot"], cwd=str(path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(path), check=True, capture_output=True)


class TestFoundryCLI(unittest.TestCase):
    def setUp(self) -> None:
        self._old_plugin_data = os.environ.get("PLUGIN_DATA")
        self._old_home = os.environ.get("HOME")
        self._old_cwd = Path.cwd()
        self._td = tempfile.TemporaryDirectory()
        self.root = Path(self._td.name)
        self.fake_home = self.root / "home"
        self.fake_home.mkdir()
        self.work_cwd = self.root / "work"
        self.work_cwd.mkdir()
        self.data_dir = self.root / "plugin_data"
        self.learned_dir = self.root / "learned-skills"
        self.registry_dir = self.root / "registry"
        os.environ["HOME"] = str(self.fake_home)
        os.environ["PLUGIN_DATA"] = str(self.data_dir)
        os.chdir(self.work_cwd)

        (self.learned_dir / "skills").mkdir(parents=True)
        _init_git_repo(self.learned_dir)
        (self.learned_dir / "skills" / ".gitkeep").write_text("", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=str(self.learned_dir), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=str(self.learned_dir), check=True, capture_output=True)

        foundry.main(["config", "--learned-dir", str(self.learned_dir)])

    def tearDown(self) -> None:
        os.chdir(self._old_cwd)
        if self._old_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = self._old_home
        if self._old_plugin_data is None:
            os.environ.pop("PLUGIN_DATA", None)
        else:
            os.environ["PLUGIN_DATA"] = self._old_plugin_data
        self._td.cleanup()

    def _create_registry_skill(self, name: str, content: str) -> Path:
        sdir = self.registry_dir / "skills" / name
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "SKILL.md").write_text(content, encoding="utf-8")
        refs = sdir / "references"
        refs.mkdir(exist_ok=True)
        (refs / "sources.md").write_text("- https://swagger.io/specification/\n", encoding="utf-8")
        return sdir

    def test_config_defaults_and_opt_in_toggle(self) -> None:
        cfg = foundry.load_config()
        self.assertFalse(cfg["opt_in_contribute"])
        self.assertFalse(cfg["opt_in_auto_sync"])

        foundry.main(["config", "--opt-in-contribute", "true", "--opt-in-auto-sync", "true"])
        updated = foundry.load_config()
        self.assertTrue(updated["opt_in_contribute"])
        self.assertTrue(updated["opt_in_auto_sync"])

    def test_build_index_and_check_freshness(self) -> None:
        self._create_registry_skill("api-contract-check", SKILL_A)
        self.assertEqual(foundry.main(["build-index", str(self.registry_dir)]), 0)
        checksums_file = self.registry_dir / "CHECKSUMS.sha256"
        self.assertTrue(checksums_file.is_file())
        self.assertIn("  skills/api-contract-check\n", checksums_file.read_text(encoding="utf-8"))
        self.assertEqual(foundry.main(["build-index", str(self.registry_dir), "--check"]), 0)

        # Tamper CHECKSUMS.sha256 -> check must detect stale checksum manifest
        checksums_file.write_text("0" * 64 + "  skills/api-contract-check\n", encoding="utf-8")
        self.assertEqual(foundry.main(["build-index", str(self.registry_dir), "--check"]), 1)
        self.assertEqual(foundry.main(["build-index", str(self.registry_dir)]), 0)

        # Mutate skill -> check must detect stale index
        sfile = self.registry_dir / "skills" / "api-contract-check" / "SKILL.md"
        sfile.write_text(SKILL_A + "\n3. Validate mock responses.\n", encoding="utf-8")
        self.assertEqual(foundry.main(["build-index", str(self.registry_dir), "--check"]), 1)

    def test_search_install_sync_and_commit(self) -> None:
        self._create_registry_skill("api-contract-check", SKILL_A)
        foundry.main(["build-index", str(self.registry_dir)])

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = foundry.main(["search", "openapi", "--json", "--offline", "--registry-file", str(self.registry_dir / "index.json")])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["matches"][0]["name"], "api-contract-check")

        # Install selectively
        rc_inst = foundry.main(["install", "api-contract-check", "--registry-dir", str(self.registry_dir)])
        self.assertEqual(rc_inst, 0)
        installed_dir = self.learned_dir / "skills" / "api-contract-check"
        self.assertTrue((installed_dir / "SKILL.md").is_file())
        self.assertTrue((installed_dir / ".foundry-meta.json").is_file())

        # Modify upstream & rebuild index -> sync detects update and applies cleanly
        (self.registry_dir / "skills" / "api-contract-check" / "SKILL.md").write_text(
            SKILL_A + "\n3. Check response status codes.\n", encoding="utf-8"
        )
        foundry.main(["build-index", str(self.registry_dir)])

        sync_buf = io.StringIO()
        with redirect_stdout(sync_buf):
            self.assertEqual(foundry.main(["sync", "--registry-dir", str(self.registry_dir)]), 0)
        self.assertIn("UPDATE AVAILABLE: api-contract-check", sync_buf.getvalue())

        self.assertEqual(foundry.main(["sync", "--registry-dir", str(self.registry_dir), "--apply"]), 0)
        self.assertIn("Check response status codes", (installed_dir / "SKILL.md").read_text(encoding="utf-8"))

        # Evolve & commit locally
        (installed_dir / "SKILL.md").write_text(
            SKILL_A + "\n3. Check response status codes and headers.\n", encoding="utf-8"
        )
        self.assertEqual(
            foundry.main(["commit", "api-contract-check", "--kind", "fix", "--summary", "Add header check"]),
            0,
        )
        self.assertIn("Add header check", (installed_dir / "references" / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_contribute_dry_run_enforces_opt_in_and_produces_diff(self) -> None:
        # Prepare a bare upstream git repo with registry/
        upstream_work = self.root / "upstream_work"
        upstream_work.mkdir()
        _init_git_repo(upstream_work)
        (upstream_work / "registry" / "skills").mkdir(parents=True)
        foundry.main(["build-index", str(upstream_work / "registry")])
        subprocess.run(["git", "add", "."], cwd=str(upstream_work), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "init registry"], cwd=str(upstream_work), check=True, capture_output=True)

        bare_remote = self.root / "upstream.git"
        subprocess.run(["git", "clone", "--bare", str(upstream_work), str(bare_remote)], check=True, capture_output=True)

        # Create local skill in learned-skills
        local_skill = self.learned_dir / "skills" / "api-contract-check"
        local_skill.mkdir(parents=True)
        (local_skill / "SKILL.md").write_text(SKILL_A, encoding="utf-8")
        (local_skill / ".foundry-meta.json").write_text('{"source":"local"}\n', encoding="utf-8")

        # Must fail when opt-in is false and --confirm not passed
        self.assertEqual(
            foundry.main(["contribute", "api-contract-check", "--dry-run", "--remote", str(bare_remote)]),
            1,
        )

        # Must pass with opt-in enabled and exclude .foundry-meta.json
        foundry.main(["config", "--opt-in-contribute", "true"])
        out_buf = io.StringIO()
        with redirect_stdout(out_buf):
            rc = foundry.main(["contribute", "api-contract-check", "--dry-run", "--remote", str(bare_remote)])
        self.assertEqual(rc, 0)
        text = out_buf.getvalue()
        self.assertIn("DRY RUN", text)
        self.assertIn("registry/skills/api-contract-check/SKILL.md", text)
        self.assertIn("registry/CHECKSUMS.sha256", text)
        self.assertNotIn(".foundry-meta.json", text)

    def test_telemetry_report_aggregates_friction(self) -> None:
        tfile = self.data_dir / "telemetry.jsonl"
        tfile.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc)
        ts0 = (now - timedelta(hours=2)).isoformat().replace("+00:00", "Z")
        ts1 = (now - timedelta(hours=1, minutes=59)).isoformat().replace("+00:00", "Z")
        ts2 = (now - timedelta(hours=1, minutes=58)).isoformat().replace("+00:00", "Z")
        events = [
            {"event": "skill_loaded", "ts": ts0, "skill": "api-contract-check", "source": "learned"},
            {"event": "tool_error_after_skill", "ts": ts1, "activeSkills": ["api-contract-check"], "tool": "run_command", "error": "boom"},
            {"event": "tool_error_after_skill", "ts": ts2, "activeSkills": ["api-contract-check"], "tool": "run_command", "error": "boom2"},
        ]
        tfile.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = foundry.main(["telemetry-report", "--json"])
        self.assertEqual(rc, 0)
        rep = json.loads(buf.getvalue())
        self.assertEqual(rep["totalEvents"], 3)
        self.assertEqual(rep["skills"][0]["skill"], "api-contract-check")
        self.assertTrue(rep["skills"][0]["highFriction"])

    def test_invalid_skill_name_rejected_before_path_join(self) -> None:
        self.assertEqual(foundry.main(["install", "../escape", "--registry-dir", str(self.registry_dir)]), 1)
        self.assertEqual(foundry.main(["commit", "../escape", "--kind", "fix", "--summary", "x"]), 1)
        self.assertEqual(foundry.main(["contribute", "../escape", "--dry-run", "--confirm"]), 1)

    def test_installer_syntax_and_help(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        install_sh = repo_root / "install.sh"
        subprocess.run(["bash", "-n", str(install_sh)], check=True, capture_output=True)
        res = subprocess.run([str(install_sh), "--help"], check=True, text=True, capture_output=True)
        self.assertIn("--harness", res.stdout)
        self.assertIn("--append-instructions", res.stdout)

    def test_federated_registry_search_install_pinning_and_sync_divergence(self) -> None:
        # Prepare two federated registries: org (bare git) and public (dir)
        org_work = self.root / "org_work"
        org_work.mkdir()
        _init_git_repo(org_work)
        self._create_skill_at(org_work / "registry" / "skills" / "api-contract-check", SKILL_A + "\n3. Org SLA gate.\n")
        foundry.main(["build-index", str(org_work / "registry")])
        subprocess.run(["git", "add", "."], cwd=str(org_work), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "v1 org skill"], cwd=str(org_work), check=True, capture_output=True)
        pinned_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(org_work), check=True, text=True, capture_output=True
        ).stdout.strip()

        org_bare = self.root / "org.git"
        subprocess.run(["git", "clone", "--bare", str(org_work), str(org_bare)], check=True, capture_output=True)

        self._create_registry_skill("api-contract-check", SKILL_A)
        foundry.main(["build-index", str(self.registry_dir)])

        # Register federated org registry + local public dir registry
        self.assertEqual(
            foundry.main(["registry", "add", "acme-org", "--repo", str(org_bare), "--tier", "org"]),
            0,
        )
        self.assertEqual(
            foundry.main(["registry", "add", "local-pub", "--repo", str(self.registry_dir.parent), "--tier", "public"]),
            0,
        )

        # Inward-to-outward search: org tier beats public tier on score ties
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(foundry.main(["search", "openapi", "--json", "--offline"]), 0)
        matches = json.loads(buf.getvalue())["matches"]
        reg_matches = [m for m in matches if m.get("registry") in ("acme-org", "local-pub")]
        self.assertEqual(reg_matches[0]["registry"], "acme-org")

        # Install fails closed on --expected-sha256 mismatch
        self.assertEqual(
            foundry.main(["install", "api-contract-check", "--registry", "acme-org", "--ref", pinned_commit, "--expected-sha256", "0" * 64]),
            1,
        )
        # Install succeeds with pinned commit SHA
        self.assertEqual(
            foundry.main(["install", "api-contract-check", "--registry", "acme-org", "--ref", pinned_commit]),
            0,
        )
        installed_dir = self.learned_dir / "skills" / "api-contract-check"
        meta = json.loads((installed_dir / ".foundry-meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["upstream_commit"], pinned_commit)
        self.assertEqual(meta["upstream_tier"], "org")

        # Local committed evolution + upstream update -> sync --apply MUST refuse overwrite unless --force
        (installed_dir / "SKILL.md").write_text(SKILL_A + "\n3. Local evolved rule.\n", encoding="utf-8")
        self.assertEqual(
            foundry.main(["commit", "api-contract-check", "--kind", "fix", "--summary", "Local evolution"]),
            0,
        )
        (org_work / "registry" / "skills" / "api-contract-check" / "SKILL.md").write_text(
            SKILL_A + "\n3. Upstream v2 rule.\n", encoding="utf-8"
        )
        foundry.main(["build-index", str(org_work / "registry")])
        subprocess.run(["git", "add", "."], cwd=str(org_work), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "v2 org skill"], cwd=str(org_work), check=True, capture_output=True)
        subprocess.run(["git", "push", str(org_bare), "main:main"], cwd=str(org_work), check=True, capture_output=True)

        # Must block overwrite on committed divergence
        self.assertEqual(foundry.main(["sync", "--registry", "acme-org", "--apply"]), 1)
        self.assertIn("Local evolved rule", (installed_dir / "SKILL.md").read_text(encoding="utf-8"))

        # Contribute from org tier outward to public tier blocked without --confirm
        self.assertEqual(
            foundry.main(["config", "--opt-in-contribute", "true"]),
            0,
        )
        self.assertEqual(
            foundry.main(["contribute", "api-contract-check", "--target", "local-pub", "--dry-run"]),
            1,
        )
        # Full diff & review warnings printed with --confirm --dry-run
        (installed_dir / "references" / "owner.md").write_text("Owner: ops@realcorp.io\n", encoding="utf-8")
        diff_buf = io.StringIO()
        with redirect_stdout(diff_buf):
            rc_dry = foundry.main(["contribute", "api-contract-check", "--target", "public", "--dry-run", "--confirm", "--remote", str(org_bare)])
        self.assertEqual(rc_dry, 0)
        dry_out = diff_buf.getvalue()
        self.assertIn("HUMAN REVIEW WARNINGS", dry_out)
        self.assertIn("ops@realcorp.io", dry_out)
        self.assertIn("Full Unified Diff", dry_out)
        self.assertIn("+Owner: ops@realcorp.io", dry_out)

    def test_ref_pinned_install_after_head_advances_and_sync_pin_preservation(self) -> None:
        org_work = self.root / "pin_work"
        org_work.mkdir()
        _init_git_repo(org_work)
        self._create_skill_at(org_work / "registry" / "skills" / "api-contract-check", SKILL_A + "\n3. Pin v1 rule.\n")
        foundry.main(["build-index", str(org_work / "registry")])
        subprocess.run(["git", "add", "."], cwd=str(org_work), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "v1"], cwd=str(org_work), check=True, capture_output=True)
        v1_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(org_work), check=True, text=True, capture_output=True
        ).stdout.strip()

        # Advance main to v2 BEFORE installing v1 by --ref
        (org_work / "registry" / "skills" / "api-contract-check" / "SKILL.md").write_text(
            SKILL_A + "\n3. Floating v2 rule.\n", encoding="utf-8"
        )
        foundry.main(["build-index", str(org_work / "registry")])
        subprocess.run(["git", "add", "."], cwd=str(org_work), check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "v2"], cwd=str(org_work), check=True, capture_output=True)

        org_bare = self.root / "pin.git"
        subprocess.run(["git", "clone", "--bare", str(org_work), str(org_bare)], check=True, capture_output=True)
        self.assertEqual(foundry.main(["registry", "add", "pin-org", "--repo", str(org_bare), "--tier", "org"]), 0)

        # Install older commit by --ref even though HEAD has moved to v2
        self.assertEqual(
            foundry.main(["install", "api-contract-check", "--registry", "pin-org", "--ref", v1_commit]),
            0,
        )
        installed_dir = self.learned_dir / "skills" / "api-contract-check"
        meta = json.loads((installed_dir / ".foundry-meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["upstream_commit"], v1_commit)
        self.assertEqual(meta["upstream_ref"], v1_commit)
        self.assertTrue(meta["verified_against_manifest"])
        self.assertIn("Pin v1 rule", (installed_dir / "SKILL.md").read_text(encoding="utf-8"))

        # Normal `sync --apply` must respect CLI pin and keep v1 without failing
        sync_buf = io.StringIO()
        with redirect_stdout(sync_buf):
            self.assertEqual(foundry.main(["sync", "--registry", "pin-org", "--apply"]), 0)
        self.assertIn("SKIP (pinned)", sync_buf.getvalue())
        self.assertIn("Pin v1 rule", (installed_dir / "SKILL.md").read_text(encoding="utf-8"))

        # `sync --apply --force` unpins and updates to v2
        self.assertEqual(foundry.main(["sync", "--registry", "pin-org", "--apply", "--force"]), 0)
        meta_after = json.loads((installed_dir / ".foundry-meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta_after["upstream_ref"], "")
        self.assertIn("Floating v2 rule", (installed_dir / "SKILL.md").read_text(encoding="utf-8"))

    def test_search_skips_disabled_plugins_and_doctor_reports_health(self) -> None:
        ag_cfg = self.root / "ag_config.json"
        ag_cfg.write_text(
            json.dumps(
                {
                    "plugins": {
                        "disabled-plug": {"enabled": False},
                        "enabled-plug": {"enabled": True},
                    }
                }
            ),
            encoding="utf-8",
        )
        old_ag_cfg = os.environ.get("ANTIGRAVITY_CONFIG_JSON")
        os.environ["ANTIGRAVITY_CONFIG_JSON"] = str(ag_cfg)
        try:
            # _load_disabled_antigravity_plugins reads ANTIGRAVITY_CONFIG_JSON
            self.assertEqual(foundry._load_disabled_antigravity_plugins(), {"disabled-plug"})

            # Create real enabled vs disabled plugin skills under isolated fake_home
            plugins_root = self.fake_home / ".gemini" / "config" / "plugins"
            self._create_skill_at(
                plugins_root / "enabled-plug" / "skills" / "enabled-only-skill",
                SKILL_A.replace("name: api-contract-check", "name: enabled-only-skill").replace(
                    "tags: [api, openapi, testing]", "tags: [api, plugcheck]"
                ),
            )
            self._create_skill_at(
                plugins_root / "disabled-plug" / "skills" / "disabled-only-skill",
                SKILL_A.replace("name: api-contract-check", "name: disabled-only-skill").replace(
                    "tags: [api, openapi, testing]", "tags: [api, plugcheck]"
                ),
            )

            # Install a valid learned skill so doctor checks learned_skills & hooks
            self._create_registry_skill("api-contract-check", SKILL_A)
            foundry.main(["build-index", str(self.registry_dir)])
            self.assertEqual(foundry.main(["install", "api-contract-check", "--registry-dir", str(self.registry_dir)]), 0)

            # Default search must include enabled-only-skill and skip disabled-only-skill
            buf_plug = io.StringIO()
            with redirect_stdout(buf_plug):
                rc_plug = foundry.main(
                    ["search", "plugcheck", "--json", "--offline", "--registry-file", str(self.registry_dir / "index.json")]
                )
            self.assertEqual(rc_plug, 0)
            plug_names = [m["name"] for m in json.loads(buf_plug.getvalue())["matches"]]
            self.assertIn("enabled-only-skill", plug_names)
            self.assertNotIn("disabled-only-skill", plug_names)

            # --include-disabled must surface both
            buf_all = io.StringIO()
            with redirect_stdout(buf_all):
                rc_all = foundry.main(
                    [
                        "search",
                        "plugcheck",
                        "--json",
                        "--offline",
                        "--include-disabled",
                        "--registry-file",
                        str(self.registry_dir / "index.json"),
                    ]
                )
            self.assertEqual(rc_all, 0)
            all_names = [m["name"] for m in json.loads(buf_all.getvalue())["matches"]]
            self.assertIn("enabled-only-skill", all_names)
            self.assertIn("disabled-only-skill", all_names)

            # Search with --limit 1 and offline registry-file
            buf_search = io.StringIO()
            with redirect_stdout(buf_search):
                rc_s = foundry.main(
                    ["search", "openapi", "--json", "--limit", "1", "--registry-file", str(self.registry_dir / "index.json")]
                )
            self.assertEqual(rc_s, 0)
            s_data = json.loads(buf_search.getvalue())
            self.assertEqual(len(s_data["matches"]), 1)
            self.assertEqual(s_data["matches"][0]["source"], "learned")

            buf_doc = io.StringIO()
            with redirect_stdout(buf_doc):
                rc_d = foundry.main(["doctor", "--json"])
            self.assertEqual(rc_d, 0)
            rep = json.loads(buf_doc.getvalue())
            self.assertTrue(rep["healthy"])
            hooks_chk = next(c for c in rep["checks"] if c["name"] == "hooks")
            self.assertEqual(hooks_chk["status"], "ok")
        finally:
            if old_ag_cfg is None:
                os.environ.pop("ANTIGRAVITY_CONFIG_JSON", None)
            else:
                os.environ["ANTIGRAVITY_CONFIG_JSON"] = old_ag_cfg

    def test_review_queue_threshold_and_prompt_snippets(self) -> None:
        self.assertEqual(foundry.main(["config", "--review-threshold", "2"]), 0)
        self.assertEqual(foundry.load_config()["review_nudge_threshold"], 2)
        self.assertEqual(foundry.main(["config", "--review-threshold", "0"]), 1)

        s1 = self._create_skill_at(self.learned_dir / "skills" / "api-contract-check", SKILL_A)
        self.assertTrue((s1 / "SKILL.md").is_file())
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            rc1 = foundry.main(["commit", "api-contract-check", "--kind", "feat", "--summary", "Initial API skill"])
        self.assertEqual(rc1, 0)
        self.assertIn("Review checkpoint (1 unreviewed local skill(s))", buf1.getvalue())

        rev_buf = io.StringIO()
        with redirect_stdout(rev_buf):
            self.assertEqual(foundry.main(["review", "--json"]), 0)
        rev_data = json.loads(rev_buf.getvalue())
        self.assertEqual(rev_data["pendingReviewCount"], 1)
        self.assertEqual(rev_data["skills"][0]["status"], "pending-review")

        self.assertEqual(foundry.main(["review", "--mark-reviewed", "api-contract-check", "--json"]), 0)
        rev_after = io.StringIO()
        with redirect_stdout(rev_after):
            self.assertEqual(foundry.main(["review", "--json"]), 0)
        self.assertEqual(json.loads(rev_after.getvalue())["pendingReviewCount"], 0)

        p_sub = io.StringIO()
        with redirect_stdout(p_sub):
            self.assertEqual(foundry.main(["prompt", "--subagent-only"]), 0)
        self.assertIn('foundry.py search "<topic>"', p_sub.getvalue())

        p_cur = io.StringIO()
        with redirect_stdout(p_cur):
            self.assertEqual(foundry.main(["prompt", "--harness", "cursor"]), 0)
        self.assertIn(".cursor/skills/skill-foundry/scripts/foundry.py", p_cur.getvalue())
        self.assertIn("skill-foundry-loop", p_cur.getvalue())

    def _create_skill_at(self, sdir: Path, content: str) -> Path:
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "SKILL.md").write_text(content, encoding="utf-8")
        refs = sdir / "references"
        refs.mkdir(exist_ok=True)
        (refs / "sources.md").write_text("- https://swagger.io/specification/\n", encoding="utf-8")
        return sdir


if __name__ == "__main__":
    unittest.main()
