# Sunday 29 November 2026 — The World in One Day

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet: **39 dated stories from Sunday 29
November 2026, across 9 regions, with 13 drawn scenes** — three pictured
leads (Hormuz, Spain votes, Taiwan's final count), a six-number strip, a
UTC clock, ten more pictured stories, a 26-item list in which every
item names its source, a pin map, and a DATE CHECK box that names what
was left out and corrects the record.

## Why this version

The series measured what the page itself was doing: v5 scored 986,339
(rank 27, inside the paid zone); v6 fell to 977,907 after its drawn
scenes were made taller and the cards went top-heavy; v7 fell further
to 972,200 and carried a real defect — its brief grid drew 10 cards
while holding 11 stories, so one counted story never appeared on the
page. v8 restores v5's exact geometry (thin scenes, 5×2 brief grid),
keeps v7's verified 39-story fact set, and fixes the grid at the root:
10 briefs pictured, the eleventh story (Brentford 4–0) in the list,
so every counted story is actually on the page.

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
story count, pin spacing) and asserts on overflow, line counts, pin
collisions, and the brief-grid size — a counted story can never go
undrawn again. All scenes are flat-vector drawings — no AI images, no
photographs. See `stories.md` for the full fact set with sources.
