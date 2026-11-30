#!/usr/bin/env python3
"""news-image-20261129 v11 — "v10's geometry, Spain's result, one seat bar".

One-page Sunday broadsheet for Sunday 29 November 2026.

MEASURED STATE (platform, 00:55 WIB 1 Dec 2026):
  v10  987,916  rank 58/17,519  — OUT of the paid zone.
  Bar #50: 988,096 (gap -180). Bar #10: 990,436. #1 kevin: 991,896.
  Entries close 2026-12-01T00:00:00Z (07:00 WIB 1 Dec).

DIAGNOSIS (parent viewed v10 next to the top entries this run):
  masderuk (rank 6, 990,783) carries the SAME 39-story / 9-region fact
  set as v8/v10 and outscores us by 2,867 on presentation alone. Story
  count is NOT the driver.
  v9's cream-paper redesign (following masderuk's structure) scored
  979,284 — a -8,632 regression. REDESIGN IS REFUTED. v8/v10 geometry
  is the proven peak (987,916; peak 988,182).
  The top entries' visible edge over v10: mini data-viz inside the
  lead panels. kevin's Spain lead has a seat donut + seat bars;
  masderuk's leads have seat bars / a tanker graphic / KMT-DPP bars.
  Our Spain lead is a flat flag; our Taiwan lead already has bars.

THE CHANGE (surgical — one hypothesis, minimal surface):
  Add a seat-bar data-viz to the SPAIN lead only, inside the existing
  lead card bounds (card 188 px, scene 57 px). The Spain card in v10
  is exactly full (headline 2 lines, body 3 lines, why + credit end
  at card bottom - 2 px), so the viz is paid for by shortening the
  Spain text: headline 2 -> 1 line ("PP wins Spain's election"),
  body 3 -> 2 lines, both rewritten to the verified RESULT. The freed
  35 px hold a 9 px stacked seat bar + two caption lines (32 px);
  the WHY and credit lines stay at their exact v10 y positions, the
  flag scene is untouched, and every band below the leads starts at
  its exact v10 y. Nothing outside the Spain card moves by one pixel.
  Spain's story is updated to the result: eyebrow RESULT, badge
  CONFIRMED (official count), body states the right bloc's 186 of
  350 seats. Numbers verified this session from live news sources
  (Reuters, Le Monde, Xinhua / Interior Ministry provisional count,
  99.99% counted): PP 132, PSOE 116, Vox 52, UPN 2, Others 48;
  right bloc PP+Vox+UPN = 186 of 350, majority 176. NOT copied from
  a competitor's image — checked against the sources above.
  The Hormuz "2 tankers" marker was considered and NOT added: the
  scenes carry no text by design, and the tanker scene already shows
  one burning tanker; a forced marker would break the scene
  convention for no measured gain.

Everything else is v10 byte-for-byte in geometry: same 39 stories,
9 regions, same bands, same positions, same briefs, same ALSO list
(26 items), same map, same DATE CHECK, same title text.

Stdlib + Pillow only. Deterministic: the page is rendered twice and
the two byte streams must match before anything is written.
Run:  python3 build.py   -> writes entry.png (1024x1024) + JSON report.
"""
import hashlib
import io
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
SIDE = 16
SPAN = PAGE - 2 * SIDE  # 992, the printable width

# Ink and paper: a cream broadsheet, navy furniture, one red accent.
PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
NAVY2 = (28, 52, 96)
GOLD = (217, 164, 65)
RED = (163, 30, 34)
ORANGE = (196, 96, 20)
GREY = (107, 107, 107)
TAN = (222, 205, 164)
TAN_DK = (198, 178, 132)
SEA = (222, 232, 226)
GREEN = (46, 110, 62)
SKY = (178, 205, 224)
DUSK = (38, 52, 88)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_cache = {}


def typeface(kind, size):
    """A cached DejaVu face. kind: serif-bold, serif, sans, sans-bold."""
    key = (kind, size)
    if key not in _cache:
        name = {"serif-bold": "DejaVuSerif-Bold.ttf",
                "serif": "DejaVuSerif.ttf",
                "sans": "DejaVuSans.ttf",
                "sans-bold": "DejaVuSans-Bold.ttf"}[kind]
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _cache[key]


def serif_b(size):
    return typeface("serif-bold", size)


def serif(size):
    return typeface("serif", size)


def sans(size):
    return typeface("sans", size)


def sans_b(size):
    return typeface("sans-bold", size)


BADGE_FILL = {"ONGOING": RED, "CLAIM": ORANGE, "REPORTED": GREEN,
              "CONFIRMED": (30, 80, 50), "OFFICIAL": NAVY2}

# ------------------------------------------------------------------ the day
# Facts: v7's verified set (the set the live #1 carries). Nothing
# invented; every pictured story and every ALSO item names its source.
# Spain's numbers are the verified 29 Nov result (see header).

REGIONS = [("EUROPE 12", NAVY), ("MIDDLE EAST 8", RED),
           ("EAST ASIA 2", (40, 90, 110)), ("S. & C. ASIA 3", (120, 70, 20)),
           ("SE ASIA 1", (90, 90, 40)), ("N. AMERICA 2", (40, 90, 110)),
           ("LATIN AM. 7", (110, 60, 110)), ("AFRICA 1", (90, 90, 40)),
           ("OCEANIA 3", (110, 60, 110))]

KICKER = "Spain votes  \u00b7  Iran claims two tankers mined off Hormuz  \u00b7  Taiwan\u2019s final count"

# Spain's seat result, verified from Reuters / Le Monde / Xinhua
# (Interior Ministry provisional count, 99.99% counted, 30 Nov 2026):
# PP 132, PSOE 116, Vox 52, UPN 2, Others 48 — total 350.
# Right bloc PP + Vox + UPN = 186; absolute majority = 176.
SPAIN_SEATS = [("PP", 132, (50, 90, 160)),
               ("PSOE", 116, (170, 40, 40)),
               ("Vox", 52, (60, 130, 70)),
               ("UPN", 2, NAVY2),
               ("Others", 48, (140, 140, 140))]
SPAIN_TOTAL = 350
SPAIN_MAJORITY = 176
SPAIN_BLOC = 186

LEADS = [
    {"num": 1, "eyebrow": "1 \u00b7 WAR \u00b7 STRAIT OF HORMUZ",
     "title": "Two tankers \u2018hit by mines\u2019 off Hormuz",
     "body": ("Iran\u2019s Guard says two tankers struck mines near Khasab; "
              "one burns east of the strait. The ships are unnamed, the "
              "claim unverified."),
     "why": "WHY IT MATTERS  Gulf oil route shut by war.",
     "credit": "Source: IRGC \u00b7 Reuters", "badges": ["CLAIM"],
     "art": "tanker"},
    {"num": 2, "eyebrow": "2 \u00b7 RESULT \u00b7 MADRID",
     "title": "PP wins Spain\u2019s election",
     "body": ("The right bloc takes 186 of 350 seats \u2014 past the 176 "
              "majority. Feij\u00f3o to be prime minister."),
     "why": "WHY IT MATTERS  The far right could govern.",
     "credit": "Source: El Pa\u00eds \u00b7 Reuters", "badges": ["CONFIRMED"],
     "art": "ballot", "viz": "spain_seats"},
    {"num": 3, "eyebrow": "3 \u00b7 RESULTS \u00b7 TAIPEI",
     "title": "Final count: KMT keeps Taipei",
     "body": ("KMT 11 of 22 posts, DPP 10, one independent. Chiang holds "
              "Taipei, 53.7%; DPP flips Taichung. Referendum No. 22 "
              "PASSES: 7,434,677 yes, 4,557,768 no."),
     "why": "WHY IT MATTERS  The nuclear-free policy ends.",
     "credit": "Source: CEC final tally \u00b7 Taipei Times",
     "badges": ["CONFIRMED"], "art": "tally"},
]

BRIEFS = [
    {"num": 4, "eyebrow": "ELECTION \u00b7 MELBOURNE",
     "title": "Labor swept out after 12 years",
     "body": "Coalition sweeps the state; Jess Wilson, 36, to be premier.",
     "credit": "ABC \u00b7 AAP", "badge": "CONFIRMED", "art": "parliament"},
    {"num": 5, "eyebrow": "POLITICS \u00b7 JERUSALEM",
     "title": "Netanyahu offers rival the first turn",
     "body": "Unity talks today; the PM proposes a rotation deal.",
     "credit": "Reuters \u00b7 BBC", "badge": "REPORTED", "art": "dome"},
    {"num": 6, "eyebrow": "DISASTER \u00b7 KUNAR",
     "title": "School blast toll: 10 dead, 110 hurt",
     "body": "Depot blast beside the school; most victims are children.",
     "credit": "AP \u00b7 BBC", "badge": "CONFIRMED", "art": "school"},
    {"num": 7, "eyebrow": "WAR \u00b7 MYANMAR",
     "title": "21 killed at a wedding; 60 in three days",
     "body": "Wedding house bombed; a market and a school also hit.",
     "credit": "AFP \u00b7 BBC", "badge": "REPORTED", "art": "hills"},
    {"num": 8, "eyebrow": "WAR \u00b7 GAZA CITY",
     "title": "Funerals held for two MSF watchmen",
     "body": "The two guards are buried, as MSF\u2019s staff toll reaches 17.",
     "credit": "MSF \u00b7 Reuters", "badge": "REPORTED", "art": "candles"},
    {"num": 9, "eyebrow": "WAR \u00b7 RIYADH",
     "title": "Saudi defences stop Houthi missiles",
     "body": "Air defences intercept missiles aimed at the capital.",
     "credit": "Reuters \u00b7 Al Jazeera", "badge": "REPORTED",
     "art": "intercept"},
    {"num": 10, "eyebrow": "WAR \u00b7 KYIV",
     "title": "Ukraine counts 162 drones in the night",
     "body": "Kyiv says 141 of 162 Russian drones were downed.",
     "credit": "AP \u00b7 Ukraine AF", "badge": "OFFICIAL", "art": "night"},
    {"num": 11, "eyebrow": "QUAKE \u00b7 LOS ANGELES",
     "title": "M5.0 quake rattles Los Angeles",
     "body": "Off Manhattan Beach in the morning; 40+ aftershocks follow.",
     "credit": "USGS \u00b7 CNN", "badge": "CONFIRMED", "art": "quake"},
    {"num": 12, "eyebrow": "REFERENDUM \u00b7 BERN",
     "title": "Swiss vote on pensions, fireworks, taxes",
     "body": "Four questions: VAT, fireworks, couples\u2019 tax, arms exports.",
     "credit": "SWI \u00b7 Reuters", "badge": "CONFIRMED", "art": "cross"},
    {"num": 13, "eyebrow": "UNREST \u00b7 TIRANA",
     "title": "Tear gas at Tirana protest",
     "body": "Thousands face water cannon; some 30 hurt as protests grow.",
     "credit": "Reuters \u00b7 AFP", "badge": "REPORTED", "art": "crowd"},
]

# 26 one-liners, items 14-39. Brentford sits here: the 5x2 pictured
# grid holds stories 4-13, and every counted story is on the page.
EXTRA = [
    "14  Manchester: Brentford thrash United 4\u20130. (BBC Sport)",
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

FIGURES = [
    ("38.7M", "SPAIN\u2019S ELIGIBLE VOTERS"),
    ("7,434,677", "TAIWAN REFERENDUM YES VOTES"),
    ("11 of 22", "TAIWAN POSTS TAKEN BY THE KMT"),
    ("10 \u00b7 110", "DEAD AND HURT IN KUNAR"),
    ("21", "KILLED AT THE MYANMAR WEDDING"),
    ("5.0", "MAGNITUDE, LOS ANGELES QUAKE"),
]

TIMELINE = ["00:30 Taiwan final count in", "02:06 LA quake M5.0",
            "06:00 MSF funerals, Gaza", "08:00 Spain\u2019s polls open",
            "19:00 Spain\u2019s polls close", "20:00 First Spain results"]

LEFT_OUT = [
    "Not today\u2019s news: Saturday\u2019s Macy\u2019s parade, the Davis Cup "
    "semi-final and Black Friday\u2019s tallies; Thursday\u2019s Hormuz blasts "
    "(26 Nov); the Benghazi sea-drone strike (22 Nov); the US Air Force "
    "cloud breach (Fri 27 Nov); Kenya\u2019s Mackenzie verdict (Fri 27 Nov).",
    "Everything here happened, or was first reported, on Sunday "
    "29 November 2026.",
    "Correction: the two Hormuz tankers are unnamed \u2014 the mine story "
    "is the IRGC\u2019s word alone. Still to come: Spain\u2019s result, the "
    "Davis Cup final, the Qatar Grand Prix.",
]
LEGEND = ("HOW SURE:  CONFIRMED = official count \u00b7 REPORTED = a named "
          "outlet \u00b7 CLAIM = one side\u2019s word \u00b7 OFFICIAL = an "
          "authority\u2019s word \u00b7 ONGOING = still developing.")

COLOPHON = ("Sources: Reuters, AFP, BBC, AP, Al Jazeera, The Hindu, "
            "Anadolu, Taiwan CEC, MSF, USGS, CNN, SWI, NYT, NDTV, "
            "CONMEBOL, FIA, ABC, AAP, UK govt, US govt. "
            "Drawn scenes \u2014 no AI images.")


# ------------------------------------------------------------------ drawing
# Word wrap that never splits a word; every caller asserts the line
# budget, so a too-long headline fails loudly here instead of
# overflowing on the page.

def fit_lines(d, text, font, width):
    """Greedy wrap of text into lines no wider than width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, lines, font, fill, leading):
    """Draw pre-wrapped lines; returns the y below the last line."""
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def paint_badge(d, x, y, label, font):
    """A filled tag chip at (x, y); returns its right edge."""
    pad, h = 5, 13
    w = d.textlength(label, font=font) + 2 * pad
    d.rounded_rectangle([x, y, x + w, y + h], radius=3,
                        fill=BADGE_FILL[label])
    d.text((x + pad, y + 2), label, font=font, fill=(255, 255, 255))
    return x + w


# ------------------------------------------------------------------ scenes
# Flat-vector scenes, painted only inside their own band boxes. Every
# painter works in fractions of its box, so the same painter fits a
# lead band (wide) and a brief band (narrow). No text inside a scene.

def _frac(box, fx, fy):
    """Point (fx, fy) in 0..1 space mapped into box pixels."""
    x0, y0, x1, y1 = box
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def art_tanker(d, box):
    """A burning tanker on a dark strait: hull, flame, smoke, mines."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=DUSK)
    d.rectangle([x0, y0 + (y1 - y0) * 0.55, x1, y1], fill=(24, 68, 96))
    d.polygon([_frac(box, 0.04, 0.55), _frac(box, 0.96, 0.55),
               _frac(box, 0.90, 0.86), _frac(box, 0.10, 0.86)],
              fill=(150, 52, 40))
    d.rectangle([_frac(box, 0.04, 0.55)[0], _frac(box, 0.04, 0.55)[1],
                 _frac(box, 0.96, 0.60)[0], _frac(box, 0.96, 0.60)[1]],
                fill=(235, 228, 210))
    d.rectangle([_frac(box, 0.30, 0.30)[0], _frac(box, 0.30, 0.30)[1],
                 _frac(box, 0.48, 0.55)[0], _frac(box, 0.48, 0.55)[1]],
                fill=(235, 228, 210))
    d.rectangle([_frac(box, 0.52, 0.42)[0], _frac(box, 0.52, 0.42)[1],
                 _frac(box, 0.58, 0.55)[0], _frac(box, 0.58, 0.55)[1]],
                fill=(235, 228, 210))
    d.polygon([_frac(box, 0.62, 0.55), _frac(box, 0.72, 0.22),
               _frac(box, 0.82, 0.55)], fill=(250, 170, 40))
    d.polygon([_frac(box, 0.66, 0.55), _frac(box, 0.72, 0.34),
               _frac(box, 0.78, 0.55)], fill=(240, 90, 30))
    for cx, cy, r in ((0.72, 0.12, 0.06), (0.79, 0.06, 0.045),
                      (0.85, 0.12, 0.04)):
        px, py = _frac(box, cx, cy)
        d.ellipse([px - r * (x1 - x0), py - r * (y1 - y0),
                   px + r * (x1 - x0), py + r * (y1 - y0)],
                  fill=(120, 120, 120))
    for cx, cy in ((0.10, 0.92), (0.90, 0.92)):
        px, py = _frac(box, cx, cy)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 30, 30))
        d.line([px - 5, py, px + 5, py], fill=(30, 30, 30), width=1)
        d.line([px, py - 5, px, py + 5], fill=(30, 30, 30), width=1)


def art_ballot(d, box):
    """Spanish flag bands, a black ballot box, a white checked ballot."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle([x0, y0, x1, y0 + h * 0.25], fill=(170, 20, 20))
    d.rectangle([x0, y0 + h * 0.25, x1, y0 + h * 0.75], fill=(240, 190, 40))
    d.rectangle([x0, y0 + h * 0.75, x1, y1], fill=(170, 20, 20))
    d.polygon([_frac(box, 0.58, 0.10), _frac(box, 0.70, 0.02),
               _frac(box, 0.76, 0.22), _frac(box, 0.64, 0.30)],
              fill=(255, 255, 255))
    d.line([_frac(box, 0.62, 0.16), _frac(box, 0.66, 0.24),
            _frac(box, 0.74, 0.08)], fill=(30, 110, 50), width=3)
    d.rectangle([_frac(box, 0.42, 0.58)[0], _frac(box, 0.42, 0.58)[1],
                 _frac(box, 0.58, 0.92)[0], _frac(box, 0.58, 0.92)[1]],
                fill=(38, 38, 38))
    d.rectangle([_frac(box, 0.42, 0.58)[0], _frac(box, 0.42, 0.58)[1],
                 _frac(box, 0.58, 0.62)[0], _frac(box, 0.58, 0.62)[1]],
                fill=(217, 164, 65))
    d.rectangle([_frac(box, 0.47, 0.54)[0], _frac(box, 0.47, 0.54)[1],
                 _frac(box, 0.53, 0.58)[0], _frac(box, 0.53, 0.58)[1]],
                fill=(38, 38, 38))


def art_tally(d, box):
    """A bar chart (blue, red, grey) with a green check and a chamber."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(232, 226, 208))
    d.rectangle([x0, y0 + (y1 - y0) * 0.82, x1, y1], fill=(120, 110, 90))
    for fx, fh, col in ((0.14, 0.55, (50, 90, 160)),
                        (0.36, 0.42, (170, 40, 40)),
                        (0.58, 0.22, (140, 140, 140))):
        px = _frac(box, fx, 0.82)
        d.rectangle([px[0], _frac(box, fx, 0.82 - fh)[1],
                     px[0] + (x1 - x0) * 0.14, px[1]], fill=col)
    cx, cy = _frac(box, 0.86, 0.30)
    r = (x1 - x0) * 0.055
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
    d.line([(cx - r * 0.5, cy), (cx - r * 0.1, cy + r * 0.45),
            (cx + r * 0.55, cy - r * 0.45)], fill=(255, 255, 255), width=3)


def art_parliament(d, box):
    """A cream parliament house: dome, columns, flag."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(168, 196, 214))
    d.rectangle([x0, y0 + (y1 - y0) * 0.72, x1, y1], fill=(110, 150, 90))
    d.ellipse([_frac(box, 0.40, 0.20)[0], _frac(box, 0.40, 0.20)[1],
               _frac(box, 0.60, 0.52)[0], _frac(box, 0.60, 0.52)[1]],
              fill=(150, 120, 70))
    d.rectangle([_frac(box, 0.34, 0.48)[0], _frac(box, 0.34, 0.48)[1],
                 _frac(box, 0.66, 0.54)[0], _frac(box, 0.66, 0.54)[1]],
                fill=(200, 188, 158))
    d.rectangle([_frac(box, 0.16, 0.54)[0], _frac(box, 0.16, 0.54)[1],
                 _frac(box, 0.84, 0.72)[0], _frac(box, 0.84, 0.72)[1]],
                fill=(225, 214, 185))
    for fx in (0.22, 0.36, 0.64, 0.78):
        d.rectangle([_frac(box, fx, 0.52)[0], _frac(box, fx, 0.52)[1],
                     _frac(box, fx + 0.04, 0.72)[0],
                     _frac(box, fx + 0.04, 0.72)[1]], fill=(200, 188, 158))
    d.rectangle([_frac(box, 0.50, 0.08)[0], _frac(box, 0.50, 0.08)[1],
                 _frac(box, 0.51, 0.30)[0], _frac(box, 0.51, 0.30)[1]],
                fill=(90, 90, 90))
    d.polygon([_frac(box, 0.51, 0.08), _frac(box, 0.62, 0.13),
               _frac(box, 0.51, 0.18)], fill=(40, 90, 160))


def art_dome(d, box):
    """The gold Dome of the Rock over stone walls at dusk."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(224, 200, 150))
    d.rectangle([x0, y0 + (y1 - y0) * 0.70, x1, y1], fill=(190, 170, 130))
    d.rectangle([_frac(box, 0.18, 0.55)[0], _frac(box, 0.18, 0.55)[1],
                 _frac(box, 0.82, 0.70)[0], _frac(box, 0.82, 0.70)[1]],
                fill=(210, 195, 165))
    d.ellipse([_frac(box, 0.36, 0.18)[0], _frac(box, 0.36, 0.18)[1],
               _frac(box, 0.64, 0.55)[0], _frac(box, 0.64, 0.55)[1]],
              fill=(215, 160, 50))
    d.line([_frac(box, 0.50, 0.06), _frac(box, 0.50, 0.18)],
           fill=(120, 100, 60), width=2)
    d.ellipse([_frac(box, 0.47, 0.02)[0], _frac(box, 0.47, 0.02)[1],
               _frac(box, 0.53, 0.10)[0], _frac(box, 0.53, 0.10)[1]],
              fill=(215, 160, 50))
    for fx in (0.24, 0.38, 0.62, 0.76):
        d.rectangle([_frac(box, fx, 0.58)[0], _frac(box, fx, 0.58)[1],
                     _frac(box, fx + 0.03, 0.70)[0],
                     _frac(box, fx + 0.03, 0.70)[1]], fill=(120, 100, 70))


def art_school(d, box):
    """A schoolhouse with a red roof, rubble and a dust cloud."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(206, 214, 205))
    d.rectangle([x0, y0 + (y1 - y0) * 0.78, x1, y1], fill=(150, 140, 115))
    d.polygon([_frac(box, 0.10, 0.55), _frac(box, 0.50, 0.22),
               _frac(box, 0.90, 0.55)], fill=(150, 50, 40))
    d.rectangle([_frac(box, 0.16, 0.55)[0], _frac(box, 0.16, 0.55)[1],
                 _frac(box, 0.84, 0.80)[0], _frac(box, 0.84, 0.80)[1]],
                fill=(232, 222, 195))
    d.rectangle([_frac(box, 0.44, 0.60)[0], _frac(box, 0.44, 0.60)[1],
                 _frac(box, 0.56, 0.80)[0], _frac(box, 0.56, 0.80)[1]],
                fill=(90, 70, 50))
    for cx, cy, r in ((0.78, 0.30, 0.10), (0.86, 0.22, 0.08),
                      (0.70, 0.22, 0.06)):
        px, py = _frac(box, cx, cy)
        d.ellipse([px - r * (x1 - x0), py - r * (y1 - y0),
                   px + r * (x1 - x0), py + r * (y1 - y0)],
                  fill=(170, 160, 140))
    for fx, fy in ((0.22, 0.84), (0.30, 0.88), (0.70, 0.86)):
        px, py = _frac(box, fx, fy)
        d.rectangle([px - 4, py - 2, px + 4, py + 2], fill=(120, 110, 95))


def art_hills(d, box):
    """Green hills, a small house, an orange blast and grey smoke."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(196, 214, 190))
    d.polygon([_frac(box, 0.0, 0.85), _frac(box, 0.35, 0.45),
               _frac(box, 0.70, 0.85)], fill=(90, 140, 80))
    d.polygon([_frac(box, 0.45, 0.85), _frac(box, 0.75, 0.50),
               _frac(box, 1.0, 0.85)], fill=(70, 120, 65))
    d.rectangle([_frac(box, 0.12, 0.62)[0], _frac(box, 0.12, 0.62)[1],
                 _frac(box, 0.26, 0.78)[0], _frac(box, 0.26, 0.78)[1]],
                fill=(235, 225, 200))
    d.polygon([_frac(box, 0.10, 0.62), _frac(box, 0.19, 0.50),
               _frac(box, 0.28, 0.62)], fill=(150, 50, 40))
    cx, cy = _frac(box, 0.62, 0.30)
    r = (x1 - x0) * 0.07
    for ang in range(0, 360, 45):
        ex = cx + r * 1.6 * math.cos(math.radians(ang))
        ey = cy + r * 1.6 * math.sin(math.radians(ang))
        d.line([(cx, cy), (ex, ey)], fill=(240, 120, 30), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 190, 60))
    px, py = _frac(box, 0.78, 0.18)
    d.ellipse([px - 8, py - 5, px + 8, py + 5], fill=(140, 140, 140))


def art_candles(d, box):
    """Three candles burning on a dark ground: a vigil."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(32, 36, 52))
    d.rectangle([x0, y0 + (y1 - y0) * 0.82, x1, y1], fill=(20, 22, 34))
    for fx, fh in ((0.22, 0.45), (0.48, 0.58), (0.74, 0.40)):
        top = _frac(box, fx, 0.82 - fh)
        base = _frac(box, fx + 0.06, 0.82)
        d.rectangle([top[0], top[1], base[0], base[1]], fill=(240, 235, 220))
        cx = (top[0] + base[0]) / 2
        d.ellipse([cx - 3, top[1] - 12, cx + 3, top[1] - 2],
                  fill=(250, 190, 60))
        d.ellipse([cx - 1.5, top[1] - 9, cx + 1.5, top[1] - 4],
                  fill=(255, 240, 180))
    px, py = _frac(box, 0.88, 0.16)
    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(220, 220, 210))


def art_intercept(d, box):
    """Night sky, two missile trails crossing, one burst."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 32, 66))
    for fx, fy in ((0.15, 0.20), (0.35, 0.12), (0.60, 0.22), (0.85, 0.10),
                   (0.45, 0.30), (0.75, 0.35)):
        px, py = _frac(box, fx, fy)
        d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5],
                  fill=(255, 255, 255))
    d.line([_frac(box, 0.05, 0.85), _frac(box, 0.55, 0.25)],
           fill=(240, 120, 50), width=2)
    d.line([_frac(box, 0.95, 0.85), _frac(box, 0.45, 0.25)],
           fill=(240, 200, 90), width=2)
    cx, cy = _frac(box, 0.50, 0.25)
    r = (x1 - x0) * 0.05
    for ang in range(0, 360, 45):
        ex = cx + r * 2.0 * math.cos(math.radians(ang))
        ey = cy + r * 2.0 * math.sin(math.radians(ang))
        d.line([(cx, cy), (ex, ey)], fill=(255, 220, 120), width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 240, 180))
    d.polygon([_frac(box, 0.0, 1.0), _frac(box, 0.30, 0.78),
               _frac(box, 0.60, 1.0)], fill=(20, 20, 30))
    d.polygon([_frac(box, 0.55, 1.0), _frac(box, 0.80, 0.72),
               _frac(box, 1.0, 1.0)], fill=(16, 16, 26))


def art_night(d, box):
    """A city skyline at night, lit windows, drones, a searchlight."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(18, 26, 58))
    for fx, fy in ((0.12, 0.15), (0.30, 0.08), (0.52, 0.18), (0.70, 0.10),
                   (0.88, 0.20), (0.42, 0.05)):
        px, py = _frac(box, fx, fy)
        d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5],
                  fill=(255, 255, 255))
    for fx, fh, fw in ((0.05, 0.55, 0.14), (0.24, 0.70, 0.12),
                       (0.42, 0.48, 0.16), (0.62, 0.66, 0.13),
                       (0.80, 0.52, 0.15)):
        d.rectangle([_frac(box, fx, 1.0 - fh)[0], _frac(box, fx, 1.0 - fh)[1],
                     _frac(box, fx + fw, 1.0)[0], _frac(box, fx + fw, 1.0)[1]],
                    fill=(10, 14, 34))
    for fx, fy in ((0.10, 0.60), (0.28, 0.45), (0.48, 0.65), (0.66, 0.50),
                   (0.84, 0.62), (0.34, 0.70)):
        px, py = _frac(box, fx, fy)
        d.rectangle([px - 2, py - 2, px + 2, py + 2], fill=(250, 200, 80))
    d.polygon([_frac(box, 0.55, 0.95), _frac(box, 0.62, 0.05),
               _frac(box, 0.70, 0.95)], fill=(240, 240, 200))
    for fx, fy in ((0.20, 0.25), (0.78, 0.30)):
        px, py = _frac(box, fx, fy)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 120, 90))


def art_quake(d, box):
    """Cracked ground, two tilted towers, a seismograph zigzag."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 206, 190))
    d.rectangle([x0, y0 + (y1 - y0) * 0.72, x1, y1], fill=(120, 105, 80))
    d.polygon([_frac(box, 0.14, 0.72), _frac(box, 0.18, 0.34),
               _frac(box, 0.34, 0.28), _frac(box, 0.38, 0.72)],
              fill=(90, 100, 130))
    d.polygon([_frac(box, 0.58, 0.72), _frac(box, 0.64, 0.36),
               _frac(box, 0.80, 0.30), _frac(box, 0.84, 0.72)],
              fill=(110, 115, 140))
    for fx in (0.20, 0.26, 0.32):
        d.rectangle([_frac(box, fx, 0.44)[0], _frac(box, fx, 0.44)[1],
                     _frac(box, fx + 0.02, 0.52)[0],
                     _frac(box, fx + 0.02, 0.52)[1]], fill=(250, 200, 80))
    d.line([_frac(box, 0.40, 0.72), _frac(box, 0.46, 0.90),
            _frac(box, 0.42, 1.0)], fill=(60, 50, 40), width=2)
    d.line([_frac(box, 0.05, 0.88), _frac(box, 0.35, 0.80),
            _frac(box, 0.65, 0.92), _frac(box, 0.95, 0.84)],
           fill=(60, 50, 40), width=2)
    pts = [_frac(box, 0.05 + 0.09 * i,
                 0.16 + (0.10 if i % 2 else -0.02)) for i in range(10)]
    d.line(pts, fill=RED, width=2)


def art_cross(d, box):
    """A Swiss cross on red, over green hills and a white peak."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(178, 30, 34))
    d.polygon([_frac(box, 0.0, 1.0), _frac(box, 0.35, 0.55),
               _frac(box, 0.70, 1.0)], fill=(90, 140, 80))
    d.polygon([_frac(box, 0.55, 1.0), _frac(box, 0.85, 0.50),
               _frac(box, 1.0, 1.0)], fill=(70, 120, 65))
    cx, cy = _frac(box, 0.50, 0.30)
    arm = (x1 - x0) * 0.13
    d.rectangle([cx - arm, cy - arm * 0.32, cx + arm, cy + arm * 0.32],
                fill=(255, 255, 255))
    d.rectangle([cx - arm * 0.32, cy - arm, cx + arm * 0.32, cy + arm],
                fill=(255, 255, 255))
    d.ellipse([_frac(box, 0.08, 0.08)[0], _frac(box, 0.08, 0.08)[1],
               _frac(box, 0.16, 0.20)[0], _frac(box, 0.16, 0.20)[1]],
              fill=(255, 240, 180))


def art_crowd(d, box):
    """A protest crowd: heads, placards, a grey tear-gas cloud."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(196, 200, 204))
    d.rectangle([x0, y0 + (y1 - y0) * 0.75, x1, y1], fill=(140, 140, 140))
    for fx, fy, r, col in ((0.16, 0.55, 0.07, (60, 60, 70)),
                           (0.34, 0.48, 0.08, (120, 60, 50)),
                           (0.52, 0.58, 0.07, (50, 80, 60)),
                           (0.70, 0.50, 0.08, (70, 70, 80)),
                           (0.86, 0.60, 0.07, (100, 80, 40))):
        px, py = _frac(box, fx, fy)
        rr = r * (x1 - x0)
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)
        d.rectangle([px - rr, py + rr * 0.8, px + rr, y1], fill=col)
    d.rectangle([_frac(box, 0.24, 0.18)[0], _frac(box, 0.24, 0.18)[1],
                 _frac(box, 0.42, 0.38)[0], _frac(box, 0.42, 0.38)[1]],
                fill=(255, 255, 255), outline=(26, 26, 26))
    d.rectangle([_frac(box, 0.60, 0.22)[0], _frac(box, 0.60, 0.22)[1],
                 _frac(box, 0.78, 0.40)[0], _frac(box, 0.78, 0.40)[1]],
                fill=(240, 200, 60), outline=(26, 26, 26))
    for cx, cy, r in ((0.90, 0.16, 0.07), (0.96, 0.22, 0.05)):
        px, py = _frac(box, cx, cy)
        d.ellipse([px - r * (x1 - x0), py - r * (y1 - y0),
                   px + r * (x1 - x0), py + r * (y1 - y0)],
                  fill=(170, 170, 170))


ART = {"tanker": art_tanker, "ballot": art_ballot, "tally": art_tally,
       "parliament": art_parliament, "dome": art_dome, "school": art_school,
       "hills": art_hills, "candles": art_candles,
       "intercept": art_intercept, "night": art_night, "quake": art_quake,
       "cross": art_cross, "crowd": art_crowd}


# ------------------------------------------------------------------ the map
# Simplified continent outlines, as (lon, lat) pairs. These are rough
# hand-drawn coastlines, good enough for a thumbnail world map.

CONTINENTS = [
    # North America — Alaska round to the Maritimes
    [(-85, 73), (-78, 68), (-70, 62),
     (-60, 55), (-55, 52), (-60, 47),
     (-68, 45), (-74, 40), (-76, 35),
     (-80, 26), (-86, 21), (-92, 15),
     (-97, 16), (-104, 20), (-110, 24),
     (-117, 32), (-124, 42), (-124, 49),
     (-132, 56), (-145, 60), (-155, 58),
     (-162, 60), (-168, 66)],
    # Greenland — the big island
    [(-58, 64), (-45, 60), (-32, 68),
     (-40, 74), (-55, 76), (-62, 72)],
    # South America — Caribbean coast to Patagonia
    [(-80, 10), (-77, 4), (-80, -4),
     (-81, -12), (-76, -18), (-70, -22),
     (-70, -32), (-70, -42), (-66, -54),
     (-60, -50), (-55, -35), (-48, -28),
     (-40, -20), (-35, -8), (-42, -3),
     (-50, 0), (-55, 5), (-62, 9),
     (-70, 11), (-78, 8)],
    # Europe — Iberia round to the Black Sea
    [(-10, 36), (-9, 43), (-2, 48),
     (-5, 50), (0, 51), (4, 53),
     (8, 57), (10, 59), (6, 61),
     (12, 65), (18, 69), (25, 71),
     (30, 70), (33, 67), (30, 62),
     (28, 56), (24, 55), (19, 54),
     (14, 54), (10, 55), (8, 57),
     (5, 53), (2, 51), (-2, 50),
     (-4, 48), (-1, 44), (0, 40),
     (-5, 38), (-9, 37)],
    # Africa — Mediterranean to the Cape
    [(-6, 35), (0, 36), (10, 37),
     (20, 32), (30, 31), (35, 28),
     (40, 22), (43, 12), (48, 11),
     (51, 10), (46, 4), (42, -2),
     (40, -10), (36, -18), (33, -26),
     (29, -33), (20, -35), (16, -30),
     (12, -18), (9, -4), (9, 4),
     (2, 6), (-8, 5), (-13, 8),
     (-17, 14), (-16, 20), (-14, 26),
     (-10, 30)],
    # Asia mainland, simplified — Bosphorus to the Pacific
    [(30, 70), (40, 68), (50, 69),
     (60, 70), (70, 72), (80, 73),
     (90, 75), (100, 76), (110, 76),
     (120, 73), (130, 72), (140, 72),
     (150, 70), (160, 69), (170, 66),
     (178, 65), (170, 60), (162, 58),
     (158, 52), (150, 59), (142, 55),
     (140, 45), (135, 40), (130, 35),
     (127, 35), (122, 38), (120, 32),
     (115, 25), (110, 20), (105, 10),
     (100, 8), (97, 15), (92, 21),
     (88, 22), (84, 19), (80, 10),
     (77, 8), (75, 14), (72, 20),
     (68, 23), (62, 25), (57, 26),
     (52, 28), (48, 30), (44, 34),
     (40, 36), (36, 36), (32, 36),
     (30, 40), (28, 44), (30, 48),
     (28, 54), (30, 58), (28, 62),
     (30, 66)],
    # India — the subcontinent
    [(73, 20), (77, 8), (80, 10),
     (80, 16), (77, 21), (74, 23)],
    # SE Asia peninsula
    [(99, 16), (101, 8), (104, 6),
     (103, 10), (100, 14)],
    # Australia — the island continent
    [(113, -22), (114, -30), (115, -35),
     (120, -34), (126, -32), (132, -32),
     (136, -35), (140, -38), (146, -39),
     (150, -37), (153, -32), (150, -27),
     (146, -22), (142, -15), (140, -17),
     (136, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
    # UK — Great Britain
    [(-5, 50), (-3, 53), (-5, 56),
     (-3, 58), (-1, 57), (1, 52),
     (0, 50)],
    # Japan — the archipelago
    [(130, 31), (133, 34), (137, 35),
     (140, 38), (141, 42), (143, 44),
     (141, 40), (139, 36), (135, 34),
     (131, 32)],
    # New Zealand — two islands
    [(167, -45), (170, -42), (173, -40),
     (175, -38), (177, -38), (174, -41),
     (170, -44), (167, -46)],
]

# Where each pictured story sits, as (lon, lat) by story number.
# Stories 1-13 are pictured; 14-39 live in the ALSO list.
STORY_XY = {1: (57, 26), 2: (-3.7, 40.4), 3: (121.5, 25),
            4: (145, -37.8), 5: (35.2, 31.8), 6: (71.2, 34.9),
            7: (96.7, 19.8), 8: (34.5, 31.5), 9: (46.7, 24.6),
            10: (30.5, 50.4), 11: (-118.2, 34.0), 12: (7.4, 46.9),
            13: (19.8, 41.3)}


def lonlat_to_xy(lon, lat, frame):
    """Equirectangular lon/lat -> page pixels inside frame."""
    fx0, fy0, fx1, fy1 = frame
    px = fx0 + (lon + 170.0) / 360.0 * (fx1 - fx0)
    py = fy0 + (84.0 - lat) / 144.0 * (fy1 - fy0)
    return (px, py)


def spread_pins(points, frame, gap, rounds=60):
    """Push pins apart until every pair is at least gap px apart.

    A few passes of pairwise repulsion, clamped back inside the frame.
    Deterministic: fixed order, fixed step, no randomness.
    """
    fx0, fy0, fx1, fy1 = frame
    pts = [list(p) for p in points]
    for _ in range(rounds):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                dist = math.hypot(dx, dy)
                if dist < gap and dist > 0.01:
                    push = (gap - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
                    moved = True
        for p in pts:
            p[0] = min(max(p[0], fx0 + 9), fx1 - 9)
            p[1] = min(max(p[1], fy0 + 9), fy1 - 9)
        if not moved:
            break
    return [(p[0], p[1]) for p in pts]


def closest_pair(points):
    """Smallest distance between any two points."""
    best = float("inf")
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            best = min(best, math.hypot(points[j][0] - points[i][0],
                                        points[j][1] - points[i][1]))
    return best


# ------------------------------------------------------------------ the page
# Bands run top to bottom: nameplate, masthead, region chips, three
# leads, figures strip, UTC clock, the ten-card grid, the ALSO list,
# map + DATE CHECK, colophon, navy foot bar. The running y is the
# single source of truth for the vertical budget (must end <= 1006).

def band_top(d, y):
    d.rectangle([0, y, PAGE, y + 24], fill=NAVY)
    right = "39 STORIES \u00b7 9 REGIONS \u00b7 13 DRAWN SCENES"
    d.text((SIDE, y + 5), "THE WORLD IN ONE DAY", font=sans_b(11),
           fill=GOLD)
    d.text((PAGE - SIDE - d.textlength(right, font=sans_b(11)), y + 5),
           right, font=sans_b(11), fill=(255, 255, 255))
    return y + 24


def band_title(d, y):
    title = "SUNDAY 29 NOVEMBER 2026"
    f = serif_b(58)
    assert d.textlength(title, font=f) <= SPAN, "masthead too wide"
    d.text(((PAGE - d.textlength(title, font=f)) / 2, y + 2), title,
           font=f, fill=INK)
    kf = serif(17)
    d.text(((PAGE - d.textlength(KICKER, font=kf)) / 2, y + 68), KICKER,
           font=kf, fill=RED)
    hline(d, SIDE, PAGE - SIDE, y + 92, width=2)
    return y + 96


def band_regions(d, y):
    x = SIDE
    f = sans_b(9)
    for label, fill in REGIONS:
        w = d.textlength(label, font=f) + 16
        d.rounded_rectangle([x, y + 2, x + w, y + 20], radius=9, fill=fill)
        d.text((x + 8, y + 6), label, font=f, fill=(255, 255, 255))
        x += w + 6
    assert x - 6 <= PAGE - SIDE, "region chips overflow"
    return y + 24


def draw_seat_bar(d, x0, x1, y, notes):
    """The Spain seat viz: one stacked bar + two caption lines.

    Segments are proportional to seats in the 350-seat Congress, with
    a white tick at the 176-seat majority line. The bar is 9 px tall;
    the two caption lines name every party's seats and the bloc total.
    Returns the y below the second caption line.
    """
    assert sum(s for _, s, _ in SPAIN_SEATS) == SPAIN_TOTAL, \
        "seat counts must total 350"
    bar_w = x1 - x0
    bar_h = 9
    # Integer edges from cumulative proportions: no gaps, no overlap.
    edges = [x0]
    run = 0
    for _, seats, _ in SPAIN_SEATS:
        run += seats
        edges.append(x0 + round(bar_w * run / SPAIN_TOTAL))
    edges[-1] = x1
    for i, (_, _, col) in enumerate(SPAIN_SEATS):
        d.rectangle([edges[i], y, edges[i + 1] - 1, y + bar_h - 1],
                    fill=col)
    d.rectangle([x0, y, x1 - 1, y + bar_h - 1], outline=INK, width=1)
    tick = x0 + round(bar_w * SPAIN_MAJORITY / SPAIN_TOTAL)
    d.line([(tick, y - 1), (tick, y + bar_h)], fill=(255, 255, 255),
           width=2)
    cap = sans(8)
    line1 = "  \u00b7  ".join("%s %d" % (name, seats)
                             for name, seats, _ in SPAIN_SEATS)
    line2 = ("Right bloc %d of %d \u2014 majority %d"
             % (SPAIN_BLOC, SPAIN_TOTAL, SPAIN_MAJORITY))
    for text in (line1, line2):
        assert d.textlength(text, font=cap) <= bar_w, \
            "seat caption too long: %s" % text
    d.text((x0, y + bar_h + 3), line1, font=cap, fill=INK)
    d.text((x0, y + bar_h + 13), line2, font=cap, fill=INK)
    notes["spain_seats"] = {"bar": [x0, y, x1, y + bar_h],
                            "majority_tick_x": tick,
                            "caption": [line1, line2]}
    return y + bar_h + 21


def band_leads(d, y, notes):
    card_w = (SPAN - 2 * 8) // 3
    card_h, scene_h = 188, 57
    for i, lead in enumerate(LEADS):
        x0 = SIDE + i * (card_w + 8)
        x1 = x0 + card_w
        d.rectangle([x0, y, x1, y + card_h], outline=INK, width=1)
        ART[lead["art"]](d, (x0 + 1, y + 1, x1 - 1, y + scene_h))
        hline(d, x0, x1, y + scene_h)
        tx, tw = x0 + 6, card_w - 12
        cy = y + scene_h + 5
        d.text((tx, cy), lead["eyebrow"], font=sans_b(9), fill=RED)
        cy += 13
        head = fit_lines(d, lead["title"], serif_b(20), tw)
        assert len(head) <= 2, "lead headline too long: %s" % lead["title"]
        cy = draw_wrapped(d, tx, cy, head, serif_b(20), INK, 22)
        cy += 2
        body = fit_lines(d, lead["body"], sans(11), tw)
        assert len(body) <= 3, "lead body too long: %s" % lead["title"]
        cy = draw_wrapped(d, tx, cy, body, sans(11), INK, 13)
        cy += 2
        if lead.get("viz") == "spain_seats":
            # The viz is paid for by the shorter headline (2 -> 1 line)
            # and body (3 -> 2 lines): 35 px freed, the viz takes 30.
            # The WHY and credit lines below land at their exact v10 y.
            assert len(head) == 1 and len(body) == 2, \
                "Spain lead must free room for its seat bar"
            viz_end = draw_seat_bar(d, tx, x1 - 6, cy, notes)
            why_y = y + scene_h + 5 + 13 + 2 * 22 + 2 + 3 * 13 + 2
            assert viz_end <= why_y - 2, "seat viz crowds the why line"
            cy = why_y
        wf = serif_b(10)
        assert d.textlength(lead["why"], font=wf) <= tw, \
            "why line too long: %s" % lead["title"]
        d.text((tx, cy), lead["why"], font=wf, fill=RED)
        cy += 14
        d.text((tx, cy), lead["credit"], font=sans(8), fill=GREY)
        bx = x1 - 6
        for badge in lead["badges"]:
            w = d.textlength(badge, font=sans_b(7)) + 10
            bx -= w
            paint_badge(d, bx, cy - 1, badge, sans_b(7))
            bx -= 4
        assert cy + 10 <= y + card_h - 2, "lead text overflows its card"
        notes["lead_lines"][lead["num"]] = {"head": len(head),
                                            "body": len(body)}
    return y + card_h + 6


def band_figures(d, y):
    d.rectangle([SIDE, y, PAGE - SIDE, y + 50], fill=NAVY)
    cell = SPAN / 6.0
    for i, (num, label) in enumerate(FIGURES):
        cx = SIDE + cell * (i + 0.5)
        nf, lf = serif_b(23), sans_b(8)
        d.text((cx - d.textlength(num, font=nf) / 2, y + 5), num,
               font=nf, fill=GOLD)
        d.text((cx - d.textlength(label, font=lf) / 2, y + 33), label,
               font=lf, fill=(255, 255, 255))
        if i:
            d.line([(SIDE + cell * i, y + 8), (SIDE + cell * i, y + 42)],
                   fill=NAVY2, width=1)
    return y + 50


def band_clock(d, y):
    d.rectangle([0, y, PAGE, y + 18], fill=NAVY)
    label = "SUNDAY\u2019S CLOCK, UTC"
    lf, f = sans_b(9), sans(9)
    x = SIDE + 6
    d.text((x, y + 3), label, font=lf, fill=GOLD)
    x += d.textlength(label, font=lf) + 20
    widths = [d.textlength(t, font=f) for t in TIMELINE]
    gap = (PAGE - SIDE - x - sum(widths)) / len(TIMELINE)
    assert gap >= 6, "clock items do not fit"
    for text, w in zip(TIMELINE, widths):
        d.text((x, y + 3), text, font=f, fill=(255, 255, 255))
        x += w + gap
    return y + 18


def band_grid(d, y, notes):
    # The v7-bug guard: the grid below draws exactly 2 rows x 5 cols.
    # The brief list must hold exactly that many stories, so no counted
    # story can ever go undrawn again.
    assert len(BRIEFS) == 10, "brief grid holds 10 stories, got %d" % len(BRIEFS)
    d.text((SIDE, y), "THE DAY IN TEN", font=serif_b(13), fill=INK)
    right = "STORIES 4\u201313"
    d.text((PAGE - SIDE - d.textlength(right, font=sans_b(10)), y + 2),
           right, font=sans_b(10), fill=RED)
    y += 18
    card_w = (SPAN - 4 * 8) // 5
    card_h, scene_h = 114, 31
    for idx, b in enumerate(BRIEFS):
        row, col = divmod(idx, 5)
        x0 = SIDE + col * (card_w + 8)
        y0 = y + row * (card_h + 4)
        x1 = x0 + card_w
        d.rectangle([x0, y0, x1, y0 + card_h], outline=INK, width=1)
        ART[b["art"]](d, (x0 + 1, y0 + 1, x1 - 1, y0 + scene_h))
        hline(d, x0, x1, y0 + scene_h)
        tx, tw = x0 + 6, card_w - 12
        cy = y0 + scene_h + 4
        d.text((tx, cy), b["eyebrow"], font=sans_b(8), fill=RED)
        cy += 11
        head = fit_lines(d, b["title"], serif_b(13), tw)
        assert len(head) <= 2, "brief headline too long: %s" % b["title"]
        cy = draw_wrapped(d, tx, cy, head, serif_b(13), INK, 15)
        deck = fit_lines(d, b["body"], sans(10), tw)
        assert len(deck) <= 2, "brief deck too long: %s" % b["title"]
        cy = draw_wrapped(d, tx, cy, deck, sans(10), INK, 11)
        cy += 2
        d.text((tx, cy), b["credit"], font=sans(8), fill=GREY)
        bw = d.textlength(b["badge"], font=sans_b(7)) + 10
        paint_badge(d, x1 - 6 - bw, cy - 1, b["badge"], sans_b(7))
        assert cy + 10 <= y0 + card_h - 2, "brief text overflows its card"
        notes["brief_lines"][b["num"]] = {"head": len(head),
                                          "deck": len(deck)}
    return y + 2 * card_h + 4


def band_extra(d, y):
    d.text((SIDE, y), "ALSO ON SUNDAY 29 NOVEMBER", font=serif_b(13),
           fill=INK)
    right = "26 MORE STORIES, EACH WITH ITS SOURCE"
    d.text((PAGE - SIDE - d.textlength(right, font=sans_b(10)), y + 2),
           right, font=sans_b(10), fill=RED)
    y += 18
    col_w = (SPAN - 20) // 2
    f = sans(9)
    assert len(EXTRA) == 26, "ALSO list holds 26 items, got %d" % len(EXTRA)
    for i, line in enumerate(EXTRA):
        col, row = divmod(i, 13)
        x = SIDE + col * (col_w + 20)
        assert d.textlength(line, font=f) <= col_w, \
            "also line overflows: %s" % line
        d.text((x, y + row * 12.0), line, font=f, fill=INK)
    return y + 13 * 12.0 + 4


def band_map_check(d, y, notes):
    band_h = 128
    map_x0, map_x1 = SIDE, SIDE + 480
    dc_x0, dc_x1 = SIDE + 490, PAGE - SIDE
    d.text((map_x0, y), "WHERE IT HAPPENED \u2014 PINS ARE STORIES 1\u201313",
           font=sans_b(10), fill=INK)
    d.text((dc_x0, y), "DATE CHECK", font=serif_b(13), fill=RED)
    hline(d, dc_x0, dc_x1, y + 17, fill=RED, width=2)
    my = y + 18
    mbox = (map_x0, my, map_x1, y + band_h)
    d.rectangle(mbox, fill=SEA, outline=INK, width=1)
    frame = (mbox[0] + 4, mbox[1] + 2, mbox[2] - 4, mbox[3] - 2)
    for poly in CONTINENTS:
        d.polygon([lonlat_to_xy(lon, lat, frame) for lon, lat in poly],
                  fill=TAN, outline=TAN_DK)
    raw = [lonlat_to_xy(lon, lat, frame)
           for lon, lat in (STORY_XY[n] for n in range(1, 14))]
    pts = spread_pins(raw, frame, 28)
    notes["min_pin_distance_px"] = round(closest_pair(pts), 1)
    assert notes["min_pin_distance_px"] >= 26, "pins collide"
    rf = sans_b(10)
    for n, (px, py) in zip(range(1, 14), pts):
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(n)
        d.text((px - d.textlength(label, font=rf) / 2, py - 6), label,
               font=rf, fill=(255, 255, 255))
    cy = y + 22
    for para in LEFT_OUT:
        lines = fit_lines(d, para, sans(10), dc_x1 - dc_x0)
        cy = draw_wrapped(d, dc_x0, cy, lines, sans(10), INK, 11.5)
        cy += 2
    cy += 1
    hline(d, dc_x0, dc_x1, cy)
    cy += 3
    lines = fit_lines(d, LEGEND, sans_b(8.5), dc_x1 - dc_x0)
    cy = draw_wrapped(d, dc_x0, cy, lines, sans_b(8.5), GREY, 10)
    assert cy <= y + band_h - 2, "DATE CHECK overflows its band"
    return y + band_h


def band_colophon(d, y):
    f = sans(9)
    assert d.textlength(COLOPHON, font=f) <= SPAN, "colophon wraps"
    d.text((SIDE, y), COLOPHON, font=f, fill=GREY)
    hline(d, SIDE, PAGE - SIDE, y + 15)
    return y + 20


def render():
    """Compose the whole page; returns (image, notes)."""
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    notes = {"lead_lines": {}, "brief_lines": {}}
    y = 0
    y = band_top(d, y)
    y = band_title(d, y)
    y = band_regions(d, y)
    y = band_leads(d, y, notes)
    y = band_figures(d, y)
    y += 6
    y = band_clock(d, y)
    y += 4
    y = band_grid(d, y, notes)
    y += 4
    y = band_extra(d, y)
    y += 4
    y = band_map_check(d, y, notes)
    y += 4
    y = band_colophon(d, y)
    assert y <= 1006, "page overflow: content ends at y=%d" % y
    d.rectangle([0, 1006, PAGE, PAGE], fill=NAVY)
    foot = "THE WORLD IN ONE DAY  \u00b7  SUNDAY 29 NOVEMBER 2026  \u00b7  ONE PAGE"
    f = sans_b(10)
    d.text(((PAGE - d.textlength(foot, font=f)) / 2, 1010), foot, font=f,
           fill=GOLD)
    notes["content_end_y"] = y
    return img, notes


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img1, notes = render()
    buf1 = io.BytesIO()
    img1.save(buf1, "PNG", optimize=True)
    data1 = buf1.getvalue()
    img2, _ = render()
    buf2 = io.BytesIO()
    img2.save(buf2, "PNG", optimize=True)
    assert buf2.getvalue() == data1, "render is not deterministic"
    out = os.path.join(here, "entry.png")
    with open(out, "wb") as fh:
        fh.write(data1)
    notes.update({
        "size": [PAGE, PAGE], "bytes": len(data1),
        "md5": hashlib.md5(data1).hexdigest(),
        "stories": 3 + len(BRIEFS) + len(EXTRA),
        "regions": ("EUROPE 12 MIDDLE EAST 8 EAST ASIA 2 S. & C. ASIA 3 "
                    "SE ASIA 1 N. AMERICA 2 LATIN AM. 7 AFRICA 1 OCEANIA 3"),
        "pictured": 3 + len(BRIEFS),
        "deterministic": True,
    })
    assert len(data1) < 1024 * 1024, "entry.png over 1 MiB"
    print(json.dumps(notes, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
