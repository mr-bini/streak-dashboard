# 🟢 Study Streak Dashboard

A zero-dependency web dashboard for [@mr-bini](https://github.com/mr-bini)'s **100 Days of Building** challenge. It turns the real daily logs from [`100-days-of-code`](https://github.com/mr-bini/100-days-of-code) into a live, shareable page.

**Live site:** https://mr-bini.github.io/streak-dashboard/

## What it shows

- ⚡ Streak stats: days logged, current/longest streak, focused hours
- 🟩 16-week activity heatmap (GitHub-style, based on real logged days)
- 🗺️ 6-phase roadmap progress bars
- 📅 Recent daily log entries with project chips
- 📦 Links to all challenge projects
- ☀️ Dark / light theme toggle (remembers your choice)

## Run locally

No install, no build step — just open `index.html` in any browser. It works offline because the data is bundled as a plain JS file (no `fetch()` / CORS issues).

## Update after logging a day

```bash
cd ~/streak-dashboard
python3 build.py                 # reads ../100-days-of-code/logs/day-*.md
git add data/
git commit -m "Refresh streak data"
git push
```

`build.py` parses the frontmatter of every `day-NNN.md` log, computes the streaks, and regenerates both `data/streak.json` and `data/streak-data.js`. GitHub Pages serves the `main` branch automatically, so the live site updates on push.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Structure

| File | Purpose |
|---|---|
| `build.py` | Parses challenge logs, computes streaks, generates data files |
| `data/streak.json` | Generated data (clean JSON for tools/APIs) |
| `data/streak-data.js` | Same data as `window.STREAK_DATA` for `file://` use |
| `index.html`, `styles.css`, `app.js` | Static dashboard UI (no frameworks) |
| `tests/test_build.py` | Unit tests for parsing and streak math |
| `.github/workflows/ci.yml` | Runs the tests on every push |

## License

MIT — see [LICENSE](LICENSE).
