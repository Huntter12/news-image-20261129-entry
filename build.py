#!/usr/bin/env python3
"""Render 'The Sunday Globe - Second Edition' front page, 1024x1024.

Fresh renderer written 2026-11-29 for news-image-20261129 v2.
Draws a Sunday newspaper front page: masthead, region chips, UTC timeline,
lead story (Taiwan results) + numbers column, 5 + 5 pictured scenes,
2 wide pictured scenes, 27 one-line briefs, dotted world map with pins,
DATE CHECK exclusion box, HOW SURE legend and sources footer.
All facts come from the v2 prose brief; nothing is fabricated.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (179, 32, 44)
BLUE = (31, 78, 121)
MUTED = (90, 83, 72)
LIGHT = (232, 226, 212)
CREAM = (255, 252, 244)
GOLD = (198, 148, 44)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF = FD + "DejaVuSerif.ttf"
SERIFB = FD + "DejaVuSerif-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"
SANSB = FD + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, maxw):
    """Greedy word wrap returning a list of lines that fit maxw."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if d.textlength(trial, font=fnt) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, maxw, max_lines):
    """Wrap and truncate with an ellipsis to at most max_lines."""
    lines = wrap(d, text, fnt, maxw)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and d.textlength(lines[-1] + " ...", font=fnt) > maxw:
        lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
    lines[-1] = lines[-1] + " ..."
    return lines


def vgrad(d, box, top, bottom, steps=24):
    """Vertical gradient bands inside box."""
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps
        d.rectangle([x0, yy0, x1, yy1], fill=col)


def sun(d, cx, cy, r, col=(255, 214, 120)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(230, 170, 60))


def cloud(d, x, y, s, col=(255, 255, 255)):
    d.ellipse([x, y, x + 2 * s, y + s], fill=col)
    d.ellipse([x + s // 2, y - s // 2, x + 2 * s + s // 2, y + s // 2], fill=col)
    d.ellipse([x + s, y, x + 3 * s, y + s], fill=col)


# ---------------------------------------------------------------- scenes
def scene_taiwan(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (58, 96, 150), (168, 205, 228))
    sun(d, x1 - 42, y0 + 26, 15)
    cloud(d, x0 + 12, y0 + 12, 12)
    cloud(d, x0 + 90, y0 + 30, 9)
    # distant skyline
    for i, (bx, bh) in enumerate([(0, 26), (34, 40), (70, 30), (104, 46), (140, 34), (176, 42)]):
        d.rectangle([x0 + bx, y1 - 58 - bh, x0 + bx + 30, y1 - 58], fill=(120, 140, 165))
        d.rectangle([x0 + bx + 4, y1 - 58 - bh, x0 + bx + 26, y1 - 58 - bh + 2], fill=(96, 116, 142))
    d.rectangle([x0, y1 - 58, x1, y1], fill=(196, 178, 150))
    # nuclear cooling tower, right
    tx, ty = x1 - 78, y1 - 58
    d.polygon([(tx, ty - 52), (tx + 52, ty - 52), (tx + 44, ty), (tx + 8, ty)],
              fill=(226, 222, 214), outline=(120, 116, 108))
    d.ellipse([tx + 6, ty - 56, tx + 46, ty - 46], fill=(120, 116, 108))
    d.ellipse([tx + 12, ty - 54, tx + 40, ty - 48], fill=(238, 236, 230))
    d.rectangle([tx + 24, ty - 40, tx + 28, ty - 12], fill=(150, 146, 138))
    # tally board, left
    d.rectangle([x0 + 12, y0 + 56, x0 + 128, y1 - 12], fill=(24, 40, 58))
    d.rectangle([x0 + 12, y0 + 56, x0 + 128, y0 + 72], fill=(179, 32, 44))
    d.text((x0 + 18, y0 + 58), "TALLY  BOARD", font=font(SANSB, 10), fill=(255, 255, 255))
    d.text((x0 + 18, y0 + 76), "KMT  11", font=font(SANSB, 13), fill=(255, 255, 255))
    d.rectangle([x0 + 78, y0 + 78, x0 + 78 + 34, y0 + 88], fill=(70, 130, 90))
    d.text((x0 + 18, y0 + 94), "DPP  10", font=font(SANSB, 13), fill=(255, 255, 255))
    d.rectangle([x0 + 78, y0 + 96, x0 + 78 + 30, y0 + 106], fill=(70, 130, 90))
    d.text((x0 + 18, y0 + 110), "YES 62%", font=font(SANSB, 12), fill=(255, 214, 120))
    # ballot box, centre foreground
    bx0, by0 = x0 + 138, y1 - 46
    d.rectangle([bx0, by0, bx0 + 74, by0 + 34], fill=(146, 32, 40))
    d.rectangle([bx0 - 4, by0 - 8, bx0 + 78, by0 + 2], fill=(179, 32, 44))
    d.rectangle([bx0 + 28, by0 - 5, bx0 + 46, by0 - 1], fill=(17, 17, 17))
    d.polygon([(bx0 + 34, by0 - 22), (bx0 + 44, by0 - 22), (bx0 + 52, by0 - 8),
               (bx0 + 26, by0 - 8)], fill=(255, 255, 255), outline=(120, 120, 120))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(150, 132, 104))


def scene_spain(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (240, 214, 150), (250, 240, 210))
    # Spanish flag band across the top
    d.rectangle([x0, y0, x1, y0 + 8], fill=(170, 20, 30))
    d.rectangle([x0, y0 + 8, x1, y0 + 16], fill=(252, 209, 22))
    d.rectangle([x0, y0 + 16, x1, y0 + 20], fill=(170, 20, 30))
    # parliament hemicycle, back
    d.pieslice([x0 + 30, y0 + 12, x1 - 30, y0 + 84], 180, 360, fill=(196, 160, 110))
    import math
    for i in range(9):
        ang = 200 + i * 20
        cx = (x0 + x1) // 2 + int(62 * math.cos(math.radians(ang)))
        cy = y0 + 56 + int(26 * math.sin(math.radians(ang)))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(31, 78, 121))
    d.rectangle([x0, y0 + 56, x1, y1], fill=(214, 196, 164))
    # voters queue + ballot box, foreground
    for i, px in enumerate([x0 + 14, x0 + 44, x0 + 74]):
        d.ellipse([px, y0 + 62, px + 12, y0 + 74], fill=(232, 190, 150) if i != 1 else (120, 90, 70))
        d.rectangle([px - 2, y0 + 74, px + 14, y1 - 4], fill=[(31, 78, 121), (179, 32, 44), (70, 130, 90)][i])
    bx0, by0 = x1 - 62, y1 - 30
    d.rectangle([bx0, by0, bx0 + 48, by0 + 24], fill=(179, 32, 44))
    d.rectangle([bx0 - 3, by0 - 5, bx0 + 51, by0], fill=(146, 32, 40))
    d.rectangle([bx0 + 18, by0 - 3, bx0 + 30, by0], fill=(17, 17, 17))
    d.polygon([(bx0 + 20, by0 - 14), (bx0 + 28, by0 - 14), (bx0 + 34, by0 - 5),
               (bx0 + 14, by0 - 5)], fill=(255, 255, 255), outline=(120, 120, 120))


def scene_qatar(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (16, 22, 48), (58, 74, 120))
    # floodlight pylons
    for px in (x0 + 18, x1 - 18):
        d.rectangle([px - 2, y0 + 6, px + 2, y0 + 34], fill=(200, 200, 200))
        d.ellipse([px - 8, y0, px + 8, y0 + 12], fill=(255, 244, 190))
        for dx, dy in ((-6, 4), (0, 6), (6, 4)):
            d.ellipse([px + dx - 2, y0 + dy - 2, px + dx + 2, y0 + dy + 2], fill=(255, 255, 220))
    # grandstand
    d.polygon([(x0 + 40, y0 + 30), (x1 - 40, y0 + 30), (x1 - 26, y0 + 52), (x0 + 26, y0 + 52)],
              fill=(120, 126, 140))
    for i in range(14):
        px = x0 + 46 + i * 7
        d.rectangle([px, y0 + 34, px + 4, y0 + 38], fill=[(255, 255, 255), (255, 214, 120), (179, 32, 44)][i % 3])
    d.rectangle([x0, y0 + 52, x1, y1], fill=(52, 52, 58))
    # track
    d.rectangle([x0, y1 - 26, x1, y1], fill=(38, 38, 44))
    d.rectangle([x0, y1 - 26, x1, y1 - 24], fill=(255, 255, 255))
    for i in range(8):
        px = x0 + 8 + i * 24
        d.rectangle([px, y1 - 14, px + 12, y1 - 11], fill=(255, 255, 255))
    # F1 car, side profile
    cx, cy = x0 + 30, y1 - 44
    d.polygon([(cx + 8, cy + 2), (cx + 30, cy - 8), (cx + 96, cy - 10), (cx + 128, cy - 2),
               (cx + 128, cy + 8), (cx + 8, cy + 10)], fill=(20, 150, 150))
    d.polygon([(cx + 96, cy - 10), (cx + 108, cy - 22), (cx + 122, cy - 20), (cx + 128, cy - 2)],
              fill=(16, 110, 110))
    d.rectangle([cx + 2, cy - 14, cx + 8, cy + 2], fill=(20, 150, 150))  # rear wing
    d.ellipse([cx + 108, cy - 20, cx + 116, cy - 12], fill=(17, 17, 17))  # helmet
    d.polygon([(cx + 128, cy - 2), (cx + 140, cy - 4), (cx + 140, cy + 6), (cx + 128, cy + 8)],
              fill=(200, 200, 200))
    for wx in (cx + 26, cx + 112):
        d.ellipse([wx - 11, cy - 2, wx + 11, cy + 18], fill=(17, 17, 17))
        d.ellipse([wx - 5, cy + 3, wx + 5, cy + 13], fill=(120, 120, 126))
    d.text((x0 + 62, y0 + 6), "1:21.695", font=font(SANSB, 11), fill=(255, 214, 120))


def scene_quake(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (250, 226, 190), (238, 200, 160))
    # skyline
    for i, (bx, bw, bh) in enumerate([(0, 26, 34), (30, 20, 46), (54, 30, 28), (88, 22, 40), (114, 26, 30), (144, 24, 44)]):
        d.rectangle([x0 + bx, y0 + 52 - bh + 22, x0 + bx + bw, y0 + 52 + 22], fill=(150, 138, 122))
        for wy in range(y0 + 58 - bh + 26, y0 + 70, 8):
            d.rectangle([x0 + bx + 4, wy, x0 + bx + 10, wy + 4], fill=(255, 240, 190))
    d.rectangle([x0, y0 + 74, x1, y1], fill=(196, 182, 160))
    # cracked street, foreground
    d.polygon([(x0, y1 - 22), (x1, y1 - 22), (x1, y1), (x0, y1)], fill=(110, 104, 96))
    d.polygon([(x0 + 60, y1 - 22), (x0 + 80, y1 - 22), (x0 + 96, y1), (x0 + 70, y1)], fill=(70, 66, 60))
    d.line([(x0 + 96, y1 - 22), (x0 + 120, y1 - 10), (x0 + 112, y1)], fill=(60, 56, 50), width=2)
    d.line([(x0 + 20, y1 - 22), (x0 + 44, y1 - 8), (x0 + 40, y1)], fill=(60, 56, 50), width=2)
    # seismograph strip
    d.rectangle([x0 + 8, y0 + 6, x1 - 8, y0 + 26], fill=(255, 255, 255), outline=(120, 120, 120))
    pts = []
    import math
    for i in range(120):
        px = x0 + 10 + i * 1.4
        amp = 2 if i < 40 else (9 if 55 < i < 75 else 3)
        py = y0 + 16 + amp * math.sin(i * 0.9) * (1 if i % 7 else 2)
        pts.append((px, py))
    d.line(pts, fill=(179, 32, 44), width=2)
    d.text((x0 + 10, y0 + 28), "M 5.0", font=font(SANSB, 12), fill=(179, 32, 44))


def scene_brentford(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (40, 90, 60), (120, 170, 110))
    # floodlights + stand
    for px in (x0 + 12, x1 - 12):
        d.rectangle([px - 2, y0 + 4, px + 2, y0 + 22], fill=(220, 220, 220))
        d.ellipse([px - 7, y0 - 2, px + 7, y0 + 8], fill=(255, 244, 190))
    d.rectangle([x0, y0 + 22, x1, y0 + 40], fill=(120, 30, 30))
    for i in range(16):
        px = x0 + 6 + i * 12
        d.rectangle([px, y0 + 26, px + 6, y0 + 30], fill=(255, 255, 255))
    # pitch
    d.rectangle([x0, y0 + 40, x1, y1], fill=(46, 130, 62))
    d.rectangle([x0, y0 + 40, x1, y0 + 46], fill=(255, 255, 255))
    d.ellipse([x0 + 78, y0 + 48, x0 + 118, y0 + 58], fill=(255, 255, 255), outline=(200, 200, 200))
    # scoreboard
    d.rectangle([x0 + 58, y0 + 44, x0 + 138, y0 + 62], fill=(17, 17, 17))
    d.text((x0 + 64, y0 + 46), "BRE 4-0 MUN", font=font(SANSB, 11), fill=(255, 214, 120))
    # celebrating players
    for i, px in enumerate([x0 + 24, x0 + 52, x0 + 150]):
        d.ellipse([px, y1 - 26, px + 12, y1 - 14], fill=(232, 190, 150))
        d.rectangle([px - 2, y1 - 14, px + 14, y1 - 2], fill=(179, 32, 44) if i != 1 else (255, 255, 255))
        d.rectangle([px - 6, y1 - 12, px - 2, y1 - 4], fill=(232, 190, 150))
    d.ellipse([x0 + 168, y1 - 16, x0 + 178, y1 - 6], fill=(255, 255, 255), outline=(17, 17, 17))


def scene_macys(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (150, 190, 225), (210, 228, 240))
    # Manhattan buildings
    for i, (bx, bw, bh) in enumerate([(0, 26, 40), (30, 20, 56), (54, 30, 34), (150, 24, 48), (178, 18, 30)]):
        d.rectangle([x0 + bx, y0 + 62 - bh, x0 + bx + bw, y0 + 62], fill=(110, 118, 132))
        for wy in range(y0 + 66 - bh, y0 + 58, 9):
            d.rectangle([x0 + bx + 4, wy, x0 + bx + 9, wy + 5], fill=(255, 240, 190))
    d.rectangle([x0, y0 + 62, x1, y1], fill=(120, 116, 110))
    d.rectangle([x0 + 70, y0 + 62, x1 - 70, y1], fill=(90, 88, 84))  # street
    for i in range(4):
        d.rectangle([x0 + 84, y0 + 70 + i * 12, x0 + 104, y0 + 74 + i * 12], fill=(255, 214, 120))
    # giant balloon: red character balloon with ropes
    cx, cy = (x0 + x1) // 2, y0 + 30
    d.ellipse([cx - 52, cy - 18, cx + 52, cy + 18], fill=(200, 40, 50), outline=(140, 20, 30))
    d.ellipse([cx - 52, cy - 18, cx - 10, cy + 2], fill=(226, 90, 90))
    d.ellipse([cx + 34, cy - 10, cx + 46, cy + 2], fill=(255, 255, 255))
    d.ellipse([cx + 38, cy - 6, cx + 42, cy - 2], fill=(17, 17, 17))
    d.polygon([(cx - 52, cy + 6), (cx - 64, cy + 16), (cx - 48, cy + 14)], fill=(200, 40, 50))
    d.polygon([(cx + 52, cy + 6), (cx + 64, cy + 16), (cx + 48, cy + 14)], fill=(200, 40, 50))
    for rx in (cx - 34, cx - 10, cx + 14, cx + 36):
        d.line([(rx, cy + 16), (rx - 4, y0 + 62)], fill=(90, 80, 70), width=1)
    # crowd
    for i in range(12):
        px = x0 + 8 + i * 15
        d.ellipse([px, y1 - 14, px + 7, y1 - 7], fill=[(232, 190, 150), (120, 90, 70), (200, 160, 120)][i % 3])
        d.rectangle([px - 1, y1 - 7, px + 8, y1 - 1], fill=[(31, 78, 121), (179, 32, 44), (70, 130, 90)][i % 3])
    d.text((x0 + 6, y0 + 4), "100th", font=font(SANSB, 11), fill=(17, 17, 17))


def scene_kunar(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (214, 196, 164), (238, 226, 200))
    # mountains
    d.polygon([(x0, y0 + 40), (x0 + 50, y0 + 8), (x0 + 100, y0 + 40)], fill=(150, 140, 120))
    d.polygon([(x0 + 80, y0 + 40), (x0 + 140, y0 + 4), (x1, y0 + 40)], fill=(130, 122, 104))
    d.polygon([(x0 + 40, y0 + 16), (x0 + 50, y0 + 8), (x0 + 60, y0 + 16)], fill=(255, 255, 255))
    d.rectangle([x0, y0 + 40, x1, y1], fill=(196, 176, 140))
    # school building
    d.rectangle([x0 + 24, y0 + 44, x0 + 120, y0 + 74], fill=(240, 228, 200), outline=(150, 130, 100))
    d.polygon([(x0 + 20, y0 + 44), (x0 + 72, y0 + 30), (x0 + 124, y0 + 44)], fill=(150, 60, 40))
    for wx in (x0 + 34, x0 + 58, x0 + 84):
        d.rectangle([wx, y0 + 52, wx + 14, y0 + 62], fill=(120, 160, 200))
    d.rectangle([x0 + 62, y0 + 62, x0 + 80, y0 + 74], fill=(120, 90, 60))
    # smoke plume + rescue workers
    for i, (sx, sy, sr) in enumerate([(x1 - 46, y0 + 16, 10), (x1 - 38, y0 + 8, 13), (x1 - 26, y0 + 4, 9)]):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(150, 150, 150))
    for i, px in enumerate([x0 + 130, x0 + 152, x0 + 172]):
        d.ellipse([px, y1 - 24, px + 10, y1 - 14], fill=(232, 190, 150))
        d.rectangle([px - 1, y1 - 14, px + 11, y1 - 2], fill=(255, 140, 40))
        d.rectangle([px + 2, y1 - 24, px + 8, y1 - 21], fill=(255, 255, 255))
    d.text((x0 + 6, y0 + 4), "ASADABAD", font=font(SANSB, 10), fill=(90, 60, 40))


def scene_israel(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (210, 200, 170), (240, 232, 210))
    # Knesset-style chamber, columns + dome
    d.rectangle([x0, y0 + 28, x1, y0 + 33], fill=(180, 160, 120))
    for cx in (x0 + 22, x0 + 62, x1 - 62, x1 - 22):
        d.rectangle([cx - 6, y0 + 33, cx + 6, y0 + 54], fill=(220, 208, 180))
        d.rectangle([cx - 9, y0 + 29, cx + 9, y0 + 33], fill=(200, 186, 150))
    d.pieslice([x0 + 70, y0 + 2, x1 - 70, y0 + 32], 180, 360, fill=(31, 78, 121))
    d.rectangle([x0, y0 + 54, x1, y1], fill=(196, 176, 140))
    # table with two figures
    d.rectangle([x0 + 40, y0 + 62, x1 - 40, y0 + 67], fill=(120, 84, 50))
    d.rectangle([x0 + 44, y0 + 67, x0 + 50, y1 - 4], fill=(100, 70, 40))
    d.rectangle([x1 - 50, y0 + 67, x1 - 44, y1 - 4], fill=(100, 70, 40))
    for i, fx in enumerate([x0 + 52, x1 - 64]):
        d.ellipse([fx, y0 + 46, fx + 12, y0 + 57], fill=(232, 190, 150) if i == 0 else (200, 170, 140))
        d.rectangle([fx - 2, y0 + 57, fx + 14, y0 + 62], fill=(40, 40, 44) if i == 0 else (31, 78, 121))
    d.rectangle([x0 + 88, y0 + 59, x1 - 88, y0 + 62], fill=(255, 255, 255))
    d.text((x0 + 6, y0 + 4), "KNESSET", font=font(SANSB, 10), fill=(90, 70, 50))


def scene_davis(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (120, 160, 200), (190, 210, 230))
    # arena + crowd band
    d.rectangle([x0, y0 + 8, x1, y0 + 26], fill=(60, 70, 90))
    for i in range(18):
        px = x0 + 6 + i * 10
        d.rectangle([px, y0 + 12, px + 6, y0 + 16], fill=[(255, 255, 255), (255, 214, 120), (200, 60, 60)][i % 3])
    # court
    d.rectangle([x0, y0 + 26, x1, y1], fill=(70, 130, 90))
    d.rectangle([x0 + 20, y0 + 32, x1 - 20, y1 - 8], fill=(40, 100, 180))
    d.rectangle([x0 + 20, y0 + 32, x1 - 20, y1 - 8], outline=(255, 255, 255))
    d.line([(x0 + 20, (y0 + y1) // 2), (x1 - 20, (y0 + y1) // 2)], fill=(255, 255, 255), width=1)
    d.line([((x0 + x1) // 2, y0 + 32), ((x0 + x1) // 2, y1 - 8)], fill=(255, 255, 255), width=1)
    d.rectangle([x0 + 20, y0 + 32, x1 - 20, y0 + 38], fill=(255, 255, 255))
    # trophy
    tx, ty = x1 - 34, y0 + 44
    d.polygon([(tx, ty), (tx + 16, ty), (tx + 13, ty + 14), (tx + 3, ty + 14)], fill=(255, 214, 120))
    d.ellipse([tx - 3, ty + 2, tx + 3, ty + 8], fill=(255, 214, 120))
    d.ellipse([tx + 13, ty + 2, tx + 19, ty + 8], fill=(255, 214, 120))
    d.rectangle([tx + 5, ty + 14, tx + 11, ty + 18], fill=(198, 148, 44))
    d.rectangle([tx + 1, ty + 18, tx + 15, ty + 21], fill=(198, 148, 44))
    # players
    for i, px in enumerate([x0 + 40, x0 + 80]):
        d.ellipse([px, y0 + 52, px + 11, y0 + 63], fill=(232, 190, 150))
        d.rectangle([px - 1, y0 + 63, px + 12, y1 - 12], fill=(179, 32, 44) if i == 0 else (255, 255, 255))
        d.line([(px + 12, y0 + 66), (px + 24, y0 + 58)], fill=(120, 90, 60), width=2)
        d.ellipse([px + 22, y0 + 52, px + 32, y0 + 62], fill=(240, 240, 240), outline=(120, 120, 120))
    d.ellipse([x0 + 130, y1 - 16, x0 + 137, y1 - 9], fill=(220, 240, 90), outline=(120, 120, 60))


def scene_blackfriday(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (250, 240, 210), (240, 220, 180))
    # storefront awning
    d.rectangle([x0, y0, x1, y0 + 18], fill=(179, 32, 44))
    for i in range(8):
        px = x0 + i * 25
        d.polygon([(px, y0 + 18), (px + 12, y0 + 18), (px + 12, y0 + 26), (px, y0 + 26)],
                  fill=(255, 255, 255) if i % 2 == 0 else (179, 32, 44))
    d.rectangle([x0, y0 + 26, x1, y0 + 44], fill=(200, 180, 140))
    d.rectangle([x0 + 14, y0 + 30, x0 + 60, y0 + 42], fill=(160, 200, 230))
    d.rectangle([x0 + 130, y0 + 30, x1 - 14, y0 + 42], fill=(160, 200, 230))
    # rising chart
    pts = [(x0 + 12, y1 - 12), (x0 + 50, y1 - 26), (x0 + 88, y1 - 20), (x0 + 126, y1 - 38), (x0 + 168, y1 - 50)]
    d.line(pts, fill=(31, 78, 121), width=3)
    d.polygon([(x0 + 168, y1 - 50), (x0 + 176, y1 - 46), (x0 + 176, y1 - 54)], fill=(31, 78, 121))
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(179, 32, 44))
    d.text((x0 + 118, y0 + 48), "$13.1bn", font=font(SANSB, 12), fill=(31, 78, 121))
    # shopping bags
    for i, (bx, col) in enumerate([(x0 + 20, (179, 32, 44)), (x0 + 48, (31, 78, 121)), (x0 + 76, (70, 130, 90))]):
        d.polygon([(bx, y1 - 22), (bx + 26, y1 - 22), (bx + 22, y1 - 2), (bx + 4, y1 - 2)], fill=col)
        d.arc([bx + 6, y1 - 30, bx + 20, y1 - 16], 180, 360, fill=(60, 60, 60), width=2)


def scene_myanmar(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (70, 60, 70), (140, 110, 100))
    # dark sky, smoke
    for i, (sx, sy, sr) in enumerate([(x0 + 60, y0 + 14, 12), (x0 + 84, y0 + 8, 16), (x0 + 110, y0 + 16, 10)]):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(90, 84, 84))
    d.rectangle([x0, y0 + 48, x1, y1], fill=(90, 78, 60))
    # monastery / school: tiered roofs
    d.rectangle([x0 + 30, y0 + 58, x0 + 150, y1 - 8], fill=(220, 200, 160), outline=(150, 130, 100))
    for i, (ry, rw) in enumerate([(y0 + 50, 140), (y0 + 40, 110), (y0 + 30, 80)]):
        cx = (x0 + 90)
        d.polygon([(cx - rw // 2, ry), (cx, ry - 10), (cx + rw // 2, ry)], fill=(150, 60, 40))
    d.rectangle([x0 + 82, y1 - 26, x0 + 98, y1 - 8], fill=(120, 90, 60))
    # broken roof corner + figures
    d.polygon([(x0 + 150, y0 + 58), (x0 + 172, y0 + 66), (x0 + 150, y0 + 74)], fill=(90, 70, 50))
    for i, px in enumerate([x0 + 160, x0 + 178]):
        d.ellipse([px, y1 - 22, px + 9, y1 - 13], fill=(232, 190, 150))
        d.rectangle([px - 1, y1 - 13, px + 10, y1 - 2], fill=(255, 255, 255))
    d.text((x0 + 6, y0 + 4), "SINBAUNGWE", font=font(SANSB, 10), fill=(255, 220, 180))


def scene_france(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (170, 200, 230), (225, 235, 245))
    cloud(d, x0 + 120, y0 + 8, 12)
    # Eiffel Tower
    tx = x0 + 42
    d.polygon([(tx - 26, y1 - 4), (tx - 6, y0 + 8), (tx + 6, y0 + 8), (tx + 26, y1 - 4)], fill=(90, 96, 104))
    d.polygon([(tx - 26, y1 - 4), (tx - 6, y0 + 8), (tx + 6, y0 + 8), (tx + 26, y1 - 4)],
              outline=(60, 64, 70))
    d.rectangle([tx - 30, y1 - 12, tx + 30, y1 - 8], fill=(70, 76, 84))
    d.rectangle([tx - 16, y0 + 34, tx + 16, y0 + 38], fill=(70, 76, 84))
    d.rectangle([tx - 10, y0 + 20, tx + 10, y0 + 24], fill=(70, 76, 84))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(150, 160, 150))
    # falling chart + arrow
    pts = [(x0 + 92, y0 + 14), (x0 + 118, y0 + 26), (x0 + 144, y0 + 22), (x0 + 172, y0 + 44)]
    d.line(pts, fill=(179, 32, 44), width=3)
    d.polygon([(x0 + 172, y0 + 44), (x0 + 164, y0 + 38), (x0 + 178, y0 + 36)], fill=(179, 32, 44))
    d.text((x0 + 96, y0 + 46), "GDP -0.2%", font=font(SANSB, 11), fill=(179, 32, 44))
    d.text((x0 + 96, y0 + 60), "S&P outlook cut", font=font(SANSB, 10), fill=(31, 78, 121))


def scene_victoria(d, b):
    x0, y0, x1, y1 = b
    vgrad(d, b, (140, 180, 220), (210, 225, 235))
    sun(d, x1 - 30, y0 + 18, 13)
    cloud(d, x0 + 20, y0 + 10, 10)
    # parliament building
    d.rectangle([x0 + 30, y0 + 40, x0 + 160, y1 - 14], fill=(232, 224, 200), outline=(170, 158, 130))
    d.polygon([(x0 + 26, y0 + 40), (x0 + 95, y0 + 22), (x0 + 164, y0 + 40)], fill=(150, 130, 100))
    for cx in (x0 + 48, x0 + 72, x0 + 96, x0 + 120, x0 + 144):
        d.rectangle([cx - 4, y0 + 46, cx + 4, y0 + 72], fill=(200, 190, 160))
    d.rectangle([x0 + 86, y0 + 60, x0 + 104, y1 - 14], fill=(120, 90, 60))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(120, 150, 100))
    # ballot box + crowd
    bx0, by0 = x1 - 52, y1 - 34
    d.rectangle([bx0, by0, bx0 + 40, by0 + 24], fill=(31, 78, 121))
    d.rectangle([bx0 - 3, by0 - 5, bx0 + 43, by0], fill=(24, 60, 96))
    d.rectangle([bx0 + 15, by0 - 3, bx0 + 25, by0], fill=(17, 17, 17))
    for i in range(5):
        px = x0 + 12 + i * 12
        d.ellipse([px, y1 - 26, px + 8, y1 - 18], fill=(232, 190, 150))
        d.rectangle([px - 1, y1 - 18, px + 9, y1 - 12], fill=[(31, 78, 121), (179, 32, 44)][i % 2])
    d.text((x0 + 6, y0 + 4), "MELBOURNE", font=font(SANSB, 10), fill=(31, 78, 121))


SCENES = {
    "taiwan": scene_taiwan, "spain": scene_spain, "qatar": scene_qatar,
    "quake": scene_quake, "brentford": scene_brentford, "macys": scene_macys,
    "kunar": scene_kunar, "israel": scene_israel, "davis": scene_davis,
    "blackfriday": scene_blackfriday, "myanmar": scene_myanmar,
    "france": scene_france, "victoria": scene_victoria,
}

# ---------------------------------------------------------------- story data
# (num, scene_key, headline, deck, day, status, source, region)
PICTURED = [
    (1, "taiwan", "TAIWAN RESULTS IN", "KMT 11 of 22 posts, DPP 10; DPP flips Taichung. Nuclear vote passes: 7.43m yes (62%). Taipei: Chiang Wan-an re-elected, 781,312 votes, 53.7%.", "SAT/SUN", "CONFIRMED", "CEC Taiwan", "ASIA-PACIFIC"),
    (2, "spain", "SPAIN VOTES TODAY", "Snap election: 38.7m voters pick all 350 Congress seats. PP ~30% leads PSOE ~29%, Vox ~17-18%; PP+Vox projected 190-200 seats.", "SUN", "CONFIRMED", "Reuters / El Pais", "EUROPE"),
    (3, "qatar", "RUSSELL ON POLE IN QATAR", "George Russell (Mercedes) takes pole, 1:21.695, 0.128s ahead of champion Kimi Antonelli. Mercedes lock out the front row.", "SUN", "CONFIRMED", "FIA / Formula 1", "SPORT"),
    (4, "quake", "LA QUAKE: MAGNITUDE 5.0", "Biggest Los Angeles-area quake since 2014, felt by ~15.8m people. 40+ aftershocks incl. M4.5; no major damage.", "SAT", "CONFIRMED", "USGS / CNN", "AMERICAS"),
    (5, "brentford", "BRENTFORD 4-0 UTD", "First Brentford win at Old Trafford since 1937. Wilson 2, Ajer, Schade; United 19th, second straight 4+ defeat.", "SAT", "CONFIRMED", "Reuters", "SPORT"),
    (6, "macys", "MACY'S 100TH PARADE", "The 100th parade marches after its first weather postponement: 100 balloons (a record), 1,000 clowns.", "SAT", "CONFIRMED", "AP", "AMERICAS"),
    (7, "kunar", "KUNAR BLAST KILLS 10", "Explosion beside a school in Asadabad: 10 dead, 110 hurt, most children aged 10-14; depot negligence blamed.", "SAT", "CONFIRMED", "AP / CNN", "ASIA-PACIFIC"),
    (8, "israel", "ISRAEL UNITY TALK", "Netanyahu offers rival Gadi Eisenkot the premiership first in a rotation deal for a unity government; talks stuck on terms.", "SUN", "REPORTED", "BBC / NYT", "MIDDLE EAST"),
    (9, "davis", "DAVIS CUP FINAL TODAY", "Spain beat Great Britain 2-0 in the semi-final in Bologna: Jodar d. Norrie 6-2, 7-5; Alcaraz d. Fery 6-2, 6-1.", "SAT/SUN", "CONFIRMED", "Davis Cup", "SPORT"),
    (10, "blackfriday", "BLACK FRIDAY: $13.1BN", "US online sales hit a record $13.1bn, +11.1%, beating Adobe's $12.9bn forecast.", "SAT", "CONFIRMED", "Adobe / Reuters", "AMERICAS"),
    (11, "myanmar", "MYANMAR SCHOOL STRIKE", "Strike on a school + monastery compound in Sinbaungwe, Magway: 30+ killed, incl. an infant and schoolchildren.", "SAT", "REPORTED", "Reuters / NUG", "ASIA-PACIFIC"),
    (12, "france", "FRANCE IN RECESSION", "S&P cuts France's credit outlook as the country slides into technical recession: Q3 GDP -0.2%, deficit 5.6% of GDP.", "SAT", "REPORTED", "Le Monde / INSEE", "EUROPE"),
    (13, "victoria", "VICTORIA: LABOR LOSES", "Labor loses after 12 years in Victoria, Australia; Coalition landslide. Jacinta Wilson becomes first elected female premier.", "SAT", "CONFIRMED", "ABC / Reuters", "ASIA-PACIFIC"),
]

# (place, headline, day, status, source, region)
BRIEFS = [
    ("GAZA", "Funerals for two MSF watchmen killed outside a clinic", "SAT", "REPORTED", "MSF", "MIDDLE EAST"),
    ("RIYADH", "Cruise missile aimed at Riyadh downed 04:27 UTC", "SAT", "REPORTED", "SPA / Reuters", "MIDDLE EAST"),
    ("CRETE", "~1,000 migrants rescued in a dozen-plus operations", "SAT", "CONFIRMED", "Reuters", "EUROPE"),
    ("FALKLANDS", "Tribunal rules 18-3; Sea Lion oil project proceeds", "SAT", "OFFICIAL", "UN News", "AMERICAS"),
    ("UGANDA", "First mRNA Ebola vaccine trial: 224 volunteers", "SAT", "OFFICIAL", "Reuters", "AFRICA"),
    ("DRONE NIGHT", "Russia claims 1,246 drones downed in one night", "SAT", "CLAIM", "Reuters / AP", "UKRAINE"),
    ("CHESS", "World championship, Geneva: Gukesh vs Sindarov 2-2", "SAT", "REPORTED", "FIDE", "SPORT"),
    ("CRICKET", "2nd Test: NZ 356 all out; India 116/6 at day 2 close", "SAT", "REPORTED", "Reuters", "SPORT"),
    ("USWNT", "USA qualify for the 2027 Women's World Cup, 8-0", "SAT", "REPORTED", "US Soccer", "SPORT"),
    ("HOCKEY", "India beat China 3-1 in the Asian Champions final", "SAT", "REPORTED", "FIH", "SPORT"),
    ("MLS", "Columbus eliminate Inter Miami 1-0; Vancouver sweep", "SAT", "REPORTED", "MLS", "SPORT"),
    ("FOOTBALL", "Real Madrid lose 1-2 to Alaves; Inter 4-0 Genoa", "SAT", "REPORTED", "Reuters", "SPORT"),
    ("INDIA", "Delimitation bill: 97 Lok Sabha seats change", "SAT", "REPORTED", "NDTV", "ASIA-PACIFIC"),
    ("BRITAIN", "UK net migration falls to its lowest since 1997", "SAT", "REPORTED", "ONS", "EUROPE"),
    ("SPACE", "ESA's Hera photographs DART's crater on Dimorphos", "SAT", "REPORTED", "ESA", "TECH"),
    ("ALBANIA", "Protests in Tirana", "SAT", "REPORTED", "Reuters", "EUROPE"),
    ("IBIZA", "Oil spill off Ibiza", "SAT", "REPORTED", "Reuters", "EUROPE"),
    ("EUROPE", "EU agrees defence budget", "SAT", "REPORTED", "Reuters", "EUROPE"),
    ("TECH", "OpenAI countersues Apple", "SAT", "REPORTED", "Reuters", "TECH"),
    ("TECH", "Google-SpaceX deal", "SAT", "REPORTED", "Reuters", "TECH"),
    ("VICTORIA", "One Nation wins Victorian council seats", "SAT", "REPORTED", "ABC", "ASIA-PACIFIC"),
    ("PALESTINE", "Palestinian elections announced for 2027", "SAT", "REPORTED", "Reuters", "MIDDLE EAST"),
    ("SCIENCE", "Black-hole jet observed", "SAT", "REPORTED", "NASA", "TECH"),
    ("IRAN", "Neyshabur poisoning: 241 hurt, 5 dead", "SAT", "REPORTED", "IRNA", "MIDDLE EAST"),
    ("BANKING", "United Fidelity Bank closes", "SAT", "REPORTED", "FDIC", "AMERICAS"),
    ("JAPAN", "Births fall to a new low", "SAT", "REPORTED", "MHLW", "ASIA-PACIFIC"),
    ("BRAZIL", "Lula reshapes the central bank board", "SAT", "REPORTED", "Reuters", "AMERICAS"),
]

NUMBERS = [
    ("38.7M", "Spain voters today"),
    ("7.43M", "Taiwan yes votes"),
    ("190-200", "PP+Vox projected seats"),
    ("5.0", "LA quake magnitude"),
    ("4-0", "Brentford at Old Trafford"),
    ("1,246", "Drones claimed downed"),
    ("$13.1bn", "Black Friday online sales"),
    ("100", "Macy's balloons, a record"),
]

TIMELINE = [
    ("04:27 SAT", "Riyadh intercept"),
    ("05:30 SAT", "Kunar blast (10:00 local)"),
    ("13:30 SAT", "Macy's steps off (08:30 ET)"),
    ("15:00 SAT", "Brentford kick off"),
    ("16:14 SAT", "Taiwan counts done (00:14 Sun Taipei)"),
    ("17:30 SAT", "LA quake (09:30 PST)"),
    ("08:00 SUN", "Spain polls open (09:00 CET)"),
    ("16:00 SUN", "Qatar GP lights out (19:00 local)"),
]

REGIONS = ["EUROPE", "ASIA-PACIFIC", "AMERICAS", "MIDDLE EAST", "UKRAINE", "AFRICA", "SPORT", "TECH"]

DATE_CHECK = ("NOT THE WEEKEND'S NEWS - kept off this page: Kuwait deaths (Thu 26 Nov) - "
    "Gulf tanker mines (Thu 26 Nov) - NZ final results (Fri 27 Nov) - France recession announced "
    "(Fri 27 Nov - the S&P outlook cut, Sat, IS on the page) - Ukraine Merkury confirmation "
    "(Fri 27 Nov) - Peru helicopter (Fri 27 Nov) - Cloud One breach (Fri 27 Nov) - "
    "Germany's EUR 556bn budget (27 Nov) - Kenya cult verdict (27 Nov) - ICJ Rohingya ruling "
    "(21 Nov) - $6.3bn crypto theft (29 Oct) - Urda train crash (28 Oct, 69 dead - context inside "
    "the Spain story only). Every story on this page happened or was first reported Sat 28 or Sun 29 Nov 2026.")

# lon/lat of the 13 pictured stories, for map pins
PINS = [(-3, 40), (121, 23.5), (51, 25), (-118, 34), (-2.2, 53.5), (-74, 40.7),
        (71, 35), (35, 31.5), (11.3, 44.5), (-95, 38), (96, 21), (2.35, 48.85), (145, -37.8)]
PIN_NAMES = ["Spain", "Taiwan", "Qatar GP", "LA", "Brentford", "NYC", "Kunar",
             "Israel", "Bologna", "USA", "Myanmar", "Paris", "Victoria"]

LAND_BOXES = [  # (lon0, lon1, lat0, lat1) rough continent blocks
    (-168, -95, 55, 72), (-95, -55, 45, 70), (-125, -66, 25, 49), (-117, -86, 15, 32),
    (-92, -77, 7, 18), (-75, -50, 0, 12), (-70, -40, -35, 0), (-70, -55, -55, -20),
    (-10, 30, 36, 60), (5, 30, 55, 70), (-5, 2, 50, 58), (-22, -14, 63, 66),
    (-58, -20, 60, 83), (-18, 35, 0, 35), (10, 50, -35, 0), (35, 50, -25, 5),
    (43, 50, -25, -12), (40, 135, 45, 75), (60, 140, 20, 50), (95, 125, 5, 30),
    (75, 95, 8, 35), (100, 110, 5, 22), (122, 142, 30, 45), (130, 145, 42, 55),
    (130, 142, 31, 45), (95, 141, -10, 10), (113, 154, -38, -12), (166, 178, -47, -34),
]


def status_color(status):
    return {"CONFIRMED": (46, 110, 60), "REPORTED": (150, 110, 20),
            "CLAIM": (150, 90, 20), "OFFICIAL": (31, 78, 121)}.get(status, (90, 90, 90))


def tag_chip(d, x, y, day, status, source, fnt_day=None, fnt_src=None, limit=None):
    """Draw day tag + status chip + source; source is clipped to `limit`."""
    fd = fnt_day or font(SANSB, 9)
    fs = fnt_src or font(SANS, 9)
    d.rectangle([x, y, x + d.textlength(day, font=fd) + 8, y + 13], fill=INK)
    d.text((x + 4, y + 1), day, font=fd, fill=(255, 255, 255))
    x += d.textlength(day, font=fd) + 12
    sc = status_color(status)
    d.rounded_rectangle([x, y, x + d.textlength(status, font=fd) + 10, y + 13], radius=6, fill=sc)
    d.text((x + 5, y + 1), status, font=fd, fill=(255, 255, 255))
    x += d.textlength(status, font=fd) + 15
    if limit is not None:
        while source and d.textlength(source, font=fs) > limit - x:
            source = source[:-1].rstrip()
    d.text((x, y + 1), source, font=fs, fill=MUTED)
    return x + d.textlength(source, font=fs)


def pictured_card(d, x, y, w, h, story, scene_h):
    num, key, head, deck, day, status, source, region = story
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=(120, 110, 95))
    SCENES[key](d, (x + 1, y + 1, x + w - 1, y + scene_h))
    # number badge
    d.ellipse([x + 4, y + scene_h + 4, x + 20, y + scene_h + 20], fill=RED)
    d.text((x + 7, y + scene_h + 5), str(num), font=font(SANSB, 11), fill=(255, 255, 255))
    ty = y + scene_h + 4
    f_head = font(SERIFB, 12)
    lines = fit_lines(d, head, f_head, w - 26, 2)
    for ln in lines:
        d.text((x + 24, ty), ln, font=f_head, fill=INK)
        ty += 13
    f_deck = font(SANS, 9)
    for ln in fit_lines(d, deck, f_deck, w - 10, 2):
        d.text((x + 5, ty), ln, font=f_deck, fill=(40, 38, 34))
        ty += 10
    tag_chip(d, x + 5, y + h - 13, day, status, source, limit=x + w - 4)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 246), outline=(120, 110, 95))
    d.text((x + 8, y + 4), "WHERE THE NEWS HAPPENED", font=font(SANSB, 10), fill=INK)
    mx0, my0, mx1, my1 = x + 6, y + 20, x + w - 6, y + h - 28

    def proj(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my0 + (78 - lat) / 140 * (my1 - my0)
        return px, py

    lon = -178
    while lon <= 178:
        lat = -56
        while lat <= 76:
            if any(lo0 <= lon <= lo1 and la0 <= lat <= la1 for lo0, lo1, la0, la1 in LAND_BOXES):
                px, py = proj(lon, lat)
                d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(90, 110, 130))
            lat += 4
        lon += 4
    for i, (lon, lat) in enumerate(PINS, 1):
        px, py = proj(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255))
        d.text((px - 3, py - 6), str(i), font=font(SANSB, 9), fill=(255, 255, 255))
    d.text((x + 8, y + h - 25),
           "1 Spain  2 Taiwan  3 Qatar GP  4 LA  5 Brentford  6 NYC  7 Kunar",
           font=font(SANS, 8), fill=MUTED)
    d.text((x + 8, y + h - 14),
           "8 Israel  9 Bologna  10 USA  11 Myanmar  12 Paris  13 Victoria",
           font=font(SANS, 8), fill=MUTED)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # outer frame
    d.rectangle([2, 2, W - 3, H - 3], outline=RED, width=4)
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=1)

    # ---- masthead
    f_mast = font(SERIFB, 56)
    t = "THE SUNDAY GLOBE"
    d.text(((W - d.textlength(t, font=f_mast)) / 2, 12), t, font=f_mast, fill=INK)
    d.line([(14, 76), (W - 14, 76)], fill=INK, width=2)
    f_sub = font(SANSB, 15)
    t = "SUNDAY 29 NOVEMBER 2026  \u2022  THE WORLD IN ONE PAGE"
    d.text(((W - d.textlength(t, font=f_sub)) / 2, 82), t, font=f_sub, fill=INK)
    f_red = font(SANSB, 13)
    t = "Taiwan counts in: KMT 11, DPP 10  \u2022  Spain votes today  \u2022  Russell on pole for the Qatar GP"
    d.text(((W - d.textlength(t, font=f_red)) / 2, 102), t, font=f_red, fill=RED)

    # ---- region chips (computed from the story list)
    counts = {}
    for s in PICTURED:
        counts[s[7]] = counts.get(s[7], 0) + 1
    for b in BRIEFS:
        counts[b[5]] = counts.get(b[5], 0) + 1
    assert sum(counts.values()) == 40, counts
    chips = [(r, counts[r]) for r in REGIONS] + [("40 STORIES", None), ("13 PICTURED", None)]
    f_chip = font(SANSB, 10)
    total_w = sum(d.textlength((f"{n} {c}" if c is not None else n), font=f_chip) + 16 for n, c in chips)
    total_w += 8 * (len(chips) - 1)
    cx = (W - total_w) / 2
    cy = 120
    for name, cnt in chips:
        label = f"{name} {cnt}" if cnt is not None else name
        cw = d.textlength(label, font=f_chip) + 16
        fill = BLUE if cnt is not None else RED
        d.rounded_rectangle([cx, cy, cx + cw, cy + 18], radius=9, fill=fill)
        d.text((cx + 8, cy + 3), label, font=f_chip, fill=(255, 255, 255))
        cx += cw + 8

    # ---- UTC timeline
    ty0, ty1 = 142, 180
    d.rectangle([10, ty0, W - 10, ty1], fill=CREAM, outline=(120, 110, 95))
    d.text((16, ty0 + 3), "THE DAY IN UTC \u2014 SAT 28 NOV \u2192 SUN 29 NOV",
           font=font(SANSB, 10), fill=INK)
    f_tl = font(SANS, 9)
    f_tlb = font(SANSB, 9)
    colw = (W - 20) / 4
    for i, (when, what) in enumerate(TIMELINE):
        col, row = i % 4, i // 4
        ex = 16 + col * colw
        ey = ty0 + 16 + row * 12
        d.text((ex, ey), when, font=f_tlb, fill=RED)
        d.text((ex + 62, ey), what, font=f_tl, fill=INK)

    # ---- lead row: Taiwan (scene left, text right) + numbers column
    ly, lh = 186, 138
    tai = PICTURED[0]
    d.rectangle([10, ly, 658, ly + lh], fill=CREAM, outline=(120, 110, 95))
    SCENES["taiwan"](d, (11, ly + 1, 300, ly + lh - 1))
    d.ellipse([306, ly + 6, 322, ly + 22], fill=RED)
    d.text((309, ly + 7), "1", font=font(SANSB, 11), fill=(255, 255, 255))
    tx = 328
    f_lead = font(SERIFB, 21)
    d.text((tx, ly + 4), "TAIWAN RESULTS IN", font=f_lead, fill=INK)
    d.text((tx, ly + 28), "KMT 11, DPP 10", font=font(SERIFB, 16), fill=RED)
    f_deck = font(SANS, 10)
    deck = ("KMT takes 11 of 22 mayor/county posts, DPP 10; DPP flips Taichung "
            "and five more. Nuclear referendum No. 22 PASSES: 7,434,677 yes (62%) "
            "vs 4,557,768 no, turnout 62.79%. Chiang Wan-an re-elected Taipei "
            "mayor, 781,312 votes, 53.7%. Final counts done overnight.")
    dy = ly + 52
    for ln in fit_lines(d, deck, f_deck, 658 - tx - 8, 5):
        d.text((tx, dy), ln, font=f_deck, fill=(40, 38, 34))
        dy += 13
    tag_chip(d, tx, ly + lh - 18, "SAT/SUN", "CONFIRMED", "CEC Taiwan")
    # numbers column
    d.rectangle([664, ly, W - 10, ly + lh], fill=CREAM, outline=(120, 110, 95))
    d.text((672, ly + 4), "THE DAY IN NUMBERS", font=font(SANSB, 11), fill=RED)
    ny = ly + 22
    for val, lab in NUMBERS:
        d.text((672, ny), val, font=font(SANSB, 13), fill=RED)
        d.text((742, ny + 1), lab, font=font(SANS, 10), fill=INK)
        ny += 14

    # ---- mid row: 5 pictured scenes
    my, mh = 330, 150
    cw = 197
    for i, story in enumerate(PICTURED[1:6]):
        pictured_card(d, 10 + i * (cw + 4), my, cw, mh, story, 88)

    # ---- small row: 5 pictured scenes
    sy, sh = 486, 140
    for i, story in enumerate([PICTURED[6], PICTURED[7], PICTURED[8], PICTURED[9], PICTURED[11]]):
        pictured_card(d, 10 + i * (cw + 4), sy, cw, sh, story, 80)

    # ---- wide row: Myanmar + Victoria
    wy, wh = 632, 92
    for i, story in enumerate([PICTURED[10], PICTURED[12]]):
        num, key, head, deck, day, status, source, region = story
        x = 10 + i * 504
        w = 500
        d.rectangle([x, wy, x + w, wy + wh], fill=CREAM, outline=(120, 110, 95))
        SCENES[key](d, (x + 1, wy + 1, x + 200, wy + wh - 1))
        tx = x + 208
        d.ellipse([tx, wy + 6, tx + 16, wy + 22], fill=RED)
        d.text((tx + 3, wy + 7), str(num), font=font(SANSB, 11), fill=(255, 255, 255))
        f_head = font(SERIFB, 13)
        d.text((tx + 22, wy + 5), head, font=f_head, fill=INK)
        f_deck = font(SANS, 9.5)
        dy = wy + 26
        for ln in fit_lines(d, deck, f_deck, w - 216, 3):
            d.text((tx, dy), ln, font=f_deck, fill=(40, 38, 34))
            dy += 12
        tag_chip(d, tx, wy + wh - 16, day, status, source)

    # ---- ALSO ON SUNDAY: 27 briefs, 4 columns
    by0 = 730
    d.text((10, by0), "ALSO ON SUNDAY", font=font(SANSB, 11), fill=INK)
    d.line([(10, by0 + 15), (W - 10, by0 + 15)], fill=INK, width=1)
    f_b = font(SANS, 9)
    f_bb = font(SANSB, 9)
    colw = 251
    rows = 7
    for i, (place, head, day, status, source, region) in enumerate(BRIEFS):
        col, row = i // rows, i % rows
        bx = 10 + col * colw
        by = by0 + 20 + row * 14
        d.text((bx, by), place, font=f_bb, fill=RED)
        pw = d.textlength(place, font=f_bb) + 4
        avail = colw - pw - 34
        line = head
        while d.textlength(line, font=f_b) > avail and len(line) > 4:
            line = line.rsplit(" ", 1)[0] if " " in line else line[:-1]
        if line != head:
            line += "..."
        d.text((bx + pw, by), line, font=f_b, fill=INK)
        d.text((bx + colw - 26, by), day, font=f_bb, fill=INK)

    # ---- map + DATE CHECK
    ry, rh = 848, 104
    draw_map(d, 10, ry, 470, rh)
    dx = 486
    d.rectangle([dx, ry, W - 10, ry + rh], fill=(255, 248, 236), outline=RED)
    d.text((dx + 8, ry + 4), "DATE CHECK \u2014 NOT THE WEEKEND'S NEWS",
           font=font(SANSB, 10), fill=RED)
    f_dc = font(SANS, 8.5)
    dy = ry + 18
    for ln in fit_lines(d, DATE_CHECK, f_dc, W - 10 - dx - 14, 9):
        d.text((dx + 7, dy), ln, font=f_dc, fill=(60, 52, 44))
        dy += 10

    # ---- HOW SURE + sources + footer
    fy = 956
    d.text((10, fy), "HOW SURE ARE WE?", font=font(SANSB, 10), fill=INK)
    d.text((10, fy + 13),
           "CONFIRMED = verified by wire/outlet  \u2022  REPORTED = reported, not independently confirmed  \u2022  "
           "CLAIM = one side's claim  \u2022  OFFICIAL = official statement",
           font=font(SANS, 9), fill=MUTED)
    d.text((10, fy + 26),
           "Sources: Reuters \u2022 AP \u2022 BBC \u2022 NYT \u2022 El Pais \u2022 CEC Taiwan \u2022 FIA / Formula 1 \u2022 USGS \u2022 CNN \u2022 "
           "Le Monde / INSEE \u2022 ABC \u2022 NDTV \u2022 ESA \u2022 MSF \u2022 UN News \u2022 SPA \u2022 FIDE \u2022 US Soccer \u2022 MLS \u2022 Davis Cup",
           font=font(SANS, 8.5), fill=MUTED)
    d.line([(10, 992), (W - 10, 992)], fill=RED, width=2)
    f_foot = font(SANSB, 10)
    t = "THE SUNDAY GLOBE \u2014 SUNDAY 29 NOVEMBER 2026 \u2022 40 STORIES \u2022 13 PICTURED \u2022 THE WORLD IN ONE PAGE"
    d.text(((W - d.textlength(t, font=f_foot)) / 2, 996), t, font=f_foot, fill=INK)
    return img


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render().save(out, "PNG", optimize=True)
    print("wrote", out)
