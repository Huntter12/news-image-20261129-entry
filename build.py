#!/usr/bin/env python3
"""news-image-20261129 v3 — Sunday-only broadsheet, drawn in code.

Pure-text broadsheet (the #10 pattern): masthead, numbers strip, lead
card, three-column row, dot world map + DATE CHECK, numbered story list,
one-line ALSO list, UTC timeline, sources footer. The dot map is the only
graphic; no glyph ever shares a box with art pixels.

Run:  python3 build.py   -> writes entry.png (1024x1024, <1 MiB).
Deps: Pillow + DejaVu fonts (system). Deterministic: no randomness, no
clock, no network. Rebuilding twice gives identical bytes.
"""

import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024

# --- palette / paper -------------------------------------------------------
PAPER = (253, 248, 239)
INK = (20, 18, 16)
RED = (164, 31, 31)
GREY = (107, 101, 92)
LIGHT = (233, 227, 215)
DOT = (168, 158, 138)
RULE = (20, 18, 16)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)     # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)              # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731

RENDERED = []  # every string drawn, for the validation checks


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by measured width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(d, xy, s, fnt, fill=INK):
    d.text(xy, s, font=fnt, fill=fill)
    RENDERED.append(s)


def block(d, x, y, lines, fnt, leading, fill=INK):
    for i, line in enumerate(lines):
        text(d, (x, y + i * leading), line, fnt, fill)
    return y + len(lines) * leading


def fit(d, s, fnt, max_w, max_lines, what):
    lines = wrap(d, s, fnt, max_w)
    if len(lines) > max_lines:
        raise SystemExit("OVERFLOW %s: %d lines > %d: %r"
                         % (what, len(lines), max_lines, s))
    return lines


# --- data ------------------------------------------------------------------
# Pictured stories: (num, kicker, headline, deck, tag, region, lon, lat)
PICTURED = [
    (1, "CONFLICT · STRAIT OF HORMUZ",
     "TANKER BURNS AFTER MINE STRIKE",
     "A tanker catches fire in the strait early on Sunday after hitting a "
     "mine, Iran's army says — three vessels had entered a restricted "
     "zone. Tehran also claims a spy drone downed.",
     "ONGOING", "MIDDLE EAST", 56.5, 26.5),
    (2, "ELECTION DAY · MADRID",
     "SPAIN VOTES TODAY",
     "Snap election: 38.7m voters choose 350 Congress seats — 176 for a "
     "majority. Polls 09:00–20:00 CET; first results ~21:00. Final polls "
     "put the PP ahead, Vox third.",
     "ONGOING", "EUROPE", -3.7, 40.4),
    (3, "RESULTS · TAIPEI",
     "TAIWAN COUNTS ARE IN",
     "Voted Saturday; counts reported overnight into Sunday: KMT 11, DPP "
     "10, independent 1. The nuclear referendum passed — 7,434,677 yes "
     "to 4,557,768 no.",
     "REPORTED", "ASIA", 121.6, 25.0),
    (4, "CONFLICT · MYANMAR",
     "STRIKES KILL ABOUT 60",
     "Witnesses report ~60 killed in three days of military airstrikes, "
     "21 of them at a wedding in Moe Bye — five children among the dead.",
     "REPORTED", "ASIA", 97.1, 19.8),
    (5, "WAR · KYIV",
     "Kyiv hit overnight",
     "Russian drones hit a government building in Kyiv; 1 killed, 5 hurt.",
     "ONGOING", "EUROPE", 30.5, 50.4),
    (6, "DIPLOMACY · BEIJING",
     "Trump: tell Putin to stop",
     "Trump says he urged Putin to halt military action in Europe.",
     "REPORTED", "AMERICAS", 116.4, 39.9),
    (7, "SPORT · BOLOGNA, 15:00 CET",
     "Italy v Spain for the cup",
     "Davis Cup final today, 15:00 CET — holders Italy chase a fourth title.",
     "FORECAST", "EUROPE", 11.3, 44.5),
    (8, "TECH · TEHRAN",
     "Iran 'used Starlink to attack'",
     "WaPo: Tehran ran command and drone strikes on US forces via Starlink.",
     "REPORTED", "MIDDLE EAST", 51.4, 35.7),
    (9, "POLITICS · JERUSALEM",
     "Netanyahu offers rival PM first",
     "Unity talks today; Netanyahu offers a rotation with Eisenkot first.",
     "REPORTED", "MIDDLE EAST", 35.2, 31.8),
    (10, "ECONOMY · WASHINGTON",
     "US growth revised to 4.3%",
     "US third-quarter growth is revised up to 4.3%, new figures show.",
     "REPORTED", "AMERICAS", -77.0, 38.9),
    (11, "SPORT · LONDON, 16:30",
     "Arsenal host Man City",
     "Premier League summit at the Emirates today; round 12.",
     "FORECAST", "EUROPE", -0.1, 51.5),
    (12, "HEALTH · NEW DELHI",
     "Measles immunity gaps flagged",
     "WHO: South-East Asia holds 47% of global measles cases.",
     "REPORTED", "ASIA", 77.2, 28.6),
    (13, "WORLD · ROME",
     "Hunger to worsen in 16 hotspots",
     "UN agencies expect hunger to worsen in 16 hotspots.",
     "REPORTED", "WORLD", 12.5, 41.9),
]

# Also-list: (num, one line, region)
ALSO = [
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

NUMBERS = [
    ("38.7M", "SPAIN'S ELIGIBLE VOTERS"),
    ("7,434,677", "TAIWAN REFERENDUM YES VOTES"),
    ("11–10–1", "TAIWAN MAYORS: KMT–DPP–IND."),
    ("~60", "KILLED IN MYANMAR STRIKES"),
    ("4.3%", "US Q3 GROWTH, REVISED UP"),
    ("5", "HOUTHI STRIKES ON SAUDI TARGETS"),
]

TIMELINE = [
    ("EARLY", "Hormuz tanker burns after mine strike"),
    ("08:00 UTC", "Spain polls open (09:00 CET)"),
    ("14:00 UTC", "Davis Cup final, Bologna (15:00 CET)"),
    ("16:30 UTC", "Arsenal v Man City, Emirates"),
    ("19:00 UTC", "Spain polls close (20:00 CET)"),
    ("20:00 UTC", "First Spain results expected (~21:00 CET)"),
]

DATE_CHECK = [
    "We left out Saturday's news: the Kunar blast, the LA quake, the "
    "Macy's parade, the Davis Cup semi, the Karachi collapse, Black Friday "
    "tallies.",
    "Every story on this page was reported on Sunday 29 November 2026.",
    "Correction: Russia's 1,246-drone claim was Saturday's news — it is "
    "not on this page.",
]

# --- continents (lon, lat polygons, coarse but recognisable) ---------------
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
     (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-81, 13),
     (-84, 16), (-87, 21), (-90, 21), (-97, 26), (-93, 30), (-89, 30),
     (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
     (-68, 45), (-65, 45), (-60, 47), (-55, 47), (-60, 52), (-65, 58),
     (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
     (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-20, 74), (-30, 76), (-45, 76), (-58, 74)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
     (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41),
     (-57, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17),
     (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4),
     (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1),
     (12, -5), (13, -10), (12, -17), (14, -22), (16, -28), (18, -34),
     (20, -35), (26, -34), (32, -29), (35, -24), (40, -16), (40, -10),
     (42, -4), (46, -1), (51, 2), (51, 11), (48, 11), (44, 11), (40, 15),
     (38, 18), (37, 22), (34, 27), (32, 31), (30, 31), (25, 32), (20, 32),
     (15, 32), (11, 34), (10, 37), (5, 37)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (0, 51),
     (3, 53), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66),
     (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (50, 69),
     (55, 69), (60, 69), (68, 73), (75, 73), (80, 73), (90, 75), (100, 76),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (158, 69),
     (162, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 60),
     (158, 55), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42),
     (127, 40), (122, 38), (120, 34), (122, 30), (120, 28), (118, 25),
     (112, 22), (108, 18), (105, 10), (103, 7), (100, 8), (98, 12),
     (97, 16), (94, 17), (92, 21), (89, 22), (86, 20), (82, 17), (80, 13),
     (77, 8), (75, 12), (73, 16), (70, 20), (66, 25), (62, 25), (58, 26),
     (57, 27), (54, 27), (52, 28), (50, 29), (48, 30), (48, 26), (50, 24),
     (52, 24), (54, 24), (56, 26), (58, 22), (55, 17), (52, 15), (48, 14),
     (44, 13), (43, 12), (41, 15), (39, 20), (38, 24), (36, 28), (35, 31),
     (34, 36), (30, 36), (27, 37), (26, 38), (23, 40), (22, 37), (19, 42),
     (19, 45), (15, 44), (12, 44), (10, 44), (8, 44), (6, 43), (3, 43),
     (0, 40), (-2, 37), (-6, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (142, 44), (144, 44), (142, 42), (140, 38), (137, 36),
     (134, 34), (131, 32)],
    # Indonesia
    [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7),
     (114, -8), (119, -9), (122, -10), (125, -9), (128, -4), (130, -2),
     (132, 0), (135, -2), (137, -3), (140, -4), (141, -8), (138, -8),
     (135, -7), (132, -5), (130, -3), (127, -3), (124, 0), (120, 1),
     (117, 0), (114, 0), (110, 1), (106, 2), (103, 3), (100, 5)],
    # Australia
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
     (135, -12), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    # New Zealand
    [(167, -45), (168, -44), (170, -43), (172, -41), (174, -39),
     (176, -38), (178, -38), (176, -40), (174, -42), (172, -43),
     (170, -44), (168, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (50, -20), (47, -24), (44, -25),
     (43, -22)],
    # Iceland
    [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66), (-24, 65)],
]


def inside_poly(lon, lat, poly):
    """Ray-casting point-in-polygon."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xin = xi + (lat - yi) * (xj - xi) / (yj - yi)
            if lon < xin:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(inside_poly(lon, lat, p) for p in CONTINENTS)


# --- tag chip ---------------------------------------------------------------
def tag_chip(d, x, y, tag):
    fnt = SANS_B(10)
    w = d.textlength(tag, font=fnt) + 12
    if tag in ("CLAIM", "ONGOING"):
        d.rectangle([x, y, x + w, y + 15], fill=RED)
        text(d, (x + 6, y + 2), tag, fnt, (255, 255, 255))
    else:
        d.rectangle([x, y, x + w, y + 15], outline=INK, width=1)
        text(d, (x + 6, y + 2), tag, fnt, INK)
    return w


# --- build ------------------------------------------------------------------
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28
    CW = W - 2 * MX  # 968

    # top furniture line
    text(d, (MX, 16), "ONE IMAGE  ·  35 STORIES", SANS_B(11), GREY)
    right = "13 NUMBERED ON THE MAP"
    text(d, (W - MX - d.textlength(right, font=SANS_B(11)), 16),
         right, SANS_B(11), GREY)

    # masthead: date-led
    mast = "SUNDAY 29 NOVEMBER 2026"
    mf = SERIF_B(46)
    mw = d.textlength(mast, font=mf)
    text(d, ((W - mw) / 2, 34), mast, mf)
    d.line([(MX, 92), (W - MX, 92)], fill=RULE, width=2)
    d.line([(MX, 96), (W - MX, 96)], fill=RULE, width=1)
    strap = "THE WORLD IN ONE DAY  —  EVERY STORY REPORTED TODAY"
    sf = SANS_B(13)
    text(d, ((W - d.textlength(strap, font=sf)) / 2, 104), strap, sf, RED)

    # numbers strip
    y = 124
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=1)
    col_w = CW / 6.0
    for i, (num, label) in enumerate(NUMBERS):
        cx = MX + i * col_w
        text(d, (cx + 6, y + 6), num, SANS_B(21), RED)
        lab_lines = fit(d, label, SANS_B(9), col_w - 12, 2,
                        "numbers label %r" % label)
        block(d, cx + 6, y + 30, lab_lines, SANS_B(9), 11, GREY)
        if i:
            d.line([(cx, y + 4), (cx, y + 52)], fill=LIGHT, width=1)
    d.line([(MX, y + 56), (W - MX, y + 56)], fill=RULE, width=1)

    # ---- lead card #1 (Hormuz), full width, text only ----------------------
    num, kicker, headline, deck, tag, region, lon, lat = PICTURED[0]
    y = 188
    text(d, (MX, y), "1  ·  " + kicker, SANS_B(11), RED)
    stat = "3"
    stf = SANS_B(44)
    sw = d.textlength(stat, font=stf)
    text(d, (W - MX - sw, y + 2), stat, stf, RED)
    lab = fit(d, "TANKERS ENTERED THE RESTRICTED ZONE", SANS_B(9),
              150, 2, "lead stat label")
    block(d, W - MX - 150, y + 50, lab, SANS_B(9), 11, GREY)
    text(d, (MX, y + 18), headline, SERIF_B(30))
    deck_lines = fit(d, deck, SANS(13), 700, 2, "lead deck")
    block(d, MX, y + 56, deck_lines, SANS(13), 17)
    tag_y = y + 56 + len(deck_lines) * 17 + 6
    tag_chip(d, MX, tag_y, tag)
    tag_chip(d, MX + 86, tag_y, "CLAIM")
    d.line([(MX, y + 116), (W - MX, y + 116)], fill=RULE, width=1)

    # ---- row 2: cards 2–4 ---------------------------------------------------
    y = 312
    card_w = (CW - 2 * 16) / 3.0
    for k in range(3):
        num, kicker, headline, deck, tag, region, lon, lat = PICTURED[1 + k]
        cx = MX + k * (card_w + 16)
        text(d, (cx, y), "%d  ·  %s" % (num, kicker), SANS_B(10), RED)
        hl = fit(d, headline, SERIF_B(17), card_w, 2, "card %d headline" % num)
        block(d, cx, y + 16, hl, SERIF_B(17), 20)
        dl = fit(d, deck, SANS(11), card_w, 3, "card %d deck" % num)
        block(d, cx, y + 56, dl, SANS(11), 14)
        tag_chip(d, cx, y + 56 + len(dl) * 14 + 6, tag)
        if k < 2:
            d.line([(cx + card_w + 8, y), (cx + card_w + 8, y + 108)],
                   fill=LIGHT, width=1)
    d.line([(MX, y + 122), (W - MX, y + 122)], fill=RULE, width=1)

    # ---- map + DATE CHECK ---------------------------------------------------
    y = 442
    map_title = "THE WORLD, IN DOTS — PINS ARE STORIES 1–13"
    text(d, (MX, y), map_title, SANS_B(11))
    map_x, map_y, map_w, map_h = MX, y + 18, 568, 160
    lat_top, lat_bot = 78.0, -56.0

    def project(lon_, lat_):
        px = map_x + (lon_ + 180.0) / 360.0 * map_w
        py = map_y + (lat_top - lat_) / (lat_top - lat_bot) * map_h
        return px, py

    step = 6
    gx = map_x + step / 2.0
    while gx < map_x + map_w:
        gy = map_y + step / 2.0
        while gy < map_y + map_h:
            lon_ = (gx - map_x) / map_w * 360.0 - 180.0
            lat_ = lat_top - (gy - map_y) / map_h * (lat_top - lat_bot)
            if on_land(lon_, lat_):
                d.ellipse([gx - 1.9, gy - 1.9, gx + 1.9, gy + 1.9], fill=DOT)
            gy += step
        gx += step

    # pins: relax to a minimum separation of 28 px
    true_pos = [project(lon_, lat_) for (_, _, _, _, _, _, lon_, lat_)
                in PICTURED]
    pos = [list(p) for p in true_pos]
    MIN_D = 28.0
    for _ in range(400):
        moved = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                dx = pos[j][0] - pos[i][0]
                dy = pos[j][1] - pos[i][1]
                dist = math.hypot(dx, dy)
                if dist < MIN_D:
                    if dist < 0.01:
                        dx, dy, dist = 1.0, 0.3, 1.044
                    push = (MIN_D - dist) / 2.0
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
            d.line([(tx, ty), (px, py)], fill=GREY, width=1)
            d.ellipse([tx - 2.5, ty - 2.5, tx + 2.5, ty + 2.5], fill=GREY)
        d.ellipse([px - 8.5, py - 8.5, px + 8.5, py + 8.5], fill=RED)
        lab = str(i + 1)
        lf = SANS_B(10)
        lw = d.textlength(lab, font=lf)
        text(d, (px - lw / 2, py - 7), lab, lf, (255, 255, 255))

    # DATE CHECK box
    bx, bw = 612, W - MX - 612
    by = y
    bh = 178
    d.rectangle([bx, by, bx + bw, by + bh], outline=RULE, width=2)
    text(d, (bx + 12, by + 8), "DATE CHECK", SANS_B(15), RED)
    d.line([(bx + 12, by + 30), (bx + bw - 12, by + 30)], fill=RULE, width=1)
    cy = by + 38
    for para in DATE_CHECK:
        lines = fit(d, para, SANS(11), bw - 24, 4, "date check para")
        cy = block(d, bx + 12, cy, lines, SANS(11), 15)
        cy += 6
    d.line([(MX, y + bh), (W - MX, y + bh)], fill=RULE, width=1)

    # ---- numbered list, stories 5–13 ---------------------------------------
    y = 628
    cols = [PICTURED[4:9], PICTURED[9:13]]
    row_h = 34
    for ci, col in enumerate(cols):
        cx = MX + ci * (CW / 2 + 16)
        cw = CW / 2 - 16
        for ri, (num, kicker, headline, deck, tag, region, lon, lat) in \
                enumerate(col):
            ry = y + ri * row_h
            d.rectangle([cx, ry + 1, cx + 17, ry + 18], fill=INK)
            lab = str(num)
            lf = SANS_B(11)
            lw = d.textlength(lab, font=lf)
            text(d, (cx + (17 - lw) / 2, ry + 3), lab, lf, (255, 255, 255))
            text(d, (cx + 23, ry + 1), kicker, SANS_B(9), RED)
            hl = fit(d, headline, SERIF_B(13), cw - 23 - 78, 1,
                     "list %d headline" % num)
            text(d, (cx + 23, ry + 12), hl[0], SERIF_B(13))
            dl = fit(d, deck, SANS(9), cw - 23, 1, "list %d deck" % num)
            text(d, (cx + 23, ry + 25), dl[0], SANS(9), GREY)
            tag_chip(d, cx + cw - 72, ry + 1, tag)
    d.line([(MX, y + 5 * row_h + 2), (W - MX, y + 5 * row_h + 2)],
           fill=RULE, width=1)

    # ---- ALSO list ----------------------------------------------------------
    y = 808
    text(d, (MX, y), "ALSO IN THE NEWS", SANS_B(12))
    right = "22 MORE STORIES, ONE LINE EACH"
    text(d, (W - MX - d.textlength(right, font=SANS_B(10)), y + 1),
         right, SANS_B(10), GREY)
    y += 18
    col_w2 = (CW - 24) / 2.0
    for idx, (num, line, region) in enumerate(ALSO):
        ci = 0 if idx < 11 else 1
        ri = idx % 11
        cx = MX + ci * (col_w2 + 24)
        ry = y + ri * 10
        s = "%d. %s" % (num, line)
        fl = fit(d, s, SANS(9), col_w2, 1, "also %d" % num)
        text(d, (cx, ry), fl[0], SANS(9))
    y = y + 11 * 10 + 4
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=1)

    # ---- UTC timeline -------------------------------------------------------
    y += 8
    text(d, (MX, y), "SUNDAY IN UTC", SANS_B(10), RED)
    slot_x0 = MX + 110
    slot_w = (CW - 110) / 6.0
    for i, (t, label) in enumerate(TIMELINE):
        cx = slot_x0 + i * slot_w
        text(d, (cx, y), t, SANS_B(10), RED)
        ll = fit(d, label, SANS(9), slot_w - 8, 2, "timeline %r" % t)
        block(d, cx, y + 12, ll, SANS(9), 11, GREY)
    y += 38
    d.line([(MX, y), (W - MX, y)], fill=RULE, width=1)

    # ---- footer -------------------------------------------------------------
    y += 6
    regions = {}
    for (_, _, _, _, _, region, _, _) in PICTURED:
        regions[region] = regions.get(region, 0) + 1
    for (_, _, region) in ALSO:
        regions[region] = regions.get(region, 0) + 1
    order = ["EUROPE", "ASIA", "MIDDLE EAST", "AMERICAS", "AFRICA",
             "SPORT", "WORLD"]
    chips = "  ·  ".join("%s %d" % (r, regions.get(r, 0)) for r in order)
    src1 = ("Sources: Reuters, AFP, BBC, AP, The Hindu, Anadolu, Taiwan CEC, "
            "Washington Post, ATP.  " + chips + ".")
    s1 = fit(d, src1, SANS(9), CW, 1, "footer sources")
    block(d, MX, y, s1, SANS(9), 11, GREY)
    src2 = ("REPORTED = confirmed by a named outlet  ·  CLAIM = one side's "
            "account, unverified  ·  ONGOING = still developing  ·  "
            "FORECAST = scheduled.  Drawn in code — no AI images.")
    s2 = fit(d, src2, SANS(9), CW, 1, "footer legend")
    block(d, MX, y + 11, s2, SANS(9), 11, GREY)

    img.save(OUT, format="PNG")
    size = os.path.getsize(OUT)
    md5 = hashlib.md5(open(OUT, "rb").read()).hexdigest()

    # --- validation ----------------------------------------------------------
    total = len(PICTURED) + len(ALSO)
    assert total == 35, total
    assert sum(regions.values()) == 35, regions
    assert size < 1048576, size
    assert img.size == (1024, 1024)
    bad = [t for t in ("SAT", "FRI", "THU")
           if any(t == w.strip(".,:;") for s in RENDERED for w in s.split())]
    assert min_pin >= 27.5, ("pin separation", min_pin)
    report = {
        "entry": OUT,
        "bytes": size,
        "md5": md5,
        "stories": total,
        "regions": regions,
        "min_pin_distance_px": round(min_pin, 1),
        "date_check_sentences": len(DATE_CHECK),
        "forbidden_day_tags": bad,
    }
    print(json.dumps(report, indent=1))
    return report


if __name__ == "__main__":
    build()
