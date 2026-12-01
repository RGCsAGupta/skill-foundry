#!/usr/bin/env python3
"""Regression tests for foundry.py telemetry-report and validate CLI subcommands."""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "plugin" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import foundry  # noqa: E402


VALID_MINIMAL_SKILL = """---
name: minimal-check
description: >-
  Verify minimal skill frontmatter and concise instructions for CLI validation.
license: MIT
---

# Minimal Check

1. Keep instructions concise and actionable.
"""


class TestFoundryCLIEdges(unittest.TestCase):
    def setUp(self) -> None:
        self._old_plugin_data = os.environ.get("PLUGIN_DATA")

    def tearDown(self) -> None:
        if self._old_plugin_data is None:
            os.environ.pop("PLUGIN_DATA", None)
        else:
            os.environ["PLUGIN_DATA"] = self._old_plugin_data

    def test_telemetry_report_missing_file_returns_zero_events(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            os.environ["PLUGIN_DATA"] = td
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = foundry.main(["telemetry-report", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["totalEvents"], 0)
            self.assertEqual(data["skills"], [])

    def test_telemetry_report_days_cutoff_filters_old_events(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            os.environ["PLUGIN_DATA"] = td
            now = datetime.now(timezone.utc)
            old_ts = (now - timedelta(days=10)).isoformat().replace("+00:00", "Z")
            recent_ts = (now - timedelta(days=1)).isoformat().replace("+00:00", "Z")
            lines = [
                json.dumps({"ts": old_ts, "event": "skill_loaded", "skill": "old-skill"}),
                json.dumps({"ts": recent_ts, "event": "skill_loaded", "skill": "recent-skill"}),
            ]
            (Path(td) / "telemetry.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = foundry.main(["telemetry-report", "--days", "5", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["days"], 5)
            self.assertEqual(data["totalEvents"], 1)
            skill_names = [s["skill"] for s in data["skills"]]
            self.assertEqual(skill_names, ["recent-skill"])

    def test_telemetry_report_skips_malformed_jsonl_line(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            os.environ["PLUGIN_DATA"] = td
            now_ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            lines = [
                json.dumps({"ts": now_ts, "event": "skill_loaded", "skill": "alpha-skill"}),
                "{not valid json",
                json.dumps({"ts": now_ts, "event": "skill_edited", "skill": "alpha-skill"}),
            ]
            (Path(td) / "telemetry.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = foundry.main(["telemetry-report", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["totalEvents"], 2)
            self.assertEqual(len(data["skills"]), 1)
            self.assertEqual(data["skills"][0]["skill"], "alpha-skill")
            self.assertEqual(data["skills"][0]["loads"], 1)
            self.assertEqual(data["skills"][0]["edits"], 1)

    def test_telemetry_report_json_output_shape(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            os.environ["PLUGIN_DATA"] = td
            now_ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            line = json.dumps({"ts": now_ts, "event": "skill_loaded", "skill": "shape-skill"})
            (Path(td) / "telemetry.jsonl").write_text(line + "\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = foundry.main(["telemetry-report", "--days", "7", "--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertIsInstance(data, dict)
            for key in ("days", "totalEvents", "skills"):
                self.assertIn(key, data)
            self.assertEqual(data["days"], 7)
            self.assertEqual(data["totalEvents"], 1)
            self.assertIsInstance(data["skills"], list)

    def test_validate_cli_valid_minimal_skill(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            skill_dir = Path(td) / "minimal-check"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(VALID_MINIMAL_SKILL, encoding="utf-8")

            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = foundry.main(["validate", str(skill_dir)])
            self.assertEqual(rc, 0)
            self.assertIn("PASS:", out.getvalue())

    def test_validate_cli_invalid_skill_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            skill_dir = Path(td) / "broken-skill"
            skill_dir.mkdir(parents=True)
            # Missing YAML frontmatter and exceeds 150 lines
            long_body = "\n".join(f"Line {i}" for i in range(160))
            (skill_dir / "SKILL.md").write_text(long_body + "\n", encoding="utf-8")

            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                rc = foundry.main(["validate", str(skill_dir)])
            self.assertNotEqual(rc, 0)
            self.assertIn("FAIL:", err.getvalue())


if __name__ == "__main__":
    unittest.main()
