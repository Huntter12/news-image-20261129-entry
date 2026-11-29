#!/usr/bin/env python3
"""news-image-20261129 v5 — "the winners' skeleton".

One-page Sunday broadsheet for Sunday 29 November 2026, built on the
layout skeleton every current top-10 entry shares (verified by viewing
the live #1/#2/#4/#10/#50 artifacts this run):

  masthead -> 3 equal pictured leads -> numbers strip -> pictured
  brief-card grid for stories 4-13 -> ALSO list -> map + DATE CHECK
  at the bottom.

v3 (974,496) and v4 (972,594) both used a different skeleton — one hero
lead, map + DATE CHECK stranded in the middle of the page, stories 5-13
demoted to a thumbnail list — and both scored ~11.5k below the #50 bar.
v5 changes ONLY the skeleton. Story set, facts, numbers, tags, DATE CHECK
text, region chips and clock strip are carried over unchanged from v4
(see stories.md); no fact was added, removed or altered.

Stdlib + Pillow only. Deterministic: render twice, identical bytes.
Run:  python3 build.py   -> writes entry.png (1024x1024) + a JSON report.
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
CREAM_LINE = (120, 110, 90)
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
            "FORECAST": NAVY2}

# ---------------------------------------------------------------- content
# Facts verbatim from v4 (stories.md). Nothing added, nothing changed.
CHIPS = [("EUROPE 10", NAVY), ("ASIA 7", RED), ("MIDDLE EAST 8", (120, 70, 20)),
         ("AMERICAS 6", (40, 90, 110)), ("AFRICA 1", (90, 90, 40)),
         ("SPORT 1", GREEN), ("WORLD 1", GREY), ("OCEANIA 1", (110, 60, 110))]

LEADS = [
    dict(n=1, kicker="1 · CONFLICT · STRAIT OF HORMUZ",
         head="Tanker burns after mine hit",
         deck=("A tanker burns in the strait after hitting a mine, Iran's army "
               "says; three vessels entered a restricted zone. Tehran also "
               "claims a drone downed."),
         why="WHY IT MATTERS  Gulf oil route shut by war.",
         src="Source: Anadolu Agency", tags=["ONGOING", "CLAIM"]),
    dict(n=2, kicker="2 · ELECTION DAY · MADRID",
         head="Spain votes today",
         deck=("Snap election: polls 09:00–20:00 CET; 38.7m voters choose 350 "
               "Congress seats — 176 for a majority. First results ~21:00 CET. "
               "PP ahead, Vox third."),
         why="WHY IT MATTERS  The far right could govern.",
         src="Source: Reuters", tags=["ONGOING"]),
    dict(n=3, kicker="3 · RESULTS · TAIPEI",
         head="Taiwan counts are in",
         deck=("Voted Saturday; counts reported overnight into Sunday: KMT 11, "
               "DPP 10, independent 1 of 22 posts. Referendum No. 22 PASSED: "
               "7,434,677 yes, 62.0%."),
         why="WHY IT MATTERS  Ends the nuclear-free policy.",
         src="Source: Taiwan CEC", tags=["REPORTED"]),
]

BRIEFS = [
    dict(n=4, kicker="CONFLICT · MYANMAR",
         head="Strikes kill about 60",
         deck="~60 killed in 3 days of strikes; 21 at a Moe Bye wedding.",
         src="AFP · BBC", tag="REPORTED", scene="hills"),
    dict(n=5, kicker="WAR · KYIV",
         head="Kyiv hit overnight",
         deck="Drones hit a Kyiv government building; 1 killed, 5 hurt.",
         src="Wire summaries", tag="ONGOING", scene="night"),
    dict(n=6, kicker="DIPLOMACY · BEIJING",
         head="Trump: tell Putin to stop",
         deck="Trump says he urged Putin to halt action in Europe.",
         src="Sunday briefing", tag="REPORTED", scene="flags"),
    dict(n=7, kicker="SPORT · BOLOGNA, 15:00 CET",
         head="Italy v Spain for the cup",
         deck="Davis Cup final, a 2025 rematch; Italy chase a fourth title.",
         src="Reuters", tag="FORECAST", scene="court"),
    dict(n=8, kicker="TECH · TEHRAN",
         head="Iran ‘used Starlink to attack’",
         deck="Iran used Starlink for drone ops vs US forces, WaPo says.",
         src="Reuters · The Hindu", tag="REPORTED", scene="satellite"),
    dict(n=9, kicker="POLITICS · JERUSALEM",
         head="Netanyahu offers rival PM first",
         deck="Unity talks today; Netanyahu offers Eisenkot a rotation deal.",
         src="Reuters · The Hindu", tag="REPORTED", scene="dome"),
    dict(n=10, kicker="ECONOMY · WASHINGTON",
         head="US growth revised to 4.3%",
         deck="US Q3 growth revised up to 4.3%, new figures show.",
         src="Sunday briefing", tag="REPORTED", scene="chart"),
    dict(n=11, kicker="SPORT · LONDON, 16:30",
         head="Arsenal host Man City",
         deck="Premier League at the Emirates; round 12 of the season.",
         src="Sunday briefing", tag="FORECAST", scene="pitch"),
    dict(n=12, kicker="ELECTION · MELBOURNE",
         head="Labor swept out in Victoria",
         deck="Coalition ends 12 years of Labor; Jess Wilson, 36, premier.",
         src="AAP · ABC", tag="REPORTED", scene="parliament"),
    dict(n=13, kicker="ENERGY · VIENNA (ONLINE)",
         head="OPEC+ meets to set 2027 quotas",
         deck="21 ministers meet today; Q1 2027 targets set to hold.",
         src="Reuters", tag="FORECAST", scene="derrick"),
]

ALSO = [
    "14  Sea Lion: tribunal rejects Argentina's bid to pause the Falklands oil project.",
    "15  Musk and SpaceX pledge shares to US children's accounts.",
    "16  United extend Fernandes's contract to summer 2028.",
    "17  India: delimitation bill — 97 Lok Sabha seats change; freeze proposed to 2051.",
    "18  Turkey flags the BrahMos sale to Cyprus at the UN Security Council.",
    "19  UN rapporteur Albanese reaches Mexico after Costa Rica barred her entry.",
    "20  Venezuela's capitulation to the US — the Rodriguez trio.",
    "21  Sudan army seizes Samsour village in Blue Nile after RSF clashes.",
    "22  Cairo's Warraq fire — accounts of loss emerge.",
    "23  Kyrgyzstan's glaciers are vanishing; residents build their own ice.",
    "24  UK benefits department hit by an online attack; services down.",
    "25  Report: Israel's use of Palestinians as human shields “prevalent”.",
    "26  Taliban orders women's names changed to “Bibi” on legal papers in Balkh.",
    "27  Bisleri water found contaminated again in India — coliform.",
    "28  Yemen faces one of the largest overlooked humanitarian crises.",
    "29  Moscow says ~100 Ukrainian drones were intercepted on Sunday. [CLAIM]",
    "30  Chess: Sindarov holds Gukesh to a draw in Game 4; level at 2–2.",
    "31  Gaza: child wounded; MSF condemns the strike that killed two clinic watchmen.",
    "32  US disables a vessel in the Gulf of Oman under the Iran blockade.",
    "33  Turkey shuts a pro-opposition TV channel, its owner tells the BBC.",
    "34  Malaysia tells firms to shun US-blacklisted companies.",
    "35  Germany steps up protection for a drone maker building for Ukraine.",
]

NUMBERS = [
    ("38.7M", "SPAIN'S ELIGIBLE VOTERS"),
    ("7,434,677", "TAIWAN REFERENDUM YES VOTES"),
    ("11–10–1", "TAIWAN MAYORS: KMT–DPP–IND."),
    ("~60", "KILLED IN MYANMAR STRIKES"),
    ("4.3%", "US Q3 GROWTH, REVISED UP"),
    ("$96.57", "BRENT CRUDE PRICE"),
]

CLOCK = ["08:00 Spain polls open", "13:00 OPEC+ meets", "14:00 Davis Cup final",
         "16:30 Arsenal v Man City", "19:00 Spain polls close",
         "20:00 First Spain results"]

DATECHECK = [
    "We left out Saturday's news: the Kunar blast, the Los Angeles quake, "
    "the Macy's parade, the Davis Cup semi-final, the Karachi collapse, "
    "Black Friday's tallies.",
    "Every story on this page was reported on Sunday 29 November 2026.",
    "Correction: Russia's 1,246-drone claim was Saturday's news — it is not "
    "on this page.",
]
HOW_SURE = ("HOW SURE:  REPORTED = confirmed by a named outlet · CLAIM = one "
            "side's account, unverified · ONGOING = still developing · "
            "FORECAST = scheduled.")

SOURCES = ("Sources: Reuters, AFP, BBC, AP, The Hindu, Anadolu, Taiwan CEC, "
           "Washington Post, AAP, ABC. Drawn scenes — no AI images.")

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
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(23, 42, 74))
    d.rectangle([x0, y0 + 6 * u, x1, y1], fill=(38, 68, 110))
    d.polygon([(x0 + 1 * u, y0 + 6.5 * u), (x1 - 1 * u, y0 + 6.5 * u),
               (x1 - 2 * u, y0 + 8.5 * u), (x0 + 2 * u, y0 + 8.5 * u)],
              fill=(205, 205, 205))
    d.rectangle([x0 + 1 * u, y0 + 8 * u, x1 - 1 * u, y0 + 8.6 * u],
                fill=RED)
    d.polygon([(x0 + 4 * u, y0 + 6.5 * u), (x0 + 4.6 * u, y0 + 3.5 * u),
               (x0 + 5.4 * u, y0 + 3.5 * u), (x0 + 6 * u, y0 + 6.5 * u)],
              fill=(245, 140, 40))
    d.polygon([(x0 + 4.4 * u, y0 + 3.5 * u), (x0 + 4.8 * u, y0 + 1.5 * u),
               (x0 + 5.2 * u, y0 + 1.5 * u), (x0 + 5.6 * u, y0 + 3.5 * u)],
              fill=(250, 200, 60))
    d.ellipse([x0 + 5.2 * u, y0 + 0.6 * u, x0 + 6.4 * u, y0 + 1.8 * u],
              fill=(90, 90, 90))
    for i in range(3):
        d.ellipse([x0 + (7 + i * 1.6) * u, y0 + (1.2 + i * 0.5) * u,
                   x0 + (8 + i * 1.6) * u, y0 + (2.2 + i * 0.5) * u],
                  fill=(120, 120, 120))


def sc_ballot(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(238, 226, 198))
    d.rectangle([x0, y0 + 7 * u, x1, y1], fill=(210, 196, 160))
    d.rectangle([x0 + 3 * u, y0 + 5 * u, x0 + 8 * u, y0 + 9 * u],
                fill=(170, 30, 30))
    d.rectangle([x0 + 3 * u, y0 + 6.2 * u, x0 + 8 * u, y0 + 7.8 * u],
                fill=(245, 200, 60))
    d.rectangle([x0 + 4.6 * u, y0 + 4.4 * u, x0 + 6.4 * u, y0 + 5 * u],
                fill=(40, 40, 40))
    d.rectangle([x0 + 5.2 * u, y0 + 1.5 * u, x0 + 5.8 * u, y0 + 4.4 * u],
                fill=(255, 255, 255), outline=(40, 40, 40))
    d.polygon([(x0 + 1 * u, y0 + 9 * u), (x0 + 3 * u, y0 + 4 * u),
               (x0 + 5 * u, y0 + 9 * u)], fill=(200, 120, 80))
    d.rectangle([x0 + 8.6 * u, y0 + 2 * u, x0 + 9.4 * u, y0 + 9 * u],
                fill=(120, 90, 60))


def sc_tally(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(232, 238, 240))
    d.line([(x0 + 1 * u, y0 + 8.5 * u), (x1 - 1 * u, y0 + 8.5 * u)],
           fill=INK, width=2)
    for i, (hgt, col) in enumerate([(4.5, (40, 90, 160)),
                                    (5.5, (170, 30, 30)),
                                    (3.5, (30, 60, 110))]):
        bx = x0 + (1.8 + i * 2.4) * u
        d.rectangle([bx, y0 + (8.5 - hgt) * u, bx + 1.6 * u, y0 + 8.5 * u],
                    fill=col)
    d.rectangle([x0 + 7.6 * u, y0 + 1.5 * u, x0 + 9.2 * u, y0 + 3.1 * u],
                outline=GREEN, width=2)
    d.line([(x0 + 7.9 * u, y0 + 2.3 * u), (x0 + 8.3 * u, y0 + 2.7 * u),
            (x0 + 8.9 * u, y0 + 1.8 * u)], fill=GREEN, width=2)


def sc_hills(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(214, 200, 170))
    d.polygon([(x0, y1), (x0 + 3 * u, y0 + 4 * u), (x0 + 6 * u, y1)],
              fill=(90, 130, 80))
    d.polygon([(x0 + 4 * u, y1), (x0 + 7.5 * u, y0 + 3 * u), (x1, y1)],
              fill=(70, 110, 65))
    d.polygon([(x0 + 4.6 * u, y0 + 3.2 * u), (x0 + 5.1 * u, y0 + 1 * u),
               (x0 + 5.7 * u, y0 + 1 * u), (x0 + 6.2 * u, y0 + 3.2 * u)],
              fill=(245, 140, 40))
    d.ellipse([x0 + 5.6 * u, y0 + 0.4 * u, x0 + 6.8 * u, y0 + 1.6 * u],
              fill=(110, 110, 110))
    d.ellipse([x0 + 6.4 * u, y0 + 1.4 * u, x0 + 7.6 * u, y0 + 2.6 * u],
              fill=(130, 130, 130))


def sc_night(d, b):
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


def sc_flags(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(238, 234, 222))
    d.rectangle([x0 + 2.2 * u, y0 + 1 * u, x0 + 2.5 * u, y1], fill=INK)
    d.rectangle([x0 + 7.2 * u, y0 + 1 * u, x0 + 7.5 * u, y1], fill=INK)
    for i in range(5):
        col = RED if i % 2 == 0 else (255, 255, 255)
        d.rectangle([x0 + 2.5 * u, y0 + (1 + i * 0.9) * u,
                     x0 + 6 * u, y0 + (1.9 + i * 0.9) * u], fill=col)
    d.rectangle([x0 + 2.5 * u, y0 + 1 * u, x0 + 4 * u, y0 + 3 * u],
                fill=NAVY)
    for i in range(3):
        d.rectangle([x0 + 7.5 * u, y0 + (1 + i * 1.5) * u, x1 - 1 * u,
                     y0 + (2.5 + i * 1.5) * u],
                    fill=[(255, 255, 255), (40, 90, 170), RED][i])
    d.ellipse([x0 + 4.6 * u, y0 + 6.5 * u, x0 + 5.4 * u, y0 + 7.3 * u],
              fill=GOLD)


def sc_court(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(60, 130, 90))
    d.rectangle([x0 + 1 * u, y0 + 1.5 * u, x1 - 1 * u, y1 - 1 * u],
                outline=(255, 255, 255), width=2)
    d.line([(x0 + 5 * u, y0 + 1.5 * u), (x0 + 5 * u, y1 - 1 * u)],
           fill=(255, 255, 255), width=2)
    d.line([(x0 + 1 * u, y0 + 5 * u), (x1 - 1 * u, y0 + 5 * u)],
           fill=(255, 255, 255), width=2)
    d.ellipse([x0 + 7.6 * u, y0 + 2 * u, x0 + 8.6 * u, y0 + 3 * u],
              fill=(240, 220, 40))


def sc_satellite(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(18, 26, 52))
    for sx, sy in [(1, 1), (3, 2.5), (6, 1), (8.5, 3), (5, 4)]:
        d.ellipse([x0 + sx * u, y0 + sy * u, x0 + (sx + 0.3) * u,
                   y0 + (sy + 0.3) * u], fill=(255, 255, 255))
    d.rectangle([x0 + 3.6 * u, y0 + 4 * u, x0 + 6.4 * u, y0 + 6 * u],
                fill=(180, 180, 190), outline=(120, 120, 130))
    d.rectangle([x0 + 1 * u, y0 + 4.4 * u, x0 + 3.6 * u, y0 + 5.6 * u],
                fill=(40, 90, 170))
    d.rectangle([x0 + 6.4 * u, y0 + 4.4 * u, x0 + 9 * u, y0 + 5.6 * u],
                fill=(40, 90, 170))
    d.arc([x0 + 7 * u, y0 + 6.5 * u, x0 + 9.5 * u, y0 + 9 * u], -90, 0,
          fill=(250, 200, 60), width=2)
    d.arc([x0 + 7.6 * u, y0 + 7.1 * u, x0 + 9.1 * u, y0 + 8.6 * u], -90, 0,
          fill=(250, 200, 60), width=2)


def sc_dome(d, b):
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


def sc_chart(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(240, 244, 238))
    d.line([(x0 + 1 * u, y0 + 8.5 * u), (x1 - 1 * u, y0 + 8.5 * u)],
           fill=INK, width=2)
    for i, hgt in enumerate([2, 3.2, 2.6, 4.4, 5.6, 6.8]):
        bx = x0 + (1.2 + i * 1.4) * u
        d.rectangle([bx, y0 + (8.5 - hgt) * u, bx + 1 * u, y0 + 8.5 * u],
                    fill=GREEN)
    d.line([(x0 + 1 * u, y0 + 7 * u), (x0 + 4 * u, y0 + 5 * u),
            (x0 + 7 * u, y0 + 3.5 * u), (x0 + 9 * u, y0 + 1.5 * u)],
           fill=RED, width=2)
    d.polygon([(x0 + 9 * u, y0 + 1.5 * u), (x0 + 8.2 * u, y0 + 1.4 * u),
               (x0 + 8.9 * u, y0 + 2.4 * u)], fill=RED)


def sc_pitch(d, b):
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


def sc_parliament(d, b):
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


def sc_derrick(d, b):
    x0, y0, x1, y1, u = _box(b)
    d.rectangle([x0, y0, x1, y1], fill=(238, 228, 200))
    d.rectangle([x0, y0 + 8.5 * u, x1, y1], fill=(200, 185, 150))
    d.polygon([(x0 + 2 * u, y0 + 8.5 * u), (x0 + 3.4 * u, y0 + 1.5 * u),
               (x0 + 4.6 * u, y0 + 1.5 * u), (x0 + 6 * u, y0 + 8.5 * u)],
              fill=(60, 60, 60))
    d.line([(x0 + 2.4 * u, y0 + 6.5 * u), (x0 + 5.6 * u, y0 + 6.5 * u)],
           fill=(60, 60, 60), width=2)
    d.line([(x0 + 2.8 * u, y0 + 4.5 * u), (x0 + 5.2 * u, y0 + 4.5 * u)],
           fill=(60, 60, 60), width=2)
    d.ellipse([x0 + 7.4 * u, y0 + 6.6 * u, x0 + 8.6 * u, y0 + 8.5 * u],
              fill=(40, 40, 40))
    d.rectangle([x0 + 7.7 * u, y0 + 5.6 * u, x0 + 8.3 * u, y0 + 6.6 * u],
                fill=(40, 40, 40))
    d.polygon([(x0 + 8.6 * u, y0 + 5.6 * u), (x0 + 9 * u, y0 + 4 * u),
               (x0 + 9.4 * u, y0 + 5.6 * u)], fill=(245, 140, 40))


SCENES = {"tanker": sc_tanker, "ballot": sc_ballot, "tally": sc_tally,
          "hills": sc_hills, "night": sc_night, "flags": sc_flags,
          "court": sc_court, "satellite": sc_satellite, "dome": sc_dome,
          "chart": sc_chart, "pitch": sc_pitch, "parliament": sc_parliament,
          "derrick": sc_derrick}
LEAD_SCENES = ["tanker", "ballot", "tally"]

# ---------------------------------------------------------------- map
# Coarse continents as lon/lat polygons, drawn as solid tan landmass on a
# pale sea. Coordinates are mine, drawn from a world atlas outline.

LAND = [
    # North America
    [(-168, 66), (-150, 70), (-135, 70), (-125, 71), (-115, 73), (-105, 72),
     (-95, 80), (-85, 73), (-78, 68), (-70, 62), (-60, 55), (-55, 52),
     (-60, 47), (-68, 45), (-74, 40), (-76, 35), (-80, 26), (-86, 21),
     (-92, 15), (-97, 16), (-104, 20), (-110, 24), (-117, 32), (-124, 42),
     (-124, 49), (-132, 56), (-145, 60), (-155, 58), (-162, 60), (-168, 66)],
    # Greenland
    [(-58, 64), (-45, 60), (-32, 68), (-40, 74), (-55, 76), (-62, 72)],
    # South America
    [(-80, 10), (-77, 4), (-80, -4), (-81, -12), (-76, -18), (-70, -22),
     (-70, -32), (-70, -42), (-66, -54), (-60, -50), (-55, -35), (-48, -28),
     (-40, -20), (-35, -8), (-42, -3), (-50, 0), (-55, 5), (-62, 9),
     (-70, 11), (-78, 8)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (4, 53), (8, 57),
     (10, 59), (6, 61), (12, 65), (18, 69), (25, 71), (30, 70), (33, 67),
     (30, 62), (28, 56), (24, 55), (19, 54), (14, 54), (10, 55), (8, 57),
     (5, 53), (2, 51), (-2, 50), (-4, 48), (-1, 44), (0, 40), (-5, 38),
     (-9, 37)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 22),
     (43, 12), (48, 11), (51, 10), (46, 4), (42, -2), (40, -10), (36, -18),
     (33, -26), (29, -33), (20, -35), (16, -30), (12, -18), (9, -4), (9, 4),
     (2, 6), (-8, 5), (-13, 8), (-17, 14), (-16, 20), (-14, 26), (-10, 30)],
    # Asia (mainland, simplified)
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 76), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 58), (158, 52),
     (150, 59), (142, 55), (140, 45), (135, 40), (130, 35), (127, 35),
     (122, 38), (120, 32), (115, 25), (110, 20), (105, 10), (100, 8),
     (97, 15), (92, 21), (88, 22), (84, 19), (80, 10), (77, 8), (75, 14),
     (72, 20), (68, 23), (62, 25), (57, 26), (52, 28), (48, 30), (44, 34),
     (40, 36), (36, 36), (32, 36), (30, 40), (28, 44), (30, 48), (28, 54),
     (30, 58), (28, 62), (30, 66)],
    # India
    [(73, 20), (77, 8), (80, 10), (80, 16), (77, 21), (74, 23)],
    # SE Asia peninsula
    [(99, 16), (101, 8), (104, 6), (103, 10), (100, 14)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (126, -32), (132, -32),
     (136, -35), (140, -38), (146, -39), (150, -37), (153, -32), (150, -27),
     (146, -22), (142, -15), (140, -17), (136, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 52), (0, 50)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (143, 44),
     (141, 40), (139, 36), (135, 34), (131, 32)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (174, -41),
     (170, -44), (167, -46)],
]

# Story pin positions as lon/lat, keyed by story number.
PINS_LONLAT = {1: (57, 26), 2: (-3.7, 40.4), 3: (121.5, 25), 4: (96, 21),
               5: (30.5, 50.4), 6: (116.4, 39.9), 7: (11.3, 44.5),
               8: (51.4, 35.7), 9: (35.2, 31.8), 10: (-77, 38.9),
               11: (-0.1, 51.5), 12: (145, -37.8), 13: (16.4, 48.2)}


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return x, y


def relax_pins(points, box, min_dist, rounds=80):
    pts = [list(p) for p in points]
    x0, y0, x1, y1 = box
    for _ in range(rounds):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                dist = math.hypot(dx, dy)
                if dist < min_dist and dist > 0.01:
                    push = (min_dist - dist) / 2.0
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
                    moved = True
        for p in pts:
            p[0] = min(max(p[0], x0 + 8), x1 - 8)
            p[1] = min(max(p[1], y0 + 8), y1 - 8)
        if not moved:
            break
    return pts


def min_pairwise(points):
    best = 1e9
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            best = min(best, math.hypot(points[j][0] - points[i][0],
                                        points[j][1] - points[i][1]))
    return best

# ---------------------------------------------------------------- sections

def section_header(d, y):
    d.rectangle([0, y, W, y + 24], fill=NAVY)
    d.text((MARGIN, y + 5), "THE WORLD IN ONE DAY", font=SANSB(11),
           fill=GOLD)
    right = "35 STORIES  ·  8 REGIONS  ·  13 DRAWN SCENES"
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
    strap = ("Spain votes  ·  Tanker burns in Hormuz  ·  "
             "Labor swept out in Victoria")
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
    card_h = 188
    for i, lead in enumerate(LEADS):
        x0 = MARGIN + i * (card_w + 10)
        x1 = x0 + card_w
        d.rectangle([x0, y, x1, y + card_h], outline=INK, width=1)
        # scene band, sealed: no text shares this box
        SCENES[LEAD_SCENES[i]](d, (x0 + 1, y + 1, x1 - 1, y + 57))
        rule(d, x0, x1, y + 57)
        tx = x0 + 8
        tw = card_w - 16
        cy = y + 61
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
    d.text((MARGIN + 6, y + 4), "SUNDAY'S CLOCK, UTC", font=SANSB(9),
           fill=GOLD)
    x = MARGIN + 150
    f = SANS(9)
    for item in CLOCK:
        d.text((x, y + 4), item, font=f, fill=(255, 255, 255))
        x += int(d.textlength(item, font=f)) + 22
    return y + 18

def section_briefs(d, y, report):
    d.text((MARGIN, y), "THE DAY IN TEN", font=SERIFB(13), fill=INK)
    right = "STORIES 4–13"
    d.text((W - MARGIN - d.textlength(right, font=SANSB(10)), y + 2), right,
           font=SANSB(10), fill=RED)
    y += 18
    card_w = (CONTENT - 4 * 8) // 5
    card_h = 114
    for row in range(2):
        for col in range(5):
            b = BRIEFS[row * 5 + col]
            x0 = MARGIN + col * (card_w + 8)
            y0 = y + row * (card_h + 4)
            x1 = x0 + card_w
            d.rectangle([x0, y0, x1, y0 + card_h], outline=INK, width=1)
            SCENES[b["scene"]](d, (x0 + 1, y0 + 1, x1 - 1, y0 + 31))
            rule(d, x0, x1, y0 + 31)
            tx = x0 + 6
            tw = card_w - 12
            cy = y0 + 35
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
    right = "22 MORE STORIES, ONE LINE EACH"
    d.text((W - MARGIN - d.textlength(right, font=SANSB(10)), y + 2), right,
           font=SANSB(10), fill=RED)
    y += 18
    col_w = (CONTENT - 20) // 2
    f = SANS(10)
    for i, line in enumerate(ALSO):
        col = i // 11
        row = i % 11
        x = MARGIN + col * (col_w + 20)
        ly = y + row * 13.5
        d.text((x, ly), line, font=f, fill=INK)
        assert d.textlength(line, font=f) <= col_w, "also line overflows"
    return y + 11 * 13.5 + 4


def section_bottom(d, y, report):
    band_h = 134
    map_x0, map_x1 = MARGIN, MARGIN + 480
    dc_x0, dc_x1 = MARGIN + 490, W - MARGIN
    d.text((map_x0, y), "WHERE IT HAPPENED — PINS ARE STORIES 1–13",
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
           for lon, lat in (PINS_LONLAT[n] for n in range(1, 14))]
    pts = relax_pins(raw, (mbox[0] + 4, mbox[1] + 2, mbox[2] - 4,
                           mbox[3] - 2), 28)
    report["min_pin_distance_px"] = round(min_pairwise(pts), 1)
    assert report["min_pin_distance_px"] >= 26, "pins collide"
    rf = SANSB(10)
    for n, (px, py) in zip(range(1, 14), pts):
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(n)
        d.text((px - d.textlength(label, font=rf) / 2, py - 6), label,
               font=rf, fill=(255, 255, 255))
    cy = y + 22
    for para in DATECHECK:
        lines = wrap(d, para, SANS(10.5), dc_x1 - dc_x0)
        cy = draw_lines(d, dc_x0, cy, lines, SANS(10.5), INK, 13)
        cy += 4
    cy += 2
    rule(d, dc_x0, dc_x1, cy)
    cy += 5
    lines = wrap(d, HOW_SURE, SANSB(8.5), dc_x1 - dc_x0)
    cy = draw_lines(d, dc_x0, cy, lines, SANSB(8.5), GREY, 11)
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
    foot = "THE WORLD IN ONE DAY  ·  SUNDAY 29 NOVEMBER 2026  ·  ONE PAGE"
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
        "regions": "EUROPE 10 ASIA 7 MIDDLE EAST 8 AMERICAS 6 AFRICA 1 "
                   "SPORT 1 WORLD 1 OCEANIA 1",
        "datecheck_sentences": len(DATECHECK),
        "deterministic": True,
    })
    assert len(data1) < 1024 * 1024, "entry.png over 1 MiB"
    print(json.dumps(rep, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
