#!/usr/bin/env python3
"""Fresh renderer for THE SUNDAY GLOBE — news-image-20261129 v1.
Draws a dense pictured newspaper front page (1024x1024) with Pillow.
Written fresh in this session from the prose spec; no prior code reused.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (176, 30, 36)
BLUE = (29, 78, 137)
GREY = (90, 86, 76)
LIGHT = (233, 227, 210)
RULE = (120, 114, 98)

FD = "/usr/share/fonts/truetype/dejavu/"

def serif(size, bold=False):
    return ImageFont.truetype(FD + ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"), size)

def sans(size, bold=False):
    return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), size)

def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_lines(draw, lines, x, y, font, fill=INK, lh=None, align="left", width=None):
    lh = lh or int(font.size * 1.22)
    for ln in lines:
        xx = x
        if align == "center" and width is not None:
            xx = x + (width - draw.textlength(ln, font=font)) // 2
        draw.text((xx, y), ln, font=font, fill=fill)
        y += lh
    return y

def chip(draw, x, y, label, fill, fg=(255, 255, 255)):
    f = sans(8, True)
    tw = draw.textlength(label, font=f)
    draw.rounded_rectangle([x, y, x + tw + 10, y + 13], radius=6, fill=fill)
    draw.text((x + 5, y + 2), label, font=f, fill=fg)
    return x + tw + 10

def tagline(draw, x, y, day, status, source, width):
    """Day tag + status chip + source, all on one line."""
    f = sans(8, True)
    col = {"CONFIRMED": (27, 120, 60), "REPORTED": (176, 120, 20),
           "CLAIM": (176, 30, 36), "CLAIMED": (176, 30, 36),
           "OFFICIAL": (29, 78, 137)}.get(status, GREY)
    x = chip(draw, x, y, day, INK)
    x = chip(draw, x + 3, y, status, col)
    draw.text((x + 5, y + 2), source, font=sans(8), fill=GREY)
    return y + 15

# ---------------------------------------------------------------- scenes
def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 238, 200))
    # Spanish flag bands
    d.rectangle([x, y, x + w, y + 14], fill=(170, 21, 27))
    d.rectangle([x, y + 14, x + w, y + 30], fill=(241, 191, 0))
    d.rectangle([x, y + 30, x + w, y + 44], fill=(170, 21, 27))
    # ballot box
    bx, by = x + w // 2 - 52, y + 52
    d.rectangle([bx, by, bx + 104, by + 52], fill=(250, 250, 245), outline=INK, width=2)
    d.rectangle([bx - 8, by - 10, bx + 112, by], fill=RED)
    d.rectangle([bx + 42, by - 22, bx + 62, by - 10], fill=(255, 255, 255), outline=INK, width=1)
    # hemicycle seat dots, two small arcs flanking the ballot box
    import math as _m
    for cx in (x + 46, x + w - 46):
        cy = y + h - 4
        for ri, r in enumerate((16, 24, 32)):
            c = (RED, BLUE, (176, 120, 20))[ri]
            for ang in (30, 60, 90, 120, 150):
                px = cx + r * _m.cos(_m.radians(ang))
                py = cy - r * _m.sin(_m.radians(ang))
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=c)

def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 244))
    # cooling tower
    tx = x + w - 66
    d.polygon([(tx, y + 12), (tx + 44, y + 12), (tx + 36, y + h - 4), (tx + 8, y + h - 4)],
              fill=(235, 235, 230), outline=INK)
    d.ellipse([tx + 4, y + 4, tx + 40, y + 16], fill=(200, 200, 195), outline=INK)
    for i in range(3):
        d.ellipse([tx + 14 + i * 6, y + 22 + i * 14, tx + 20 + i * 6, y + 28 + i * 14], fill=(255, 255, 255))
    # ballot paper
    d.rectangle([x + 14, y + 14, x + 92, y + h - 14], fill=(255, 255, 255), outline=INK, width=2)
    d.text((x + 22, y + 20), "YES 62%", font=sans(11, True), fill=RED)
    d.rectangle([x + 22, y + 40, x + 40, y + 58], outline=INK, width=2)
    d.line([x + 24, y + 49, x + 30, y + 56, x + 38, y + 42], fill=RED, width=3)
    d.text((x + 46, y + 42), "No. 22", font=sans(9, True), fill=INK)
    d.line([x + 22, y + 66, x + 84, y + 66], fill=GREY, width=1)
    d.line([x + 22, y + 76, x + 84, y + 76], fill=GREY, width=1)

def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 22, 38))
    for i in range(4):  # floodlights
        lx = x + 18 + i * 46
        d.line([lx, y + 4, lx, y + 16], fill=(255, 240, 180), width=2)
        d.ellipse([lx - 5, y + 14, lx + 5, y + 24], fill=(255, 244, 190))
    # track
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(52, 52, 58))
    d.line([x, y + h - 22, x + w, y + h - 22], fill=(255, 255, 255), width=1)
    # F1 car silhouette
    cx, cy = x + w // 2, y + h - 30
    d.polygon([(cx - 78, cy + 4), (cx - 78, cy - 8), (cx - 60, cy - 10), (cx - 40, cy - 16),
               (cx + 10, cy - 18), (cx + 46, cy - 12), (cx + 74, cy - 8), (cx + 78, cy + 2),
               (cx + 60, cy + 6), (cx - 60, cy + 6)], fill=(0, 180, 180))
    d.polygon([(cx - 78, cy - 8), (cx - 88, cy - 22), (cx - 80, cy - 22), (cx - 70, cy - 10)], fill=(0, 150, 150))
    d.ellipse([cx - 58, cy - 4, cx - 34, cy + 10], fill=INK)
    d.ellipse([cx + 34, cy - 4, cx + 58, cy + 10], fill=INK)
    d.ellipse([cx - 52, cy - 1, cx - 40, cy + 7], fill=(180, 180, 180))
    d.ellipse([cx + 40, cy - 1, cx + 52, cy + 7], fill=(180, 180, 180))
    d.text((x + 10, y + 30), "1:21.695", font=sans(12, True), fill=(255, 255, 255))

def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 205))
    # seismograph
    d.rectangle([x + 8, y + 8, x + w - 8, y + 46], fill=(255, 255, 255), outline=INK, width=1)
    pts = []
    import math
    for i in range(0, w - 16):
        amp = 2 if i < 60 else (16 if 60 <= i < 90 else 3)
        pts.append((x + 8 + i, y + 27 + int(amp * math.sin(i * 0.55))))
    d.line(pts, fill=RED, width=2)
    d.text((x + 12, y + 12), "M 5.0", font=sans(12, True), fill=INK)
    # cracked street
    d.rectangle([x, y + 52, x + w, y + h], fill=(110, 108, 100))
    d.line([x + 20, y + 52, x + 60, y + 78, x + 40, y + h], fill=(40, 38, 34), width=3)
    d.line([x + 60, y + 78, x + 110, y + 66], fill=(40, 38, 34), width=2)
    d.line([x + 130, y + 52, x + 150, y + 80, x + 170, y + h], fill=(40, 38, 34), width=3)

def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(34, 120, 60))
    for i in range(4):
        d.line([x, y + 12 + i * 12, x + w, y + 12 + i * 12], fill=(60, 150, 84), width=6)
    # scoreboard
    d.rectangle([x + w // 2 - 52, y + 8, x + w // 2 + 52, y + 34], fill=INK)
    d.text((x + w // 2 - 46, y + 12), "BRE 4-0 MUN", font=sans(11, True), fill=(255, 220, 60))
    # ball, bottom-right corner, clear of the scoreboard
    cx, cy = x + w - 24, y + h - 16
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 255, 255), outline=INK, width=2)
    d.polygon([(cx, cy - 5), (cx + 5, cy - 1), (cx + 3, cy + 5), (cx - 3, cy + 5), (cx - 5, cy - 1)], fill=INK)

def scene_macys(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 235))
    # skyline
    for i, bh in enumerate((34, 52, 40, 60, 30)):
        bx = x + 10 + i * 36
        d.rectangle([bx, y + h - bh, bx + 28, y + h], fill=(70, 80, 100))
    # balloon
    cx, cy = x + w // 2, y + 34
    d.ellipse([cx - 52, cy - 16, cx + 52, cy + 16], fill=RED, outline=INK, width=2)
    d.polygon([(cx - 52, cy), (cx - 62, cy + 26), (cx - 44, cy + 10)], fill=RED, outline=INK)
    d.polygon([(cx + 52, cy), (cx + 62, cy + 26), (cx + 44, cy + 10)], fill=RED, outline=INK)
    d.ellipse([cx - 30, cy - 10, cx - 14, cy + 2], fill=(255, 255, 255))
    d.line([cx - 30, cy + 16, cx - 24, cy + 44], fill=GREY, width=1)
    d.line([cx + 30, cy + 16, cx + 24, cy + 44], fill=GREY, width=1)
    d.text((x + 8, y + 6), "100th PARADE", font=sans(9, True), fill=INK)

def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 190))
    # school building
    d.rectangle([x + 20, y + 22, x + w - 20, y + h - 6], fill=(250, 244, 224), outline=INK, width=2)
    d.polygon([(x + 14, y + 22), (x + w // 2, y + 6), (x + w - 14, y + 22)], fill=(150, 60, 50))
    d.rectangle([x + w // 2 - 12, y + h - 24, x + w // 2 + 12, y + h - 6], fill=(120, 90, 60), outline=INK)
    if h >= 56:
        for wx in (x + 34, x + w - 52):
            d.rectangle([wx, y + 32, wx + 18, y + 46], fill=(168, 205, 235), outline=INK)
    # rescue cross flag
    d.line([x + w - 26, y + 10, x + w - 26, y + 30], fill=INK, width=2)
    d.rectangle([x + w - 26, y + 10, x + w - 8, y + 22], fill=(255, 255, 255), outline=RED)
    d.rectangle([x + w - 20, y + 13, x + w - 16, y + 19], fill=RED)
    d.rectangle([x + w - 22, y + 15, x + w - 14, y + 17], fill=RED)

def scene_israel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 222, 240))
    # Knesset dome
    d.rectangle([x + 20, y + 30, x + w - 20, y + h - 4], fill=(240, 236, 224), outline=INK, width=2)
    d.pieslice([x + w // 2 - 26, y + 8, x + w // 2 + 26, y + 40], 180, 360, fill=(120, 140, 170), outline=INK)
    for i in range(5):
        d.rectangle([x + 34 + i * 26, y + 36, x + 46 + i * 26, y + h - 4], fill=(200, 196, 184), outline=INK)
    # table with two figures
    d.rectangle([x + w // 2 - 40, y + h - 22, x + w // 2 + 40, y + h - 14], fill=(120, 80, 50))
    d.ellipse([x + w // 2 - 52, y + h - 34, x + w // 2 - 38, y + h - 20], fill=INK)
    d.ellipse([x + w // 2 + 38, y + h - 34, x + w // 2 + 52, y + h - 20], fill=INK)

def scene_davis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 110, 180))
    d.rectangle([x + 10, y + 10, x + w - 10, y + h - 10], fill=(90, 160, 90), outline=(255, 255, 255), width=2)
    d.line([x + w // 2, y + 10, x + w // 2, y + h - 10], fill=(255, 255, 255), width=2)
    d.line([x + 10, y + (h // 2), x + w - 10, y + (h // 2)], fill=(255, 255, 255), width=2)
    # trophy
    tx, ty = x + w // 2 - 12, y + h // 2 - 18
    d.polygon([(tx, ty), (tx + 24, ty), (tx + 20, ty + 18), (tx + 4, ty + 18)], fill=(240, 200, 40), outline=INK)
    d.rectangle([tx + 8, ty + 18, tx + 16, ty + 26], fill=(240, 200, 40), outline=INK)
    d.arc([tx - 8, ty + 2, tx + 4, ty + 14], 90, 270, fill=(240, 200, 40), width=3)
    d.arc([tx + 20, ty + 2, tx + 32, ty + 14], 270, 90, fill=(240, 200, 40), width=3)
    # ball
    d.ellipse([x + 22, y + 16, x + 34, y + 28], fill=(220, 230, 60), outline=INK)

def scene_gulf(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 90))
    # sea
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(20, 90, 130))
    for i in range(5):
        d.arc([x + i * 40, y + h - 30, x + i * 40 + 34, y + h - 14], 0, 180, fill=(140, 200, 230), width=2)
    # tanker
    d.rectangle([x + 22, y + h - 58, x + w - 22, y + h - 34], fill=(120, 40, 30), outline=INK)
    d.rectangle([x + w - 52, y + h - 78, x + w - 26, y + h - 58], fill=(240, 240, 235), outline=INK)
    # flames
    fx = x + 52
    for dx, fh, c in ((0, 26, (255, 140, 0)), (12, 34, (255, 200, 0)), (24, 22, (255, 100, 0))):
        d.polygon([(fx + dx, y + h - 58), (fx + dx + 8, y + h - 58 - fh),
                   (fx + dx + 16, y + h - 58)], fill=c)
    d.ellipse([x + 30, y + 8, x + 44, y + 22], fill=(255, 220, 120))
    d.text((x + 10, y + h - 20), "GULF OF OMAN", font=sans(8, True), fill=(255, 255, 255))

def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 200))
    # rising chart
    pts = [(x + 12, y + h - 18), (x + 50, y + h - 40), (x + 88, y + h - 30),
           (x + 126, y + h - 52), (x + w - 14, y + 14)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + w - 14, y + 14), (x + w - 26, y + 16), (x + w - 16, y + 26)], fill=RED)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    # shopping bags (headline already carries the $13.1bn figure)
    for bx, c in ((x + 18, BLUE), (x + 52, RED)):
        d.polygon([(bx, y + h - 34), (bx + 30, y + h - 34), (bx + 34, y + h - 8), (bx - 4, y + h - 8)], fill=c)
        d.arc([bx + 8, y + h - 40, bx + 22, y + h - 28], 180, 360, fill=INK, width=2)

def scene_myanmar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 58, 70))
    d.ellipse([x + w - 44, y + 8, x + w - 16, y + 36], fill=(230, 220, 180))
    # monastery roof tiers
    for i, (ry, rw) in enumerate(((int(h * 0.32), 150), (int(h * 0.48), 120), (int(h * 0.64), 90))):
        d.polygon([(x + w // 2 - rw // 2, y + ry), (x + w // 2 + rw // 2, y + ry),
                   (x + w // 2 + rw // 2 - 12, y + ry + 8), (x + w // 2 - rw // 2 + 12, y + ry + 8)],
                  fill=(150, 50, 40), outline=(220, 180, 80))
    d.rectangle([x + w // 2 - 26, y + int(h * 0.78), x + w // 2 + 26, y + h - 4], fill=(200, 170, 120), outline=INK)
    d.rectangle([x + w // 2 - 8, y + int(h * 0.82), x + w // 2 + 8, y + h - 4], fill=(90, 60, 30))
    d.text((x + 10, y + h - 16), "MAGWAY", font=sans(8, True), fill=(220, 220, 210))

def scene_france(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 242))
    # Eiffel tower
    cx = x + 52
    d.polygon([(cx - 30, y + h - 4), (cx - 6, y + 10), (cx + 6, y + 10), (cx + 30, y + h - 4)],
              outline=INK, width=2)
    d.line([cx - 22, y + h - 26, cx + 22, y + h - 26], fill=INK, width=2)
    d.line([cx - 12, y + h - 52, cx + 12, y + h - 52], fill=INK, width=2)
    d.line([cx, y + 10, cx, y + 2], fill=INK, width=2)
    # falling chart
    pts = [(x + 96, y + 14), (x + 126, y + 30), (x + 156, y + 26), (x + 186, y + 48)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + 186, y + 48), (x + 176, y + 44), (x + 184, y + 58)], fill=RED)
    d.text((x + 100, y + 56), "GDP -0.2%", font=sans(10, True), fill=RED)

# ---------------------------------------------------------------- data
# (headline, deck, day, status, source, region, scene_fn)
PICTURED = [
    ("SPAIN VOTES TODAY",
     "Snap election: 38.7m voters pick all 350 Congress seats. PP ~30% leads PSOE ~29%; PP+Vox projected 190-200 seats.",
     "SUN", "CONFIRMED", "Reuters / El Pais", "EUROPE", scene_spain),
    ("TAIWAN RESULTS IN",
     "KMT 11 of 22 posts, DPP 10; nuclear referendum passes: 7.43m yes (62%). Chiang Wan-an re-elected in Taipei.",
     "SAT/SUN", "CONFIRMED", "CEC Taiwan", "ASIA-PACIFIC", scene_taiwan),
    ("RUSSELL ON POLE IN QATAR",
     "George Russell takes pole, 1:21.695, 0.128s ahead of champion Antonelli. Mercedes lock out the front row.",
     "SUN", "CONFIRMED", "FIA / Formula 1", "SPORT", scene_f1),
    ("LA QUAKE: MAGNITUDE 5.0",
     "Biggest LA-area quake since 2014, felt by 15.8m people. 40+ aftershocks incl. M4.5; no major damage.",
     "SAT", "CONFIRMED", "USGS / CNN", "AMERICAS", scene_quake),
    ("BRENTFORD 4-0 MAN UTD",
     "First Brentford win at Old Trafford since 1937. Wilson 2, Ajer, Schade. United 19th; Pochettino 10 days in.",
     "SAT", "CONFIRMED", "Reuters", "EUROPE", scene_football),
    ("MACY'S 100TH PARADE",
     "The centenary parade marches after its first weather postponement: 100 balloons, a record, and 1,000 clowns.",
     "SAT", "CONFIRMED", "AP", "AMERICAS", scene_macys),
    ("KUNAR BLAST KILLS 10",
     "Explosion beside a school in Asadabad: 10 dead, 110 hurt, most children aged 10-14. A depot blamed.",
     "SAT", "CONFIRMED", "AP / CNN", "ASIA-PACIFIC", scene_kunar),
    ("ISRAEL UNITY TALK",
     "Netanyahu offers rival Eisenkot the premiership first in a rotation deal. Talks stuck; they meet again today.",
     "SUN", "REPORTED", "BBC / NYT", "MIDDLE EAST", scene_israel),
    ("DAVIS CUP FINAL TODAY",
     "Spain beat Great Britain 2-0 in the semi: Jodar d. Norrie 6-2 7-5; Alcaraz d. Fery 6-2 6-1. Final today.",
     "SAT/SUN", "CONFIRMED", "Davis Cup", "SPORT", scene_davis),
    ("GULF TANKERS BURN",
     "Two tankers explode after hitting suspected sea mines near Khasab; US disables ship Pacific Archer in the Gulf.",
     "THU", "REPORTED", "Reuters / CENTCOM", "MIDDLE EAST", scene_gulf),
    ("BLACK FRIDAY: $13.1BN",
     "US online sales hit a record $13.1bn, +11.1%, beating Adobe's $12.9bn forecast.",
     "SAT", "CONFIRMED", "Adobe / Reuters", "AMERICAS", scene_blackfriday),
    ("MYANMAR SCHOOL STRIKE",
     "Strike on a school and monastery compound in Sinbaungwe, Magway: 30+ killed, incl. an infant and children.",
     "THU/SAT", "REPORTED", "Reuters / NUG", "ASIA-PACIFIC", scene_myanmar),
    ("FRANCE IN RECESSION",
     "Technical recession: Q3 GDP -0.2%, Q2 revised negative; first since 2020. Deficit worsens to 5.6% of GDP.",
     "FRI", "CONFIRMED", "Le Monde / INSEE", "EUROPE", scene_france),
]

# (place, headline, day, status, source, region)
BRIEFS = [
    ("NEW ZEALAND", "Coalition 65 of 130 seats, one short; Opportunity Party (7) is kingmaker", "FRI", "CONFIRMED", "WSJ", "ASIA-PACIFIC"),
    ("KUWAIT", "Two Italian technicians killed by debris from intercepted drones blamed on Iran", "THU", "CONFIRMED", "CNN", "MIDDLE EAST"),
    ("GAZA", "Funerals for two MSF watchmen killed outside a clinic; 17 MSF staff now killed", "SAT", "REPORTED", "MSF", "MIDDLE EAST"),
    ("UKRAINE", "Zelensky: sea-drone sinking of corvette Merkury done without EU coordination", "FRI", "REPORTED", "Kyiv", "UKRAINE"),
    ("VICTORIA", "Labor loses after 12 years; Jacinta Wilson first elected female premier", "SAT", "CONFIRMED", "ABC / Reuters", "ASIA-PACIFIC"),
    ("RIYADH", "Cruise missile aimed at Riyadh downed 04:27 UTC; Sanaa strikes wound 13-15", "SAT", "REPORTED", "SPA / Reuters", "MIDDLE EAST"),
    ("CRETE", "~1,000 migrants rescued in a dozen-plus operations off Crete and Gavdos", "SAT", "CONFIRMED", "Reuters", "EUROPE"),
    ("PERU", "Army helicopter crashes in the VRAEM: 8 dead, pilot sole survivor", "FRI", "REPORTED", "BBC / AFP", "AMERICAS"),
    ("FALKLANDS", "Tribunal rules 18-3 against Argentina; Sea Lion oil project proceeds", "SAT", "OFFICIAL", "UN News", "EUROPE"),
    ("UGANDA", "First mRNA Ebola vaccine trial launches: 224 volunteers, Bundibugyo strain", "FRI", "OFFICIAL", "Reuters", "AFRICA"),
    ("DRONE NIGHT", "Russia claims 1,246 drones downed in one night; Ukraine says 162 launched", "SAT", "CLAIM", "Reuters / AP", "UKRAINE"),
    ("CHESS", "World championship, Geneva: Gukesh vs Sindarov 2-2 after a fourth straight draw", "SAT", "REPORTED", "FIDE", "EUROPE"),
    ("CRICKET", "2nd Test, Christchurch: NZ 356 all out; India 116/6; Akash Deep 5 wickets", "SAT", "REPORTED", "ESPNcricinfo", "ASIA-PACIFIC"),
    ("USWNT", "USA qualify for the 2027 Women's World Cup, 8-0 vs El Salvador", "SAT", "REPORTED", "US Soccer", "AMERICAS"),
    ("HOCKEY", "India beat China 3-1 in the Women's Asian Champions Trophy final", "SAT", "REPORTED", "FIH", "ASIA-PACIFIC"),
    ("MLS", "Columbus Crew eliminate Inter Miami 1-0; Vancouver sweep Real Salt Lake 2-0", "SAT", "REPORTED", "MLS", "AMERICAS"),
    ("FOOTBALL", "Real Madrid lose 1-2 to Alaves; Atletico 3-2 Elche; Inter 4-0 Genoa", "SAT", "REPORTED", "La Liga", "EUROPE"),
    ("INDIA", "Delimitation bill: 97 Lok Sabha seats change; freeze proposed to 2051", "SAT", "REPORTED", "NDTV", "ASIA-PACIFIC"),
    ("BRITAIN", "UK net migration falls to its lowest since 1997", "SAT", "REPORTED", "ONS", "EUROPE"),
    ("SPACE", "ESA's Hera photographs the crater NASA's DART made on asteroid Dimorphos", "SAT", "REPORTED", "ESA", "TECH"),
    ("CLOUD ONE", "Hackers breach the US Air Force's flagship Cloud One platform", "FRI", "REPORTED", "Reuters", "TECH"),
    ("FRANCE OUTLOOK", "S&P cuts France's credit outlook", "SAT", "REPORTED", "S&P", "EUROPE"),
    ("ALBANIA", "Protests in Tirana", "SAT", "REPORTED", "Reuters", "EUROPE"),
    ("IBIZA", "Oil spill off Ibiza", "SAT", "REPORTED", "Reuters", "EUROPE"),
    ("EUROPE", "EU agrees defence budget", "SAT", "REPORTED", "EU Council", "EUROPE"),
    ("TECH", "OpenAI countersues Apple", "SAT", "REPORTED", "Reuters", "TECH"),
    ("TECH", "Google-SpaceX deal", "SAT", "REPORTED", "Reuters", "TECH"),
]

NUMBERS = [
    ("38.7M", "Spain voters today"),
    ("190-200", "PP+Vox projected seats"),
    ("7.43M", "Taiwan yes votes"),
    ("5.0", "LA quake magnitude"),
    ("4-0", "Brentford at Old Trafford"),
    ("1,246", "drones claimed downed"),
    ("$13.1bn", "Black Friday online sales"),
    ("100", "Macy's balloons, a record"),
]

TIMELINE = [
    ("04:27 SAT", "Riyadh intercept"),
    ("05:30 SAT", "Kunar blast"),
    ("13:30 SAT", "Macy's steps off"),
    ("15:00 SAT", "Brentford kick off"),
    ("16:14 SAT", "Taiwan counts done"),
    ("17:30 SAT", "LA quake"),
    ("08:00 SUN", "Spain polls open"),
    ("16:00 SUN", "Qatar GP lights out"),
]

# lon, lat for the 13 pictured stories
PINS = [(-8, 36), (121, 23.5), (51.5, 25.3), (-118, 34), (-2, 54),
        (-74, 40.7), (71, 35), (35, 31.8), (14, 43), (56.2, 26.2),
        (-95, 38), (95, 21), (4, 49)]
PIN_NAMES = ["Spain", "Taiwan", "Qatar GP", "LA", "Brentford", "NYC", "Kunar",
             "Israel", "Bologna", "Gulf", "USA", "Myanmar", "Paris"]

# land as (lon0, lat0, lon1, lat1) boxes, coarse continent shapes
LAND = [
    (-168, 66, -140, 71), (-140, 60, -120, 70), (-125, 48, -66, 60),
    (-120, 32, -95, 49), (-100, 25, -80, 32), (-95, 15, -80, 25),
    (-80, 8, -60, 12), (-75, -5, -35, 10), (-70, -35, -40, -5),
    (-20, 36, 10, 43), (-10, 43, 30, 60), (5, 55, 30, 70),
    (20, 36, 45, 60), (30, 60, 60, 70), (40, 45, 60, 55),
    (60, 50, 135, 70), (100, 60, 180, 70), (135, 42, 160, 60),
    (60, 20, 100, 50), (75, 8, 90, 35), (95, 5, 105, 28),
    (100, 0, 120, 20), (120, 20, 145, 45), (130, 30, 145, 45),
    (113, -35, 150, -12), (145, -40, 153, -12),
    (10, 35, 35, 42), (20, 5, 35, 35), (10, -5, 30, 5),
    (10, -35, 30, -15), (30, -10, 42, 0), (35, -35, 50, -18),
    (-18, 5, -10, 15), (35, 27, 60, 42), (43, 12, 60, 30),
    (55, 24, 60, 28), (95, 15, 100, 25),
]

# ---------------------------------------------------------------- layout
def panel(d, x, y, w, h, fill=(255, 255, 255)):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=INK, width=1)

def story_panel(d, x, y, w, h, story, idx, art_h):
    head, deck, day, status, source, region, fn = story
    panel(d, x, y, w, h)
    fn(d, x + 1, y + 1, w - 2, art_h)
    d.rectangle([x, y + art_h + 1, x + w, y + art_h + 1], fill=RULE)
    ty = y + art_h + 6
    # pin number badge
    d.ellipse([x + 5, ty, x + 19, ty + 14], fill=RED)
    num = str(idx + 1)
    tw = d.textlength(num, font=sans(8, True))
    d.text((x + 12 - tw / 2, ty + 2), num, font=sans(8, True), fill=(255, 255, 255))
    hf = serif(12, True) if w < 220 else serif(15, True)
    lines = wrap(d, head, hf, w - 28)
    y2 = draw_lines(d, lines[:2], x + 24, ty, hf, lh=int(hf.size * 1.15))
    df = sans(9)
    dl = wrap(d, deck, df, w - 12)
    y2 = draw_lines(d, dl[:2], x + 6, y2 + 2, df, lh=11)
    tagline(d, x + 6, y + h - 16, day, status, source, w - 12)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 5], fill=RED)
    d.rectangle([0, H - 5, W, H], fill=RED)

    # ---- masthead
    f_mast = serif(56, True)
    t = "THE SUNDAY GLOBE"
    d.text(((W - d.textlength(t, font=f_mast)) / 2, 10), t, font=f_mast, fill=INK)
    d.line([40, 72, W - 40, 72], fill=INK, width=2)
    f_sub = sans(15, True)
    t2 = "SUNDAY 29 NOVEMBER 2026  \u00b7  THE WORLD IN ONE PAGE"
    d.text(((W - d.textlength(t2, font=f_sub)) / 2, 78), t2, font=f_sub, fill=INK)
    f_red = sans(13, True)
    t3 = "Spain votes today  \u00b7  Taiwan counts in  \u00b7  Russell on pole for the Qatar GP"
    d.text(((W - d.textlength(t3, font=f_red)) / 2, 100), t3, font=f_red, fill=RED)

    # ---- region chips (computed from the story lists)
    all_stories = [(s[5], s) for s in PICTURED] + [(b[5], b) for b in BRIEFS]
    order = ["EUROPE", "ASIA-PACIFIC", "AMERICAS", "MIDDLE EAST", "UKRAINE", "AFRICA", "SPORT", "TECH"]
    counts = {r: sum(1 for reg, _ in all_stories if reg == r) for r in order}
    assert sum(counts.values()) == 40, sum(counts.values())
    chips = [f"{r} {counts[r]}" for r in order]
    chips.append(f"{len(PICTURED) + len(BRIEFS)} STORIES")
    chips.append(f"{len(PICTURED)} PICTURED")
    total_w = sum(d.textlength(c, font=sans(8, True)) + 12 for c in chips) + 3 * (len(chips) - 1)
    cx = (W - total_w) / 2
    y = 122
    for c in chips:
        cx = chip(d, cx, y, c, BLUE) + 3

    # ---- UTC timeline bar (label on its own line, entries below)
    y = 142
    d.rectangle([8, y, W - 8, y + 40], fill=(255, 255, 255), outline=INK, width=1)
    d.text((16, y + 3), "THE DAY IN UTC \u2014 SAT 28 NOV \u2192 SUN 29 NOV", font=sans(9, True), fill=RED)
    for i, (tm, ev) in enumerate(TIMELINE):
        col = 16 + (i % 4) * 250
        row = y + 16 + (i // 4) * 12
        d.text((col, row), tm, font=sans(8, True), fill=INK)
        d.text((col + 58, row), ev, font=sans(8), fill=GREY)
    # tick marks
    for i in range(9):
        pass

    # ---- lead row: Spain + numbers
    y = 188
    lead_h = 140
    sp = PICTURED[0]
    panel(d, 8, y, 660, lead_h)
    scene_spain(d, 9, y + 1, 300, lead_h - 2)
    d.line([310, y + 1, 310, y + lead_h - 1], fill=RULE, width=1)
    tx = 320
    d.ellipse([tx, y + 8, tx + 16, y + 24], fill=RED)
    d.text((tx + 5, y + 10), "1", font=sans(9, True), fill=(255, 255, 255))
    hf = serif(21, True)
    lines = wrap(d, sp[0], hf, 668 - (tx + 24) - 10)
    y2 = draw_lines(d, lines, tx + 24, y + 8, hf, lh=24)
    df = sans(11)
    dl = wrap(d, sp[1], df, 668 - (tx + 24) - 10)
    y2 = draw_lines(d, dl, tx + 24, y2 + 2, df, lh=13)
    tagline(d, tx + 24, y + lead_h - 18, sp[2], sp[3], sp[4], 320)
    # numbers column: single column, number + label per row
    nx, nw = 676, 340
    panel(d, nx, y, nw, lead_h, fill=(255, 255, 255))
    d.text((nx + 10, y + 6), "THE DAY IN NUMBERS", font=sans(10, True), fill=RED)
    d.line([nx + 8, y + 22, nx + nw - 8, y + 22], fill=RULE, width=1)
    ny = y + 26
    for num, lab in NUMBERS:
        d.text((nx + 10, ny), num, font=sans(12, True), fill=RED)
        d.text((nx + 78, ny + 1), lab, font=sans(10), fill=INK)
        ny += 14

    # ---- mid row: 5 pictured scenes (stories 2-6)
    y = 334
    mid_h = 132
    pw, gap = 198, 4
    for i, st in enumerate(PICTURED[1:6]):
        story_panel(d, 8 + i * (pw + gap), y, pw, mid_h, st, i + 1, 58)

    # ---- small row: 5 pictured scenes (stories 7-11)
    y = 470
    sm_h = 122
    for i, st in enumerate(PICTURED[6:11]):
        story_panel(d, 8 + i * (pw + gap), y, pw, sm_h, st, i + 6, 50)

    # ---- stories 12-13 as a wide strip? No: they join the map row area.
    # Instead: two half-width panels under the small row, beside ALSO ON SUNDAY header.
    y = 596
    d.text((8, y), "ALSO ON SUNDAY", font=sans(11, True), fill=RED)
    d.line([8, y + 16, W - 8, y + 16], fill=INK, width=1)
    # briefs in 4 columns
    by = y + 22
    col_w = 244
    rows = 7
    bf = sans(9)
    bfb = sans(9, True)
    for ci in range(4):
        cx0 = 8 + ci * (col_w + 4)
        for ri in range(rows):
            idx = ri * 4 + ci
            if idx >= len(BRIEFS):
                break
            place, head, day, status, source, region = BRIEFS[idx]
            yy = by + ri * 19
            d.text((cx0, yy), place, font=bfb, fill=INK)
            pw2 = d.textlength(place + " ", font=bfb)
            avail = col_w - pw2 - 24
            # truncate headline to one line with an ellipsis
            htxt = head
            while htxt and d.textlength(htxt, font=bf) > avail:
                htxt = htxt.rsplit(" ", 1)[0] if " " in htxt else htxt[:-1]
            if htxt != head:
                htxt = htxt.rstrip(".,;:") + "\u2026"
            d.text((cx0 + pw2, yy), htxt, font=bf, fill=INK)
            d.text((cx0 + col_w - 20, yy), day, font=sans(8, True), fill=RED)
    # stories 12 & 13 strip below briefs
    y = by + rows * 19 + 4    # draw 12/13 as horizontal panels
    for i, st in enumerate(PICTURED[11:13]):
        px = 8 + i * 506
        panel(d, px, y, 500, 92)
        st_fn = st[6]
        st_fn(d, px + 1, y + 1, 150, 90)
        d.line([px + 152, y + 1, px + 152, y + 91], fill=RULE, width=1)
        tx = px + 160
        d.ellipse([tx, y + 8, tx + 16, y + 24], fill=RED)
        d.text((tx + 5, y + 10), str(12 + i), font=sans(9, True), fill=(255, 255, 255))
        hf = serif(14, True)
        d.text((tx + 22, y + 8), st[0], font=hf, fill=INK)
        dl = wrap(d, st[1], sans(10), 500 - 170)
        draw_lines(d, dl[:2], tx + 22, y + 30, sans(10), lh=12)
        tagline(d, tx + 22, y + 92 - 18, st[2], st[3], st[4], 320)
    y += 92

    # ---- map row
    y += 6
    map_h = 118
    mx, mw = 8, 560
    panel(d, mx, y, mw, map_h)
    d.text((mx + 8, y + 4), "WHERE THE NEWS HAPPENED", font=sans(9, True), fill=RED)
    map_x0, map_y0, map_w, map_h2 = mx + 8, y + 18, mw - 16, map_h - 40
    def lonlat(lon, lat):
        return (map_x0 + (lon + 180) / 360 * map_w,
                map_y0 + (75 - lat) / 130 * map_h2)
    # land dots
    for (lo0, la0, lo1, la1) in LAND:
        x0, y1b = lonlat(lo0, la1)
        x1, y0b = lonlat(lo1, la0)
        gx, gy = x0, y0b
        while gy <= y1b:
            gx = x0
            while gx <= x1:
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(150, 140, 118))
                gx += 6
            gy += 6
    for i, (lon, lat) in enumerate(PINS):
        px, py = lonlat(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        num = str(i + 1)
        tw = d.textlength(num, font=sans(7, True))
        d.text((px - tw / 2, py - 5), num, font=sans(7, True), fill=(255, 255, 255))
    legend = "  ".join(f"{i+1} {n}" for i, n in enumerate(PIN_NAMES))
    d.text((mx + 8, y + map_h - 18), legend, font=sans(8), fill=GREY)
    # right column: DATE CHECK + HOW SURE
    rx, rw = 576, 440
    dch = 62
    panel(d, rx, y, rw, dch, fill=(255, 248, 220))
    d.text((rx + 8, y + 5), "DATE CHECK \u2014 NOT TODAY'S NEWS, KEPT OFF THIS PAGE", font=sans(9, True), fill=RED)
    dc = ("Germany's \u20ac556bn budget (27 Nov) \u00b7 Kenya cult verdict (27 Nov) \u00b7 ICJ Rohingya ruling "
          "(21 Nov) \u00b7 $6.3bn crypto theft (29 Oct) \u00b7 Urda train crash (28 Oct, 69 dead \u2014 context "
          "inside the Spain story only). Saturday's stories are tagged SAT, Sunday's SUN \u2014 a Sunday "
          "paper carries Saturday's news.")
    draw_lines(d, wrap(d, dc, sans(9), rw - 16), rx + 8, y + 20, sans(9), lh=11)
    hy = y + dch + 6
    panel(d, rx, hy, rw, map_h - dch - 6)
    d.text((rx + 8, hy + 5), "HOW SURE ARE WE?", font=sans(9, True), fill=RED)
    hs = ("CONFIRMED = verified by a wire or outlet \u00b7 REPORTED = reported, not independently confirmed "
          "\u00b7 CLAIMED = one side's claim. Every story on this page names its source.")
    draw_lines(d, wrap(d, hs, sans(9), rw - 16), rx + 8, hy + 20, sans(9), lh=11)
    y += map_h

    # ---- footer
    y += 6
    d.line([8, y, W - 8, y], fill=INK, width=1)
    src = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 NYT \u00b7 El Pa\u00eds \u00b7 CEC Taiwan \u00b7 FIA / Formula 1 \u00b7 "
           "USGS \u00b7 CNN \u00b7 Le Monde / INSEE \u00b7 ABC \u00b7 NDTV \u00b7 ESA \u00b7 MSF \u00b7 UN News \u00b7 SPA \u00b7 "
           "FIDE \u00b7 US Soccer \u00b7 MLS")
    draw_lines(d, wrap(d, src, sans(9), W - 16), 8, y + 5, sans(9), lh=11)
    f_bot = sans(9, True)
    t4 = "THE SUNDAY GLOBE \u2014 SUNDAY 29 NOVEMBER 2026 \u00b7 40 STORIES \u00b7 13 PICTURED \u00b7 THE WORLD IN ONE PAGE"
    d.text(((W - d.textlength(t4, font=f_bot)) / 2, H - 22), t4, font=f_bot, fill=INK)

    img.save("entry.png", optimize=True)
    data = open("entry.png", "rb").read()
    print("bytes:", len(data), "md5:", hashlib.md5(data).hexdigest())
    print("stories:", len(PICTURED) + len(BRIEFS), "pictured:", len(PICTURED))

if __name__ == "__main__":
    main()
