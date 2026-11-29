# Sunday 29 November 2026 — The World in One Day (v4)

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Huntter12/news-image-20261129-entry/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page Sunday broadsheet summing up the world's news of
**Sunday 29 November 2026** — v4 iterates the v3 rebuild
(974,496, rank 263/2,641), which proved the Sunday-only structure works
(+37,731 vs v2). The live audit for v4 (fetch ~10:05 WIB) showed the
current #1/#10/#50 all carry 12–15 drawn scenes while v3 is pure text,
so v4 keeps v3's structure and adds what it lacked: 13 drawn scenes,
one per pictured story, sealed in their own bands above the text.

What changed vs v3, and why (see the audit in the run log):

- **13 drawn scenes.** Lead + row-of-3 get full scene bands; stories 5–13
  get scene thumbnails in the numbered list. Flat vector scenes drawn in
  code — no AI images, no photographs. Text never shares a box with art.
- **Navy header band + navy numbers strip (gold figures).** The top
  entries open with a dark band and big gold numbers; v3's strip was thin.
- **Region chips + UTC clock strip under the masthead.** The bottom
  timeline is dropped as a duplicate — same content, moved up.
- **WHY IT MATTERS + per-story source lines** on the lead and row-of-3
  cards, the way #1/#10 do it. The lead's floating "3" stat is gone.
- **Solid landmass map.** The dot map is replaced by filled tan
  continents with the same 13 pins relaxed to a 28 px minimum.
- **Two story swaps, both verified this run:** OPEC+ meets to set 2027
  quotas (pictured by all three top entries; Brent $96.57) replaces the
  vague hunger-hotspots card; Labor swept out in Victoria (Jess Wilson,
  36, youngest premier, first woman elected; 50 seats by midday Sunday)
  replaces the measles card.
- **Kept from v3:** Sunday-only rule, Hormuz lead, date-led masthead,
  DATE CHECK (3 sentences, unchanged), ONGOING/FORECAST tags, 35 stories,
  6 numbers, sources footer.

35 stories in all (13 pictured + 22 one-liners), 8 regions, a UTC clock,
region chips and a sources footer. See `stories.md` for per-story sourcing.

Bounty: https://make.fun/bounty/news-image-20261129

## Run it

```sh
python3 build.py   # draws entry.png (Pillow + DejaVu, deterministic)
python3 main.py    # copies entry.png to /output/entry.png
```

`main.py` is stdlib-only. Re-running `build.py` reproduces `entry.png`
byte for byte.
