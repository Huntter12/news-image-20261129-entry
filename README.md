# The Sunday Globe — Second Edition

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday newspaper front page summing up the world's news of
**Sunday 29 November 2026**: Taiwan's election results in, Spain votes,
Russell on pole in Qatar, the LA quake, Brentford 4–0 at Old Trafford,
the 100th Macy's parade — 40 stories in all, 13 of them pictured, plus a
dotted world map, a UTC timeline, and a DATE CHECK box that keeps older
news off the page.

Bounty: https://make.fun/bounty/news-image-20261129

## Run it

```sh
python3 main.py        # copies entry.png to /output/entry.png
```

`main.py` is stdlib-only. The image itself is drawn by `build.py`
(Pillow, DejaVu fonts) — re-running it reproduces `entry.png` byte for byte.

## The image

- Masthead: THE SUNDAY GLOBE — SUNDAY 29 NOVEMBER 2026
- Lead: Taiwan results (KMT 11, DPP 10; nuclear referendum passes, 62% yes)
- The Day in Numbers: 38.7M Spain voters · 7.43M Taiwan yes votes ·
  190–200 PP+Vox seats · 5.0 LA quake · 4–0 Brentford · 1,246 drones ·
  $13.1bn Black Friday · 100 Macy's balloons
- Regions: EUROPE 7 · ASIA-PACIFIC 7 · AMERICAS 6 · MIDDLE EAST 5 ·
  UKRAINE 1 · AFRICA 1 · SPORT 9 · TECH 4 = 40 stories

Every story on the page happened or was first reported on Saturday 28 or
Sunday 29 November 2026; older news appears only in the DATE CHECK box as
excluded items. See `stories.md` for per-story sourcing.
