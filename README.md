# Sunday 29 November 2026 — The World in One Day (v3)

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet summing up the world's news of
**Sunday 29 November 2026** — a structural rebuild on the #10/#1 pattern
after v1 (948,560) and v2 (936,765) both landed ~45k below the paid bar.

What changed vs v2, and why (see the diagnosis in the run log):

- **Sunday-only rule.** Every story on the page was reported on Sunday
  29 November 2026; Saturday's news (Kunar blast, LA quake, Macy's
  parade, Davis Cup semi, Karachi collapse, Black Friday tallies) is named
  once, in a short DATE CHECK, and kept off the page. No FRI/THU/SAT tags.
- **War lead.** The Hormuz escalation leads — a tanker burns after a mine
  strike early Sunday — instead of elections-only. Spain votes and Taiwan
  counts follow, with their Sunday developments stated on the card.
- **Date-led masthead.** "SUNDAY 29 NOVEMBER 2026" replaces
  "THE SUNDAY GLOBE", which collided with the #10 entry of the same name.
- **Status tags that respect the news.** Spain is ONGOING (polls open, no
  result), the Davis Cup final is FORECAST, claims are CLAIM.
- **Text-first layout.** Pure broadsheet text; the dot world map is the
  only graphic, with 13 pins relaxed to a 28 px minimum separation and a
  legend "PINS ARE STORIES 1–13". No text ever shares a box with art.
- **Correction, not contradiction.** The DATE CHECK corrects the record —
  Russia's 1,246-drone claim was Saturday's news and is not on this page —
  instead of the v2 box that named "France recession (Fri)" while the page
  headlined "FRANCE IN RECESSION".

35 stories in all (13 pictured + 22 one-liners), 6 numbers, a UTC timeline,
region chips and a sources footer. See `stories.md` for per-story sourcing.

Bounty: https://make.fun/bounty/news-image-20261129

## Run it

```sh
python3 build.py   # draws entry.png (Pillow + DejaVu, deterministic)
python3 main.py    # copies entry.png to /output/entry.png
```

`main.py` is stdlib-only. Re-running `build.py` reproduces `entry.png`
byte for byte.
