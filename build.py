#!/usr/bin/env python3
"""Generate data/streak.json from the 100-days-of-code challenge logs.

Zero external dependencies. Run after logging a new day:

    python3 build.py

You can also point it at another log folder:

    python3 build.py --logs /path/to/100-days-of-code/logs
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_LOGS = ROOT.parent / "100-days-of-code"
OUT_FILE = ROOT / "data" / "streak.json"

DAY_FILE_RE = re.compile(r"day-(\d+)\.md$")
DAY_DIR_RE = re.compile(r"^Day #(\d+) - (.+)$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
FIELD_RE = re.compile(r'^([a-z_]+):\s*"?([^"\n]*)"?\s*$', re.M)

PROFILE = {
    "name": "Biniyam Wondimu",
    "handle": "mr-bini",
    "challenge": "100 Days of Building",
    "started": "2026-12-30",
    "goal": 100,
}

# Mirrors roadmap/100-day-plan.md
PHASES = [
    {"name": "Ship what you built", "start": 1, "end": 7,
     "description": "Publish existing projects and polish them"},
    {"name": "Math notes + Python basics", "start": 8, "end": 28,
     "description": "Finish MATH1011 chapters and build small math tools"},
    {"name": "Level up edx-tui", "start": 29, "end": 49,
     "description": "Tests, CI, features and a release"},
    {"name": "Chatbot v2", "start": 50, "end": 63,
     "description": "Tests, CI and real features"},
    {"name": "Tiny tools + CS foundations", "start": 64, "end": 84,
     "description": "10 small CLI tools and logic programs"},
    {"name": "Portfolio & share", "start": 85, "end": 100,
     "description": "Portfolio site, write-ups and v1.0 releases"},
]

PROJECTS = [
    {"name": "personal-chatbot",
     "url": "https://github.com/mr-bini/personal-chatbot",
     "description": "Local-first AI chatbot: Ollama/Gemini, voice, uploads, memory"},
    {"name": "100-days-of-code",
     "url": "https://github.com/mr-bini/100-days-of-code",
     "description": "This challenge's daily log, roadmap and streak tooling"},
    {"name": "edx-tui",
     "url": "https://github.com/mr-bini/edx-tui",
     "description": "Terminal client for the Hawassa University LMS"},
    {"name": "math1011-notes",
     "url": "https://github.com/mr-bini/math1011-notes",
     "description": "MATH1011 Mathematics for Natural Sciences notes"},
]


def parse_log(path: Path) -> dict | None:
    """Read day number, date, title, repo and minutes from a day's frontmatter."""
    text = path.read_text(encoding="utf-8")
    fm = FRONTMATTER_RE.match(text)
    if not fm:
        return None
    match = DAY_FILE_RE.search(path.name)
    folder_match = DAY_DIR_RE.match(path.parent.name)
    day_hint = (
        int(match.group(1)) if match
        else int(folder_match.group(1)) if folder_match
        else None
    )
    if day_hint is None:
        return None
    fields = {k: v.strip() for k, v in FIELD_RE.findall(fm.group(1))}
    try:
        day = int(fields.get("day", day_hint))
        minutes = int(fields.get("minutes", "0") or 0)
        date = dt.date.fromisoformat(fields["date"])
    except (KeyError, ValueError):
        return None
    return {
        "day": day,
        "date": date.isoformat(),
        "title": fields.get("title", ""),
        "repo": fields.get("repo", ""),
        "minutes": minutes,
        "folder": path.parent.name if folder_match else "",
    }


def load_entries(logs_dir: Path) -> list[dict]:
    if not logs_dir.is_dir():
        return []
    entries = []
    for folder in sorted(logs_dir.iterdir()):
        if folder.is_dir() and DAY_DIR_RE.match(folder.name):
            readme = folder / "README.md"
            if readme.exists():
                entry = parse_log(readme)
                if entry:
                    entries.append(entry)
    for path in sorted(logs_dir.glob("day-*.md")):  # legacy support
        entry = parse_log(path)
        if entry:
            entries.append(entry)
    return sorted(entries, key=lambda e: e["day"])


def compute_streaks(entries: list[dict], today: dt.date | None = None) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from ISO dates."""
    dates = set()
    for e in entries:
        try:
            dates.add(dt.date.fromisoformat(e["date"]))
        except ValueError:
            continue
    today = today or dt.date.today()
    cursor = today if today in dates else today - dt.timedelta(days=1)
    current = 0
    while cursor in dates:
        current += 1
        cursor -= dt.timedelta(days=1)

    longest = run = 0
    previous = None
    for day in sorted(dates):
        run = run + 1 if previous and (day - previous).days == 1 else 1
        longest = max(longest, run)
        previous = day
    return current, longest


def build(logs_dir: Path, out_file: Path, today: dt.date | None = None) -> dict:
    entries = load_entries(logs_dir)
    current, longest = compute_streaks(entries, today)
    minutes = sum(e["minutes"] for e in entries)
    days_logged = len({e["date"] for e in entries})

    phases = []
    for phase in PHASES:
        logged = sum(
            1 for e in entries if phase["start"] <= e["day"] <= phase["end"]
        )
        span = phase["end"] - phase["start"] + 1
        phases.append({
            **phase,
            "logged": logged,
            "progress": round(logged / span * 100),
        })

    payload = {
        "profile": PROFILE,
        "generated_at": (today or dt.date.today()).isoformat(),
        "stats": {
            "days_logged": days_logged,
            "current_streak": current,
            "longest_streak": longest,
            "total_minutes": minutes,
            "total_hours": round(minutes / 60, 1),
        },
        "entries": entries,
        "phases": phases,
        "projects": PROJECTS,
    }
    out_file.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False)
    out_file.write_text(serialized + "\n", encoding="utf-8")
    # Also emit a plain JS assignment so index.html works when opened
    # directly from disk (file://), where fetch() is blocked by CORS.
    out_file.with_name("streak-data.js").write_text(
        "window.STREAK_DATA = " + json.dumps(payload, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate streak.json from challenge logs")
    parser.add_argument("--logs", type=Path, default=DEFAULT_LOGS)
    parser.add_argument("--out", type=Path, default=OUT_FILE)
    args = parser.parse_args(argv)
    payload = build(args.logs, args.out)
    s = payload["stats"]
    print(
        f"✅ {args.out.relative_to(ROOT)} — "
        f"{s['days_logged']}/100 days, "
        f"streak {s['current_streak']}, "
        f"{s['total_minutes']} min"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
