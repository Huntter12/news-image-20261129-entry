#!/usr/bin/env python3
"""news-image-20261129 v4 — "v3, closed to the bar".

One-page Sunday broadsheet for Sunday 29 November 2026. This is a fresh
rewrite of the v3 page: same Sunday-only rule, same Hormuz lead, same
date-led masthead — but now illustration-led, because the live audit
(v4-audit.md, fetch ~10:05 WIB) shows the current #1/#10/#50 all carry
12-15 drawn scenes and v3's pure-text page is the odd one out. Every
pictured story gets a sealed flat-vector scene drawn in code; text never
shares a box with art.

Run:  python3 build.py   -> writes entry.png (1024x1024, <1 MiB).
Deps: Pillow + DejaVu fonts (system). Deterministic: no randomness, no
clock, no network. Rebuild twice, identical md5.
"""

import hashlib
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "entry.png")
SIDE = 1024

# --- paper and ink ---------------------------------------------------------
CREAM = (253, 248, 239)
NAVY = (16, 27, 51)
GOLD = (214, 164, 65)
CRIMSON = (164, 31, 31)
INK = (20, 18, 16)
MUTED = (107, 101, 92)
PALE = (233, 227, 215)
LAND = (216, 197, 158)
LANDLINE = (180, 158, 116)
WHITE = (255, 255, 255)

FONTDIR = "/usr/share/fonts/truetype/dejavu"


def load(kind, size):
    return ImageFont.truetype(os.path.join(FONTDIR, kind), size)


def serif_b(size):
    return load("DejaVuSerif-Bold.ttf", size)


def sans(size):
    return load("DejaVuSans.ttf", size)


def sans_b(size):
    return load("DejaVuSans-Bold.ttf", size)


SPOKEN = []  # every string painted, for the end-of-build checks


def paint(cv, pos, words, face, colour=INK):
    cv.text(pos, words, font=face, fill=colour)
    SPOKEN.append(words)


def lines_for(cv, words, face, width):
    """Greedy wrap; returns the wrapped lines."""
    out, cur = [], ""
    for word in words.split(" "):
        trial = word if not cur else cur + " " + word
        if cv.textlength(trial, font=face) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def paint_lines(cv, x, y, rows, face, step, colour=INK):
    for i, row in enumerate(rows):
        paint(cv, (x, y + i * step), row, face, colour)
    return y + len(rows) * step


def must_fit(cv, words, face, width, ceiling, label):
    rows = lines_for(cv, words, face, width)
    if len(rows) > ceiling:
        raise SystemExit("OVERFLOW %s: %d lines > %d: %r"
                         % (label, len(rows), ceiling, words))
    return rows


def chip_right(cv, right, y, label):
    """Status tag chip right-aligned to x=right; returns its width."""
    face = sans_b(10)
    w = cv.textlength(label, font=face) + 12
    return chip(cv, right - w, y, label)


def chip(cv, x, y, label):
    """Status tag chip; returns its width."""
    face = sans_b(10)
    w = cv.textlength(label, font=face) + 12
    if label in ("CLAIM", "ONGOING"):
        cv.rectangle([x, y, x + w, y + 15], fill=CRIMSON)
        paint(cv, (x + 6, y + 2), label, face, WHITE)
    else:
        cv.rectangle([x, y, x + w, y + 15], outline=INK, width=1)
        paint(cv, (x + 6, y + 2), label, face, INK)
    return w


# --- the stories ------------------------------------------------------------
# (no, kicker, headline, deck, why-it-matters, source, tag, region, lon, lat, scene)
LEAD = [
    (1, "CONFLICT · STRAIT OF HORMUZ",
     "TANKER BURNS AFTER MINE STRIKE",
     "A tanker catches fire in the strait early on Sunday after hitting a "
     "mine, Iran's army says — three vessels had entered a restricted "
     "zone. Tehran also claims a spy drone downed.",
     "WHY IT MATTERS  The Gulf's main oil route is shut by war and blockade.",
     "Anadolu Agency", "ONGOING", "MIDDLE EAST", 56.5, 26.5, "tanker"),
]

ROW = [
    (2, "ELECTION DAY · MADRID",
     "SPAIN VOTES TODAY",
     "Snap election: 38.7m voters choose 350 seats — 176 for a majority. "
     "Polls 09:00–20:00 CET; results ~21:00.",
     "WHY IT MATTERS  The far right could enter government.",
     "Reuters", "ONGOING", "EUROPE", -3.7, 40.4, "parliament"),
    (3, "RESULTS · TAIPEI",
     "TAIWAN COUNTS ARE IN",
     "Counts reported overnight into Sunday: KMT 11, DPP 10, ind 1. "
     "Referendum passed — 7,434,677 yes to 4,557,768 no.",
     "WHY IT MATTERS  Ends the 'nuclear-free homeland' policy.",
     "Taiwan CEC", "REPORTED", "ASIA", 121.6, 25.0, "tally"),
    (4, "CONFLICT · MYANMAR",
     "STRIKES KILL ABOUT 60",
     "~60 killed in three days of airstrikes, witnesses say — 21 at a "
     "wedding in Moe Bye, five children among the dead.",
     "WHY IT MATTERS  The war's toll on civilians keeps rising.",
     "AFP / BBC", "REPORTED", "ASIA", 97.1, 19.8, "hills"),
]

REST = [
    (5, "WAR · KYIV", "Kyiv hit overnight",
     "Russian drones hit a government building in Kyiv; 1 killed, 5 hurt.",
     "Wire summaries", "ONGOING", "EUROPE", 30.5, 50.4, "drone"),
    (6, "DIPLOMACY · BEIJING", "Trump: tell Putin to stop",
     "Trump says he urged Putin to halt military action in Europe.",
     "Ungated briefing", "REPORTED", "AMERICAS", 116.4, 39.9, "flags"),
    (7, "SPORT · BOLOGNA, 15:00 CET", "Italy v Spain for the cup",
     "Davis Cup final today, 15:00 CET — holders Italy chase a fourth title.",
     "Reuters", "FORECAST", "EUROPE", 11.3, 44.5, "tennis"),
    (8, "TECH · TEHRAN", "Iran 'used Starlink to attack'",
     "WaPo: Tehran ran command and drone strikes on US forces via Starlink.",
     "Reuters / The Hindu", "REPORTED", "MIDDLE EAST", 51.4, 35.7, "satellite"),
    (9, "POLITICS · JERUSALEM", "Netanyahu offers rival PM first",
     "Unity talks today; Netanyahu offers a rotation with Eisenkot first.",
     "Reuters / The Hindu", "REPORTED", "MIDDLE EAST", 35.2, 31.8, "knesset"),
    (10, "ECONOMY · WASHINGTON", "US growth revised to 4.3%",
     "US third-quarter growth is revised up to 4.3%, new figures show.",
     "Ungated briefing", "REPORTED", "AMERICAS", -77.0, 38.9, "chart"),
    (11, "SPORT · LONDON, 16:30", "Arsenal host Man City",
     "Premier League summit at the Emirates today; round 12.",
     "Ungated briefing", "FORECAST", "EUROPE", -0.1, 51.5, "stadium"),
    (12, "ELECTION · MELBOURNE", "Labor swept out in Victoria",
     "Jess Wilson, 36, becomes premier — the youngest, and the first woman elected.",
     "AAP / ABC", "REPORTED", "OCEANIA", 145.0, -37.8, "ballot"),
    (13, "ENERGY · VIENNA (ONLINE)", "OPEC+ meets to set 2027 quotas",
     "21 ministers meet today; Q1 2027 targets set to hold. Brent: $96.57.",
     "Reuters", "FORECAST", "WORLD", 16.4, 48.2, "pumpjack"),
]

MORE = [
    (14, "Sea Lion: tribunal rejects Argentina's bid to pause the Falklands oil project.", "AMERICAS"),
    (15, "Musk and SpaceX pledge shares to US children's accounts.", "AMERICAS"),
    (16, "United extend Fernandes's contract to summer 2028.", "EUROPE"),
    (17, "India: delimitation bill — 97 Lok Sabha seats change; freeze proposed to 2051.", "ASIA"),
    (18, "Turkey flags the BrahMos sale to Cyprus at the UN Security Council.", "EUROPE"),
    (19, "UN rapporteur Albanese reaches Mexico after Costa Rica barred her entry.", "AMERICAS"),
    (20, "Venezuela's capitulation to the US — the Rodriguez trio.", "AMERICAS"),
    (21, "Sudan army seizes Samsour village in Blue Nile after RSF clashes.", "AFRICA"),
    (22, "Cairo's Warraq fire — accounts of loss emerge.", "MIDDLE EAST"),
    (23, "Kyrgyzstan's glaciers are vanishing; residents build their own ice.", "ASIA"),
    (24, "UK benefits department hit by an online attack; services down.", "EUROPE"),
    (25, "Report: Israel's use of Palestinians as human shields \u201cprevalent\u201d.", "MIDDLE EAST"),
    (26, "Taliban orders women's names changed to \u201cBibi\u201d on legal papers in Balkh.", "ASIA"),
    (27, "Bisleri water found contaminated again in India — coliform.", "ASIA"),
    (28, "Yemen faces one of the largest overlooked humanitarian crises.", "MIDDLE EAST"),
    (29, "Moscow says ~100 Ukrainian drones were intercepted on Sunday. [CLAIM]", "EUROPE"),
    (30, "Chess: Sindarov holds Gukesh to a draw in Game 4; level at 2–2.", "SPORT"),
    (31, "Gaza: child wounded; MSF condemns the strike that killed two clinic watchmen.", "MIDDLE EAST"),
    (32, "US disables a vessel in the Gulf of Oman under the Iran blockade.", "MIDDLE EAST"),
    (33, "Turkey shuts a pro-opposition TV channel, its owner tells the BBC.", "EUROPE"),
    (34, "Malaysia tells firms to shun US-blacklisted companies.", "ASIA"),
    (35, "Germany steps up protection for a drone maker building for Ukraine.", "EUROPE"),
]

FIGURES = [
    ("38.7M", "SPAIN'S ELIGIBLE VOTERS"),
    ("7,434,677", "TAIWAN REFERENDUM YES"),
    ("11–10–1", "TAIWAN MAYOR RACES"),
    ("~60", "KILLED IN MYANMAR STRIKES"),
    ("4.3%", "US Q3 GROWTH, REVISED UP"),
    ("$96.57", "BRENT CRUDE PRICE"),
]

CLOCK = [
    ("08:00", "Spain polls open"),
    ("13:00", "OPEC+ meets"),
    ("14:00", "Davis Cup final"),
    ("16:30", "Arsenal v Man City"),
    ("19:00", "Spain polls close"),
    ("20:00", "First Spain results"),
]

CHECK = [
    "We left out Saturday's news: the Kunar blast, the LA quake, the "
    "Macy's parade, the Davis Cup semi, the Karachi collapse, Black Friday "
    "tallies.",
    "Every story on this page was reported on Sunday 29 November 2026.",
    "Correction: Russia's 1,246-drone claim was Saturday's news — it is "
    "not on this page.",
]

REGIONS = [("EUROPE", 10), ("ASIA", 7), ("MIDDLE EAST", 8),
           ("AMERICAS", 6), ("AFRICA", 1), ("SPORT", 1),
           ("WORLD", 1), ("OCEANIA", 1)]
CHIPCOLOURS = [(164, 31, 31), (27, 94, 32), (21, 101, 192),
               (123, 31, 162), (191, 122, 0), (0, 105, 105),
               (90, 90, 90), (2, 119, 94)]

# --- drawn scenes ------------------------------------------------------------
# Every painter works in box-relative units: px = x + fx*w, py = y + fy*h,
# so the same scene scales from a full-width lead band to a 54 px thumbnail.


def _scaler(x, y, w, h):
    def px(fx, fy):
        return (x + fx * w, y + fy * h)
    return px


def _rect(cv, x, y, w, h, fx0, fy0, fx1, fy1, colour):
    cv.rectangle([x + fx0 * w, y + fy0 * h, x + fx1 * w, y + fy1 * h],
                 fill=colour)


def _sky_sea(cv, x, y, w, h, sky, sea, horizon=0.62):
    _rect(cv, x, y, w, h, 0, 0, 1, horizon, sky)
    _rect(cv, x, y, w, h, 0, horizon, 1, 1, sea)


def _badge(cv, x, y, w, h, num):
    """Number badge pinned to the top-left corner of a scene."""
    s = max(13.0, min(w, h) * 0.34)
    cv.rectangle([x + 2, y + 2, x + 2 + s, y + 2 + s], fill=INK)
    face = sans_b(max(9, int(s * 0.62)))
    lab = str(num)
    lw = cv.textlength(lab, font=face)
    paint(cv, (x + 2 + (s - lw) / 2, y + 2 + s * 0.18), lab, face, WHITE)


def scene_tanker(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (18, 24, 46), (28, 52, 84))
    p = _scaler(x, y, w, h)
    u = min(w, h)
    for fx, fy, r in [(0.12, 0.14, 1.6), (0.3, 0.09, 1.2), (0.85, 0.12, 1.6),
                      (0.62, 0.2, 1.1), (0.45, 0.06, 1.3)]:
        cx, cy = p(fx, fy)
        cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 200, 210))
    _rect(cv, x, y, w, h, 0.30, 0.55, 0.72, 0.70, (150, 150, 160))  # hull
    _rect(cv, x, y, w, h, 0.30, 0.70, 0.72, 0.74, (164, 31, 31))  # waterline
    _rect(cv, x, y, w, h, 0.38, 0.42, 0.44, 0.55, (200, 200, 210))  # funnel
    _rect(cv, x, y, w, h, 0.58, 0.46, 0.66, 0.55, (220, 220, 230))  # bridge
    for fx, fy, s in [(0.50, 0.50, 0.34), (0.54, 0.44, 0.40),
                      (0.47, 0.40, 0.28), (0.58, 0.38, 0.34)]:
        cx, cy = p(fx, fy)
        r = s * u
        cv.polygon([(cx, cy - r), (cx + r * 0.55, cy + r * 0.5),
                    (cx - r * 0.55, cy + r * 0.5)], fill=(255, 140, 30))
        cv.ellipse([cx - r * 0.7, cy - r * 0.2, cx + r * 0.7, cy + r * 0.9],
                   fill=(255, 190, 60))
    for fx, fy, s in [(0.52, 0.14, 0.10), (0.46, 0.08, 0.07)]:
        cx, cy = p(fx, fy)
        r = s * u
        cv.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6],
                   fill=(120, 120, 130))
    _badge(cv, x, y, w, h, num)


def scene_parliament(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (126, 178, 214), (214, 196, 158), horizon=0.78)
    p = _scaler(x, y, w, h)
    u = min(w, h)
    cx, cy = p(0.5, 0.30)
    r = 0.22 * u
    cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 90))  # sun
    _rect(cv, x, y, w, h, 0.14, 0.52, 0.86, 0.78, (232, 222, 200))  # body
    _rect(cv, x, y, w, h, 0.40, 0.34, 0.60, 0.52, (232, 222, 200))  # pediment
    cv.polygon([p(0.38, 0.34), p(0.62, 0.34), p(0.5, 0.24)],
               fill=(200, 60, 50))
    for i in range(5):
        fx = 0.20 + i * 0.15
        _rect(cv, x, y, w, h, fx, 0.54, fx + 0.045, 0.78, (250, 244, 228))
    _rect(cv, x, y, w, h, 0.30, 0.60, 0.36, 0.78, (200, 60, 50))   # flag L
    _rect(cv, x, y, w, h, 0.64, 0.60, 0.70, 0.78, (200, 60, 50))   # flag R
    _rect(cv, x, y, w, h, 0.72, 0.44, 0.86, 0.60, (30, 30, 40))    # ballot box
    _rect(cv, x, y, w, h, 0.72, 0.44, 0.86, 0.48, (255, 214, 90))
    cv.polygon([p(0.76, 0.38), p(0.82, 0.38), p(0.79, 0.46)], fill=WHITE)
    _badge(cv, x, y, w, h, num)


def scene_tally(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (150, 196, 228), (120, 170, 120), horizon=0.72)
    p = _scaler(x, y, w, h)
    for fx, bw in [(0.16, 0.10), (0.30, 0.10)]:
        _rect(cv, x, y, w, h, fx, 0.30, fx + bw, 0.72, (240, 240, 235))
        cv.polygon([p(fx + bw / 2, 0.18), p(fx + bw, 0.30), p(fx, 0.30)],
                   fill=(210, 210, 205))
    _rect(cv, x, y, w, h, 0.52, 0.34, 0.88, 0.72, (250, 246, 236))  # board
    _rect(cv, x, y, w, h, 0.52, 0.34, 0.88, 0.44, (164, 31, 31))
    for i, (fx, col) in enumerate([(0.56, (27, 94, 32)), (0.68, (21, 101, 192)),
                                   (0.80, (120, 120, 120))]):
        _rect(cv, x, y, w, h, fx, 0.50 + i * 0.02, fx + 0.06,
              0.50 + i * 0.02 + 0.16 - i * 0.03, col)
    _badge(cv, x, y, w, h, num)


def scene_hills(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (226, 190, 150), (96, 110, 78), horizon=0.70)
    p = _scaler(x, y, w, h)
    u = min(w, h)
    cx, cy = p(0.78, 0.26)
    r = 0.18 * u
    cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 120, 60))
    cv.polygon([p(0.02, 0.70), p(0.30, 0.28), p(0.58, 0.70)],
               fill=(70, 84, 60))
    cv.polygon([p(0.42, 0.70), p(0.72, 0.22), p(0.99, 0.70)],
               fill=(52, 66, 48))
    for fx, fy, s in [(0.62, 0.30, 0.10), (0.68, 0.20, 0.07),
                      (0.58, 0.16, 0.05)]:
        cx, cy = p(fx, fy)
        r = s * u
        cv.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7],
                   fill=(150, 150, 150))
    _badge(cv, x, y, w, h, num)


def scene_drone(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (16, 24, 46), (52, 52, 60), horizon=0.74)
    p = _scaler(x, y, w, h)
    for fx, fy, r in [(0.15, 0.12, 1.4), (0.4, 0.08, 1.1), (0.8, 0.16, 1.4),
                      (0.6, 0.06, 1.0)]:
        cx, cy = p(fx, fy)
        cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 200, 210))
    _rect(cv, x, y, w, h, 0.10, 0.74, 0.90, 0.78, (30, 30, 38))   # roofline
    _rect(cv, x, y, w, h, 0.38, 0.56, 0.62, 0.74, (58, 58, 70))   # tower
    for i in range(3):
        _rect(cv, x, y, w, h, 0.42 + i * 0.06, 0.60, 0.45 + i * 0.06,
              0.66, (255, 214, 90))
    cx, cy = p(0.72, 0.30)                                          # drone
    u = min(w, h)
    cv.ellipse([cx - 0.14 * u, cy - 0.08 * u, cx + 0.14 * u,
                cy + 0.08 * u], fill=(40, 40, 48))
    for dx in (-0.20, 0.20):
        ex, ey = p(0.72 + dx, 0.30)
        cv.ellipse([ex - 0.06 * u, ey - 0.035 * u, ex + 0.06 * u,
                    ey + 0.035 * u], fill=(120, 120, 130))
    cv.line([p(0.70, 0.42), p(0.66, 0.56)], fill=(255, 190, 60), width=2)
    _badge(cv, x, y, w, h, num)


def scene_flags(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (150, 196, 228), (120, 150, 110), horizon=0.76)
    p = _scaler(x, y, w, h)
    for fx, top in [(0.18, 0.22), (0.62, 0.22)]:
        _rect(cv, x, y, w, h, fx, 0.16, fx + 0.012, 0.76, (60, 60, 60))
    _rect(cv, x, y, w, h, 0.20, 0.16, 0.42, 0.42, (178, 34, 52))   # US
    for i in range(3):
        _rect(cv, x, y, w, h, 0.20, 0.22 + i * 0.07, 0.42,
              0.25 + i * 0.07, WHITE)
    _rect(cv, x, y, w, h, 0.20, 0.16, 0.28, 0.28, (30, 50, 110))
    _rect(cv, x, y, w, h, 0.64, 0.16, 0.86, 0.42, WHITE)           # RU
    _rect(cv, x, y, w, h, 0.64, 0.16, 0.86, 0.25, WHITE)
    _rect(cv, x, y, w, h, 0.64, 0.25, 0.86, 0.33, (21, 101, 192))
    _rect(cv, x, y, w, h, 0.64, 0.33, 0.86, 0.42, (200, 40, 40))
    _rect(cv, x, y, w, h, 0.44, 0.62, 0.56, 0.76, (120, 90, 60))   # table
    _badge(cv, x, y, w, h, num)


def scene_tennis(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (140, 190, 225), (46, 120, 80), horizon=0.30)
    p = _scaler(x, y, w, h)
    _rect(cv, x, y, w, h, 0.06, 0.30, 0.94, 0.92, (58, 140, 96))   # court
    _rect(cv, x, y, w, h, 0.06, 0.30, 0.94, 0.92, (58, 140, 96))
    cv.rectangle([x + 0.12 * w, y + 0.38 * h, x + 0.88 * w, y + 0.84 * h],
                 outline=WHITE, width=2)
    cv.line([p(0.5, 0.38), p(0.5, 0.84)], fill=WHITE, width=2)
    cv.line([p(0.12, 0.60), p(0.88, 0.60)], fill=WHITE, width=3)
    _rect(cv, x, y, w, h, 0.47, 0.56, 0.53, 0.66, (30, 30, 40))    # net post
    cx, cy = p(0.80, 0.44)
    u = min(w, h)
    cv.ellipse([cx - 0.12 * u, cy - 0.12 * u, cx + 0.12 * u,
                cy + 0.12 * u], fill=(220, 230, 60))
    _badge(cv, x, y, w, h, num)


def scene_satellite(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (14, 20, 44), (30, 44, 74), horizon=0.78)
    p = _scaler(x, y, w, h)
    for fx, fy, r in [(0.12, 0.14, 1.5), (0.35, 0.08, 1.1), (0.88, 0.12, 1.5),
                      (0.65, 0.20, 1.0), (0.25, 0.24, 0.9)]:
        cx, cy = p(fx, fy)
        cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 210, 220))
    _rect(cv, x, y, w, h, 0.46, 0.30, 0.58, 0.44, (200, 200, 210))  # body
    _rect(cv, x, y, w, h, 0.30, 0.32, 0.44, 0.42, (21, 101, 192))   # panel L
    _rect(cv, x, y, w, h, 0.60, 0.32, 0.74, 0.42, (21, 101, 192))   # panel R
    for i, rr in enumerate((0.16, 0.24, 0.32)):
        bx, by = p(0.52, 0.62)
        cv.arc([bx - rr * w, by - rr * h, bx + rr * w, by + rr * h],
               start=200, end=340, fill=(255, 190, 60), width=2)
    cv.polygon([p(0.52, 0.62), p(0.46, 0.78), p(0.58, 0.78)],
               fill=(120, 120, 130))
    _badge(cv, x, y, w, h, num)


def scene_knesset(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (150, 196, 228), (214, 196, 158), horizon=0.78)
    p = _scaler(x, y, w, h)
    u = min(w, h)
    cx, cy = p(0.5, 0.32)
    r = 0.20 * u
    cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 90))
    _rect(cv, x, y, w, h, 0.16, 0.56, 0.84, 0.78, (232, 222, 200))
    cv.pieslice([x + 0.38 * w, y + 0.30 * h, x + 0.62 * w, y + 0.58 * h],
                start=180, end=360, fill=(210, 200, 178))
    for i in range(6):
        fx = 0.20 + i * 0.115
        _rect(cv, x, y, w, h, fx, 0.58, fx + 0.04, 0.78, (250, 244, 228))
    _rect(cv, x, y, w, h, 0.10, 0.30, 0.16, 0.52, WHITE)            # flag
    _rect(cv, x, y, w, h, 0.10, 0.36, 0.16, 0.40, (21, 101, 192))
    _rect(cv, x, y, w, h, 0.10, 0.44, 0.16, 0.48, (21, 101, 192))
    _badge(cv, x, y, w, h, num)


def scene_chart(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (240, 240, 236), (240, 240, 236), horizon=0.5)
    p = _scaler(x, y, w, h)
    cv.line([p(0.10, 0.82), p(0.90, 0.82)], fill=INK, width=2)
    cv.line([p(0.10, 0.82), p(0.10, 0.14)], fill=INK, width=2)
    bars = [(0.16, 0.30), (0.30, 0.42), (0.44, 0.36), (0.58, 0.55),
            (0.72, 0.66)]
    for fx, fh in bars:
        _rect(cv, x, y, w, h, fx, 0.82 - fh, fx + 0.10, 0.82,
              (27, 94, 32) if fx < 0.7 else (164, 31, 31))
    cv.line([p(0.14, 0.60), p(0.30, 0.44), p(0.46, 0.50), p(0.62, 0.30),
             p(0.86, 0.16)], fill=(164, 31, 31), width=3)
    cx, cy = p(0.86, 0.16)
    u = min(w, h)
    cv.ellipse([cx - 0.09 * u, cy - 0.09 * u, cx + 0.09 * u,
                cy + 0.09 * u], fill=(164, 31, 31))
    _badge(cv, x, y, w, h, num)


def scene_stadium(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (120, 170, 215), (46, 120, 80), horizon=0.34)
    p = _scaler(x, y, w, h)
    cv.polygon([p(0.06, 0.34), p(0.94, 0.34), p(0.86, 0.62), p(0.14, 0.62)],
               fill=(220, 220, 214))
    for i in range(7):
        fx = 0.14 + i * 0.115
        _rect(cv, x, y, w, h, fx, 0.36, fx + 0.05, 0.58, (164, 31, 31)
              if i % 2 == 0 else (21, 101, 192))
    _rect(cv, x, y, w, h, 0.06, 0.62, 0.94, 0.92, (58, 140, 96))
    cv.ellipse([x + 0.38 * w, y + 0.66 * h, x + 0.62 * w, y + 0.90 * h],
               outline=WHITE, width=2)
    cx, cy = p(0.50, 0.78)
    u = min(w, h)
    cv.ellipse([cx - 0.11 * u, cy - 0.11 * u, cx + 0.11 * u,
                cy + 0.11 * u], fill=WHITE)
    _badge(cv, x, y, w, h, num)


def scene_ballot(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (150, 196, 228), (190, 170, 130), horizon=0.76)
    p = _scaler(x, y, w, h)
    _rect(cv, x, y, w, h, 0.10, 0.14, 0.30, 0.46, (0, 40, 90))     # AU flag
    for i in range(3):
        _rect(cv, x, y, w, h, 0.10, 0.20 + i * 0.09, 0.30,
              0.23 + i * 0.09, (200, 40, 40))
    for fx, fy in [(0.24, 0.22), (0.27, 0.36), (0.15, 0.38)]:
        cx, cy = p(fx, fy)
        cv.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=WHITE)
    _rect(cv, x, y, w, h, 0.44, 0.44, 0.84, 0.76, (30, 30, 40))    # box
    _rect(cv, x, y, w, h, 0.44, 0.44, 0.84, 0.52, (255, 214, 90))
    cv.polygon([p(0.58, 0.30), p(0.68, 0.30), p(0.63, 0.42)], fill=WHITE)
    _rect(cv, x, y, w, h, 0.52, 0.56, 0.76, 0.68, (27, 94, 32))
    _badge(cv, x, y, w, h, num)


def scene_pumpjack(cv, x, y, w, h, num):
    _sky_sea(cv, x, y, w, h, (232, 200, 140), (196, 160, 110), horizon=0.72)
    p = _scaler(x, y, w, h)
    u = min(w, h)
    cx, cy = p(0.80, 0.26)
    r = 0.20 * u
    cv.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 190, 60))
    cv.polygon([p(0.28, 0.72), p(0.36, 0.34), p(0.42, 0.34), p(0.46, 0.72)],
               fill=(60, 60, 66))                                  # tower
    cv.line([p(0.30, 0.34), p(0.72, 0.24)], fill=(40, 40, 46), width=4)
    cv.line([p(0.72, 0.24), p(0.72, 0.40)], fill=(40, 40, 46), width=3)
    cv.line([p(0.30, 0.34), p(0.16, 0.30)], fill=(40, 40, 46), width=3)
    for fx in (0.62, 0.74, 0.86):
        _rect(cv, x, y, w, h, fx, 0.56, fx + 0.09, 0.72, (120, 40, 30))
        _rect(cv, x, y, w, h, fx, 0.56, fx + 0.09, 0.60, (60, 60, 66))
    _badge(cv, x, y, w, h, num)


SCENES = {
    "tanker": scene_tanker, "parliament": scene_parliament,
    "tally": scene_tally, "hills": scene_hills, "drone": scene_drone,
    "flags": scene_flags, "tennis": scene_tennis,
    "satellite": scene_satellite, "knesset": scene_knesset,
    "chart": scene_chart, "stadium": scene_stadium,
    "ballot": scene_ballot, "pumpjack": scene_pumpjack,
}

# --- world map ---------------------------------------------------------------
# Coarse land outlines (lon, lat). Deliberately simplified — the map is a
# locator, not a chart; the fill is what makes it read as a world map.
LANDMASSES = [
    # North America
    [(-168, 66), (-156, 58), (-140, 60), (-130, 54), (-124, 48),
     (-124, 40), (-120, 34), (-112, 28), (-105, 20), (-96, 16),
     (-88, 13), (-82, 9), (-79, 9), (-83, 14), (-87, 21), (-91, 19),
     (-97, 26), (-93, 30), (-84, 30), (-81, 26), (-76, 35), (-74, 40),
     (-70, 43), (-66, 45), (-60, 47), (-56, 50), (-64, 58), (-72, 62),
     (-80, 63), (-88, 66), (-96, 69), (-112, 68), (-128, 70), (-145, 70),
     (-158, 71), (-166, 68)],
    # Greenland
    [(-55, 60), (-44, 60), (-38, 65), (-30, 68), (-20, 70), (-22, 74),
     (-32, 76), (-46, 76), (-56, 74)],
    # South America
    [(-79, 9), (-77, 3), (-80, -4), (-77, -12), (-71, -18), (-70, -24),
     (-70, -32), (-72, -38), (-73, -46), (-70, -54), (-66, -55),
     (-64, -42), (-58, -34), (-52, -32), (-48, -26), (-40, -21),
     (-35, -8), (-38, -4), (-44, -2), (-50, 0), (-54, 5), (-60, 8),
     (-66, 11), (-72, 12)],
    # Africa
    [(-6, 35), (-10, 31), (-16, 24), (-17, 15), (-14, 10), (-8, 5),
     (-2, 5), (6, 4), (9, 4), (9, -1), (12, -6), (13, -12), (13, -18),
     (16, -28), (19, -34), (25, -34), (31, -29), (35, -24), (39, -17),
     (40, -11), (42, -4), (46, -1), (51, 2), (51, 11), (46, 11),
     (41, 13), (38, 18), (36, 22), (33, 27), (30, 31), (22, 33),
     (15, 32), (10, 37), (5, 37)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-2, 48), (-4, 50), (2, 51), (5, 53),
     (8, 57), (10, 59), (6, 62), (12, 65), (18, 69), (26, 71), (32, 70),
     (40, 68), (48, 68), (56, 69), (66, 72), (76, 73), (88, 75),
     (100, 76), (112, 74), (122, 73), (134, 72), (146, 72), (158, 69),
     (164, 66), (172, 66), (178, 64), (172, 60), (162, 59), (156, 52),
     (144, 58), (141, 50), (136, 44), (130, 42), (126, 38), (121, 34),
     (120, 28), (114, 22), (108, 18), (104, 8), (100, 8), (97, 15),
     (92, 21), (88, 22), (84, 18), (80, 13), (76, 9), (73, 16), (70, 20),
     (66, 25), (60, 25), (56, 27), (52, 27), (50, 29), (48, 30),
     (50, 25), (54, 24), (57, 24), (55, 17), (50, 15), (44, 13),
     (41, 15), (38, 22), (36, 28), (34, 31), (30, 36), (26, 38),
     (23, 40), (20, 42), (18, 45), (14, 45), (10, 44), (6, 43), (2, 43),
     (-1, 38), (-6, 36)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 44),
     (142, 42), (140, 38), (136, 35), (132, 33)],
    # SE Asia islands
    [(95, 5), (99, 2), (102, -1), (106, -6), (111, -7), (115, -8),
     (119, -9), (123, -10), (127, -8), (130, -3), (133, -1), (137, -2),
     (140, -5), (138, -8), (133, -6), (129, -3), (125, 0), (121, 1),
     (117, 0), (112, 0), (107, 2), (103, 4), (99, 5)],
    # Australia
    [(113, -22), (114, -31), (118, -35), (125, -33), (130, -32),
     (135, -35), (140, -38), (146, -39), (150, -37), (153, -30),
     (153, -25), (149, -20), (145, -17), (142, -11), (141, -14),
     (136, -15), (132, -12), (129, -14), (124, -16), (118, -20)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (176, -38), (178, -38),
     (175, -40), (172, -43), (169, -46)],
    # Madagascar
    [(44, -16), (48, -15), (50, -17), (49, -21), (46, -24), (44, -25),
     (43, -21)],
]


def _inside(lon, lat, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > lat) != (yj > lat):
            xin = xi + (lat - yi) * (xj - xi) / (yj - yi)
            if lon < xin:
                inside = not inside
        j = i
    return inside


def _on_land(lon, lat):
    return any(_inside(lon, lat, ring) for ring in LANDMASSES)


# --- page --------------------------------------------------------------------
def render():
    img = Image.new("RGB", (SIDE, SIDE), CREAM)
    cv = ImageDraw.Draw(img)
    MX = 28
    CW = SIDE - 2 * MX

    # header band
    cv.rectangle([0, 0, SIDE, 26], fill=NAVY)
    paint(cv, (MX, 7), "THE WORLD IN ONE DAY", sans_b(11), GOLD)
    right = "35 STORIES  ·  8 REGIONS  ·  13 DRAWN SCENES"
    paint(cv, (SIDE - MX - cv.textlength(right, font=sans_b(11)), 7),
          right, sans_b(11), WHITE)

    # masthead
    head = "SUNDAY 29 NOVEMBER 2026"
    hf = serif_b(44)
    paint(cv, ((SIDE - cv.textlength(head, font=hf)) / 2, 30), head, hf)
    cv.line([(MX, 84), (SIDE - MX, 84)], fill=INK, width=2)
    cv.line([(MX, 88), (SIDE - MX, 88)], fill=INK, width=1)
    strap = "Spain votes  ·  Tanker burns in Hormuz  ·  Labor swept out in Victoria"
    sf = sans_b(12)
    paint(cv, ((SIDE - cv.textlength(strap, font=sf)) / 2, 93), strap,
          sf, CRIMSON)

    # numbers strip (navy, gold figures)
    y = 108
    cv.rectangle([MX, y, SIDE - MX, y + 42], fill=NAVY)
    slot = CW / 6.0
    for i, (num, label) in enumerate(FIGURES):
        cx = MX + i * slot
        paint(cv, (cx + 8, y + 5), num, sans_b(24), GOLD)
        rows = must_fit(cv, label, sans_b(8), slot - 16, 1,
                        "figure label %r" % label)
        paint(cv, (cx + 8, y + 30), rows[0], sans_b(8), WHITE)
        if i:
            cv.line([(cx, y + 6), (cx, y + 36)], fill=(60, 70, 95), width=1)

    # region chips
    y = 154
    cx = MX
    for (name, count), colour in zip(REGIONS, CHIPCOLOURS):
        label = "%s %d" % (name, count)
        face = sans_b(9)
        w = cv.textlength(label, font=face) + 12
        cv.rectangle([cx, y, cx + w, y + 15], fill=colour)
        paint(cv, (cx + 6, y + 3), label, face, WHITE)
        cx += w + 6

    # UTC clock strip
    y = 172
    cv.rectangle([MX, y, SIDE - MX, y + 16], fill=NAVY)
    paint(cv, (MX + 6, y + 3), "SUNDAY'S CLOCK, UTC", sans_b(9), GOLD)
    parts = []
    for t, label in CLOCK:
        parts.append("%s %s" % (t, label))
    clock_line = "  ·  ".join(parts)
    face = sans(9)
    tw = cv.textlength(clock_line, font=face)
    assert tw <= CW - 150, ("clock strip too wide", tw)
    paint(cv, (MX + 148, y + 3), clock_line, face, WHITE)

    # ---- lead story #1 ------------------------------------------------------
    y = 192
    num, kicker, head, deck, why, src, tag, region, lon, lat, kind = LEAD[0]
    SCENES[kind](cv, MX, y, CW, 52, num)
    y += 56
    paint(cv, (MX, y), "1  ·  " + kicker, sans_b(11), CRIMSON)
    chip_right(cv, SIDE - MX, y, "CLAIM")
    chip_right(cv, SIDE - MX - 54, y, tag)
    y += 16
    paint(cv, (MX, y), head, serif_b(25))
    y += 28
    rows = must_fit(cv, deck, sans(13), CW, 2, "lead deck")
    y = paint_lines(cv, MX, y, rows, sans(13), 16)
    rows = must_fit(cv, why, sans_b(10), CW, 1, "lead why")
    y = paint_lines(cv, MX, y + 2, rows, sans_b(10), 13, CRIMSON)
    paint(cv, (MX, y + 2), "Source: " + src, sans(9), MUTED)
    y += 14
    cv.line([(MX, y), (SIDE - MX, y)], fill=INK, width=1)

    # ---- row 2: stories 2-4 -------------------------------------------------
    y += 4
    card_w = (CW - 2 * 16) / 3.0
    row_bottom = y
    for k, item in enumerate(ROW):
        (num, kicker, head, deck, why, src, tag, region, lon, lat,
         kind) = item
        cx = MX + k * (card_w + 16)
        SCENES[kind](cv, cx, y, card_w, 48, num)
        cy = y + 52
        paint(cv, (cx, cy), "%d  ·  %s" % (num, kicker), sans_b(9), CRIMSON)
        cy += 14
        rows = must_fit(cv, head, serif_b(15), card_w, 2,
                        "card %d head" % num)
        cy = paint_lines(cv, cx, cy, rows, serif_b(15), 18)
        rows = must_fit(cv, deck, sans(10), card_w, 2, "card %d deck" % num)
        cy = paint_lines(cv, cx, cy + 2, rows, sans(10), 13)
        rows = must_fit(cv, why, sans_b(9), card_w, 1, "card %d why" % num)
        cy = paint_lines(cv, cx, cy + 2, rows, sans_b(9), 12, CRIMSON)
        paint(cv, (cx, cy + 2), "Source: " + src, sans(8), MUTED)
        chip_right(cv, cx + card_w, y + 52, tag)
        row_bottom = max(row_bottom, cy + 14)
        if k < 2:
            cv.line([(cx + card_w + 8, y), (cx + card_w + 8, row_bottom)],
                    fill=PALE, width=1)
    y = row_bottom
    cv.line([(MX, y), (SIDE - MX, y)], fill=INK, width=1)

    # ---- map + DATE CHECK ---------------------------------------------------
    y += 4
    paint(cv, (MX, y), "WHERE IT HAPPENED — PINS ARE STORIES 1–13",
          sans_b(11))
    map_x, map_y, map_w, map_h = MX, y + 16, 560, 124
    top_lat, bot_lat = 78.0, -56.0

    def project(lon_, lat_):
        return (map_x + (lon_ + 180.0) / 360.0 * map_w,
                map_y + (top_lat - lat_) / (top_lat - bot_lat) * map_h)

    cv.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                 fill=(238, 236, 228))
    for ring in LANDMASSES:
        pts = [project(lon_, lat_) for lon_, lat_ in ring]
        cv.polygon(pts, fill=LAND, outline=LANDLINE)
    pictured = LEAD + ROW + REST
    true_pos = [project(item[-3], item[-2]) for item in pictured]
    pos = [list(p) for p in true_pos]
    for _ in range(400):
        moved = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dx = pos[j][0] - pos[i][0]
                dy = pos[j][1] - pos[i][1]
                dist = math.hypot(dx, dy)
                if dist < 28.0:
                    if dist < 0.01:
                        dx, dy, dist = 1.0, 0.3, 1.044
                    push = (28.0 - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    pos[i][0] -= ux * push
                    pos[i][1] -= uy * push
                    pos[j][0] += ux * push
                    pos[j][1] += uy * push
                    moved = True
        for p in pos:
            p[0] = min(max(p[0], map_x + 10), map_x + map_w - 10)
            p[1] = min(max(p[1], map_y + 10), map_y + map_h - 10)
        if not moved:
            break
    min_pin = min(math.hypot(pos[j][0] - pos[i][0],
                             pos[j][1] - pos[i][1])
                  for i in range(len(pos)) for j in range(i + 1, len(pos)))
    for i, (px, py) in enumerate(pos):
        tx, ty = true_pos[i]
        if math.hypot(px - tx, py - ty) > 2:
            cv.line([(tx, ty), (px, py)], fill=MUTED, width=1)
            cv.ellipse([tx - 2.5, ty - 2.5, tx + 2.5, ty + 2.5], fill=MUTED)
        cv.ellipse([px - 8.5, py - 8.5, px + 8.5, py + 8.5], fill=CRIMSON)
        lab = str(i + 1)
        lf = sans_b(10)
        lw = cv.textlength(lab, font=lf)
        paint(cv, (px - lw / 2, py - 7), lab, lf, WHITE)

    # DATE CHECK box (right of the map)
    bx, bw = 612, SIDE - MX - 612
    by = y
    bh = 138
    cv.rectangle([bx, by, bx + bw, by + bh], outline=INK, width=2)
    paint(cv, (bx + 12, by + 8), "DATE CHECK", sans_b(15), CRIMSON)
    cv.line([(bx + 12, by + 30), (bx + bw - 12, by + 30)], fill=INK, width=1)
    cy = by + 38
    for para in CHECK:
        rows = must_fit(cv, para, sans(10), bw - 24, 4, "date check")
        cy = paint_lines(cv, bx + 12, cy, rows, sans(10), 14)
        cy += 6
    assert cy <= by + bh - 4, ("date check overflows box", cy, by + bh)
    y = map_y + map_h
    cv.line([(MX, y + 4), (SIDE - MX, y + 4)], fill=INK, width=1)

    # ---- numbered list, stories 5–13 ---------------------------------------
    y += 6
    cols = [REST[0:5], REST[5:9]]
    row_h = 34
    for ci, col in enumerate(cols):
        cx = MX + ci * (CW / 2 + 16)
        cw = CW / 2 - 16
        for ri, item in enumerate(col):
            (num, kicker, head, deck, src, tag, region, lon, lat,
             kind) = item
            ry = y + ri * row_h
            SCENES[kind](cv, cx, ry + 1, 54, 30, num)
            tx = cx + 60
            paint(cv, (tx, ry + 1), kicker, sans_b(9), CRIMSON)
            rows = must_fit(cv, head, serif_b(12), cw - 60 - 78, 1,
                            "list %d head" % num)
            paint(cv, (tx, ry + 11), rows[0], serif_b(12))
            rows = must_fit(cv, deck, sans(9), cw - 60, 1,
                            "list %d deck" % num)
            paint(cv, (tx, ry + 22), rows[0], sans(9), MUTED)
            chip_right(cv, cx + cw, ry + 1, tag)
    y += 5 * row_h + 2
    cv.line([(MX, y), (SIDE - MX, y)], fill=INK, width=1)

    # ---- ALSO list ----------------------------------------------------------
    y += 4
    paint(cv, (MX, y), "ALSO IN THE NEWS", sans_b(12))
    right = "22 MORE STORIES, ONE LINE EACH"
    paint(cv, (SIDE - MX - cv.textlength(right, font=sans_b(10)), y + 1),
          right, sans_b(10), MUTED)
    y += 14
    half = (CW - 24) / 2.0
    for idx, (num, line, region) in enumerate(MORE):
        ci = 0 if idx < 11 else 1
        ri = idx % 11
        cx = MX + ci * (half + 24)
        ry = y + ri * 9
        s = "%d. %s" % (num, line)
        rows = must_fit(cv, s, sans(9), half, 1, "also %d" % num)
        paint(cv, (cx, ry), rows[0], sans(9))
    y += 11 * 9 + 4
    cv.line([(MX, y), (SIDE - MX, y)], fill=INK, width=1)

    # ---- footer -------------------------------------------------------------
    y += 4
    chips = "  ·  ".join("%s %d" % (r, n) for r, n in REGIONS)
    s1 = ("Sources: Reuters, AFP, BBC, AP, The Hindu, Anadolu, Taiwan CEC, "
          "Washington Post, ATP, AAP, ABC.  " + chips + ".")
    rows = must_fit(cv, s1, sans(9), CW, 1, "footer sources")
    y = paint_lines(cv, MX, y, rows, sans(9), 11, MUTED)
    s2 = ("REPORTED = confirmed by a named outlet  ·  CLAIM = one side's "
          "account, unverified  ·  ONGOING = still developing  ·  "
          "FORECAST = scheduled.")
    rows = must_fit(cv, s2, sans(9), CW, 1, "footer legend")
    y = paint_lines(cv, MX, y, rows, sans(9), 11, MUTED)
    s3 = ("Drawn in code — no AI images, no photographs. Every story on "
          "this page was reported on Sunday 29 November 2026.")
    rows = must_fit(cv, s3, sans(9), CW, 1, "footer honesty")
    y = paint_lines(cv, MX, y, rows, sans(9), 11, MUTED)

    # bottom band (fills the page foot, like the top entries)
    y = 986
    cv.rectangle([0, y, SIDE, y + 26], fill=NAVY)
    band = "THE WORLD IN ONE DAY  ·  SUNDAY 29 NOVEMBER 2026  ·  ONE PAGE"
    bf = sans_b(11)
    paint(cv, ((SIDE - cv.textlength(band, font=bf)) / 2, y + 7), band,
          bf, GOLD)
    y += 26

    img.save(TARGET, format="PNG")
    size = os.path.getsize(TARGET)
    md5 = hashlib.md5(open(TARGET, "rb").read()).hexdigest()

    # --- validation ----------------------------------------------------------
    total = len(LEAD) + len(ROW) + len(REST) + len(MORE)
    assert total == 35, total
    assert sum(n for _, n in REGIONS) == 35, REGIONS
    assert size < 1048576, size
    assert img.size == (SIDE, SIDE)
    assert min_pin >= 27.5, ("pin separation", min_pin)
    bad = [t for t in ("SAT", "FRI", "THU")
           if any(t == w.strip(".,:;") for s in SPOKEN for w in s.split())]
    assert not bad, ("day tags", bad)
    assert y <= 1014, ("page overflow, final y", y)
    report = {
        "entry": TARGET,
        "bytes": size,
        "md5": md5,
        "stories": total,
        "min_pin_distance_px": round(min_pin, 1),
        "date_check_sentences": len(CHECK),
        "forbidden_day_tags": bad,
        "final_y": y,
    }
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    render()
