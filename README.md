# The Sunday Globe

![make.fun badge](https://make.fun/badge/news-image-20261129.svg)

Entry for the make.fun bounty: [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129)

A Sunday newspaper front page — **THE SUNDAY GLOBE, Sunday 29 November 2026** — summing up the day's world news in one 1024×1024 image: 40 stories, 13 pictured, a UTC timeline, a dotted world map with numbered pins, and a date check that keeps older news off the page.

## What's inside

- `entry.png` — the front page (1024×1024, under 1 MiB)
- `build.py` — the Pillow renderer that draws the page (local build only)
- `main.py` — stdlib-only copy-entrypoint: copies `entry.png` to `/output/entry.png`
- `stories.md` — per-story sourcing: fact, status, source

## How to run

```sh
python3 main.py   # writes /output/entry.png
```

No network, no dependencies beyond the Python standard library at run time.
The renderer (`build.py`) needs Pillow and the DejaVu fonts, and is only
used to draw the image locally; the grader never runs it.
