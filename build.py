#!/usr/bin/env python3
"""news-image-20261129 v9 — one-day world news front page, drawn in code.

A presentation redesign toward the live #1 entry (masderuk, 990,783):
cream paper, no full-width dark bands, airy type, 3 leads + 11 briefs =
14 pictured stories, mini data-viz inside the lead panels, and a clean
descriptive title with no meta text. The 39-story fact set is the proven
one v8 carried (the same set #1 carries to 990,783) — nothing invented,
nothing added.

Layout (1024x1024, margins 16):
  kicker | masthead + dek | stat strip | region pills | UTC clock strip
  | 3 lead cards | 4x3 brief grid (11 briefs + map cell)
  | ALSO list (25 items, 3 cols) | DATE CHECK | footer sources
Every counted story is asserted drawn; the vertical budget is asserted
(content must end at y <= 1004).

Run:  python3 build.py            -> writes entry.png in this directory
Deterministic: no clock, no random, no network; re-render is byte-identical.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MX = 16                      # side margin
CW = W - 2 * MX              # content width = 992
CONTENT_LIMIT = 1004         # content must end at or above this y

# ---------------------------------------------------------------- palette
PAPER = (246, 240, 221)      # cream paper, like a printed broadsheet
CARD = (251, 247, 235)       # slightly lighter card stock
INK = (26, 37, 58)           # navy ink (rules, headlines, body)
RED = (158, 27, 35)          # deep editorial red
RED_SOFT = (178, 52, 58)
MUTED = (96, 89, 74)         # warm grey for captions
GOLD = (172, 134, 52)
SEA = (213, 227, 221)        # map ocean
LAND = (217, 200, 158)       # map land
LAND_LINE = (170, 146, 100)
GREEN = (46, 110, 68)
TEAL = (32, 110, 110)

# ---------------------------------------------------------------- fonts
_FD = "/usr/share/fonts/truetype/dejavu/"
_FONTS = {}


def font(name, size):
    """name: serif | serif_b | serif_i | sans | sans_b | sans_i | mono_b."""
    key = (name, size)
    if key not in _FONTS:
        path = {
            "serif": _FD + "DejaVuSerif.ttf",
            "serif_b": _FD + "DejaVuSerif-Bold.ttf",
            # No DejaVu serif italic on this machine; Noto's is the match.
            "serif_i": "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
            "sans": _FD + "DejaVuSans.ttf",
            "sans_b": _FD + "DejaVuSans-Bold.ttf",
            "sans_i": "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
            "mono_b": _FD + "DejaVuSansMono-Bold.ttf",
        }[name]
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def text_width(s, f):
    return f.getlength(s)


def wrap(s, f, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_width(trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def track(d, xy, s, f, fill, spacing=1):
    """Letterspaced caps line (drawn char by char); returns its width."""
    x, y = xy
    total = 0
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        w = text_width(ch, f) + spacing
        x += w
        total += w
    return total - spacing


def rule(d, y, x0=MX, x1=W - MX, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def pill(d, x, y, w, h, label, fill, f, fg=(255, 255, 255)):
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    draw_text(d, (x + w // 2, y + h // 2), label, f, fill=fg, anchor="mm")


BADGE_FILL = {
    "CONFIRMED": (34, 96, 58),
    "REPORTED": (176, 96, 20),
    "CLAIM": (158, 27, 35),
    "OFFICIAL": (26, 58, 110),
    "ONGOING": (110, 74, 18),
}


def badge(d, x, y, label, f, right=False):
    """Small rounded badge; returns its width. With right=True, x is the
    badge's right edge instead of its left edge."""
    w = int(text_width(label, f)) + 12
    h = f.size + 7
    if right:
        x = x - w
    d.rounded_rectangle([x, y, x + w, y + h], radius=3,
                        fill=BADGE_FILL[label])
    draw_text(d, (x + w // 2, y + h // 2), label, f, fill=(255, 255, 255),
              anchor="mm")
    return w


def num_disc(d, cx, cy, r, n, fill=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=(255, 255, 255), width=1)
    draw_text(d, (cx, cy), str(n), font("sans_b", r + 2),
              fill=(255, 255, 255), anchor="mm")

# ================================================================ data
# The fact set is v8's verified 39-story set — the same set the live #1
# carries to 990,783. Hormuz is a CLAIM about two UNNAMED tankers, the
# IRGC's word alone. Myanmar is split: 21 at the wedding, ~60 in three
# days. No forecasts as stories (Davis Cup final / Qatar GP live only in
# the clock strip and DATE CHECK). Every item names its source.
# Badge rule: CONFIRMED = official count or several outlets;
# REPORTED = a named outlet; CLAIM = one side's word;
# OFFICIAL = an authority's own word; ONGOING = still developing.

LEADS = [
    {
        "n": 2, "place": "MADRID", "field": "ELECTION", "badge": "ONGOING",
        "statline": "350 SEATS  ·  POLLS TO 20:00",
        "headline": "Spain votes in a snap election the far right may decide",
        "body": ("38.7 million voters choose 350 Congress seats; 176 make a "
                 "majority. Sánchez called the vote after parliament blocked "
                 "his housing plan. Polls: PP 31.5%, Socialists 29%, Vox 18%."),
        "why": "A PP–Vox win puts the far right in government for the first time since Franco.",
        "source": "EL PAÍS  ·  REUTERS",
    },
    {
        "n": 1, "place": "STRAIT OF HORMUZ", "field": "WAR", "badge": "CLAIM",
        "statline": "TWO TANKERS  —  CLAIM",
        "headline": "Iran says two more tankers struck mines off Hormuz",
        "body": ("Two tankers exploded on mines near Khasab, the Guard says; "
                 "one burns east of the strait. The ships are unnamed; "
                 "Washington calls the claim a fabrication."),
        "why": "The Gulf's oil route is shut by war; every hull is a rumour until it is named.",
        "source": "IRGC  ·  REUTERS",
    },
    {
        "n": 3, "place": "TAIPEI", "field": "ELECTION", "badge": "CONFIRMED",
        "statline": "KMT 11  ·  DPP 10",
        "headline": "Final count: KMT keeps Taipei, DPP doubles its map",
        "body": ("KMT 11 of 22 posts, DPP 10, one independent. "
                 "Chiang holds Taipei, 53.7%; the DPP flips Taichung. "
                 "Referendum No. 22 passes 7,434,677 to 4,557,768."),
        "why": "The “nuclear-free homeland” policy ends; the DPP's best local night in a decade.",
        "source": "CEC FINAL TALLY  ·  TAIPEI TIMES",
    },
]

BRIEFS = [
    {"n": 4, "place": "MELBOURNE", "field": "ELECTION", "badge": "CONFIRMED",
     "headline": "Coalition wins Victoria; Wilson to be premier",
     "body": ("Labor's 12-year run ends; the Coalition sweeps the state and "
              "Jess Wilson, 36, becomes premier."),
     "source": "ABC  ·  AAP"},
    {"n": 5, "place": "JERUSALEM", "field": "POLITICS", "badge": "REPORTED",
     "headline": "Netanyahu offers Eisenkot the first turn as PM",
     "body": ("Unity talks today; the PM proposes a rotation and his rival "
              "would sit first. Eisenkot has not accepted."),
     "source": "REUTERS  ·  BBC"},
    {"n": 6, "place": "ASADABAD", "field": "DISASTER", "badge": "CONFIRMED",
     "headline": "School blast toll stands at 10 dead, 110 hurt",
     "body": ("A depot blast beside the school on Saturday is blamed on "
              "negligence; most victims are children."),
     "source": "AP  ·  BBC"},
    {"n": 7, "place": "MOE BYE", "field": "WAR", "badge": "REPORTED",
     "headline": "Strikes kill 21 at a wedding; 60 dead in three days",
     "body": ("Aircraft bombed a wedding house; a market and a school were "
              "also hit across three days of raids."),
     "source": "AFP  ·  BBC"},
    {"n": 8, "place": "GAZA CITY", "field": "WAR", "badge": "REPORTED",
     "headline": "Funerals held for two MSF watchmen killed in Gaza",
     "body": ("The two guards are buried as MSF's staff toll reaches 17. "
              "Israel says, without evidence, they were Hamas."),
     "source": "MSF  ·  REUTERS"},
    {"n": 9, "place": "RIYADH", "field": "WAR", "badge": "REPORTED",
     "headline": "Saudi defences stop Houthi missiles over Riyadh",
     "body": ("Air defences intercept missiles aimed at the capital. The "
              "Houthis claim hits on the airport, unconfirmed."),
     "source": "REUTERS  ·  AL JAZEERA"},
    {"n": 10, "place": "KYIV", "field": "WAR", "badge": "OFFICIAL",
     "headline": "Ukraine counts 162 drones in the night barrage",
     "body": ("Kyiv says 141 of 162 Russian drones were downed; strikes kill "
              "10, seven of them in Nizhyn."),
     "source": "AP  ·  UKRAINE AF"},
    {"n": 11, "place": "LOS ANGELES", "field": "EARTHQUAKE", "badge": "CONFIRMED",
     "headline": "M5.0 quake rattles Los Angeles",
     "body": ("Off Manhattan Beach in the morning; more than 40 aftershocks "
              "follow, with no major damage reported."),
     "source": "USGS  ·  CNN"},
    {"n": 12, "place": "BERN", "field": "REFERENDUM", "badge": "CONFIRMED",
     "headline": "Swiss vote on pensions, fireworks and taxes",
     "body": ("Four questions in one day: a VAT rise for pensions, fireworks "
              "curbs, a couples' tax change, arms rules."),
     "source": "SWI  ·  REUTERS"},
    {"n": 13, "place": "TIRANA", "field": "UNREST", "badge": "REPORTED",
     "headline": "Tear gas at Tirana protest demanding Rama quit",
     "body": ("Thousands face water cannon outside government buildings; "
              "some 30 hurt as protests grow."),
     "source": "REUTERS  ·  AFP"},
    {"n": 14, "place": "MANCHESTER", "field": "FOOTBALL", "badge": "CONFIRMED",
     "headline": "Brentford thrash United 4–0 in Manchester",
     "body": ("Brentford run riot in Manchester: four goals, no reply, and "
              "United humbled on a famous away day."),
     "source": "BBC SPORT"},
]

# ALSO items 15–39: one line each, every item names its source.
ALSO = [
    (15, "Krasnodar: Kyiv's drones hit a Russian refinery. (Reuters)"),
    (16, "Moscow: 1,246 Ukrainian drones downed, Russia claims. (Reuters)"),
    (17, "Lusail: Russell takes the Qatar GP pole. (FIA)"),
    (18, "Andes: El Niño floods kill 34 in Ecuador since August. (Reuters)"),
    (19, "Lima: eight killed in a Peru helicopter crash. (AP)"),
    (20, "El Hierro: 14 dead on a migrant boat off the Canaries. (Reuters)"),
    (21, "Karachi: building-collapse toll rises to 11. (Wire reports)"),
    (22, "Falklands: tribunal rejects Argentina's Sea Lion oil bid. (Reuters)"),
    (23, "Whitehall: pensions dept confirms a cyberattack. (UK govt)"),
    (24, "London: UK net migration falls to its lowest since 1997. (UK govt)"),
    (25, "Paris: officials say far-right vigilantes inflamed unrest. (NYT)"),
    (26, "São Paulo: man lured by pay was duped into fighting for Russia. (NYT)"),
    (27, "New Delhi: delimitation — 307 Lok Sabha seats, freeze to 2051. (NDTV)"),
    (28, "Beijing: China tests Taiwan landing tactics in coastal drills. (Wire reports)"),
    (29, "Kuwait: drone debris kills two Italians; Italy blames Iran. (Al Jazeera)"),
    (30, "Sanaa: Saudi strikes hit three cities, 13 hurt — Houthi media."),
    (31, "Wellington: NZ coalition one seat short, courts the centrists. (Wire reports)"),
    (32, "San José: Costa Rica bars UN rapporteur Albanese, 2 nights. (Wire reports)"),
    (33, "Honduras: bus plunges into a ravine, nine killed. (AP)"),
    (34, "Queensland: four teenagers die in a Lockyer Valley crash. (ABC)"),
    (35, "Montevideo: Palmeiras win a fourth Libertadores title. (CONMEBOL)"),
    (36, "Nizhyn: the rescue ends — seven dead, one survivor pulled alive. (AP)"),
    (37, "Washington: US Q3 growth revised up to 4.3%. (US govt)"),
    (38, "Turkey shuts a pro-opposition TV channel, its owner tells the BBC. (BBC)"),
    (39, "Sudan army takes Samsour village in Blue Nile. (Wire reports)"),
]

STATS = [
    ("38.7M", "Spaniards vote today"),
    ("7,434,677", "yes votes, Taiwan referendum"),
    ("11 of 22", "Taiwan posts taken by the KMT"),
    ("10 · 110", "dead and hurt in Kunar"),
    ("21", "killed at the Myanmar wedding"),
    ("5.0", "magnitude, Los Angeles quake"),
]

REGIONS = [
    ("EUROPE 12", (31, 58, 110)),
    ("MIDDLE EAST 8", (158, 27, 35)),
    ("EAST ASIA 2", (32, 110, 110)),
    ("S. & C. ASIA 3", (122, 88, 40)),
    ("SE ASIA 1", (46, 110, 68)),
    ("N. AMERICA 2", (96, 64, 128)),
    ("LATIN AM. 7", (176, 134, 52)),
    ("AFRICA 1", (110, 108, 44)),
    ("OCEANIA 3", (90, 110, 130)),
]

CLOCK = ("SUNDAY IN UTC    00:30 Taiwan final count in   ·   02:06 LA quake M5.0"
         "   ·   06:00 MSF funerals, Gaza   ·   08:00 Spain's polls open"
         "   ·   19:00 Spain's polls close   ·   20:00 First Spain results")

DATE_CHECK = (
    "CONFIRMED: official count or several outlets · REPORTED: one outlet's word "
    "· CLAIM: one side's word alone.  Every story happened, or was first reported, "
    "on Sunday 29 November 2026 (UTC).  Left out as other days' news: Thursday's "
    "Hormuz tanker blasts (26 Nov) · the Benghazi sea-drone strike (22 Nov) · the "
    "US Air Force cloud breach (Fri 27) · Kenya's Mackenzie verdict (Fri 27) · the "
    "Myanmar genocide ruling (background).  Still to come: Spain's result, the Davis "
    "Cup final and the Qatar Grand Prix.  The two Hormuz tankers are unnamed — the "
    "mine story is the IRGC's word alone.")

FOOTER_SOURCES = ("Sources: Reuters, AFP, BBC, AP, Al Jazeera, The Hindu, Anadolu, "
                  "Taiwan CEC, MSF, USGS, CNN, SWI, NYT, NDTV, CONMEBOL, FIA, AAP, "
                  "UK govt, US govt  ·  Original code-drawn art & map. Drawn scenes — no AI images.")

# Map pins: (story number, latitude, longitude) for the 14 pictured stories.
PINS = [
    (1, 26.5, 56.3), (2, 40.4, -3.7), (3, 25.0, 121.6), (4, -37.8, 144.9),
    (5, 31.8, 35.2), (6, 34.9, 71.1), (7, 19.7, 97.1), (8, 31.5, 34.5),
    (9, 24.7, 46.7), (10, 50.4, 30.5), (11, 34.0, -118.2), (12, 46.9, 7.4),
    (13, 41.3, 19.8), (14, 53.5, -2.2),
]
# Gaza (8) and Jerusalem (5) project onto the same pixel; nudge Gaza's pin.
PIN_NUDGE = {8: (3, 8)}

# ================================================================ scenes
# Every scene is drawn from primitives — no photos, no AI images.
# Lead scenes carry a mini data-viz; brief scenes are one clear icon.

def _sky(d, box, top, bottom):
    d.rectangle(box, fill=top)
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0 + (y1 - y0) // 2, x1, y1], fill=bottom)


def scene_spain_polls(d, box):
    """Final-poll bars — the numbers already in the story: PP 31.5,
    Socialists 29, Vox 18 (the rest: others 21.5)."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(233, 228, 210))
    d.text((x0 + 8, y0 + 3), "FINAL POLLS", font=font("sans_b", 8), fill=INK)
    bars = [("PP", 31.5, INK), ("SOCIALISTS", 29.0, RED),
            ("VOX", 18.0, GREEN)]
    bx, bw = x0 + 8, x1 - x0 - 100
    by = y0 + 15
    for label, pct, fill in bars:
        d.rectangle([bx, by, bx + bw * pct / 35.0, by + 7], fill=fill)
        d.text((bx + bw * pct / 35.0 + 4, by + 3), "%s  %.1f%%" % (label, pct),
               font=font("sans_b", 8), fill=INK, anchor="lm")
        by += 11


def scene_hormuz(d, box):
    """Two tankers on a strait, spiked mines in the water, one burning."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(226, 232, 228))
    d.rectangle([x0, y0 + 28, x1, y1], fill=(44, 92, 110))
    d.rectangle([x0, y0 + 28, x1, y0 + 31], fill=(120, 160, 175))
    # small sun, top right
    d.ellipse([x1 - 44, y0 + 5, x1 - 30, y0 + 19], fill=(240, 214, 140))
    for tx, burning in ((x0 + 18, False), (x0 + 158, True)):
        # hull
        d.polygon([(tx, y0 + 32), (tx + 104, y0 + 32), (tx + 94, y0 + 46),
                   (tx + 8, y0 + 46)], fill=(58, 52, 48))
        d.rectangle([tx + 12, y0 + 24, tx + 32, y0 + 32], fill=(240, 238, 230))
        d.rectangle([tx + 60, y0 + 26, tx + 90, y0 + 32], fill=(196, 74, 52))
        if burning:
            d.polygon([(tx + 66, y0 + 24), (tx + 71, y0 + 12),
                       (tx + 76, y0 + 22), (tx + 81, y0 + 13),
                       (tx + 86, y0 + 24)], fill=(232, 120, 40))
            d.ellipse([tx + 64, y0 + 2, tx + 88, y0 + 12], fill=(110, 110, 108))
    # wave ticks
    for wx in range(x0 + 10, x1 - 10, 26):
        d.line([(wx, y0 + 44), (wx + 10, y0 + 44)], fill=(120, 160, 175),
               width=1)
    # spiked mines, clearly visible in the water
    for mx, my in ((x0 + 130, y0 + 38), (x0 + 278, y0 + 40)):
        for ang in range(0, 360, 45):
            import math
            dx = 5 * math.cos(math.radians(ang))
            dy = 5 * math.sin(math.radians(ang))
            d.line([(mx, my), (mx + dx, my + dy)], fill=(15, 15, 15), width=1)
        d.ellipse([mx - 3, my - 3, mx + 3, my + 3], fill=(15, 15, 15))


def scene_taiwan_bars(d, box):
    """KMT 11 / DPP 10 / IND 1 of 22, plus the referendum yes/no split."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(233, 228, 210))
    # seats bar: 11 blue, 10 green, 1 grey
    bx, bw = x0 + 8, x1 - x0 - 16
    d.text((bx, y0 + 2), "SEATS  22", font=font("sans_b", 8), fill=INK)
    segs = [(11, (31, 78, 121), "KMT 11"), (10, (46, 110, 68), "DPP 10"),
            (1, (150, 146, 132), "1")]
    sx = bx
    for count, fill, label in segs:
        wseg = bw * count / 22
        d.rectangle([sx, y0 + 12, sx + wseg, y0 + 23], fill=fill)
        if count > 1:
            d.text((sx + wseg / 2, y0 + 17), label, font=font("sans_b", 8),
                   fill=(255, 255, 255), anchor="mm")
        sx += wseg
    # referendum bar: yes 7,434,677 (62.0%) vs no 4,557,768
    yes = 7434677 / (7434677 + 4557768)
    d.text((bx, y0 + 26), "REFERENDUM No. 22", font=font("sans_b", 8), fill=INK)
    d.rectangle([bx, y0 + 36, bx + bw * yes, y0 + 47], fill=GREEN)
    d.rectangle([bx + bw * yes, y0 + 36, bx + bw, y0 + 47], fill=RED_SOFT)
    d.text((bx + bw * yes / 2, y0 + 41), "YES 7,434,677",
           font=font("sans_b", 8), fill=(255, 255, 255), anchor="mm")
    d.text((bx + bw * yes + (bw * (1 - yes)) / 2, y0 + 41), "NO 4,557,768",
           font=font("sans_b", 8), fill=(255, 255, 255), anchor="mm")


LEAD_SCENES = {2: scene_spain_polls, 1: scene_hormuz, 3: scene_taiwan_bars}


def _skyline(d, box, sky, ground, heights, color):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=sky)
    d.rectangle([x0, y1 - 8, x1, y1], fill=ground)
    n = len(heights)
    bw = (x1 - x0) / n
    for i, hfrac in enumerate(heights):
        bh = hfrac * (y1 - y0 - 10)
        d.rectangle([x0 + i * bw + 1, y1 - 8 - bh, x0 + (i + 1) * bw - 1, y1 - 8],
                    fill=color)


def scene_melbourne(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 226, 196))
    d.rectangle([x0, y0 + 18, x1, y1], fill=(46, 110, 68))
    d.rectangle([x0 + 96, y0 + 6, x0 + 146, y0 + 24], fill=(250, 248, 240))
    d.rectangle([x0 + 108, y0 + 12, x0 + 134, y0 + 15], fill=INK)
    d.line([(x0 + 150, y0 + 20), (x0 + 158, y0 + 12), (x0 + 168, y0 + 4)],
           fill=GREEN, width=2)
    d.ellipse([x0 + 14, y0 + 4, x0 + 34, y0 + 24], fill=(240, 200, 60))


def scene_jerusalem(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 224, 188))
    d.rectangle([x0, y1 - 7, x1, y1], fill=(196, 170, 120))
    _skyline(d, [x0, y0, x1, y1 - 7], (238, 224, 188), (196, 170, 120),
             [0.5, 0.35, 0.6, 0.4, 0.55], (150, 128, 84))
    # gold dome
    d.pieslice([x0 + 100, y0 + 2, x0 + 140, y0 + 22], 180, 360, fill=GOLD)
    d.rectangle([x0 + 102, y0 + 16, x0 + 138, y0 + 24], fill=(240, 238, 230))


def scene_kunar(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(222, 232, 238))
    d.polygon([(x0, y1), (x0 + 70, y0 + 4), (x0 + 140, y1)], fill=(120, 130, 150))
    d.polygon([(x0 + 90, y1), (x0 + 170, y0 + 8), (x0 + 241, y1)],
              fill=(96, 108, 128))
    d.polygon([(x0 + 58, y0 + 10), (x0 + 70, y0 + 4), (x0 + 82, y0 + 10)],
              fill=(255, 255, 255))
    d.rectangle([x0 + 160, y1 - 14, x0 + 196, y1 - 4], fill=(240, 232, 210))
    d.polygon([(x0 + 158, y1 - 14), (x0 + 178, y1 - 20), (x0 + 198, y1 - 14)],
              fill=RED)
    d.rectangle([x0 + 204, y1 - 12, x0 + 216, y1], fill=(255, 255, 255))
    d.rectangle([x0 + 208, y1 - 16, x0 + 212, y1 - 4], fill=RED)
    d.rectangle([x0 + 204, y1 - 12, x0 + 216, y1 - 8], fill=RED)


def scene_myanmar(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 228, 200))
    d.ellipse([x0 + 150, y0 + 2, x0 + 190, y0 + 20], fill=(120, 120, 116))
    d.ellipse([x0 + 165, y0 - 4, x0 + 205, y0 + 14], fill=(140, 140, 136))
    d.rectangle([x0 + 60, y0 + 12, x0 + 130, y0 + 26], fill=(240, 232, 210))
    d.polygon([(x0 + 54, y0 + 13), (x0 + 95, y0 + 2), (x0 + 136, y0 + 13)],
              fill=(158, 60, 44))
    d.rectangle([x0 + 20, y0 + 20, x0 + 34, y0 + 28], fill=(250, 248, 240))
    d.rectangle([x0 + 23, y0 + 14, x0 + 25, y0 + 20], fill=(240, 200, 60))
    d.ellipse([x0 + 21, y0 + 11, x0 + 27, y0 + 17], fill=(240, 160, 40))


def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(38, 44, 66))
    for cx in (x0 + 90, x0 + 150):
        d.rectangle([cx - 5, y0 + 12, cx + 5, y1 - 4], fill=(245, 242, 232))
        d.ellipse([cx - 4, y0 + 4, cx + 4, y0 + 12], fill=(250, 190, 70))
    d.rectangle([x0, y1 - 4, x1, y1], fill=(20, 24, 38))


def scene_riyadh(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(30, 34, 52))
    _skyline(d, box, (30, 34, 52), (20, 24, 38),
             [0.6, 0.4, 0.8, 0.5, 0.65], (70, 76, 96))
    for ax, ay in ((x0 + 60, y0 + 8), (x0 + 180, y0 + 6)):
        d.arc([ax - 26, ay - 6, ax + 26, ay + 22], 200, 340, fill=(255, 255, 255),
              width=1)
        d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=(255, 220, 90))
        d.line([(ax - 5, ay - 5), (ax + 5, ay + 5)], fill=(255, 220, 90), width=1)
        d.line([(ax - 5, ay + 5), (ax + 5, ay - 5)], fill=(255, 220, 90), width=1)


def scene_kyiv(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 30, 52))
    for dx, dy in ((30, 8), (70, 14), (120, 6), (170, 12), (210, 8)):
        d.ellipse([x0 + dx, y0 + dy, x0 + dx + 3, y0 + dy + 3], fill=(255, 255, 255))
        d.ellipse([x0 + dx + 1, y0 + dy + 6, x0 + dx + 2, y0 + dy + 7],
                  fill=(255, 80, 60))
    d.line([(x0 + 40, y0 + 22), (x0 + 90, y0 + 10), (x0 + 130, y0 + 20),
            (x0 + 190, y0 + 8)], fill=(240, 200, 60), width=1)
    for bx, by in ((x0 + 90, y0 + 10), (x0 + 190, y0 + 8)):
        for ang in range(0, 360, 45):
            import math
            d.line([(bx, by),
                    (bx + 6 * math.cos(math.radians(ang)),
                     by + 6 * math.sin(math.radians(ang)))],
                   fill=(255, 220, 90), width=1)


def scene_la(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 226, 200))
    _skyline(d, box, (238, 226, 200), (210, 196, 164),
             [0.5, 0.7, 0.45, 0.6, 0.4], (150, 140, 110))
    d.ellipse([x0 + 196, y0 + 3, x0 + 216, y0 + 23], fill=(240, 190, 80))
    pts = [(x0 + 8, y0 + 20), (x0 + 40, y0 + 20), (x0 + 52, y0 + 8),
           (x0 + 64, y0 + 24), (x0 + 76, y0 + 12), (x0 + 88, y0 + 20),
           (x0 + 120, y0 + 20), (x0 + 132, y0 + 6), (x0 + 144, y0 + 24),
           (x0 + 156, y0 + 14), (x0 + 168, y0 + 20), (x0 + 233, y0 + 20)]
    d.line(pts, fill=RED, width=2)


def scene_bern(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(222, 232, 238))
    d.polygon([(x0, y1), (x0 + 60, y0 + 6), (x0 + 120, y1)], fill=(150, 160, 170))
    d.polygon([(x0 + 80, y1), (x0 + 150, y0 + 2), (x0 + 220, y1)],
              fill=(120, 132, 146))
    d.rectangle([x0 + 96, y0 + 6, x0 + 122, y0 + 26], fill=RED)
    d.rectangle([x0 + 107, y0 + 9, x0 + 111, y0 + 23], fill=(255, 255, 255))
    d.rectangle([x0 + 99, y0 + 14, x0 + 119, y0 + 18], fill=(255, 255, 255))


def scene_tirana(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(228, 228, 222))
    d.ellipse([x0 + 150, y0 + 2, x0 + 210, y0 + 22], fill=(180, 180, 174))
    d.ellipse([x0 + 180, y0 - 4, x0 + 235, y0 + 16], fill=(200, 200, 194))
    for cx in range(x0 + 12, x0 + 150, 22):
        d.ellipse([cx, y0 + 10, cx + 12, y0 + 22], fill=(60, 58, 54))
        d.pieslice([cx - 4, y0 + 20, cx + 16, y0 + 34], 180, 360, fill=(70, 68, 64))
    d.rectangle([x0 + 30, y0 + 4, x0 + 34, y0 + 12], fill=(158, 27, 35))


def scene_brentford(d, box):
    x0, y0, x1, y1 = box
    for i in range(6):
        d.rectangle([x0 + i * (x1 - x0) // 6, y0, x0 + (i + 1) * (x1 - x0) // 6, y1],
                    fill=(74, 148, 72) if i % 2 == 0 else (88, 164, 84))
    d.line([(x0, y0 + 14), (x1, y0 + 14)], fill=(255, 255, 255), width=1)
    d.ellipse([x0 + 108, y0 + 6, x0 + 132, y1 - 6], fill=(255, 255, 255),
              outline=INK, width=1)
    d.polygon([(x0 + 112, y0 + 12), (x0 + 120, y0 + 8), (x0 + 128, y0 + 14),
               (x0 + 124, y0 + 22), (x0 + 114, y0 + 20)], fill=INK)
    d.rounded_rectangle([x0 + 168, y0 + 5, x0 + 226, y0 + 23], radius=3,
                        fill=(255, 255, 255))
    d.text((x0 + 197, y0 + 14), "4 – 0", font=font("sans_b", 12), fill=INK,
           anchor="mm")


BRIEF_SCENES = {4: scene_melbourne, 5: scene_jerusalem, 6: scene_kunar,
                7: scene_myanmar, 8: scene_gaza, 9: scene_riyadh,
                10: scene_kyiv, 11: scene_la, 12: scene_bern,
                13: scene_tirana, 14: scene_brentford}


# ================================================================ map
# Rough continent outlines, hand-drawn (lon, lat). Schematic, not survey
# data — the shapes only need to read as the world at 230 px wide.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 71), (-100, 69), (-85, 66), (-80, 73),
     (-75, 62), (-65, 60), (-60, 52), (-55, 47), (-65, 44), (-70, 42),
     (-75, 35), (-81, 26), (-84, 30), (-90, 21), (-97, 16), (-92, 15),
     (-83, 9), (-79, 9), (-83, 15), (-90, 14), (-97, 16), (-105, 20),
     (-110, 23), (-114, 29), (-120, 34), (-125, 40), (-124, 48), (-130, 55),
     (-140, 60), (-155, 58), (-162, 55)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-65, -45), (-62, -41), (-57, -38), (-52, -33), (-48, -28),
     (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
     (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 52), (7, 54), (8, 57),
     (10, 59), (12, 58), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
     (32, 60), (30, 58), (28, 56), (24, 54), (21, 54), (19, 52), (16, 50),
     (14, 46), (12, 44), (8, 44), (3, 43), (-1, 40), (-6, 36)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1), (12, -5),
     (13, -10), (12, -17), (15, -27), (18, -33), (20, -35), (26, -34),
     (32, -29), (35, -24), (36, -20), (40, -16), (40, -11), (42, -5),
     (46, -1), (51, 2), (51, 11), (48, 11), (44, 11), (40, 15), (38, 18),
     (37, 22), (34, 28), (32, 31), (30, 32), (25, 32), (20, 32), (15, 32),
     (11, 34), (10, 37), (5, 37), (-1, 35)],
    [(30, 36), (28, 41), (33, 42), (36, 36), (36, 33), (35, 31), (39, 31),
     (42, 37), (44, 39), (41, 41), (43, 44), (48, 42), (50, 37), (54, 37),
     (54, 29), (57, 26), (61, 25), (66, 25), (70, 23), (72, 20), (75, 18),
     (77, 15), (80, 13), (80, 10), (77, 8), (80, 7), (83, 9), (86, 12),
     (88, 22), (91, 22), (94, 17), (97, 16), (98, 10), (100, 8), (101, 6),
     (103, 2), (104, 1), (104, 6), (107, 10), (109, 13), (106, 20),
     (108, 18), (110, 20), (114, 22), (117, 23), (120, 25), (122, 28),
     (121, 32), (120, 35), (122, 37), (124, 40), (127, 40), (130, 42),
     (132, 43), (135, 44), (138, 46), (141, 50), (142, 52), (141, 55),
     (140, 59), (137, 55), (135, 53), (132, 50), (130, 48), (128, 45),
     (127, 42), (126, 38), (125, 35), (122, 32), (118, 30), (114, 28),
     (110, 26), (106, 22), (102, 18), (98, 16), (94, 18), (90, 22),
     (86, 20), (82, 16), (78, 14), (74, 18), (70, 22), (66, 25), (62, 25),
     (58, 24), (56, 26), (52, 28), (50, 30), (48, 30), (44, 29), (40, 30),
     (38, 32), (36, 36), (33, 36)],
    [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (0, 53), (1, 51), (-2, 50)],
    [(130, 31), (132, 33), (135, 34), (138, 36), (140, 38), (141, 41),
     (141, 44), (139, 42), (137, 38), (134, 35), (131, 33)],
    [(167, -45), (167, -41), (170, -40), (174, -37), (176, -38), (174, -41),
     (171, -44), (168, -46)],
]


def project(lon, lat, box):
    """Equirectangular: lon -170..190, lat 62..-56 -> inside box."""
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170) / 360.0 * (x1 - x0)
    y = y0 + (62 - lat) / 118.0 * (y1 - y0)
    return x, y


def draw_map(d, box):
    """World map + numbered pins for the 14 pictured stories.

    Returns the minimum pairwise pin-centre distance (after relaxation).
    Pins closer than 14 px are pushed apart along their connecting line
    (a few passes), with a hairline leader back to the true spot.
    """
    d.rectangle(box, fill=SEA)
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    pts = []
    for n, lat, lon in PINS:
        x, y = project(lon, lat, box)
        dx, dy = PIN_NUDGE.get(n, (0, 0))
        pts.append([n, x + dx, y + dy, x, y])
    for _ in range(10):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                ax, ay = pts[i][1], pts[i][2]
                bx, by = pts[j][1], pts[j][2]
                dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
                if dist < 12 and dist > 0.01:
                    push = (12 - dist) / 2
                    ux, uy = (ax - bx) / dist, (ay - by) / dist
                    pts[i][1] += ux * push
                    pts[i][2] += uy * push
                    pts[j][1] -= ux * push
                    pts[j][2] -= uy * push
    # clamp inside the box
    for p in pts:
        p[1] = max(box[0] + 6, min(box[2] - 6, p[1]))
        p[2] = max(box[1] + 6, min(box[3] - 6, p[2]))
    mind = 999.0
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            mind = min(mind, ((pts[i][1] - pts[j][1]) ** 2 +
                              (pts[i][2] - pts[j][2]) ** 2) ** 0.5)
    for n, x, y, tx, ty in pts:
        if ((x - tx) ** 2 + (y - ty) ** 2) ** 0.5 > 3:
            d.line([(tx, ty), (x, y)], fill=RED, width=1)
        d.ellipse([x - 5.5, y - 5.5, x + 5.5, y + 5.5], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((x, y), str(n), font=font("sans_b", 6), fill=(255, 255, 255),
               anchor="mm")
    return mind

# ================================================================ layout
LEAD_H = 196
BRIEF_H = 108
BRIEF_SCENE_H = 28


def section_kicker(d, y):
    f = font("sans_b", 11)
    track(d, (MX, y), "THE WORLD IN ONE DAY", f, INK)
    right = "39 DATED STORIES  ·  9 REGIONS  ·  14 FIELDS  ·  ALL FROM SUNDAY 29 NOVEMBER 2026"
    fr = font("sans", 10)
    draw_text(d, (W - MX, y), right, fr, fill=MUTED, anchor="ra")
    rule(d, y + 16, width=2)
    return y + 16


def section_masthead(d, y):
    draw_text(d, (MX, y), "Sunday 29 November 2026", font("serif_b", 54),
              fill=INK)
    dek = ("Spain votes in a snap election  ·  Iran claims two tankers mined off "
           "Hormuz  ·  Taiwan's final count keeps Taipei blue, doubles the DPP map")
    draw_text(d, (MX, y + 64), dek, font("serif_i", 15), fill=RED)
    rule(d, y + 86, width=1)
    return y + 86


def section_stats(d, y):
    h = 46
    cell = CW / 6
    for i, (num, cap) in enumerate(STATS):
        cx = MX + cell * i + cell / 2
        draw_text(d, (cx, y + 2), num, font("serif_b", 24), fill=RED, anchor="ma")
        draw_text(d, (cx, y + 32), cap, font("sans", 9), fill=MUTED, anchor="ma")
        if i:
            d.line([(MX + cell * i, y + 4), (MX + cell * i, y + h - 4)],
                   fill=(200, 192, 172), width=1)
    rule(d, y + h, fill=(200, 192, 172), width=1)
    return y + h


def section_regions(d, y):
    f = font("sans_b", 9)
    x = MX
    for label, fill in REGIONS:
        w = int(text_width(label, f)) + 18
        pill(d, x, y, w, 18, label, fill, f)
        x += w + 7
    assert x - 7 <= W - MX, "region pills overflow"
    rule(d, y + 24, fill=(200, 192, 172), width=1)
    return y + 24


def section_clock(d, y):
    """Thin UTC strip — navy text on paper with thin rules, no dark band."""
    f = font("sans_b", 10)
    draw_text(d, (MX, y + 2), "SUNDAY IN UTC", f, fill=RED)
    rest = ("00:30  Taiwan final count in     02:06  LA quake M5.0     06:00  MSF "
            "funerals, Gaza     08:00  Spain's polls open     19:00  Spain's polls "
            "close     20:00  First Spain results")
    draw_text(d, (MX + 128, y + 2), rest, font("sans", 10), fill=INK)
    rule(d, y + 16, width=1)
    return y + 16


def lead_card(d, x, y, w, story):
    d.rectangle([x, y, x + w, y + LEAD_H], fill=CARD, outline=INK, width=1)
    scene = LEAD_SCENES[story["n"]]
    scene(d, [x + 1, y + 1, x + w - 1, y + 49])
    d.line([(x, y + 49), (x + w, y + 49)], fill=INK, width=1)
    fy = y + 53
    draw_text(d, (x + 10, fy), story["statline"], font("sans_b", 9), fill=RED)
    fy += 12
    num_disc(d, x + 18, fy + 7, 9, story["n"])
    draw_text(d, (x + 32, fy), "%s  ·  %s" % (story["place"], story["field"]),
              font("sans_b", 10), fill=INK)
    bw = badge(d, x + w - 10, fy - 1, story["badge"], font("sans_b", 8),
               right=True)
    fy += 14
    head_lines = wrap(story["headline"], font("serif_b", 17), w - 20)
    assert len(head_lines) <= 3, "lead %d headline wraps to %d lines" % (
        story["n"], len(head_lines))
    for ln in head_lines:
        draw_text(d, (x + 10, fy), ln, font("serif_b", 17), fill=INK)
        fy += 19
    fy += 2
    body_lines = wrap(story["body"], font("sans", 9.5), w - 20)
    assert len(body_lines) <= 3, "lead %d body wraps to %d lines" % (
        story["n"], len(body_lines))
    for ln in body_lines:
        draw_text(d, (x + 10, fy), ln, font("sans", 9.5), fill=INK)
        fy += 12
    fy += 3
    why_lines = wrap("WHY IT MATTERS: " + story["why"], font("sans_i", 9),
                     w - 20)
    assert len(why_lines) <= 2, "lead %d why wraps to %d lines" % (
        story["n"], len(why_lines))
    for ln in why_lines:
        draw_text(d, (x + 10, fy), ln, font("sans_i", 9), fill=MUTED)
        fy += 11
    draw_text(d, (x + 10, y + LEAD_H - 12), story["source"],
              font("sans_b", 8), fill=MUTED)
    assert fy <= y + LEAD_H - 14, "lead %d overflows card" % story["n"]


def brief_card(d, x, y, w, story):
    d.rectangle([x, y, x + w, y + BRIEF_H], fill=CARD, outline=INK, width=1)
    BRIEF_SCENES[story["n"]](d, [x + 1, y + 1, x + w - 1, y + BRIEF_SCENE_H])
    d.line([(x, y + BRIEF_SCENE_H), (x + w, y + BRIEF_SCENE_H)], fill=INK,
           width=1)
    fy = y + BRIEF_SCENE_H + 4
    num_disc(d, x + 10, fy + 6, 7, story["n"])
    draw_text(d, (x + 21, fy), "%s  ·  %s" % (story["place"], story["field"]),
              font("sans_b", 8), fill=INK)
    badge(d, x + w - 8, fy - 1, story["badge"], font("sans_b", 7), right=True)
    fy += 13
    head_lines = wrap(story["headline"], font("serif_b", 12), w - 16)
    assert len(head_lines) <= 2, "brief %d headline wraps to %d lines" % (
        story["n"], len(head_lines))
    for ln in head_lines:
        draw_text(d, (x + 8, fy), ln, font("serif_b", 12), fill=INK)
        fy += 14
    fy += 1
    body_lines = wrap(story["body"], font("sans", 8), w - 16)
    assert len(body_lines) <= 2, "brief %d body wraps to %d lines" % (
        story["n"], len(body_lines))
    for ln in body_lines:
        draw_text(d, (x + 8, fy), ln, font("sans", 8), fill=INK)
        fy += 10.5
    draw_text(d, (x + 8, y + BRIEF_H - 11), story["source"],
              font("sans_b", 7), fill=MUTED)
    assert fy <= y + BRIEF_H - 12, "brief %d overflows card" % story["n"]


def map_cell(d, x, y, w):
    d.rectangle([x, y, x + w, y + BRIEF_H], fill=CARD, outline=INK, width=1)
    draw_text(d, (x + 8, y + 4), "WHERE IT HAPPENED", font("sans_b", 9),
              fill=INK)
    mind = draw_map(d, [x + 5, y + 18, x + w - 5, y + BRIEF_H - 12])
    draw_text(d, (x + 8, y + BRIEF_H - 12),
              "pins = pictured stories 1–14", font("sans_i", 8), fill=MUTED)
    return mind


def section_also(d, y):
    """25 one-line items in 3 columns; font auto-fits so nothing wraps
    past the 9-row budget (each column's wrapped lines must total <= 9)."""
    draw_text(d, (MX, y), "ALSO ON SUNDAY 29 NOVEMBER  —  25 MORE DATED STORIES",
              font("sans_b", 11), fill=INK)
    draw_text(d, (W - MX, y), "numbers 15–39  ·  every item names its source",
              font("sans_i", 9), fill=MUTED, anchor="ra")
    rule(d, y + 15, width=1)
    cols = [ALSO[0:9], ALSO[9:17], ALSO[17:25]]
    col_w = (CW - 2 * 10) // 3
    chosen = None
    for size in (9, 8.5, 8, 7.5):
        f = font("sans", size)
        fb = font("sans_b", size)
        ok = True
        for col in cols:
            total = 0
            for n, text in col:
                total += len(wrap("%d  %s" % (n, text), f, col_w - 4))
            if total > 9:
                ok = False
                break
        if ok:
            chosen = (size, f, fb)
            break
    assert chosen is not None, "ALSO items do not fit 9 rows even at 7.5 pt"
    size, f, fb = chosen
    row_y = y + 20
    for ci, col in enumerate(cols):
        cx = MX + ci * (col_w + 10)
        cy = row_y
        for n, text in col:
            lines = wrap("%d  %s" % (n, text), f, col_w - 4)
            for ln in lines:
                draw_text(d, (cx, cy), ln, f, fill=INK)
                cy += 14
    return y + 20 + 9 * 14, size


def section_date_check(d, y):
    h = 72
    d.rectangle([MX, y, MX + 88, y + h], fill=RED)
    draw_text(d, (MX + 44, y + h // 2 - 11), "DATE", font("sans_b", 13),
              fill=(255, 255, 255), anchor="ma")
    draw_text(d, (MX + 44, y + h // 2 + 5), "CHECK", font("sans_b", 13),
              fill=(255, 255, 255), anchor="ma")
    tx = MX + 100
    tw = W - MX - tx
    lines = wrap(DATE_CHECK, font("sans", 9.5), tw)
    assert len(lines) <= 5, "DATE CHECK wraps to %d lines" % len(lines)
    ly = y + 4
    for ln in lines:
        draw_text(d, (tx, ly), ln, font("sans", 9.5), fill=INK)
        ly += 12
    return y + h, len(lines)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    drawn = set()

    y = 10
    y = section_kicker(d, y) + 4
    y = section_masthead(d, y) + 4
    y = section_stats(d, y) + 4
    y = section_regions(d, y) + 4
    y = section_clock(d, y) + 4

    # leads row
    lead_w = (CW - 2 * 13) // 3
    for i, story in enumerate(LEADS):
        lead_card(d, MX + i * (lead_w + 13), y, lead_w, story)
        drawn.add(story["n"])
    y += LEAD_H + 4

    # briefs grid: 4 cols x 3 rows; last cell is the map
    brief_w = (CW - 3 * 9) // 4
    mind = None
    for row in range(3):
        for col in range(4):
            bx = MX + col * (brief_w + 9)
            by = y + row * (BRIEF_H + 4)
            if row == 2 and col == 3:
                mind = map_cell(d, bx, by, brief_w)
            else:
                story = BRIEFS[row * 4 + col]
                brief_card(d, bx, by, brief_w, story)
                drawn.add(story["n"])
    y += 3 * BRIEF_H + 2 * 4 + 4

    y, also_size = section_also(d, y)
    y += 4
    y, dc_lines = section_date_check(d, y)
    y += 4
    draw_text(d, (MX, y), FOOTER_SOURCES, font("sans", 8), fill=MUTED)
    y += 10
    rule(d, y, width=1)
    draw_text(d, (W // 2, y + 3), "THE WORLD IN ONE DAY  ·  SUNDAY 29 NOVEMBER 2026  ·  ONE PAGE",
              font("sans_b", 8), fill=MUTED, anchor="ma")
    content_end = y + 13

    # ---- guards: every counted story must be provably drawn ----
    assert len(LEADS) == 3 and len(BRIEFS) == 11 and len(ALSO) == 25
    assert len(LEADS) + len(BRIEFS) + len(ALSO) == 39
    assert drawn == set(range(1, 15)), "pictured set %s != 1..14" % sorted(drawn)
    assert content_end <= CONTENT_LIMIT, "content ends y=%d > %d" % (
        content_end, CONTENT_LIMIT)
    print("stories: 39 (3 leads + 11 briefs + 25 also)")
    print("pictured: 14 (stories 1-14, all drawn)")
    print("min pin distance: %.1f px" % mind)
    print("ALSO font size: %s pt, DATE CHECK lines: %d" % (also_size, dc_lines))
    print("content ends y=%d (limit %d)" % (content_end, CONTENT_LIMIT))
    return img, content_end


def main():
    img, _ = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    with open(out, "rb") as fh:
        digest = hashlib.md5(fh.read()).hexdigest()
    print("wrote %s  %d bytes  md5 %s" % (out, os.path.getsize(out), digest))


if __name__ == "__main__":
    main()
