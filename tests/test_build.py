"""Tests for build.py — run with: python3 -m unittest discover -s tests"""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

import build


LOG_SAMPLE = """---
day: 1
date: 2026-12-30
title: "Shipped personal-chatbot"
repo: "personal-chatbot"
minutes: 150
---

# Day 001 — Shipped personal-chatbot

## What I did

- Published the chatbot
"""


class BuildTests(unittest.TestCase):
    def test_parse_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "day-001.md"
            path.write_text(LOG_SAMPLE, encoding="utf-8")
            entry = build.parse_log(path)
            self.assertEqual(entry["day"], 1)
            self.assertEqual(entry["date"], "2026-12-30")
            self.assertEqual(entry["title"], "Shipped personal-chatbot")
            self.assertEqual(entry["repo"], "personal-chatbot")
            self.assertEqual(entry["minutes"], 150)

    def test_parse_invalid_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "day-002.md"
            path.write_text("# no frontmatter\n", encoding="utf-8")
            self.assertIsNone(build.parse_log(path))

    def test_compute_streaks(self):
        today = dt.date(2026, 12, 31)
        entries = [
            {"date": "2026-12-29"},
            {"date": "2026-12-30"},
            {"date": "2026-12-31"},
            {"date": "2026-12-20"},
            {"date": "2026-12-21"},
        ]
        # 3 consecutive days ending today; earlier 2-day run is the longest run
        current, longest = build.compute_streaks(entries, today)
        self.assertEqual(current, 3)
        self.assertEqual(longest, 3)

    def test_streak_survives_until_end_of_day(self):
        today = dt.date(2026, 12, 31)
        entries = [{"date": "2026-12-30"}]
        current, longest = build.compute_streaks(entries, today)
        self.assertEqual((current, longest), (1, 1))

    def test_build_writes_json_and_js(self):
        with tempfile.TemporaryDirectory() as tmp:
            logs = Path(tmp) / "logs"
            logs.mkdir()
            (logs / "day-001.md").write_text(LOG_SAMPLE, encoding="utf-8")
            out = Path(tmp) / "out" / "streak.json"
            payload = build.build(logs, out, today=dt.date(2026, 12, 31))
            self.assertEqual(payload["stats"]["days_logged"], 1)
            self.assertEqual(payload["stats"]["total_minutes"], 150)
            self.assertEqual(payload["phases"][0]["logged"], 1)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["entries"][0]["day"], 1)
            js = out.with_name("streak-data.js").read_text(encoding="utf-8")
            self.assertTrue(js.startswith("window.STREAK_DATA = "))

    def test_empty_logs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "streak.json"
            payload = build.build(Path(tmp) / "missing", out, today=dt.date(2026, 12, 31))
            self.assertEqual(payload["stats"]["days_logged"], 0)
            self.assertEqual(payload["stats"]["current_streak"], 0)


if __name__ == "__main__":
    unittest.main()
