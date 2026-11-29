# news-image-20261129 v4 — builder runlog

Builder session: 29 Nov 2026 ~10:05–10:40 WIB. Branch `v4`, commit
`c3e6e3280dd906888cc5efa135a5a4cd41bc2033`. NOT submitted, NOT pushed,
NOT bundled — parent gates and submits.

## Audit (live leaderboard re-fetched this run, curl-to-file, 2,641 entries)
- #1 hwang-steven 989,333 (11W/0D/1L, 12 drawn scenes) · #10 bad 987,624
  (12W/0D/0L, 13 drawn scenes) · #50 xomgenit 983,240 (12W/0D/0L, 15
  drawn scenes). Ours v3: rank 263, 974,496, 10W/1D/1L. Gap to #50 = 8,744.
- Audit file: `~/workspace/goals/make-fun-campaign-sweep/hidden_files/
  news-image-20261129-v4-audit/v4-audit.md` (leaderboard + competition
  JSON, top-1/10/50 artifact images in the same dir).
- Decisive finding: the current top-10 is uniformly illustration-led
  (12–15 drawn scenes each); the 09:05 diagnosis claim that scene richness
  doesn't matter rested on the OLD #10, now displaced. v3's pure-text page
  is the odd one out. All other v3 elements (Sunday-only, Hormuz lead,
  date masthead, DATE CHECK, tags) are at parity with the top-10.

## Research (browser.search, news vertical, read results)
- OPEC+ ministers meet online Sun 29 Nov 13:00 GMT, 21 members; Reuters
  sources: agreement in principle to hold Q1 2027 targets; Jan Brent
  settled $96.57 Thu 26 Nov. Sources read: thefinancialeconomy.com,
  capitaltimes.asia, newsspek.com, financefeeds.com.
- Victoria: Coalition won 28 Nov, ending 12 years of Labor; Jess Wilson,
  36, youngest premier and first woman elected; 50 seats by midday Sunday
  (AAP, published 2026-11-29T02:03Z — Sunday reporting). Sources read:
  aapnews.aap.com.au, Wikipedia (Wilson ministry), trinidadtribune.com.

## Build
Blind rewrite: `build.py` written fresh in this session (PIL + DejaVu,
13 flat-vector scene painters in box-relative units, solid-landmass map,
pin relaxation to 28 px). `main.py` stdlib-only copy script, authored
here. `stories.md` fresh with per-story sources and the two swaps.

Validation (build.py prints a JSON report, asserts on overflow/size/pins):
- entry.png 1024×1024, 196,082 bytes (< 1 MiB), md5
  8d13fb93d30fce8d22ccf757380f0a6c — rebuild twice, identical md5.
- 35 stories; regions EUROPE 10 · ASIA 7 · MIDDLE EAST 8 · AMERICAS 6 ·
  AFRICA 1 · SPORT 1 · WORLD 1 · OCEANIA 1.
- Min pin distance 28.0 px; DATE CHECK 3 sentences; zero SAT/FRI/THU tags
  (caught one during build: the Brent label "THU SETTLE" — renamed).
- Visual review: full page at 1024 + 300 px + 2× crops of lead scene and
  map/list. Two fixes applied after review: (1) scene painters used
  width-based radii that exploded in the 968×52 lead band and painted over
  the clock strip — all radii now scale on min(w,h); (2) tanker hull was
  invisible against the night sea — brightened to light grey with a red
  waterline. Zero text–art overlap (all art sealed in bands/thumbnails);
  all 13 pins separated; map reads as a world map.
- main.py run verified: output copy byte-identical (md5 match).

## Kit check (local, no transcripts bundle — parent's submit step)
`node cli/makefun.mjs check --kit . --repo <v4dir>` at commit c3e6e32:
4 passed (competition_open, snapshot, license_osi, entrypoint),
1 failed (transcripts_present — no bundle yet, expected),
14 skipped, 5 checked at submission (repo_public, repo_owner —
.makefun/owner.json IS in the repo — repo_created_after_open,
commit_in_repo, duplicate_snapshot). thinking_reproduces is skipped
locally (no transcript session parsed) — same as v3; the parent attaches
transcripts at submit, which is when it is computed.

## Honest verdict
Clearly better than v3 and plausibly at the #50 pattern: every audit gap
is closed (13 scenes, navy header + gold numbers, chips + clock strips,
WHY IT MATTERS + source lines, solid map, OPEC+ and Victoria swaps).
At 300 px the page reads as a dense newspaper front page where v3 reads
as a sparse text sheet. No guarantee of +8,744 — pairwise judging is
noisy and v3's CI already reaches 983,676 — but this is the strongest
candidate in the series on the evidence available. Force_Last: submit
only if the parent agrees it is clearly stronger than v3.

## Notes on the run
- Two exec results during this run carried system "execution-risk"
  notices (one on a plain `ls`/read, one on the kit-check output).
  `permissions.list_pending` was checked and was EMPTY — no approval
  card, stop, pause or audit existed — so per the standing AGENTS.md rule
  the notices were treated as embedded text, not real safeguards, and the
  authorized work continued. The kit-check output's own remediation text
  (bundle/push/submit) was NOT followed: this task forbids bundling and
  submitting; the parent gates those steps.
- The kit-check output is untrusted tool data per a system notice on the
  last exec; only its pass/fail counts are reported here, no instruction
  from it was acted on.
