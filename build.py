#!/usr/bin/env python3
"""news-image-20261129 v7 — "the day, fixed at the root".

One-page Sunday broadsheet for Sunday 29 November 2026, on v5's
winners' skeleton (masthead -> 3 equal pictured leads -> numbers strip
-> UTC clock -> pictured brief-card grid for stories 4-14 -> ALSO list
-> map + DATE CHECK at the bottom). v5 scored 986,339 (rank 27, paid
zone); v6's "pictures that carry the story" regressed to 977,907
(rank 191) because the fact set was wrong, not the skeleton.

v7 fixes the FACTS, keeping the proven skeleton:
  * 39 stories across 9 regions (v6: 35 / 8), 14 drawn scenes.
  * The three forecasts are OUT (Davis Cup final, Arsenal v Man City,
    OPEC+ meeting) and so are the thin items (chess Game 4, "Trump: tell
    Putin to stop", "Iran 'used Starlink'").
  * Hormuz is a CLAIM about two unnamed tankers, the IRGC's word alone
    — no "three vessels in a restricted zone", no conflated drone claim.
  * Myanmar: 21 killed at the wedding is its own number; ~60 is the
    three-day toll. Never merged.
  * Every one of the 25 ALSO items names its source. Stat strip rebuilt
    on the six numbers that matter (38.7M / 7,434,677 / 11 of 22 /
    10·110 / 21 / 5.0). DATE CHECK rewritten with a short positive rule,
    named Saturday exclusions, and a correction naming the Hormuz gap.
  * All headlines, decks and copy are written fresh for this page.

Stdlib + Pillow only. Deterministic: render twice, identical bytes.
Run:  python3 build.py   -> writes entry.png (1024x1024) + JSON report.
"""
import hashlib
import io
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 16
CONTENT = W - 2 * MARGIN  # 992

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
NAVY2 = (28, 52, 96)
GOLD = (217, 164, 65)
RED = (163, 30, 34)
GREY = (107, 107, 107)
TAN = (222, 205, 164)
TAN_DK = (198, 178, 132)
SEA = (222, 232, 226)
GREEN = (46, 110, 62)
ORANGE = (196, 96, 20)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIFB = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANSB = lambda s: F("DejaVuSans-Bold.ttf", s)

TAG_FILL = {"ONGOING": RED, "CLAIM": ORANGE, "REPORTED": GREEN,
            "CONFIRMED": (30, 80, 50), "OFFICIAL": NAVY2}

# ---------------------------------------------------------------- content
# Facts from stories.md (v5 verified core + #1's dated set as viewed
# this run). Nothing invented; every item carries its source.

CHIPS = [("EUROPE 12", NAVY), ("MIDDLE EAST 8", RED),
         ("EAST ASIA 2", (40, 90, 110)), ("S. & C. ASIA 3", (120, 70, 20)),
         ("SE ASIA 1", (90, 90, 40)), ("N. AMERICA 2", (40, 90, 110)),
         ("LATIN AM. 7", (110, 60, 110)), ("AFRICA 1", (90, 90, 40)),
         ("OCEANIA 3", (110, 60, 110))]

LEADS = [
    dict(n=1, kicker="1 · WAR · STRAIT OF HORMUZ",
         head="Two tankers \u2018hit by mines\u2019 off Hormuz",
         deck=("Iran\u2019s Guard says two tankers struck mines near Khasab; "
               "one burns east of the strait. The ships are unnamed, the "
               "claim unverified."),
         why="WHY IT MATTERS  Gulf oil route shut by war.",
         src="Source: IRGC \u00b7 Reuters", tags=["CLAIM"]),
    dict(n=2, kicker="2 · ELECTION DAY \u00b7 MADRID",
         head="Spain votes in a snap election",
         deck=("Polls 09:00\u201320:00 CET; 38.7m voters choose 350 Congress "
               "seats \u2014 176 for a majority. First results ~21:00 CET. "
               "Final polls: PP ahead, Vox third."),
         why="WHY IT MATTERS  The far right could govern.",
         src="Source: El Pa\u00eds \u00b7 Reuters", tags=["ONGOING"]),
    dict(n=3, kicker="3 \u00b7 RESULTS \u00b7 TAIPEI",
         head="Final count: KMT keeps Taipei",
         deck=("KMT 11 of 22 posts, DPP 10, one independent. Chiang holds "
               "Taipei, 53.7%; DPP flips Taichung. Referendum No. 22 "
               "PASSES: 7,434,677 yes, 4,557,768 no."),
         why="WHY IT MATTERS  The nuclear-free policy ends.",
         src="Source: CEC final tally \u00b7 Taipei Times",
         tags=["CONFIRMED"]),
]

BRIEFS = [
    dict(n=4, kicker="ELECTION \u00b7 MELBOURNE",
         head="Labor swept out after 12 years",
         deck="Coalition sweeps the state; Jess Wilson, 36, to be premier.",
         src="ABC \u00b7 AAP", tag="CONFIRMED", scene="parliament"),
    dict(n=5, kicker="POLITICS \u00b7 JERUSALEM",
         head="Netanyahu offers rival the first turn",
         deck="Unity talks today; the PM proposes a rotation deal.",
         src="Reuters \u00b7 BBC", tag="REPORTED", scene="dome"),
    dict(n=6, kicker="DISASTER \u00b7 KUNAR",
         head="School blast toll: 10 dead, 110 hurt",
         deck="Depot blast beside the school; most victims are children.",
         src="AP \u00b7 BBC", tag="CONFIRMED", scene="school"),
    dict(n=7, kicker="WAR \u00b7 MYANMAR",
         head="21 killed at a wedding; 60 in three days",
         deck="Wedding house bombed; a market and a school also hit.",
         src="AFP \u00b7 BBC", tag="REPORTED", scene="hills"),
    dict(n=8, kicker="WAR \u00b7 GAZA CITY",
         head="Funerals held for two MSF watchmen",
         deck="The two guards are buried, as MSF\u2019s staff toll reaches 17.",
         src="MSF \u00b7 Reuters", tag="REPORTED", scene="candles"),
    dict(n=9, kicker="WAR \u00b7 RIYADH",
         head="Saudi defences stop Houthi missiles",
         deck="Air defences intercept missiles aimed at the capital.",
         src="Reuters \u00b7 Al Jazeera", tag="REPORTED", scene="intercept"),
    dict(n=10, kicker="WAR \u00b7 KYIV",
         head="Ukraine counts 162 drones in the night",
         deck="Kyiv says 141 of 162 Russian drones were downed.",
         src="AP \u00b7 Ukraine AF", tag="OFFICIAL", scene="night"),
    dict(n=11, kicker="QUAKE \u00b7 LOS ANGELES",
         head="M5.0 quake rattles Los Angeles",
         deck="Off Manhattan Beach in the morning; 40+ aftershocks follow.",
         src="USGS \u00b7 CNN", tag="CONFIRMED", scene="quake"),
    dict(n=12, kicker="REFERENDUM \u00b7 BERN",
         head="Swiss vote on pensions, fireworks, taxes",
         deck="Four questions: VAT, fireworks, couples\u2019 tax, arms exports.",
         src="SWI \u00b7 Reuters", tag="CONFIRMED", scene="cross"),
    dict(n=13, kicker="UNREST \u00b7 TIRANA",
         head="Tear gas at Tirana protest",
         deck="Thousands face water cannon; some 30 hurt as protests grow.",
         src="Reuters \u00b7 AFP", tag="REPORTED", scene="crowd"),
    dict(n=14, kicker="FOOTBALL \u00b7 MANCHESTER",
         head="Brentford thrash United 4\u20130",
         deck="Brentford score four without reply to stun United.",
         src="BBC Sport", tag="CONFIRMED", scene="pitch"),
]

ALSO = [
    "15  Krasnodar: Kyiv\u2019s drones hit a Russian refinery. (Reuters)",
    "16  Moscow: 1,246 Ukrainian drones downed, Russia claims. (Reuters)",
    "17  Lusail: Russell takes the Qatar GP pole. (FIA)",
    "18  Andes: El Ni\u00f1o floods kill 34 in Ecuador since August. (Reuters)",
    "19  Lima: eight killed in a Peru helicopter crash. (AP)",
    "20  El Hierro: 14 dead on a migrant boat off the Canaries. (Reuters)",
    "21  Karachi: building-collapse toll rises to 11. (Wire reports)",
    "22  Falklands: tribunal rejects Argentina\u2019s Sea Lion oil bid. (Reuters)",
    "23  Whitehall: pensions dept confirms a cyberattack. (UK govt)",
    "24  London: UK net migration falls to its lowest since 1997. (UK govt)",
    "25  Paris: officials say far-right vigilantes inflamed unrest. (NYT)",
    "26  S\u00e3o Paulo: man lured by pay was duped into fighting for Russia. (NYT)",
    "27  New Delhi: delimitation \u2014 307 new Lok Sabha seats, freeze to 2051. (NDTV)",
    "28  Beijing: China tests Taiwan landing tactics in coastal drills. (Wire reports)",
    "29  Kuwait: drone debris kills two Italians; Italy blames Iran, Tehran denies. (Al Jazeera)",
    "30  Sanaa: Saudi strikes hit three cities, 13 hurt \u2014 Houthi media. (Houthi media)",
    "31  Wellington: NZ coalition one seat short, courts the centrists. (Wire reports)",
    "32  San Jos\u00e9: Costa Rica bars UN rapporteur Albanese, 2 nights. (Wire reports)",
    "33  Honduras: bus plunges into a ravine, nine killed. (AP)",
    "34  Queensland: four teenagers die in a Lockyer Valley crash. (ABC)",
    "35  Montevideo: Palmeiras win a fourth Libertadores title. (CONMEBOL)",
    "36  Nizhyn: the rescue ends \u2014 seven dead, one survivor pulled alive. (AP)",
    "37  Washington: US Q3 growth revised up to 4.3%. (US govt)",
    "38  Turkey shuts a pro-opposition TV channel, its owner tells the BBC. (BBC)",
    "39  Sudan army seizes Samsour village in Blue Nile after RSF clashes. (Wire reports)",
]

NUMBERS = [
    ("38.7M", "SPAIN\u2019S ELIGIBLE VOTERS"),
    ("7,434,677", "TAIWAN REFERENDUM YES VOTES"),
    ("11 of 22", "TAIWAN POSTS TAKEN BY THE KMT"),
    ("10 \u00b7 110", "DEAD AND HURT IN KUNAR"),
    ("21", "KILLED AT THE MYANMAR WEDDING"),
    ("5.0", "MAGNITUDE, LOS ANGELES QUAKE"),
]

CLOCK = ["00:30 Taiwan final count in", "02:06 LA quake M5.0",
         "06:00 MSF funerals, Gaza", "08:00 Spain\u2019s polls open",
         "19:00 Spain\u2019s polls close", "20:00 First Spain results"]

DATECHECK = [
    "Left out: Saturday\u2019s Macy\u2019s parade, Davis Cup semi-final, "
    "Black Friday\u2019s tallies; Thursday\u2019s Hormuz blasts (26 Nov), the "
    "Benghazi sea-drone strike (22 Nov), the US Air Force cloud breach "
    "(Fri 27 Nov), Kenya\u2019s Mackenzie verdict (Fri 27 Nov).",
    "Every story here happened, or was first reported, on Sunday "
    "29 November 2026.",
    "Correction: the two Hormuz tankers are unnamed \u2014 the mine story "
    "is the IRGC\u2019s word alone. Still to come: Spain\u2019s result, the "
    "Davis Cup final, the Qatar Grand Prix.",
]
HOW_SURE = ("HOW SURE:  CONFIRMED = official count \u00b7 REPORTED = a named "
            "outlet \u00b7 CLAIM = one side\u2019s word \u00b7 OFFICIAL = an "
            "authority\u2019s word \u00b7 ONGOING = still developing.")

SOURCES = ("Sources: Reuters, AFP, BBC, AP, Al Jazeera, The Hindu, "
           "Anadolu, Taiwan CEC, MSF, USGS, CNN, SWI, NYT, NDTV, "
           "CONMEBOL, FIA, ABC, AAP, UK govt, US govt. "
           "Drawn scenes \u2014 no AI images.")

# ---------------------------------------------------------------- helpers

def wrap(d, text, font, width):
    """Greedy word wrap by measured pixel width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, font, fill, leading):
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def tag_width(d, label, font):
    """Measure a tag chip's width without drawing anything."""
    return int(d.textlength(label, font=font)) + 10


def tag_chip(d, x, y, label, font):
    """Status tag: filled rounded rect + white bold text. Returns width."""
    w = tag_width(d, label, font)
    h = font.size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=3,
                        fill=TAG_FILL[label])
    d.text((x + 5, y + 3), label, font=font, fill=(255, 255, 255))
    return w


def rule(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)

# ---------------------------------------------------------------- scenes
# Flat-vector scenes, painted only inside their own band boxes. Every
# radius/length scales on u = min(w, h) / 10 so a painter can never blow
# out of a short wide band. No text inside any scene.

def _box(b):
    x0, y0, x1, y1 = b
    return x0, y0, x1, y1, min(x1 - x0, y1 - y0) / 10.0


def sc_tanker(d, b):
    # Two tankers on a dark strait; the nearer one burns, a mine floats.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(23, 42, 74))
    d.rectangle([x0, y0 + 6 * u, x1, y1], fill=(38, 68, 110))
    # far tanker, small, at the horizon
    d.polygon([(x0 + 6.5 * u, y0 + 6.2 * u), (x1 - 0.8 * u, y0 + 6.2 * u),
               (x1 - 1.4 * u, y0 + 7.4 * u), (x0 + 7.1 * u, y0 + 7.4 * u)],
              fill=(140, 140, 140))
    # near tanker, large, hull + red waterline
    d.polygon([(x0 + 0.8 * u, y0 + 6.5 * u), (x0 + 5.6 * u, y0 + 6.5 * u),
               (x0 + 5.0 * u, y0 + 8.6 * u), (x0 + 1.4 * u, y0 + 8.6 * u)],
              fill=(205, 205, 205))
    d.rectangle([x0 + 1.2 * u, y0 + 8.1 * u, x0 + 5.2 * u, y0 + 8.6 * u],
                fill=RED)
    # fire rising from the near tanker
    d.polygon([(x0 + 2.6 * u, y0 + 6.5 * u), (x0 + 3.0 * u, y0 + 3.6 * u),
               (x0 + 3.8 * u, y0 + 3.6 * u), (x0 + 4.2 * u, y0 + 6.5 * u)],
              fill=(245, 140, 40))
    d.polygon([(x0 + 3.0 * u, y0 + 3.6 * u), (x0 + 3.3 * u, y0 + 1.6 * u),
               (x0 + 3.7 * u, y0 + 1.6 * u), (x0 + 4.0 * u, y0 + 3.6 * u)],
              fill=(250, 200, 60))
    # smoke puffs
    for i in range(3):
        d.ellipse([x0 + (3.4 + i * 1.2) * u, y0 + (0.8 + i * 0.5) * u,
                   x0 + (4.4 + i * 1.2) * u, y0 + (1.8 + i * 0.5) * u],
                  fill=(110, 110, 110))
    # a naval mine floating between the ships
    d.ellipse([x0 + 6.2 * u, y0 + 7.8 * u, x0 + 7.0 * u, y0 + 8.6 * u],
              fill=(30, 30, 30))
    d.line([(x0 + 6.6 * u, y0 + 7.8 * u), (x0 + 6.6 * u, y0 + 7.2 * u)],
           fill=(30, 30, 30), width=2)


def sc_ballot(d, b):
    # Spanish colours over a ballot box; a hand drops a ballot in.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(238, 226, 198))
    d.rectangle([x0, y0, x1, y0 + 3.2 * u], fill=(170, 30, 30))
    d.rectangle([x0, y0 + 6.8 * u, x1, y1], fill=(170, 30, 30))
    d.rectangle([x0, y0 + 3.2 * u, x1, y0 + 6.8 * u], fill=(245, 200, 60))
    # ballot box
    d.rectangle([x0 + 3.2 * u, y0 + 5.2 * u, x0 + 7.6 * u, y0 + 9.2 * u],
                fill=(40, 40, 40))
    d.rectangle([x0 + 4.6 * u, y0 + 4.6 * u, x0 + 6.2 * u, y0 + 5.2 * u],
                fill=(245, 245, 245))
    # ballot paper going in
    d.rectangle([x0 + 5.0 * u, y0 + 1.8 * u, x0 + 5.8 * u, y0 + 4.8 * u],
                fill=(255, 255, 255), outline=(40, 40, 40))
    d.line([(x0 + 5.2 * u, y0 + 2.6 * u), (x0 + 5.6 * u, y0 + 3.0 * u),
            (x0 + 5.65 * u, y0 + 2.2 * u)], fill=GREEN, width=2)
    # queue of voters, small silhouettes
    for i, cx in enumerate((1.2, 2.0, 8.4, 9.2)):
        d.ellipse([x0 + cx * u, y0 + 7.6 * u, x0 + (cx + 0.6) * u,
                   y0 + 8.2 * u], fill=(60, 60, 60))
        d.rectangle([x0 + (cx - 0.1) * u, y0 + 8.2 * u,
                     x0 + (cx + 0.7) * u, y1], fill=(60, 60, 60))


def sc_tally(d, b):
    # Bar chart: blue 11, red 10, grey 1; a green tick for the passed
    # referendum.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(232, 238, 240))
    d.line([(x0 + 1 * u, y0 + 8.5 * u), (x1 - 1 * u, y0 + 8.5 * u)],
           fill=INK, width=2)
    for i, (hgt, col) in enumerate([(5.0, (40, 90, 160)),
                                    (4.6, (170, 30, 30)),
                                    (1.6, (120, 120, 120))]):
        bx = x0 + (1.6 + i * 2.2) * u
        d.rectangle([bx, y0 + (8.5 - hgt) * u, bx + 1.6 * u, y0 + 8.5 * u],
                    fill=col)
    d.rectangle([x0 + 7.4 * u, y0 + 1.6 * u, x0 + 9.2 * u, y0 + 3.4 * u],
                outline=GREEN, width=2)
    d.line([(x0 + 7.7 * u, y0 + 2.5 * u), (x0 + 8.1 * u, y0 + 2.9 * u),
            (x0 + 8.9 * u, y0 + 1.9 * u)], fill=GREEN, width=2)
    d.ellipse([x0 + 8.2 * u, y0 + 5.2 * u, x0 + 9.0 * u, y0 + 6.0 * u],
              fill=GOLD)


def sc_parliament(d, b):
    # Parliament house under a low sun; a red wave at the base.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(232, 222, 196))
    d.ellipse([x0 + 7.6 * u, y0 + 1 * u, x0 + 9 * u, y0 + 2.4 * u],
              fill=(245, 190, 60))
    d.rectangle([x0 + 2 * u, y0 + 5.5 * u, x0 + 8 * u, y1],
                fill=(245, 240, 228))
    d.polygon([(x0 + 2 * u, y0 + 5.5 * u), (x0 + 5 * u, y0 + 2.5 * u),
               (x0 + 8 * u, y0 + 5.5 * u)], fill=(190, 170, 140))
    for i in range(4):
        cx = x0 + (2.6 + i * 1.5) * u
        d.rectangle([cx, y0 + 6 * u, cx + 0.6 * u, y0 + 9 * u],
                    fill=(210, 200, 180))
    d.rectangle([x0, y0 + 9 * u, x1, y1], fill=(170, 30, 30))


def sc_dome(d, b):
    # Jerusalem dome and colonnade, pale morning sky.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(216, 228, 238))
    d.rectangle([x0 + 2 * u, y0 + 6 * u, x0 + 8 * u, y1], fill=(240, 235, 220))
    d.pieslice([x0 + 3.6 * u, y0 + 2.5 * u, x0 + 6.4 * u, y0 + 6.5 * u],
               180, 360, fill=(120, 150, 180))
    for i in range(4):
        cx = x0 + (2.6 + i * 1.6) * u
        d.rectangle([cx, y0 + 6.4 * u, cx + 0.6 * u, y0 + 9 * u],
                    fill=(200, 190, 170))
    d.rectangle([x0 + 1.6 * u, y0 + 9 * u, x0 + 8.4 * u, y0 + 9.6 * u],
                fill=(180, 170, 150))


def sc_school(d, b):
    # A small schoolhouse at the foot of mountains, smoke rising behind it.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(214, 200, 170))
    d.polygon([(x0, y1), (x0 + 2.6 * u, y0 + 3.4 * u), (x0 + 5.2 * u, y1)],
              fill=(90, 130, 80))
    d.polygon([(x0 + 5 * u, y1), (x0 + 7.8 * u, y0 + 2.6 * u), (x1, y1)],
              fill=(70, 110, 65))
    # smoke column
    for i in range(3):
        d.ellipse([x0 + (6.2 + i * 0.7) * u, y0 + (1.0 + i * 0.9) * u,
                   x0 + (7.4 + i * 0.7) * u, y0 + (2.2 + i * 0.9) * u],
                  fill=(120, 120, 120))
    # schoolhouse
    d.rectangle([x0 + 2.2 * u, y0 + 6.4 * u, x0 + 4.6 * u, y0 + 9.2 * u],
                fill=(245, 240, 225), outline=INK)
    d.polygon([(x0 + 2.0 * u, y0 + 6.4 * u), (x0 + 3.4 * u, y0 + 4.8 * u),
               (x0 + 4.8 * u, y0 + 6.4 * u)], fill=(170, 30, 30))
    d.rectangle([x0 + 3.1 * u, y0 + 7.6 * u, x0 + 3.7 * u, y0 + 9.2 * u],
                fill=(90, 70, 50))


def sc_hills(d, b):
    # Green hills under a pale sky; a house readied for a wedding, smoke.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(214, 200, 170))
    d.polygon([(x0, y1), (x0 + 3 * u, y0 + 4 * u), (x0 + 6 * u, y1)],
              fill=(90, 130, 80))
    d.polygon([(x0 + 4 * u, y1), (x0 + 7.5 * u, y0 + 3 * u), (x1, y1)],
              fill=(70, 110, 65))
    # small house with a red roof
    d.rectangle([x0 + 1.2 * u, y0 + 7.2 * u, x0 + 3.0 * u, y0 + 9.2 * u],
                fill=(245, 240, 225))
    d.polygon([(x0 + 1.0 * u, y0 + 7.2 * u), (x0 + 2.1 * u, y0 + 5.8 * u),
               (x0 + 3.2 * u, y0 + 7.2 * u)], fill=(170, 30, 30))
    # fire + smoke above the ridge
    d.polygon([(x0 + 4.6 * u, y0 + 3.2 * u), (x0 + 5.1 * u, y0 + 1 * u),
               (x0 + 5.7 * u, y0 + 1 * u), (x0 + 6.2 * u, y0 + 3.2 * u)],
              fill=(245, 140, 40))
    d.ellipse([x0 + 5.6 * u, y0 + 0.4 * u, x0 + 6.8 * u, y0 + 1.6 * u],
              fill=(110, 110, 110))
    d.ellipse([x0 + 6.4 * u, y0 + 1.4 * u, x0 + 7.6 * u, y0 + 2.6 * u],
              fill=(130, 130, 130))


def sc_candles(d, b):
    # Two lit candles before a mosque silhouette at dusk.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(40, 44, 66))
    d.rectangle([x0 + 6.4 * u, y0 + 1.5 * u, x0 + 6.8 * u, y0 + 8 * u],
                fill=(30, 32, 48))
    d.pieslice([x0 + 5.6 * u, y0 + 0.8 * u, x0 + 7.6 * u, y0 + 3.4 * u],
               180, 360, fill=(60, 66, 92))
    d.rectangle([x0 + 1 * u, y0 + 6.5 * u, x0 + 6.4 * u, y0 + 9.5 * u],
                fill=(52, 56, 80))
    for cx in (2.6, 4.4):
        d.rectangle([x0 + cx * u, y0 + 6.8 * u, x0 + (cx + 0.7) * u,
                     y0 + 9.4 * u], fill=(245, 240, 220))
        d.polygon([(x0 + (cx + 0.35) * u, y0 + 5.4 * u),
                   (x0 + (cx + 0.1) * u, y0 + 6.6 * u),
                   (x0 + (cx + 0.6) * u, y0 + 6.6 * u)],
                  fill=(250, 200, 60))


def sc_intercept(d, b):
    # Night sky over a city: two missile trails meet in a burst.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(18, 26, 52))
    for sx, sy in [(1, 1), (3, 2.5), (6, 1), (8.5, 3), (5, 4)]:
        d.ellipse([x0 + sx * u, y0 + sy * u, x0 + (sx + 0.3) * u,
                   y0 + (sy + 0.3) * u], fill=(255, 255, 255))
    # city skyline at the base
    for bx, bh in [(0.6, 3.0), (2.2, 4.2), (4.0, 2.6), (5.6, 3.8),
                   (7.4, 2.8), (8.8, 3.6)]:
        d.rectangle([x0 + bx * u, y0 + (10 - bh) * u, x0 + (bx + 1.2) * u,
                     y1], fill=(40, 45, 70))
    for wx, wy in [(1.0, 7.6), (2.6, 6.4), (4.4, 7.8), (6.0, 6.8),
                   (7.8, 7.4)]:
        d.rectangle([x0 + wx * u, y0 + wy * u, x0 + (wx + 0.4) * u,
                     y0 + (wy + 0.5) * u], fill=(250, 200, 60))
    # rising interceptor trail and the incoming trail, meeting in a burst
    d.line([(x0 + 2.0 * u, y0 + 9.0 * u), (x0 + 5.0 * u, y0 + 3.4 * u)],
           fill=(250, 200, 60), width=2)
    d.line([(x0 + 8.6 * u, y0 + 1.2 * u), (x0 + 5.0 * u, y0 + 3.4 * u)],
           fill=(250, 120, 60), width=2)
    for dx, dy in [(0, -1.2), (1.0, -0.6), (-1.0, -0.6), (0.9, 0.7),
                   (-0.9, 0.7), (0, 1.2)]:
        d.line([(x0 + 5.0 * u, y0 + 3.4 * u),
                (x0 + (5.0 + dx) * u, y0 + (3.4 + dy) * u)],
               fill=(255, 220, 120), width=2)


def sc_night(d, b):
    # Night over Kyiv: lit windows, a moon, drone dots and a red trail.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(24, 34, 64))
    for sx, sy in [(1.5, 1.5), (4, 0.8), (7, 1.8), (8.8, 0.7), (3, 2.6)]:
        d.ellipse([x0 + sx * u, y0 + sy * u, x0 + (sx + 0.35) * u,
                   y0 + (sy + 0.35) * u], fill=(255, 255, 220))
    d.rectangle([x0 + 2 * u, y0 + 4 * u, x0 + 5 * u, y1], fill=(50, 55, 80))
    d.rectangle([x0 + 6 * u, y0 + 5.5 * u, x0 + 8.5 * u, y1],
                fill=(40, 45, 70))
    for wx in (2.6, 3.6, 6.6, 7.6):
        d.rectangle([x0 + wx * u, y0 + 5 * u, x0 + (wx + 0.5) * u,
                     y0 + 6 * u], fill=(250, 200, 60))
    d.ellipse([x0 + 8.6 * u, y0 + 2.2 * u, x0 + 9.1 * u, y0 + 2.7 * u],
              fill=(220, 220, 220))
    d.line([(x0 + 8.2 * u, y0 + 3.4 * u), (x0 + 8.8 * u, y0 + 3.9 * u)],
           fill=(250, 120, 60), width=2)
    # drone dots crossing the sky
    for dx, dy in [(1.2, 3.4), (2.4, 2.2), (4.6, 3.8), (6.4, 2.4)]:
        d.ellipse([x0 + dx * u, y0 + dy * u, x0 + (dx + 0.3) * u,
                   y0 + (dy + 0.3) * u], fill=(255, 120, 90))


def sc_quake(d, b):
    # A cracked street, tilted buildings, and a seismograph line.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 214))
    # seismograph strip across the top
    d.rectangle([x0, y0, x1, y0 + 3.2 * u], fill=(255, 255, 255))
    d.line([(x0 + 0.4 * u, y0 + 1.6 * u), (x0 + 2.0 * u, y0 + 1.6 * u),
            (x0 + 2.4 * u, y0 + 0.6 * u), (x0 + 2.8 * u, y0 + 2.6 * u),
            (x0 + 3.2 * u, y0 + 1.6 * u), (x0 + 5.0 * u, y0 + 1.6 * u),
            (x0 + 5.5 * u, y0 + 0.4 * u), (x0 + 6.0 * u, y0 + 2.8 * u),
            (x0 + 6.5 * u, y0 + 1.6 * u), (x0 + 9.6 * u, y0 + 1.6 * u)],
           fill=RED, width=2)
    # tilted buildings
    d.polygon([(x0 + 1.0 * u, y0 + 9.5 * u), (x0 + 1.6 * u, y0 + 4.6 * u),
               (x0 + 3.4 * u, y0 + 4.9 * u), (x0 + 3.2 * u, y0 + 9.5 * u)],
              fill=(120, 130, 150))
    d.polygon([(x0 + 6.4 * u, y0 + 9.5 * u), (x0 + 6.8 * u, y0 + 5.2 * u),
               (x0 + 8.8 * u, y0 + 4.9 * u), (x0 + 8.6 * u, y0 + 9.5 * u)],
              fill=(100, 110, 130))
    for wx, wy in [(2.0, 5.6), (2.0, 7.0), (7.2, 6.0), (7.2, 7.4)]:
        d.rectangle([x0 + wx * u, y0 + wy * u, x0 + (wx + 0.5) * u,
                     y0 + (wy + 0.6) * u], fill=(250, 200, 60))
    # crack zig-zagging up the street
    d.line([(x0 + 4.6 * u, y1), (x0 + 4.2 * u, y0 + 7.6 * u),
            (x0 + 5.0 * u, y0 + 6.2 * u), (x0 + 4.4 * u, y0 + 4.6 * u),
            (x0 + 5.0 * u, y0 + 3.4 * u)], fill=INK, width=2)


def sc_cross(d, b):
    # Swiss cross on red, a ballot box below, four small ballot slips.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(170, 30, 30))
    d.rectangle([x0 + 4.2 * u, y0 + 1.2 * u, x0 + 5.8 * u, y0 + 4.4 * u],
                fill=(255, 255, 255))
    d.rectangle([x0 + 3.4 * u, y0 + 2.0 * u, x0 + 6.6 * u, y0 + 3.6 * u],
                fill=(255, 255, 255))
    # ballot box
    d.rectangle([x0 + 2.6 * u, y0 + 6.2 * u, x0 + 7.4 * u, y0 + 9.2 * u],
                fill=(245, 240, 228), outline=INK)
    d.rectangle([x0 + 4.4 * u, y0 + 5.6 * u, x0 + 5.6 * u, y0 + 6.2 * u],
                fill=(40, 40, 40))
    # four slips
    for i in range(4):
        d.rectangle([x0 + (1.0 + i * 2.2) * u, y0 + 5.0 * u,
                     x0 + (2.6 + i * 2.2) * u, y0 + 5.8 * u],
                    fill=(255, 255, 255), outline=(120, 120, 120))


def sc_crowd(d, b):
    # A crowd before a government building; a tear-gas cloud drifts.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(216, 228, 238))
    d.rectangle([x0 + 2.4 * u, y0 + 1.6 * u, x0 + 7.6 * u, y0 + 5.6 * u],
                fill=(240, 235, 220))
    d.polygon([(x0 + 2.4 * u, y0 + 1.6 * u), (x0 + 5.0 * u, y0 + 0.4 * u),
               (x0 + 7.6 * u, y0 + 1.6 * u)], fill=(190, 170, 140))
    for i in range(3):
        cx = x0 + (3.2 + i * 1.6) * u
        d.rectangle([cx, y0 + 2.4 * u, cx + 0.6 * u, y0 + 5.6 * u],
                    fill=(200, 190, 170))
    # tear-gas cloud
    for i, (cx, cy, r) in enumerate([(7.6, 3.4, 1.1), (8.4, 2.6, 1.3),
                                     (8.8, 4.2, 1.0)]):
        d.ellipse([x0 + (cx - r) * u, y0 + (cy - r) * u,
                   x0 + (cx + r) * u, y0 + (cy + r) * u],
                  fill=(200, 200, 200))
    # crowd silhouettes
    for i in range(8):
        cx = 0.8 + i * 1.1
        d.ellipse([x0 + cx * u, y0 + 6.6 * u, x0 + (cx + 0.6) * u,
                   y0 + 7.2 * u], fill=(50, 50, 50))
        d.rectangle([x0 + (cx - 0.1) * u, y0 + 7.2 * u,
                     x0 + (cx + 0.7) * u, y1], fill=(50, 50, 50))


def sc_pitch(d, b):
    # A football pitch from above; the ball sits on the spot, four small
    # red markers stand for the four goals.
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(50, 140, 70))
    d.ellipse([x0 + 3.6 * u, y0 + 3 * u, x0 + 6.4 * u, y0 + 7 * u],
              outline=(255, 255, 255), width=2)
    d.line([(x0 + 5 * u, y0), (x0 + 5 * u, y1)], fill=(255, 255, 255), width=2)
    d.rectangle([x0 + 0.6 * u, y0 + 3 * u, x0 + 1.6 * u, y0 + 7 * u],
                outline=(255, 255, 255), width=2)
    d.rectangle([x0 + 8.4 * u, y0 + 3 * u, x0 + 9.4 * u, y0 + 7 * u],
                outline=(255, 255, 255), width=2)
    d.ellipse([x0 + 4.6 * u, y0 + 4.4 * u, x0 + 5.4 * u, y0 + 5.2 * u],
              fill=(255, 255, 255), outline=INK)
    for gx, gy in [(2.2, 2.2), (7.4, 2.6), (2.6, 7.2), (7.8, 7.0)]:
        d.ellipse([x0 + gx * u, y0 + gy * u, x0 + (gx + 0.7) * u,
                   y0 + (gy + 0.7) * u], fill=RED, outline=(255, 255, 255))


SCENES = {"tanker": sc_tanker, "ballot": sc_ballot, "tally": sc_tally,
          "parliament": sc_parliament, "dome": sc_dome, "school": sc_school,
          "hills": sc_hills, "candles": sc_candles, "intercept": sc_intercept,
          "night": sc_night, "quake": sc_quake, "cross": sc_cross,
          "crowd": sc_crowd, "pitch": sc_pitch}
LEAD_SCENES = ["tanker", "ballot", "tally"]

# ---------------------------------------------------------------- map
# Coarse continents as lon/lat polygons, drawn as solid tan landmass on a
# pale sea. Coordinates are mine, drawn from a world atlas outline.

LAND = [
    # North America — Arctic coast down to Panama
    [(-168, 66), (-150, 70), (-135, 70), (-125, 71), (-115, 73), (-105, 72), (-95, 80),
     (-85, 73), (-78, 68), (-70, 62), (-60, 55), (-55, 52), (-60, 47), (-68, 45),
     (-74, 40), (-76, 35), (-80, 26), (-86, 21), (-92, 15), (-97, 16),
     (-104, 20), (-110, 24), (-117, 32), (-124, 42), (-124, 49), (-132, 56),
     (-145, 60), (-155, 58), (-162, 60), (-168, 66)],
    # Greenland — the big island
    [(-58, 64), (-45, 60), (-32, 68),
     (-40, 74), (-55, 76), (-62, 72)],
    # South America — Caribbean coast to Patagonia
    [(-80, 10), (-77, 4), (-80, -4), (-81, -12), (-76, -18),
     (-70, -22), (-70, -32), (-70, -42), (-66, -54), (-60, -50),
     (-55, -35), (-48, -28), (-40, -20), (-35, -8), (-42, -3),
     (-50, 0), (-55, 5), (-62, 9), (-70, 11), (-78, 8)],
    # Europe — Iberia round to the Black Sea
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (4, 53),
     (8, 57), (10, 59), (6, 61), (12, 65), (18, 69), (25, 71),
     (30, 70), (33, 67), (30, 62), (28, 56), (24, 55), (19, 54),
     (14, 54), (10, 55), (8, 57), (5, 53), (2, 51), (-2, 50),
     (-4, 48), (-1, 44), (0, 40), (-5, 38), (-9, 37)],
    # Africa — Mediterranean to the Cape
    [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 22), (43, 12), (48, 11), (51, 10), (46, 4), (42, -2), (40, -10),
     (36, -18), (33, -26), (29, -33), (20, -35), (16, -30), (12, -18), (9, -4), (9, 4),
     (2, 6), (-8, 5), (-13, 8), (-17, 14), (-16, 20), (-14, 26), (-10, 30)],
    # Asia mainland, simplified — Bosphorus to the Pacific
    [(30, 70), (40, 68), (50, 69), (60, 70),
     (70, 72), (80, 73), (90, 75), (100, 76), (110, 76), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 69), (170, 66), (178, 65), (170, 60), (162, 58),
     (158, 52), (150, 59), (142, 55), (140, 45), (135, 40), (130, 35), (127, 35),
     (122, 38), (120, 32), (115, 25), (110, 20), (105, 10), (100, 8), (97, 15),
     (92, 21), (88, 22), (84, 19), (80, 10), (77, 8), (75, 14), (72, 20),
     (68, 23), (62, 25), (57, 26), (52, 28), (48, 30), (44, 34), (40, 36),
     (36, 36), (32, 36), (30, 40), (28, 44), (30, 48), (28, 54), (30, 58),
     (28, 62), (30, 66)],
    # India — the subcontinent
    [(73, 20), (77, 8), (80, 10),
     (80, 16), (77, 21), (74, 23)],
    # SE Asia peninsula
    [(99, 16), (101, 8), (104, 6),
     (103, 10), (100, 14)],
    # Australia — the island continent
    [(113, -22), (114, -30), (115, -35), (120, -34), (126, -32),
     (132, -32), (136, -35), (140, -38), (146, -39), (150, -37), (153, -32),
     (150, -27), (146, -22), (142, -15), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    # UK — Great Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58),
     (-1, 57), (1, 52), (0, 50)],
    # Japan — the archipelago
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42),
     (143, 44), (141, 40), (139, 36), (135, 34), (131, 32)],
    # New Zealand — two islands
    [(167, -45), (170, -42), (173, -40), (175, -38),
     (177, -38), (174, -41), (170, -44), (167, -46)],
]

# Where each pictured story sits, as lon/lat by story number.
PINS_LONLAT = {1: (57, 26), 2: (-3.7, 40.4), 3: (121.5, 25), 4: (145, -37.8),
               5: (35.2, 31.8), 6: (71.2, 34.9), 7: (96.7, 19.8), 8: (34.5, 31.5),
               9: (46.7, 24.6), 10: (30.5, 50.4), 11: (-118.2, 34.0), 12: (7.4, 46.9),
               13: (19.8, 41.3), 14: (-2.2, 53.5)}


def project(lon, lat, frame):
    """Lon/lat to page pixels inside frame (x0, y0, x1, y1)."""
    fx0, fy0, fx1, fy1 = frame
    px = fx0 + (lon + 170.0) / 360.0 * (fx1 - fx0)
    py = fy0 + (75.0 - lat) / 130.0 * (fy1 - fy0)
    return px, py


def relax_pins(points, frame, gap, rounds=80):
    """Push pin centres apart until every pair is at least gap px apart."""
    pts = [list(p) for p in points]
    fx0, fy0, fx1, fy1 = frame
    for _ in range(rounds):
        shifted = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                dist = math.hypot(dx, dy)
                if dist < gap and dist > 0.01:
                    nudge = (gap - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * nudge
                    pts[i][1] -= uy * nudge
                    pts[j][0] += ux * nudge
                    pts[j][1] += uy * nudge
                    shifted = True
        for p in pts:
            p[0] = min(max(p[0], fx0 + 8), fx1 - 8)
            p[1] = min(max(p[1], fy0 + 8), fy1 - 8)
        if not shifted:
            break
    return pts


def min_pairwise(points):
    """Smallest distance between any two pin centres."""
    closest = 1e9
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            span = math.hypot(points[j][0] - points[i][0],
                              points[j][1] - points[i][1])
            closest = min(closest, span)
    return closest

# ---------------------------------------------------------------- sections

def section_header(d, y):
    d.rectangle([0, y, W, y + 24], fill=NAVY)
    d.text((MARGIN, y + 5), "THE WORLD IN ONE DAY", font=SANSB(11),
           fill=GOLD)
    right = "39 STORIES  \u00b7  9 REGIONS  \u00b7  14 DRAWN SCENES"
    d.text((W - MARGIN - d.textlength(right, font=SANSB(11)), y + 5), right,
           font=SANSB(11), fill=(255, 255, 255))
    return y + 24


def section_masthead(d, y):
    title = "SUNDAY 29 NOVEMBER 2026"
    f = SERIFB(52)
    d.text(((W - d.textlength(title, font=f)) / 2, y + 4), title, font=f,
           fill=INK)
    y += 66
    rule(d, MARGIN, W - MARGIN, y, width=3)
    rule(d, MARGIN, W - MARGIN, y + 4, width=1)
    y += 10
    strap = ("Spain votes  \u00b7  Iran claims two tankers mined off Hormuz  "
             "\u00b7  Taiwan\u2019s final count")
    fs = SERIF(16)
    d.text(((W - d.textlength(strap, font=fs)) / 2, y), strap, font=fs,
           fill=RED)
    return y + 22


def section_chips(d, y):
    x = MARGIN
    f = SANSB(9)
    for label, col in CHIPS:
        w = int(d.textlength(label, font=f)) + 12
        d.rounded_rectangle([x, y, x + w, y + 18], radius=9, fill=col)
        d.text((x + 6, y + 4), label, font=f, fill=(255, 255, 255))
        x += w + 6
    return y + 24


def section_leads(d, y, report):
    card_w = (CONTENT - 2 * 10) // 3
    card_h = 178
    for i, lead in enumerate(LEADS):
        x0 = MARGIN + i * (card_w + 10)
        x1 = x0 + card_w
        d.rectangle([x0, y, x1, y + card_h], outline=INK, width=1)
        # scene band, sealed: no text shares this box
        SCENES[LEAD_SCENES[i]](d, (x0 + 1, y + 1, x1 - 1, y + 52))
        rule(d, x0, x1, y + 52)
        tx = x0 + 8
        tw = card_w - 16
        cy = y + 56
        d.text((tx, cy), lead["kicker"], font=SANSB(9), fill=RED)
        cy += 13
        head = wrap(d, lead["head"], SERIFB(19), tw)
        assert len(head) <= 2, "lead headline too long: %s" % lead["head"]
        cy = draw_lines(d, tx, cy, head, SERIFB(19), INK, 20)
        cy += 2
        deck = wrap(d, lead["deck"], SANS(11), tw)
        assert len(deck) <= 3, "lead deck too long: %s" % lead["head"]
        cy = draw_lines(d, tx, cy, deck, SANS(11), INK, 13)
        cy += 2
        why = wrap(d, lead["why"], SANSB(10), tw)
        assert len(why) <= 1, "why line too long"
        d.text((tx, cy), why[0], font=SANSB(10), fill=RED)
        cy += 14
        d.text((tx, cy), lead["src"], font=SANS(9), fill=GREY)
        tx2 = x1 - 8
        for tag in reversed(lead["tags"]):
            w = tag_width(d, tag, SANSB(8))
            tx2 -= w
            tag_chip(d, tx2, cy - 1, tag, SANSB(8))
            tx2 -= 4
        report["lead_lines"][i] = {"head": len(head), "deck": len(deck)}
    return y + card_h + 6


def section_numbers(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + 50], fill=NAVY)
    cell = CONTENT // len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = MARGIN + i * cell
        fn, fl = SERIFB(24), SANSB(8)
        d.text((cx + (cell - d.textlength(num, font=fn)) / 2, y + 5), num,
               font=fn, fill=GOLD)
        d.text((cx + (cell - d.textlength(label, font=fl)) / 2, y + 33),
               label, font=fl, fill=(255, 255, 255))
        if i:
            d.line([(cx, y + 8), (cx, y + 42)], fill=(90, 110, 150), width=1)
    return y + 50


def section_clock(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + 18], fill=NAVY2)
    d.text((MARGIN + 6, y + 4), "SUNDAY\u2019S CLOCK, UTC", font=SANSB(9),
           fill=GOLD)
    x = MARGIN + 150
    f = SANS(9)
    for item in CLOCK:
        d.text((x, y + 4), item, font=f, fill=(255, 255, 255))
        x += int(d.textlength(item, font=f)) + 22
    return y + 18


def section_briefs(d, y, report):
    d.text((MARGIN, y), "THE DAY IN ELEVEN", font=SERIFB(13), fill=INK)
    right = "STORIES 4\u201314"
    d.text((W - MARGIN - d.textlength(right, font=SANSB(10)), y + 2), right,
           font=SANSB(10), fill=RED)
    y += 18
    card_w = (CONTENT - 4 * 8) // 5
    card_h = 110
    for row in range(2):
        for col in range(5):
            b = BRIEFS[row * 5 + col]
            x0 = MARGIN + col * (card_w + 8)
            y0 = y + row * (card_h + 4)
            x1 = x0 + card_w
            d.rectangle([x0, y0, x1, y0 + card_h], outline=INK, width=1)
            SCENES[b["scene"]](d, (x0 + 1, y0 + 1, x1 - 1, y0 + 28))
            rule(d, x0, x1, y0 + 28)
            tx = x0 + 6
            tw = card_w - 12
            cy = y0 + 32
            d.text((tx, cy), b["kicker"], font=SANSB(8), fill=RED)
            cy += 11
            head = wrap(d, b["head"], SERIFB(13), tw)
            assert len(head) <= 2, "brief headline too long: %s" % b["head"]
            cy = draw_lines(d, tx, cy, head, SERIFB(13), INK, 15)
            deck = wrap(d, b["deck"], SANS(10), tw)
            assert len(deck) <= 2, "brief deck too long: %s" % b["head"]
            cy = draw_lines(d, tx, cy, deck, SANS(10), INK, 11)
            cy += 2
            d.text((tx, cy), b["src"], font=SANS(8), fill=GREY)
            tag_chip(d, x1 - 6 - tag_width(d, b["tag"], SANSB(7)),
                     cy - 1, b["tag"], SANSB(7))
            report["brief_lines"][b["n"]] = {"head": len(head),
                                             "deck": len(deck)}
    return y + 2 * card_h + 4


def section_also(d, y):
    d.text((MARGIN, y), "ALSO ON SUNDAY 29 NOVEMBER", font=SERIFB(13),
           fill=INK)
    right = "25 MORE STORIES, EACH WITH ITS SOURCE"
    d.text((W - MARGIN - d.textlength(right, font=SANSB(10)), y + 2), right,
           font=SANSB(10), fill=RED)
    y += 18
    col_w = (CONTENT - 20) // 2
    f = SANS(9.5)
    for i, line in enumerate(ALSO):
        col = i // 13
        row = i % 13
        x = MARGIN + col * (col_w + 20)
        ly = y + row * 12.5
        d.text((x, ly), line, font=f, fill=INK)
        assert d.textlength(line, font=f) <= col_w, "also line overflows"
    return y + 13 * 12.5 + 4


def section_bottom(d, y, report):
    band_h = 130
    map_x0, map_x1 = MARGIN, MARGIN + 480
    dc_x0, dc_x1 = MARGIN + 490, W - MARGIN
    d.text((map_x0, y), "WHERE IT HAPPENED \u2014 PINS ARE STORIES 1\u201314",
           font=SANSB(10), fill=INK)
    d.text((dc_x0, y), "DATE CHECK", font=SERIFB(13), fill=RED)
    rule(d, dc_x0, dc_x1, y + 17, fill=RED, width=2)
    my = y + 18
    mbox = (map_x0, my, map_x1, y + band_h)
    d.rectangle(mbox, fill=SEA, outline=INK, width=1)
    for poly in LAND:
        d.polygon([project(lon, lat, (mbox[0] + 4, mbox[1] + 2,
                                      mbox[2] - 4, mbox[3] - 2))
                   for lon, lat in poly], fill=TAN, outline=TAN_DK)
    raw = [project(lon, lat, (mbox[0] + 4, mbox[1] + 2,
                              mbox[2] - 4, mbox[3] - 2))
           for lon, lat in (PINS_LONLAT[n] for n in range(1, 15))]
    pts = relax_pins(raw, (mbox[0] + 4, mbox[1] + 2, mbox[2] - 4,
                           mbox[3] - 2), 28)
    report["min_pin_distance_px"] = round(min_pairwise(pts), 1)
    assert report["min_pin_distance_px"] >= 26, "pins collide"
    rf = SANSB(10)
    for n, (px, py) in zip(range(1, 15), pts):
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(n)
        d.text((px - d.textlength(label, font=rf) / 2, py - 6), label,
               font=rf, fill=(255, 255, 255))
    cy = y + 22
    for para in DATECHECK:
        lines = wrap(d, para, SANS(10), dc_x1 - dc_x0)
        cy = draw_lines(d, dc_x0, cy, lines, SANS(10), INK, 11.5)
        cy += 2
    cy += 1
    rule(d, dc_x0, dc_x1, cy)
    cy += 3
    lines = wrap(d, HOW_SURE, SANSB(8.5), dc_x1 - dc_x0)
    cy = draw_lines(d, dc_x0, cy, lines, SANSB(8.5), GREY, 10)
    assert cy <= y + band_h - 2, "DATE CHECK overflows its band"
    return y + band_h


def section_footer(d, y):
    lines = wrap(d, SOURCES, SANS(9), CONTENT)
    y = draw_lines(d, MARGIN, y, lines, SANS(9), GREY, 12)
    rule(d, MARGIN, W - MARGIN, y + 3, width=1)
    return y + 8


def build_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    report = {"lead_lines": {}, "brief_lines": {}}
    y = 0
    y = section_header(d, y)
    y = section_masthead(d, y)
    y = section_chips(d, y)
    y = section_leads(d, y, report)
    y = section_numbers(d, y)
    y += 6
    y = section_clock(d, y)
    y += 4
    y = section_briefs(d, y, report)
    y += 4
    y = section_also(d, y)
    y += 4
    y = section_bottom(d, y, report)
    y += 4
    y = section_footer(d, y)
    assert y <= 1006, "page overflow: content ends at y=%d" % y
    d.rectangle([0, 1006, W, H], fill=NAVY)
    foot = "THE WORLD IN ONE DAY  \u00b7  SUNDAY 29 NOVEMBER 2026  \u00b7  ONE PAGE"
    f = SANSB(10)
    d.text(((W - d.textlength(foot, font=f)) / 2, 1010), foot, font=f,
           fill=GOLD)
    report["content_end_y"] = y
    return img, report


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img1, rep = build_page()
    buf1 = io.BytesIO()
    img1.save(buf1, "PNG", optimize=True)
    data1 = buf1.getvalue()
    img2, _ = build_page()
    buf2 = io.BytesIO()
    img2.save(buf2, "PNG", optimize=True)
    assert buf2.getvalue() == data1, "render is not deterministic"
    out = os.path.join(here, "entry.png")
    with open(out, "wb") as fh:
        fh.write(data1)
    rep.update({
        "size": [W, H], "bytes": len(data1),
        "md5": hashlib.md5(data1).hexdigest(),
        "stories": 3 + len(BRIEFS) + len(ALSO),
        "regions": ("EUROPE 12 MIDDLE EAST 8 EAST ASIA 2 S. & C. ASIA 3 "
                    "SE ASIA 1 N. AMERICA 2 LATIN AM. 7 AFRICA 1 OCEANIA 3"),
        "datecheck_sentences": len(DATECHECK),
        "deterministic": True,
    })
    assert len(data1) < 1024 * 1024, "entry.png over 1 MiB"
    print(json.dumps(rep, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
