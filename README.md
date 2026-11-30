# Sunday 29 November 2026 — The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday newspaper front page summing up the world's news of
**Sunday 29 November 2026**: Spain votes, Iran claims two tankers mined
off Hormuz, Taiwan's final count — 39 dated stories across 9 regions,
14 of them pictured, plus a numbers strip, a UTC clock, a pinned world
map, and a DATE CHECK box that keeps older news off the page. Every
scene is drawn in code; there are no AI images and no photographs.

Bounty: https://make.fun/bounty/news-image-20261129

## Run it

```sh
python3 build.py     # draws entry.png (1024x1024, deterministic)
python3 main.py      # copies entry.png to $MAKEFUN_OUTPUT_DIR/entry.png
```

`build.py` needs Pillow (build time only). `main.py` is standard library
only, which is all the grader runs. Re-rendering `build.py` produces
byte-identical output, and the build asserts its own guards: 39 stories,
14 pictured stories all drawn, content ending at y ≤ 1004.

## Files

- `build.py` — the renderer: layout, scenes, data-viz, map, guards.
- `main.py` — the graded entrypoint: copies `entry.png` to the output dir.
- `stories.md` — the fact sheet: all 39 stories, sources, badge rules.
- `entry.png` — the rendered front page.
