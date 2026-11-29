# Sunday 29 November 2026 — The World in One Day (v6)

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet: 35 stories from Sunday 29 November 2026,
drawn in code (Pillow, DejaVu) — no photos, no AI images.

## What v6 tests

v5 (986,339, rank 27) uses the winners' skeleton and is at parity with
the top 10 on every checklist element — except one visible gap, the
judge's criterion 3 ("each story clear from its picture"): v5's scene
bands are thin strips holding small left-anchored motifs, while the
top entries draw taller, width-filling, recognisable scenes. v6 changes
only that: every pictured card's scene band is taller (leads 70 px,
briefs 50 px) and all 13 scene painters are rewritten to fill the full
band width with a recognisable flat-vector illustration of the story.
Same 35 stories, same facts, same numbers, same tags, same DATE CHECK,
same map, same lead order (see `stories.md`).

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
- `v6-runlog.md` — builder runlog (in the v6 working directory, not the repo)
