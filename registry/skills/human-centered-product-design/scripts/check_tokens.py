#!/usr/bin/env python3
"""
Zero-dependency WCAG contrast & HTML/CSS accessibility anti-pattern checker.

Usage:
  python3 check_tokens.py <target_dir_or_file>
  python3 check_tokens.py --pair "#1E293B" "#FFFFFF"
  python3 check_tokens.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"Invalid hex color: {hex_str}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def lin(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1 = relative_luminance(hex_to_rgb(c1))
    l2 = relative_luminance(hex_to_rgb(c2))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def scan_files(target: Path) -> dict:
    files = [target] if target.is_file() else sorted(
        p for p in target.rglob("*")
        if p.is_file() and p.suffix.lower() in {".html", ".htm", ".css", ".js", ".ts", ".tsx", ".jsx"}
        and "node_modules" not in p.parts
    )
    findings = []
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        rel = str(f)
        if f.suffix.lower() in {".html", ".htm"}:
            # Clickable div/span anti-pattern
            for m in re.finditer(r"<(div|span)\b[^>]*\bonclick\s*=", text, re.I):
                line = text[:m.start()].count("\n") + 1
                findings.append({"severity": "high", "rule": "native-button", "file": rel, "line": line, "detail": f"Clickable <{m.group(1)}> found; use <button>."})
            # Blocked paste anti-pattern
            for m in re.finditer(r"\bonpaste\s*=\s*['\"][^'\"]*return\s+false", text, re.I):
                line = text[:m.start()].count("\n") + 1
                findings.append({"severity": "high", "rule": "wcag-3.3.8-no-paste-block", "file": rel, "line": line, "detail": "onpaste blocks pasting into input."})
            # Inputs without id/aria-label/aria-labelledby/wrapping label heuristic
            for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", text, re.I):
                tag, attrs = m.group(1).lower(), m.group(2)
                if re.search(r'\btype\s*=\s*["\']?(hidden|submit|button|reset)', attrs, re.I):
                    continue
                has_aria = re.search(r'\baria-label(ledby)?\s*=', attrs, re.I)
                id_m = re.search(r'\bid\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
                has_for = bool(id_m and re.search(rf'<label[^>]*\bfor\s*=\s*["\']{re.escape(id_m.group(1))}["\']', text, re.I))
                if not (has_aria or has_for):
                    line = text[:m.start()].count("\n") + 1
                    findings.append({"severity": "medium", "rule": "visible-label", "file": rel, "line": line, "detail": f"<{tag}> missing explicit <label for> or aria-label."})
        if f.suffix.lower() == ".css":
            if re.search(r"outline\s*:\s*(none|0)\b", text, re.I) and not re.search(r":focus-visible", text, re.I):
                findings.append({"severity": "high", "rule": "focus-visible", "file": rel, "line": 1, "detail": "outline: none/0 found without :focus-visible replacement."})
            if not re.search(r"prefers-reduced-motion", text, re.I) and re.search(r"(transition|animation)\s*:", text, re.I):
                findings.append({"severity": "low", "rule": "reduced-motion", "file": rel, "line": 1, "detail": "Animations/transitions defined without @media (prefers-reduced-motion)."})
    return {"files_scanned": len(files), "finding_count": len(findings), "findings": findings}


def run_self_test() -> int:
    assert abs(contrast_ratio("#000000", "#FFFFFF") - 21.0) < 0.01
    assert contrast_ratio("#64748B", "#FFFFFF") > 4.5
    assert contrast_ratio("#94A3B8", "#FFFFFF") < 4.5
    print("SELF_TEST_OK: contrast math and assertions passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Check WCAG contrast pairs and HTML/CSS a11y patterns.")
    parser.add_argument("target", nargs="?", help="File or directory to scan")
    parser.add_argument("--pair", nargs=2, metavar=("FG_HEX", "BG_HEX"), help="Check contrast ratio of two hex colors")
    parser.add_argument("--self-test", action="store_true", help="Run internal self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if args.pair:
        ratio = contrast_ratio(args.pair[0], args.pair[1])
        print(json.dumps({
            "fg": args.pair[0], "bg": args.pair[1], "ratio": round(ratio, 2),
            "aa_normal": ratio >= 4.5, "aa_large_or_ui": ratio >= 3.0, "aaa_normal": ratio >= 7.0
        }, indent=2))
        return 0 if ratio >= 4.5 else 2
    if args.target:
        res = scan_files(Path(args.target))
        print(json.dumps(res, indent=2))
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
