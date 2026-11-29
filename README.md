# Sunday 29 November 2026 — The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet: **39 dated stories from Sunday 29
November 2026, across 9 regions, with 14 drawn scenes** — three pictured
leads (Hormuz, Spain votes, Taiwan's final count), a six-number strip, a
UTC clock, eleven more pictured stories, a 25-item list in which every
item names its source, a pin map, and a DATE CHECK box that names what
was left out and corrects the record.

## The day

- **Hormuz (CLAIM):** Iran's Revolutionary Guard says two tankers struck
  mines near Khasab; one burns east of the strait. The ships are unnamed
  and the claim is unverified.
- **Spain votes (ONGOING):** snap election — 38.7m voters, 350 Congress
  seats, 176 for a majority; first results ~21:00 CET.
- **Taiwan counts (CONFIRMED):** KMT 11 of 22 posts, DPP 10; Referendum
  No. 22 passes 7,434,677 to 4,557,768, ending the nuclear-free policy.

Every story on the page happened, or was first reported, on Sunday
29 November 2026. Forecasts and scheduled fixtures are not presented as
stories. Badge discipline: CONFIRMED = official count or several
outlets · REPORTED = one named outlet · CLAIM = one side's word,
unverified · OFFICIAL = an authority's own word · ONGOING = still
developing.

## How to run

```sh
python3 build.py        # renders entry.png (1024x1024, deterministic)
python3 main.py         # copies entry.png to $MAKEFUN_OUTPUT_DIR
```

Stdlib + Pillow only. `build.py` prints a JSON report (size, md5,
story count, pin spacing) and asserts on overflow, line counts and pin
collisions. All scenes are flat-vector drawings — no AI images, no
photographs. See `stories.md` for the full fact set with sources.
