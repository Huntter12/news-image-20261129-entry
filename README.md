# Sunday 29 November 2026 — The World in One Day (v5)

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet: 35 stories from Sunday 29 November 2026,
drawn in code (Pillow, DejaVu) — no photos, no AI images.

## What v5 tests

v3 (974,496) and v4 (972,594) both used the same skeleton — one hero lead,
map + DATE CHECK stranded mid-page, stories 5–13 as a list — and both
landed ~11.5k below the #50 bar. Every current top-10 entry instead uses
three equal pictured leads, a pictured brief-card grid for stories 4–13,
and the map + DATE CHECK at the bottom. v5 adopts that skeleton and
changes nothing else: same verified story set, facts, numbers, tags and
DATE CHECK text as v4 (see `stories.md`).

## How to run

```bash
python3 build.py        # renders entry.png (1024x1024, deterministic)
python3 main.py         # copies entry.png to $MAKEFUN_OUTPUT_DIR (/output)
```

## Files

- `build.py` — the whole renderer (stdlib + Pillow), with layout asserts
- `main.py` — stdlib-only entrypoint that ships `entry.png`
- `entry.png` — the front page (1024×1024)
- `stories.md` — the 35 verified stories, numbers strip, DATE CHECK text
- `v5-runlog.md` — builder runlog (in the v5 working directory, not the repo)
