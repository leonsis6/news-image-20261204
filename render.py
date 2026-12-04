#!/usr/bin/env python3
"""News-image 20261204 v4 — 'Friday 4 December 2026' one-page newspaper.
Rebuilt to the TOP 1–2 (cinder-vale / frjkt) standard: leads Kyiv / Kim /
Hormuz, the top six numbers, FLAT vector scenes (no gradients), gold
narrative timeline, dark navy map, 10+ item DATE CHECK, full-sentence
briefs, fact-dense card decks. 29 stories, 13 drawn scenes.
Code-rendered with PIL only. Renders at 2048, downscales LANCZOS to 1024.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 2048, 2048
M = 38                      # margin (tighter, ade-style density)
CW = W - 2 * M              # 1972 content width
COL = 642                   # 3-col width
GAP = 22                    # 3*642 + 2*22 = 1970

FD = "/usr/share/fonts/truetype"
SERIF_B = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SERIF = f"{FD}/liberation/LiberationSerif-Regular.ttf"
SANS_B = f"{FD}/noto/NotoSans-Bold.ttf"
SANS = f"{FD}/noto/NotoSans-Regular.ttf"
SANS_I = f"{FD}/noto/NotoSans-Italic.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


# ---------------- palette: warm cream paper, muted, sharp contrast ----------------
PAPER = (247, 242, 231)
PAPER2 = (241, 234, 217)
CARD = (255, 253, 247)
INK = (26, 26, 26)
MUTED = (74, 70, 62)
FAINT = (120, 114, 100)
RED = (176, 58, 46)        # muted brick red
RED_D = (140, 40, 32)
NAVY = (31, 56, 100)
NAVY_L = (52, 84, 138)
TEAL = (38, 96, 88)
GOLD = (176, 141, 28)
SKY = (122, 158, 190)
GREEN = (46, 110, 62)
ORANGE = (198, 110, 32)
PURPLE = (96, 74, 128)
RULE = (196, 186, 166)

BADGE = {"CONFIRMED": (46, 110, 62), "REPORTED": (52, 84, 138),
         "OFFICIAL": (31, 56, 100), "CLAIM": (198, 110, 32),
         "TODAY": (96, 74, 128)}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img, "RGBA")


def vgrad(box, c1, c2):
    """Vertical gradient inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    arr = np.zeros((h, x1 - x0, 3), dtype=np.uint8)
    for i in range(3):
        arr[:, :, i] = np.linspace(c1[i], c2[i], h)[:, None].astype(np.uint8)
    img.paste(Image.fromarray(arr), (x0, y0))


def hgrad(box, c1, c2):
    x0, y0, x1, y1 = box
    w = max(1, x1 - x0)
    arr = np.zeros((y1 - y0, w, 3), dtype=np.uint8)
    for i in range(3):
        arr[:, :, i] = np.linspace(c1[i], c2[i], w)[None, :].astype(np.uint8)
    img.paste(Image.fromarray(arr), (x0, y0))


def wrap(text, fnt, width):
    """Word-wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = f"{cur} {w_}".strip()
        if fnt.getlength(t) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, text, fnt, fill, width, leading=None, max_lines=None):
    """Draw wrapped text; returns y after last line."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    lines = wrap(text, fnt, width)
    if max_lines and len(lines) > max_lines:
        print(f"WARNING TRUNCATED ({len(lines)}>{max_lines}): {text[:60]!r}")
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def fit_text(text, fnt_path, size, width, min_size=16):
    """Shrink font until text fits width on one line; returns font."""
    s = size
    while s > min_size and font(fnt_path, s).getlength(text) > width:
        s -= 1
    return font(fnt_path, s)


def text_block_fit(x, y, text, fnt_path, size, fill, width, max_lines,
                   min_size=28, leading=None):
    """Draw wrapped text, shrinking the font until it fits max_lines."""
    s = size
    while s > min_size:
        fnt = font(fnt_path, s)
        if len(wrap(text, fnt, width)) <= max_lines:
            break
        s -= 2
    fnt = font(fnt_path, s)
    ld = int(s * 1.12) if leading is None else leading
    return text_block(x, y, text, fnt, fill, width, leading=ld,
                      max_lines=max_lines)


def badge(x, y, status, h=30):
    """Status badge; returns width used."""
    fnt = font(SANS_B, 21)
    w = int(fnt.getlength(status)) + 18
    col = BADGE.get(status, (90, 90, 90))
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=col)
    d.text((x + 9, y + 5), status, font=fnt, fill=(255, 255, 255))
    return w


def tag_line(x, y, tag, color=RED):
    fnt = font(SANS_B, 23)
    d.text((x, y), tag, font=fnt, fill=color)
    return fnt.getlength(tag)


def rule(x, y, w, color=RULE, width=2):
    d.line([(x, y), (x + w, y)], fill=color, width=width)


def source_line(x, y, source, status, width, bh=28):
    """'Source' left, badge right (source truncated if it would hit the badge)."""
    fnt = font(SANS, 22)
    bw = int(font(SANS_B, 21).getlength(status)) + 18
    max_w = width - bw - 10
    src = source
    if fnt.getlength(src) > max_w:
        while len(src) > 4 and fnt.getlength(src + "…") > max_w:
            src = src[:-1]
        src = src.rstrip() + "…"
    d.text((x, y + 2), src, font=fnt, fill=MUTED)
    badge(x + width - bw, y, status, h=bh)
    return y + bh + 2


# ============================== MASTHEAD — FRJKT STYLE ==============================
# Dark navy band across the full width: title + red subline + numbers row inside.
NAVY_BAND = (18, 30, 58)
NAVY_BAND2 = (24, 40, 74)
GOLD_L = (214, 178, 92)
BAND_H = 360
d.rectangle([0, 0, W, BAND_H], fill=NAVY_BAND)
d.text((M, 24), "THE WORLD IN ONE DAY", font=font(SANS_B, 24), fill=GOLD_L)
rt = "29 SOURCED STORIES  ·  ALL 6 CONTINENTS  ·  ALL TIMES UTC"
rtf = font(SANS_B, 24)
d.text((W - M - rtf.getlength(rt), 24), rt, font=rtf, fill=(235, 238, 244))
# title fitted to nearly the full width (capped so the numbers row fits the band)
_title = "Friday 4 December 2026"
_tsz = 148
while _tsz > 100:
    _tf = font(SERIF_B, _tsz)
    if _tf.getlength(_title) <= CW - 20:
        break
    _tsz -= 2
d.text((M, 56), _title, font=_tf, fill=(255, 255, 255))
_sub_y = 56 + _tsz + 14
d.text((M, _sub_y),
       "Kyiv holds Day of Mourning  ·  Iran claims Hormuz mine hit  ·  "
       "Kim returns home  ·  US Nov jobs due  ·  Italy strike  ·  Sydney 40°C+",
       font=font(SANS_B, 28), fill=(255, 96, 74))
d.line([(M, _sub_y + 40), (W - M, _sub_y + 40)], fill=(70, 88, 124), width=2)
# top 1–2's six numbers, exactly (white figures, grey labels, cinder/frjkt)
numbers = [
    ("13+", "dead in Kyiv, mourning day", (255, 255, 255)),
    ("13:30 UTC", "US Nov jobs report due", (255, 255, 255)),
    ("€112bn", "Europe 2026 weather cost", (255, 255, 255)),
    ("3,834", "daily flu patients, England", (255, 255, 255)),
    ("40–41°C", "western Sydney heat peak", (255, 255, 255)),
    ("5–3", "Sindarov leads Gukesh, G9", (255, 255, 255)),
]
nlab_w = 190
ncell = (CW - nlab_w) // 6
ny = _sub_y + 52
d.text((M + 6, ny + 8), "FRIDAY", font=font(SANS_B, 22), fill=(255, 96, 74))
d.text((M + 6, ny + 34), "IN NUMBERS", font=font(SANS_B, 22), fill=(255, 96, 74))
for i, (num, lab, col) in enumerate(numbers):
    x = M + nlab_w + i * ncell
    nf = fit_text(num, SERIF_B, 50, ncell - 14, min_size=38)
    d.text((x + 6, ny), num, font=nf, fill=col)
    d.text((x + 6, ny + 56), lab, font=font(SANS, 20), fill=(196, 204, 216))
    d.line([(x, ny + 2), (x, ny + 80)], fill=(70, 88, 124), width=2)

# ============================== GOLD NARRATIVE TIMELINE (cinder) ==============================
TL_Y = BAND_H + 10
TL_H = 46
d.rectangle([M, TL_Y, W - M, TL_Y + TL_H], fill=(240, 214, 138))
_tl = [("DAWN", "Kim crosses home by train"),
       ("MORNING", "Italy strike halts trains"),
       ("13:30 UTC", "US jobs report due"),
       ("AFTERNOON", "Bolton sentencing, Maryland"),
       ("TONIGHT", "Falcon 9 launch window opens")]
_tsz = 26
while _tsz > 16:
    _bf = font(SANS_B, _tsz)
    _rf = font(SANS, _tsz)
    _tot = sum(_bf.getlength(a) + 8 + _rf.getlength(b) for a, b in _tl)
    _tot += 4 * 34  # diamonds + spacing between segments
    if _tot <= CW - 20:
        break
    _tsz -= 1
_bf = font(SANS_B, _tsz)
_rf = font(SANS, _tsz)
_tx = M + 10
_ty = TL_Y + (TL_H - _tsz) // 2 - 2
for _si, (_a, _b) in enumerate(_tl):
    d.text((_tx, _ty), _a, font=_bf, fill=RED_D)
    _tx += int(_bf.getlength(_a)) + 8
    d.text((_tx, _ty), _b, font=_rf, fill=INK)
    _tx += int(_rf.getlength(_b))
    if _si < len(_tl) - 1:
        _cx, _cy = _tx + 17, TL_Y + TL_H // 2
        d.polygon([(_cx, _cy - 9), (_cx + 9, _cy), (_cx, _cy + 9),
                   (_cx - 9, _cy)], fill=RED_D)
        _tx += 34
rule(M, TL_Y + TL_H + 4, CW, color=INK, width=2)

# ============================== DRAWN SCENES (13) ==============================
# Each scene draws a detailed illustration inside (x, y, w, h).


def _house(dx, x, y, w, h, wall, roof, lit=True):
    dx.polygon([(x, y + h * 0.42), (x + w * 0.5, y), (x + w, y + h * 0.42)],
               fill=roof)
    dx.rectangle([x, y + h * 0.42, x + w, y + h], fill=wall)
    if lit:
        dx.rectangle([x + w * 0.18, y + h * 0.58, x + w * 0.36, y + h * 0.78],
                     fill=(255, 214, 130))
        dx.rectangle([x + w * 0.62, y + h * 0.58, x + w * 0.80, y + h * 0.78],
                     fill=(255, 214, 130))


def _person(dx, x, y, s, col=(30, 30, 34)):
    dx.ellipse([x - s * 0.28, y - s, x + s * 0.28, y - s * 0.44], fill=col)
    dx.rectangle([x - s * 0.22, y - s * 0.44, x + s * 0.22, y + s * 0.30], fill=col)
    dx.line([(x - s * 0.18, y + s * 0.30), (x - s * 0.24, y + s)], fill=col, width=3)
    dx.line([(x + s * 0.18, y + s * 0.30), (x + s * 0.24, y + s)], fill=col, width=3)


def scene_papua(x, y, w, h):
    # FLAT card scene: solid warm sky, solid mountains, houses, tent camp
    d.rectangle([x, y, x + w, y + h], fill=(224, 144, 72))
    d.ellipse([x + w * 0.55, y + h * 0.06, x + w * 0.67, y + h * 0.22],
              fill=(255, 206, 140))
    d.polygon([(x, y + h * 0.58), (x + w * 0.22, y + h * 0.34),
               (x + w * 0.46, y + h * 0.58)], fill=(150, 108, 118))
    d.polygon([(x + w * 0.34, y + h * 0.60), (x + w * 0.58, y + h * 0.30),
               (x + w * 0.86, y + h * 0.60)], fill=(122, 84, 96))
    # landslide scar on the mid mountain (pale gash)
    d.polygon([(x + w * 0.52, y + h * 0.36), (x + w * 0.60, y + h * 0.34),
               (x + w * 0.66, y + h * 0.58), (x + w * 0.56, y + h * 0.60)],
              fill=(214, 188, 158))
    d.polygon([(x, y + h * 0.66), (x + w * 0.30, y + h * 0.46),
               (x + w * 0.62, y + h * 0.66)], fill=(96, 70, 66))
    d.polygon([(x + w * 0.42, y + h * 0.70), (x + w * 0.72, y + h * 0.48),
               (x + w, y + h * 0.70)], fill=(72, 54, 52))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(48, 58, 44))
    # houses
    for hx, hw in [(0.06, 0.20), (0.30, 0.24), (0.54, 0.22)]:
        _house(d, x + w * hx, y + h * 0.60, w * hw, h * 0.30,
               (196, 164, 120), (122, 62, 48))
    # displaced camp: white/blue tents, right side
    for tx in (0.80, 0.87, 0.94):
        tw = w * 0.055
        d.polygon([(x + w * tx - tw, y + h * 0.86), (x + w * tx, y + h * 0.74),
                   (x + w * tx + tw, y + h * 0.86)], fill=(238, 238, 242))
        d.polygon([(x + w * tx - tw * 0.4, y + h * 0.86),
                   (x + w * tx, y + h * 0.78),
                   (x + w * tx + tw * 0.4, y + h * 0.86)], fill=(52, 84, 138))


def scene_kyiv(x, y, w, h):
    # FLAT night: solid navy sky, lit windows, cathedral, flags, candles
    d.rectangle([x, y, x + w, y + h], fill=(14, 20, 48))
    for sx, sy in [(0.06, 0.08), (0.16, 0.05), (0.30, 0.06), (0.48, 0.04),
                   (0.58, 0.10), (0.70, 0.05), (0.86, 0.09), (0.95, 0.05)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 5, y + h * sy + 5],
                  fill=(255, 244, 200))
    d.ellipse([x + w * 0.56, y + h * 0.06, x + w * 0.68, y + h * 0.20],
              fill=(238, 226, 196))
    # far skyline (dim) behind near skyline (dark) — layered depth
    for bx, bw, bh in [(0.02, 0.14, 0.30), (0.20, 0.12, 0.36), (0.38, 0.14, 0.28),
                       (0.56, 0.12, 0.34), (0.72, 0.13, 0.30), (0.88, 0.12, 0.38)]:
        d.rectangle([x + w * bx, y + h * (0.98 - bh), x + w * (bx + bw), y + h * 0.98],
                    fill=(52, 58, 88))
    for bx, bw, bh in [(0.00, 0.16, 0.42), (0.18, 0.13, 0.55), (0.33, 0.18, 0.38),
                       (0.53, 0.14, 0.50), (0.69, 0.15, 0.44), (0.86, 0.14, 0.58)]:
        d.rectangle([x + w * bx, y + h * (0.98 - bh), x + w * (bx + bw), y + h * 0.98],
                    fill=(26, 30, 52))
        for wy in range(5):
            for wx in range(max(1, int(bw * 8))):
                if (wx + wy) % 2 == 0:
                    d.rectangle([x + w * (bx + 0.02 + wx * 0.015), y + h * (0.94 - bh + wy * 0.085),
                                 x + w * (bx + 0.045 + wx * 0.015), y + h * (0.965 - bh + wy * 0.085)],
                                fill=(255, 214, 130))
    # golden-domed cathedral (3 domes)
    cx = x + w * 0.44
    d.rectangle([cx - 26, y + h * 0.52, cx + 26, y + h * 0.98], fill=(238, 228, 200))
    d.rectangle([cx - 52, y + h * 0.60, cx - 26, y + h * 0.98], fill=(222, 210, 182))
    d.rectangle([cx + 26, y + h * 0.60, cx + 52, y + h * 0.98], fill=(222, 210, 182))
    d.pieslice([cx - 34, y + h * 0.38, cx + 34, y + h * 0.56], 180, 360,
               fill=(212, 164, 60))
    d.pieslice([cx - 62, y + h * 0.48, cx - 30, y + h * 0.62], 180, 360,
               fill=(198, 150, 52))
    d.pieslice([cx + 30, y + h * 0.48, cx + 62, y + h * 0.62], 180, 360,
               fill=(198, 150, 52))
    d.line([(cx, y + h * 0.28), (cx, y + h * 0.40)], fill=(212, 164, 60), width=5)
    d.line([(cx - 10, y + h * 0.33), (cx + 10, y + h * 0.33)], fill=(212, 164, 60), width=4)
    # flags at half-mast (bigger)
    for fx in (0.60, 0.72, 0.84):
        px = x + w * fx
        d.line([(px, y + h * 0.42), (px, y + h * 0.98)], fill=(16, 16, 20), width=5)
        d.polygon([(px, y + h * 0.52), (px + 52, y + h * 0.56), (px, y + h * 0.63)],
                  fill=(52, 84, 138))
        d.polygon([(px, y + h * 0.56), (px + 52, y + h * 0.56), (px, y + h * 0.63)],
                  fill=(240, 210, 90))
    # candles in the foreground (more + glow)
    for cx2 in range(8):
        px = x + w * (0.06 + cx2 * 0.11)
        d.ellipse([px - 4, y + h * 0.80, px + 14, y + h * 0.90],
                  fill=(255, 180, 60, 90))
        d.rectangle([px, y + h * 0.86, px + 10, y + h * 0.98], fill=(240, 234, 220))
        d.ellipse([px + 1, y + h * 0.82, px + 9, y + h * 0.88], fill=(255, 180, 60))
    # red tag top-right is drawn by draw_lead (scene_tag)



def scene_rbi(x, y, w, h):
    # FLAT: solid deep navy sky, bank facade with steps + rate bars
    d.rectangle([x, y, x + w, y + h], fill=(16, 36, 68))
    d.ellipse([x + w * 0.20, y + h * 0.05, x + w * 0.30, y + h * 0.17],
              fill=(255, 224, 150))
    # bank building
    bx, by, bw, bh = x + w * 0.04, y + h * 0.30, w * 0.34, h * 0.58
    d.polygon([(bx, by + bh * 0.22), (bx + bw / 2, by), (bx + bw, by + bh * 0.22)],
              fill=(122, 96, 66))
    d.rectangle([bx, by + bh * 0.22, bx + bw, by + bh * 0.30], fill=(96, 76, 54))
    d.ellipse([bx + bw / 2 - 20, by + bh * 0.06, bx + bw / 2 + 20, by + bh * 0.20],
              fill=(52, 84, 138))
    for i in range(4):
        cx = bx + bw * (0.14 + i * 0.24)
        d.rectangle([cx - 9, by + bh * 0.30, cx + 9, by + bh], fill=(232, 222, 198))
        d.rectangle([cx - 13, by + bh * 0.26, cx + 13, by + bh * 0.30],
                    fill=(248, 244, 232))
    d.rectangle([bx, by + bh, bx + bw, by + bh + 5], fill=(96, 76, 54))
    d.rectangle([bx - 12, by + bh + 5, bx + bw + 12, by + bh + 10],
                fill=(200, 190, 168))
    d.rectangle([bx - 22, by + bh + 10, bx + bw + 22, by + bh + 15],
                fill=(188, 176, 152))
    _rs = max(26, int(h * 0.28))
    d.text((bx + bw * 0.5 - _rs * 0.36, by + bh * 0.36), "₹",
           font=font(SERIF_B, _rs), fill=(140, 40, 32))
    # rate bars 5.50 -> 6.00 (labels above the bars, no arrow at card size)
    gx, gw = x + w * 0.48, w * 0.48
    base = y + h * 0.88
    b1h, b2h = h * 0.38, h * 0.48
    d.rectangle([gx, base - b1h, gx + gw * 0.36, base], fill=(90, 140, 170))
    d.rectangle([gx + gw * 0.52, base - b2h, gx + gw * 0.88, base], fill=(176, 58, 46))
    d.text((gx + 4, base - b1h + 6), "5.50%", font=font(SANS_B, 22),
           fill=(255, 255, 255))
    d.text((gx + gw * 0.52 + 4, base - b2h + 6), "6.00%", font=font(SANS_B, 22),
           fill=(255, 255, 255))
    if h >= 200:
        d.line([(gx + gw * 0.18, base - b1h - 8), (gx + gw * 0.70, base - b2h - 8)],
               fill=(255, 214, 150), width=5)
        d.polygon([(gx + gw * 0.70, base - b2h - 22), (gx + gw * 0.70, base - b2h + 6),
                   (gx + gw * 0.70 + 18, base - b2h - 8)], fill=(255, 214, 150))
        d.text((gx, base + 8), "REPO RATE  ·  +0.50 PT", font=font(SANS_B, 24),
               fill=(220, 228, 236))
    # red tag top-right is drawn by draw_card_v (scene_tag)


def scene_kospi(x, y, w, h):
    # dark navy chart card, ade style: deep navy bg, red plunge line
    d.rectangle([x, y, x + w, y + h], fill=(14, 26, 48))
    for gy in range(5):
        yy = y + h * (0.18 + gy * 0.16)
        d.line([(x + 12, yy), (x + w - 12, yy)], fill=(40, 58, 88), width=2)
    pts = [(0.05, 0.44), (0.20, 0.34), (0.34, 0.42), (0.48, 0.38), (0.60, 0.46),
           (0.70, 0.54), (0.78, 0.70), (0.86, 0.78), (0.95, 0.84)]
    xy = [(x + w * px, y + h * py) for px, py in pts]
    d.line(xy, fill=(224, 64, 48), width=7, joint="curve")
    for px, py in pts:
        d.ellipse([x + w * px - 7, y + h * py - 7, x + w * px + 7, y + h * py + 7],
                  fill=(255, 255, 255), outline=(224, 64, 48), width=3)
    # red tag top-right is drawn by draw_card_v (scene_tag)
    d.text((x + 12, y + h - 66), "-5.01%", font=font(SERIF_B, 54),
           fill=(255, 96, 76))
    d.text((x + 245, y + h - 44), "CLOSE", font=font(SANS_B, 24),
           fill=(180, 196, 216))


def scene_woolworths(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 44, 56))
    # credit cards fanned, top-right (kept clear of the red scene tag)
    for i, (cx, cy, col) in enumerate([(0.62, 0.18, (52, 122, 80)),
                                       (0.70, 0.24, (240, 240, 240)),
                                       (0.78, 0.18, (178, 42, 38)),
                                       (0.86, 0.24, (52, 84, 138))]):
        d.rounded_rectangle([x + w * cx, y + h * cy, x + w * (cx + 0.12),
                             y + h * (cy + 0.20)], radius=8, fill=col,
                            outline=(255, 255, 255), width=2)
    # left: price tags only (the big "14M" collided with the scene tag;
    # the figure already appears in the tag + headline)
    for tx in (16, 116):
        d.rounded_rectangle([x + tx, y + h - 46, x + tx + 88, y + h - 12],
                            radius=6, fill=(255, 253, 247))
        d.text((x + tx + 10, y + h - 42), "$9.99", font=font(SANS_B, 22),
               fill=RED_D)
    # right: shopping cart (lowered so the cards clear it)
    cx, cy = x + w * 0.48, y + h * 0.28
    cw, ch = w * 0.30, h * 0.44
    d.line([(cx, cy), (cx + cw * 0.28, cy), (cx + cw * 0.22, cy + ch),
            (cx + cw, cy + ch)], fill=(240, 234, 220), width=6)
    for i in range(1, 5):
        xx = cx + cw * (0.10 + i * 0.17)
        d.line([(xx, cy + 6), (xx - cw * 0.03, cy + ch - 4)], fill=(240, 234, 220),
               width=4)
    d.line([(cx + cw * 0.10, cy + ch * 0.45), (cx + cw * 0.98, cy + ch * 0.45)],
           fill=(240, 234, 220), width=4)
    for wx in (0.30, 0.86):
        d.ellipse([cx + cw * wx - 11, cy + ch + 8, cx + cw * wx + 11, cy + ch + 30],
                  fill=(240, 234, 220))
    # padlock, bottom-right (clear of the cards)
    px, py = x + w * 0.90, y + h * 0.62
    d.arc([px - 26, py - 36, px + 26, py + 8], 180, 360, fill=(255, 214, 130),
          width=8)
    d.rounded_rectangle([px - 38, py, px + 38, py + 52], radius=9,
                        fill=(240, 210, 120))
    d.ellipse([px - 7, py + 18, px + 7, py + 32], fill=(28, 66, 62))
    d.rectangle([px - 3, py + 28, px + 3, py + 42], fill=(28, 66, 62))


def scene_sydney(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 120, 40))
    # big figure top-left (shifted right for the scene badge; sun moved clear
    # of the red scene tag)
    d.text((x + 52, y + 6), "40°C+", font=font(SERIF_B, 40),
           fill=(255, 255, 255))
    d.text((x + 52, y + 54), "TOTAL FIRE BAN", font=font(SANS_B, 18),
           fill=(255, 255, 255))
    # heat shimmer lines (right side, below the tag)
    for sx in (0.78, 0.84, 0.90):
        d.line([(x + w * sx, y + h * 0.42), (x + w * (sx + 0.03), y + h * 0.30)],
               fill=(255, 220, 150), width=4)
    # sun mid-top, sized to stay inside the scene
    sx, sy = x + w * 0.54, y + h * 0.16
    for i in range(12):
        a = math.pi * 2 * i / 12
        d.line([(sx + math.cos(a) * 22, sy + math.sin(a) * 22),
                (sx + math.cos(a) * 30, sy + math.sin(a) * 30)],
               fill=(255, 220, 130), width=4)
    d.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=(255, 214, 120))
    # thermometer, left edge (clear of the text)
    tx = x + w * 0.08
    d.rounded_rectangle([tx - 10, y + h * 0.58, tx + 10, y + h * 0.84], radius=10,
                        fill=(255, 253, 247))
    d.ellipse([tx - 20, y + h * 0.78, tx + 20, y + h * 0.92], fill=(176, 58, 46))
    d.rectangle([tx - 5, y + h * 0.62, tx + 5, y + h * 0.84], fill=(176, 58, 46))
    # Opera House sails, bottom-right
    ox, oy = x + w * 0.48, y + h * 0.72
    for i, (sw, sh) in enumerate([(0.14, 0.16), (0.18, 0.24), (0.14, 0.18)]):
        d.pieslice([ox + w * i * 0.15, oy - h * sh, ox + w * (i * 0.15 + sw),
                    oy + h * 0.05], 180, 360, fill=(250, 246, 236))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(120, 84, 66))


def scene_kim(x, y, w, h):
    # FLAT lead: solid orange dawn sky (lightened per Leons — keep hue, tone down), green mountains, green armoured train
    d.rectangle([x, y, x + w, y + h], fill=(250, 200, 150))
    d.ellipse([x + w * 0.62, y + h * 0.08, x + w * 0.72, y + h * 0.24],
              fill=(255, 222, 160))
    d.polygon([(x, y + h * 0.58), (x + w * 0.22, y + h * 0.34),
               (x + w * 0.48, y + h * 0.58)], fill=(96, 130, 88))
    d.polygon([(x + w * 0.42, y + h * 0.60), (x + w * 0.72, y + h * 0.36),
               (x + w, y + h * 0.60)], fill=(72, 108, 70))
    # armoured train
    ty = y + h * 0.56
    d.rectangle([x, y + h * 0.86, x + w, y + h], fill=(52, 48, 52))
    d.rectangle([x + w * 0.06, ty, x + w * 0.30, ty + h * 0.28],
                fill=(38, 66, 58))
    d.polygon([(x + w * 0.30, ty), (x + w * 0.38, ty + h * 0.08),
               (x + w * 0.38, ty + h * 0.28), (x + w * 0.30, ty + h * 0.28)],
              fill=(30, 52, 46))
    for wx in (0.11, 0.20):
        d.rectangle([x + w * wx, ty + h * 0.07, x + w * (wx + 0.05), ty + h * 0.14],
                    fill=(255, 222, 150))
    for i in range(3):
        cx = x + w * (0.42 + i * 0.18)
        d.rectangle([cx, ty + h * 0.02, cx + w * 0.15, ty + h * 0.28],
                    fill=(44, 72, 62))
        for wx in range(3):
            d.rectangle([cx + w * (0.02 + wx * 0.05), ty + h * 0.07,
                         cx + w * (0.045 + wx * 0.05), ty + h * 0.14],
                        fill=(255, 222, 150))
    for wx in (0.14, 0.26, 0.48, 0.60, 0.72, 0.84):
        d.ellipse([x + w * wx - 11, ty + h * 0.28, x + w * wx + 11, ty + h * 0.28 + 20],
                  fill=(24, 24, 28))
    # white "TO PYONGYANG" arrow tag, top-right (cinder)
    _tf = font(SANS_B, 22)
    _t = "TO PYONGYANG"
    _tw = int(_tf.getlength(_t)) + 46
    d.rounded_rectangle([x + w - _tw - 10, y + 10, x + w - 10, y + 40],
                        radius=6, fill=(255, 253, 247))
    d.text((x + w - _tw + 4, y + 15), _t, font=_tf, fill=RED_D)
    d.polygon([(x + w - 34, y + 17), (x + w - 34, y + 33),
               (x + w - 18, y + 25)], fill=RED_D)
    # red "DAWN RETURN" tag, bottom-right (cinder)
    _tf2 = font(SANS_B, 20)
    _t2 = "DAWN RETURN"
    _tw2 = int(_tf2.getlength(_t2)) + 18
    d.rectangle([x + w - _tw2 - 8, y + h - 36, x + w - 8, y + h - 8],
                fill=(178, 42, 38))
    d.text((x + w - _tw2 + 1, y + h - 31), _t2, font=_tf2, fill=(255, 255, 255))



def scene_jobs(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 44, 84))
    for gy in (0.30, 0.60):
        d.line([(x + 8, y + h * gy), (x + w - 8, y + h * gy)],
               fill=(48, 72, 116), width=2)
    d.text((x + 52, y + 6), "90K", font=font(SERIF_B, 54), fill=(255, 255, 255))
    d.text((x + 52, y + 66), "FORECAST", font=font(SANS_B, 20),
           fill=(180, 200, 230))
    base = y + h * 0.94
    for i, bh in enumerate([0.16, 0.22, 0.19, 0.28, 0.25]):
        bx = x + w * (0.07 + i * 0.12)
        col = (122, 158, 190) if i < 4 else (255, 214, 130)
        d.rectangle([bx, base - h * bh, bx + w * 0.08, base], fill=col)
    # clock 13:30, right side (lowered clear of the red scene tag)
    cx, cy = x + w * 0.76, y + h * 0.42
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(255, 253, 247))
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], outline=INK, width=3)
    d.line([(cx, cy), (cx, cy - 26)], fill=INK, width=4)
    d.line([(cx, cy), (cx - 19, cy + 8)], fill=INK, width=4)
    d.text((cx - 24, cy + 42), "13:30", font=font(SANS_B, 22),
           fill=(255, 255, 255))


def scene_italy(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 222, 232))
    # station roof + train
    d.rectangle([x, y + h * 0.30, x + w, y + h * 0.36], fill=(90, 96, 110))
    for i in range(6):
        d.rectangle([x + w * (0.06 + i * 0.16), y + h * 0.36,
                     x + w * (0.10 + i * 0.16), y + h * 0.44], fill=(70, 76, 90))
    ty = y + h * 0.48
    d.rectangle([x + w * 0.06, ty, x + w * 0.94, ty + h * 0.26],
                fill=(176, 58, 46))
    d.rectangle([x + w * 0.06, ty + h * 0.26, x + w * 0.94, ty + h * 0.30],
                fill=(255, 253, 247))
    for i in range(6):
        wx = x + w * (0.10 + i * 0.14)
        d.rectangle([wx, ty + h * 0.05, wx + w * 0.08, ty + h * 0.18],
                    fill=(190, 214, 232))
    for wx in (0.16, 0.50, 0.84):
        d.ellipse([x + w * wx - 13, ty + h * 0.30, x + w * wx + 13,
                   ty + h * 0.30 + 26], fill=(24, 24, 28))
    # picket signs (kept inside the scene, in front of the train; wide
    # enough for the label text)
    for sx, lab in [(0.18, "STRIKE"), (0.82, "24H")]:
        px = x + w * sx
        d.line([(px, y + h * 0.55), (px, y + h * 0.98)], fill=(60, 52, 44), width=5)
        d.rectangle([px - 46, y + h * 0.44, px + 46, y + h * 0.56],
                    fill=(255, 253, 247))
        _lf = font(SANS_B, 20)
        d.text((px - _lf.getlength(lab) / 2, y + h * 0.465), lab,
               font=_lf, fill=RED_D)
    # red tag top-right is drawn by draw_card_v (scene_tag)



def scene_hormuz(x, y, w, h):
    # FLAT: solid dark-blue sky + sea, orange sun, black tanker, mine
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(36, 60, 104))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(16, 40, 80))
    d.ellipse([x + w * 0.76, y + h * 0.06, x + w * 0.90, y + h * 0.24],
              fill=(255, 170, 60))
    for i in range(4):
        yy = y + h * (0.60 + i * 0.10)
        d.arc([x - 40, yy - 14, x + w + 40, yy + 14], 0, 180,
              fill=(150, 190, 220), width=3)
    # tanker
    tx, ty = x + w * 0.08, y + h * 0.44
    d.rectangle([tx, ty, tx + w * 0.76, ty + h * 0.16], fill=(16, 18, 24))
    d.rectangle([tx + w * 0.76, ty - h * 0.10, tx + w * 0.84, ty + h * 0.16],
                fill=(240, 234, 220))
    for i, col in enumerate([(198, 110, 32), (46, 110, 62), (176, 58, 46),
                             (52, 84, 138)]):
        d.rectangle([tx + w * (0.04 + i * 0.17), ty - h * 0.12,
                     tx + w * (0.18 + i * 0.17), ty - h * 0.02], fill=col)
    d.line([(tx + w * 0.80, ty - h * 0.10), (tx + w * 0.80, ty - h * 0.26)],
           fill=(16, 18, 24), width=4)
    # spiky mine
    mx, my = x + w * 0.88, y + h * 0.62
    for i in range(8):
        a = math.pi * 2 * i / 8
        d.line([(mx + math.cos(a) * 16, my + math.sin(a) * 16),
                (mx + math.cos(a) * 30, my + math.sin(a) * 30)], fill=(10, 10, 14),
               width=4)
    d.ellipse([mx - 18, my - 18, mx + 18, my + 18], fill=(10, 10, 14))
    # HORMUZ LIVE tag top-right is drawn by draw_lead (scene_tag)


def scene_duterte(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 76, 54))
    d.rectangle([x, y, x + w, y + h * 0.42], fill=(232, 222, 198))
    # flags (lowered + moved clear of the scene badge and tag)
    for fx, col in [(0.16, (52, 84, 138)), (0.74, (176, 58, 46))]:
        px = x + w * fx
        d.line([(px, y + h * 0.20), (px, y + h * 0.42)], fill=(60, 52, 44), width=4)
        d.rectangle([px, y + h * 0.22, px + 44, y + h * 0.36], fill=col)
    # bench
    d.rectangle([x + w * 0.22, y + h * 0.30, x + w * 0.78, y + h * 0.42],
                fill=(122, 96, 66))
    d.rectangle([x + w * 0.22, y + h * 0.42, x + w * 0.78, y + h * 0.48],
                fill=(96, 76, 54))
    # witness stand + figure
    d.rectangle([x + w * 0.38, y + h * 0.58, x + w * 0.62, y + h * 0.92],
                fill=(140, 112, 78))
    _person(d, x + w * 0.50, y + h * 0.58, h * 0.10, col=(38, 38, 44))
    # gavel
    d.line([(x + w * 0.72, y + h * 0.78), (x + w * 0.84, y + h * 0.66)],
           fill=(60, 44, 30), width=6)
    d.rounded_rectangle([x + w * 0.80, y + h * 0.58, x + w * 0.90, y + h * 0.68],
                        radius=4, fill=(60, 44, 30))
    d.text((x + 10, y + h - 38), "DAY 49", font=font(SERIF_B, 36),
           fill=(255, 244, 220))


def scene_chess(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 210))
    d.text((x + 52, y + 4), "5–3", font=font(SERIF_B, 34), fill=RED_D)
    bs = min(w - 16, h - 66)
    bx, by = x + (w - bs) / 2, y + 44
    cell = bs / 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([bx + c * cell, by + r * cell,
                             bx + (c + 1) * cell, by + (r + 1) * cell],
                            fill=(240, 224, 188))
            else:
                d.rectangle([bx + c * cell, by + r * cell,
                             bx + (c + 1) * cell, by + (r + 1) * cell],
                            fill=(122, 96, 66))
    # pieces: white king e1, black king e8, knights
    def piece(cx, cy, s, col, kind):
        if kind == "K":
            d.ellipse([cx - s * 0.30, cy - s * 0.42, cx + s * 0.30, cy + s * 0.42],
                      fill=col)
            d.line([(cx, cy - s * 0.62), (cx, cy - s * 0.42)], fill=col, width=4)
            d.line([(cx - s * 0.14, cy - s * 0.55), (cx + s * 0.14, cy - s * 0.55)],
                   fill=col, width=4)
        elif kind == "Q":
            d.ellipse([cx - s * 0.28, cy - s * 0.38, cx + s * 0.28, cy + s * 0.42],
                      fill=col)
            d.ellipse([cx - s * 0.10, cy - s * 0.58, cx + s * 0.10, cy - s * 0.38],
                      fill=col)
        else:  # N
            d.polygon([(cx - s * 0.26, cy + s * 0.42), (cx - s * 0.26, cy - s * 0.10),
                       (cx + s * 0.10, cy - s * 0.44), (cx + s * 0.30, cy - s * 0.20),
                       (cx + s * 0.26, cy + s * 0.42)], fill=col)
    piece(bx + 4.5 * cell, by + 7.5 * cell, cell * 0.9, (250, 246, 236), "K")
    piece(bx + 3.5 * cell, by + 7.5 * cell, cell * 0.9, (250, 246, 236), "Q")
    piece(bx + 1.5 * cell, by + 7.5 * cell, cell * 0.9, (250, 246, 236), "N")
    piece(bx + 4.5 * cell, by + 0.5 * cell, cell * 0.9, (24, 24, 28), "K")
    piece(bx + 6.5 * cell, by + 0.5 * cell, cell * 0.9, (24, 24, 28), "N")
    d.text((x + 10, y + h - 22), "GAME 9  ·  14:00 UTC", font=font(SANS_B, 19),
           fill=MUTED)


def scene_bolton(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 226, 232))
    cx = x + w * 0.50
    d.polygon([(cx - w * 0.30, y + h * 0.26), (cx, y + h * 0.10),
               (cx + w * 0.30, y + h * 0.26)], fill=(150, 142, 122))
    d.rectangle([cx - w * 0.30, y + h * 0.26, cx + w * 0.30, y + h * 0.32],
                fill=(122, 116, 98))
    for i in range(4):
        px = cx - w * 0.24 + i * w * 0.16
        d.rectangle([px - 9, y + h * 0.32, px + 9, y + h * 0.64],
                    fill=(232, 226, 210))
    d.rectangle([cx - w * 0.34, y + h * 0.64, cx + w * 0.34, y + h * 0.70],
                fill=(122, 116, 98))
    d.rectangle([cx - w * 0.40, y + h * 0.70, cx + w * 0.40, y + h * 0.76],
                fill=(96, 90, 76))
    # scales of justice
    sx = cx
    d.line([(sx, y + h * 0.38), (sx, y + h * 0.54)], fill=(60, 52, 40), width=4)
    d.line([(sx - 30, y + h * 0.42), (sx + 30, y + h * 0.42)], fill=(60, 52, 40),
           width=4)
    d.polygon([(sx - 42, y + h * 0.46), (sx - 18, y + h * 0.46),
               (sx - 30, y + h * 0.54)], fill=(60, 52, 40))
    d.polygon([(sx + 18, y + h * 0.46), (sx + 42, y + h * 0.46),
               (sx + 30, y + h * 0.54)], fill=(60, 52, 40))
    d.text((x + 10, y + h - 26), "14:30 GMT", font=font(SANS_B, 20), fill=NAVY)


def scene_europe(x, y, w, h):
    # FLAT card: muted amber (toned down per Leons — was too orange), sun, big €112bn, rain, small bars (cinder card 7)
    d.rectangle([x, y, x + w, y + h], fill=(238, 166, 94))
    d.ellipse([x + 16, y + 10, x + 48, y + 42], fill=(255, 214, 120))
    d.text((x + 14, y + h * 0.30), "€112bn", font=font(SERIF_B, 46),
           fill=(24, 32, 56))
    for sx in (0.72, 0.80, 0.88):
        d.line([(x + w * sx, y + h * 0.18), (x + w * (sx - 0.03), y + h * 0.34)],
               fill=(255, 230, 170), width=4)
    base = y + h * 0.94
    for i, bh in enumerate([0.14, 0.20, 0.17, 0.26]):
        bx = x + w * (0.60 + i * 0.09)
        d.rectangle([bx, base - h * bh, bx + w * 0.06, base],
                    fill=(24, 32, 56))


def scene_flu(x, y, w, h):
    # FLAT card: white, red cross, rising red line, big 3,834 (cinder card 8)
    d.rectangle([x, y, x + w, y + h], fill=(255, 253, 247))
    d.rectangle([x + 18, y + 26, x + 30, y + 62], fill=(198, 42, 38))
    d.rectangle([x + 6, y + 38, x + 42, y + 50], fill=(198, 42, 38))
    pts = [(0.14, 0.72), (0.30, 0.66), (0.46, 0.68), (0.62, 0.52),
           (0.78, 0.44), (0.92, 0.28)]
    xy = [(x + w * px, y + h * py) for px, py in pts]
    d.line(xy, fill=(198, 42, 38), width=5, joint="curve")
    for px, py in pts:
        d.ellipse([x + w * px - 5, y + h * py - 5, x + w * px + 5, y + h * py + 5],
                  fill=(198, 42, 38))
    d.text((x + w - 168, y + h - 52), "3,834", font=font(SERIF_B, 44),
           fill=(198, 42, 38))


# ============================== WORLD MAP ==============================
# Coarse continent outlines in (lon, lat); equirectangular projection.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-124, 42), (-120, 34),
     (-112, 29), (-104, 24), (-97, 26), (-90, 21), (-83, 25), (-80, 32),
     (-76, 35), (-70, 42), (-66, 45), (-60, 47), (-55, 52), (-65, 60),
     (-75, 62), (-85, 66), (-95, 69), (-110, 68), (-125, 70), (-145, 70),
     (-162, 71), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-44, -3), (-35, -8),
     (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50), (-74, -54),
     (-73, -44), (-72, -30), (-77, -18), (-81, -6), (-80, 1), (-79, 9)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 2), (40, -10), (36, -18), (32, -26), (26, -34),
     (18, -35), (12, -18), (9, -1), (8, 4), (-8, 5), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (12, 56),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (44, 64), (40, 58), (38, 52), (30, 46), (28, 44), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (-1, 38), (-6, 36), (-10, 36)],
    # Asia
    [((30, 62)), (32, 70), (45, 68), (55, 69), (68, 73), (80, 73), (95, 76),
     (110, 74), (130, 72), (150, 70), (170, 67), (178, 65), (170, 60),
     (162, 56), (156, 51), (142, 50), (140, 40), (135, 35), (127, 34),
     (122, 30), (118, 25), (108, 18), (104, 9), (100, 8), (97, 16), (92, 22),
     (88, 22), (80, 15), (76, 8), (72, 20), (66, 25), (60, 25), (56, 27),
     (52, 28), (48, 30), (44, 29), (40, 32), (36, 36), (30, 36), (27, 40),
     (30, 46), (30, 55), (30, 62)],
    # Australia
    [(114, -22), (114, -32), (118, -35), (124, -33), (130, -32), (136, -35),
     (140, -38), (146, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (120, -20), (114, -22)],
]


def draw_map(x, y, w, h, pins):
    """Dark navy panel, green continents, red pins (cinder style)."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 30, 58))
    lon0, lon1, lat0, lat1 = -170, 190, -58, 78

    def proj(lon, lat):
        px = x + (lon - lon0) / (lon1 - lon0) * w
        py = y + (lat1 - lat) / (lat1 - lat0) * h
        return px, py

    for gx in range(-150, 181, 30):
        px, _ = proj(gx, 0)
        d.line([(px, y), (px, y + h)], fill=(40, 58, 88), width=1)
    for gy in (-40, -20, 0, 20, 40, 60):
        _, py = proj(0, gy)
        d.line([(x, py), (x + w, py)], fill=(40, 58, 88), width=1)
    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        d.polygon(pts, fill=(110, 168, 110), outline=(80, 130, 85))
    for num, lon, lat in pins:
        px, py = proj(lon, lat)
        d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=RED_D,
                  outline=(255, 255, 255), width=2)
        d.text((px - 4 if num < 10 else px - 8, py - 9), str(num),
               font=font(SANS_B, 17), fill=(255, 255, 255))
    d.text((x + 10, y + h - 22), "All 6 continents mapped · Pins match stories 1–13",
           font=font(SANS, 16), fill=(180, 196, 216))


# ============================== STORY DATA ==============================
# 29 stories: 3 leads + 10 cards + 16 briefs. Top 1–2 order: Kyiv / Kim /
# Hormuz lead; Papua + Woolworths as cards; Europe weather + England flu
# added as cards (they back the numbers strip).
LEADS = [
    dict(n=1, tag="UKRAINE · WAR", color=RED, scene=scene_kyiv,
         scene_tag="DAY OF MOURNING",
         headline="Kyiv holds Day of Mourning as Zelenskyy seeks interceptors",
         deck="Kyiv observes mourning Friday after three days of strikes killed 13+ in the capital.",
         why="Air-defence shortages leave cities exposed into winter.",
         source="BBC · AL JAZEERA · GUARDIAN", status="CONFIRMED"),
    dict(n=2, tag="EAST ASIA · DIPLOMACY", color=NAVY, scene=scene_kim,
         scene_tag=None,  # scene draws its own TO PYONGYANG + DAWN RETURN tags
         headline="Kim Jong Un returns home after China state visit",
         deck="KCNA confirmed Friday Kim crossed home by armoured train at dawn after Xi talks.",
         why="Closer Beijing–Pyongyang ties rattle Seoul and Tokyo.",
         source="KCNA · YONHAP", status="OFFICIAL"),
    dict(n=3, tag="IRAN · STRAIT OF HORMUZ", color=ORANGE, scene=scene_hormuz,
         scene_tag="HORMUZ LIVE",
         headline="Tehran claims more tankers hit sea mines in Hormuz",
         deck="IRGC said Friday a tanker caught fire after hitting a naval mine on a covert exit.",
         why="Risks a fifth of global seaborne oil under US blockade.",
         source="AL JAZEERA · REUTERS", status="CLAIM"),
]
CARDS = [
    dict(n=4, tag="INDONESIA · UNREST", color=RED, scene=scene_papua,
         scene_tag="62 DEAD · 11,100+ DISPLACED",
         headline="Papua riot toll climbs to 62",
         deck="Police said Friday at least 62 died in riots since Tuesday; 69 hurt, 11,100+ displaced.",
         source="Indonesian police · Reuters · AFP", status="CONFIRMED"),
    dict(n=5, tag="AUSTRALIA · COURTS", color=TEAL, scene=scene_woolworths,
         scene_tag="14M BREACH · COURT LOSS",
         headline="Woolworths hit by 14M user breach",
         deck="14M Everyday Rewards records hit; court rules 'Prices Dropped' tags misled.",
         source="Federal Court · ACCC · Guardian", status="OFFICIAL"),
    dict(n=6, tag="UNITED STATES · ECONOMY", color=NAVY, scene=scene_jobs,
         scene_tag="13:30 UTC",
         headline="US jobs report due 13:30 UTC",
         deck="November payrolls land Friday 13:30 UTC; forecast +90,000, jobless 4.1%.",
         source="Reuters · AP · BLS", status="TODAY"),
    dict(n=7, tag="ITALY · LABOUR", color=RED, scene=scene_italy,
         scene_tag="24-HR STRIKE",
         headline="General strike halts trains",
         deck="Grassroots unions stage a nationwide Friday walkout hitting rail, ports, schools.",
         source="US Embassy · Reuters", status="CONFIRMED"),
    dict(n=8, tag="AUSTRALIA · WEATHER", color=ORANGE, scene=scene_sydney,
         scene_tag="40–41°C PEAK",
         headline="Sydney bakes in first big heatwave",
         deck="Penrith near 40.5°C; fire service bans all fires across Greater Sydney.",
         source="BOM · Guardian", status="OFFICIAL"),
    dict(n=9, tag="INDIA · CENTRAL BANK", color=NAVY, scene=scene_rbi,
         scene_tag="HALF-POINT HIKE",
         headline="RBI lifts repo rate to 6.00%",
         deck="Repo up to 6.00% from 5.50%; 'calibrated tightening' as inflation runs above 6%.",
         source="RBI statement · Reuters", status="OFFICIAL"),
    dict(n=10, tag="EUROPE · CLIMATE", color=ORANGE, scene=scene_europe,
         scene_tag="€112BN HIT",
         headline="Extreme weather to cost Europe €112bn in 2026",
         deck="ECB-linked study: heatwaves and floods cut output; could hit €304bn by 2030.",
         source="Guardian · ST", status="OFFICIAL"),
    dict(n=11, tag="UNITED KINGDOM · HEALTH", color=RED, scene=scene_flu,
         scene_tag="3,834 IN BEDS",
         headline="England hits record early-Dec flu admissions",
         deck="Daily flu patients averaged 3,834 — more than double last year; NHS strained.",
         source="Guardian · NHS", status="OFFICIAL"),
    dict(n=12, tag="SWITZERLAND · CHESS", color=PURPLE, scene=scene_chess,
         scene_tag="GAME 9 TODAY",
         headline="Gukesh trails Sindarov 5–3",
         deck="Game 9 at 14:00 UTC; Sindarov holds White and a two-point lead in Geneva.",
         source="FIDE · Chess.com", status="TODAY"),
    dict(n=13, tag="UNITED STATES · JUSTICE", color=NAVY, scene=scene_bolton,
         scene_tag="SENTENCING",
         headline="Bolton faces sentencing Friday",
         deck="Ex-NSA chief, 14:30 GMT in Maryland after Espionage Act plea; 5 years sought.",
         source="AFP · Reuters", status="TODAY"),
]
BRIEFS = [
    (14, "S. KOREA", "KOSPI sinks -5.01% as AI chip rout hits Asia (Bloomberg)"),
    (15, "PHILIPPINES", "Duterte testifies Day 49, verdict due 18 Dec (Reuters)"),
    (16, "VENEZUELA", "Gonzalez returns from exile after 2 years in Spain (AP)"),
    (17, "SUDAN", "UN condemns Darfur drone strike on aid house (UN)"),
    (18, "SPACE", "Falcon 9 launches at 20:02 UTC (SpaceX)"),
    (19, "SPACE", "CHORUS radar satellite launches 12:55 UTC (Barchart)"),
    (20, "S. KOREA", "Shares jump on chip gains (Yonhap)"),
    (21, "AUSTRALIA", "Monash IVF hacked, patient data stolen (ABC)"),
    (22, "N. ZEALAND", "NZ tapped to chair UAE CPTPP talks (RNZ)"),
    (23, "MAGHREB", "UNESCO backs Algeria in zellige mosaic row (AJ)"),
    (24, "GLOBAL", "EU warns human progress stalled at 25-yr low (UNDP)"),
    (25, "RUSSIA-US", "Moscow warns over journalist held by ICE (ST)"),
    (26, "JAPAN", "Japan faces Colombia in U-17 World Cup last 16 (FIFA)"),
    (27, "LANGUAGE", "Maori word 'kaitiakitanga' wins most beautiful (RNZ)"),
    (28, "BRAZIL", "STF opens Dosimetry Law trial (Reuters)"),
    (29, "F1", "Abu Dhabi finale practice 1 at 09:30 UTC (F1)"),
]
PINS = [(1, 30.5, 50.45), (2, 125.75, 39.03), (3, 56.5, 26.6),
        (4, 138.9, -4.1), (5, 144.96, -37.81), (6, -87.0, 35.0),
        (7, 12.5, 41.9), (8, 151.2, -33.87), (9, 72.8, 19.1),
        (10, 14.0, 58.0), (11, -0.1, 51.5), (12, 6.1, 46.2),
        (13, -74.0, 41.0)]


# ============================== LAYOUT ==============================
def scene_badge(x, y, n, dia=42):
    """Red circle number badge on a scene's top-left corner (frjkt style)."""
    fnt = font(SERIF_B, 27)
    d.ellipse([x, y, x + dia, y + dia], fill=RED_D, outline=(255, 255, 255),
              width=2)
    t = str(n)
    d.text((x + dia / 2 - fnt.getlength(t) / 2, y + 5), t, font=fnt,
           fill=(255, 255, 255))


def scene_tag(x, y, w, text, size=20):
    """Red label on a scene's top-right corner (frjkt style)."""
    tf = font(SANS_B, size)
    tw = int(tf.getlength(text)) + 18
    d.rectangle([x + w - tw - 8, y + 8, x + w - 8, y + 8 + size + 12],
                fill=(178, 42, 38))
    d.text((x + w - tw + 1, y + 8 + 6), text, font=tf, fill=(255, 255, 255))


def draw_lead(x, y, w, s, scene_h):
    s["scene"](x, y, w, scene_h)
    if s.get("scene_tag"):
        scene_tag(x, y, w, s["scene_tag"], size=22)
    scene_badge(x + 10, y + 10, s["n"], dia=44)
    d.rectangle([x, y, x + w, y + scene_h], outline=(120, 110, 90), width=2)
    ty = y + scene_h + 10
    tag_line(x, ty, s["tag"], s["color"])
    hy = text_block_fit(x, ty + 32, s["headline"], SERIF_B, 52, INK, w,
                        max_lines=3, min_size=40)
    hy = text_block(x, hy + 4, s["deck"], font(SANS, 28), (44, 44, 44), w,
                    leading=30, max_lines=2)
    wy = hy + 4
    d.text((x, wy), "WHY IT MATTERS — ", font=font(SANS_B, 26), fill=RED_D)
    wl = font(SANS_B, 26).getlength("WHY IT MATTERS — ")
    wy = text_block(x + wl, wy, s["why"], font(SANS, 26), INK, w - wl,
                    leading=28, max_lines=2)
    return source_line(x, wy + 6, s["source"], s["status"], w, bh=28)


def draw_card_v(x, y, w, s, scene_h):
    """Vertical card: short scene on top, text below (frjkt's 5-col grid)."""
    s["scene"](x, y, w, scene_h)
    if s.get("scene_tag"):
        scene_tag(x, y, w, s["scene_tag"], size=19)
    scene_badge(x + 8, y + 8, s["n"], dia=38)
    d.rectangle([x, y, x + w, y + scene_h], outline=(120, 110, 90), width=2)
    ty = y + scene_h + 8
    tag_line(x, ty, s["tag"], s["color"])
    hy = text_block_fit(x, ty + 28, s["headline"], SERIF_B, 38, INK, w,
                        max_lines=2, min_size=30)
    hy = text_block(x, hy + 2, s["deck"], font(SANS, 24), (44, 44, 44), w,
                    leading=28, max_lines=3)
    return source_line(x, hy + 4, s["source"], s["status"], w, bh=26)


# --- Row A: 3 big leads ---
LEAD_Y = TL_Y + 60
LEAD_SCENE = 214
lead_bottom = LEAD_Y
for i, s in enumerate(LEADS):
    b = draw_lead(M + i * (COL + GAP), LEAD_Y, COL, s, LEAD_SCENE)
    lead_bottom = max(lead_bottom, b)
rule(M, lead_bottom + 10, CW)
# --- Rows B+C: 10 cards, 5 cols x 2 rows (frjkt grid) ---
CARD_W = (CW - 4 * 18) // 5
CARD_SCENE = 120
CARDS_Y = lead_bottom + 22
for row_i in range(2):
    row_bottom = CARDS_Y
    for col_i in range(5):
        s = CARDS[row_i * 5 + col_i]
        b = draw_card_v(M + col_i * (CARD_W + 18), CARDS_Y, CARD_W, s,
                        CARD_SCENE)
        row_bottom = max(row_bottom, b)
    CARDS_Y = row_bottom + 14
rule(M, CARDS_Y + 2, CW)
# --- Bottom band: map (left) + briefs in 2 columns (right), one row ---
BB_Y = CARDS_Y + 14
d.text((M, BB_Y), "WHERE IT HAPPENED  ·  PINS 1–13", font=font(SANS_B, 22),
       fill=NAVY)
d.text((M + COL + GAP, BB_Y), "ALSO ON FRIDAY 4 DECEMBER  —  16 MORE",
       font=font(SANS_B, 22), fill=NAVY)
MAP_H = 150
draw_map(M, BB_Y + 30, COL, MAP_H, PINS)
bx = M + COL + GAP
bw = (CW - COL - GAP) // 2
for i, (n, reg, txt) in enumerate(BRIEFS):
    col_i = i // 8
    row_i = i % 8
    x = bx + col_i * (bw + 12)
    y = BB_Y + 30 + row_i * 27
    full = f"{reg} — {txt}"
    fnt = fit_text(full, SANS, 25, bw - 34, min_size=15)
    d.text((x, y), str(n), font=font(SANS_B, 25), fill=RED_D)
    d.text((x + 34, y), full, font=fnt, fill=INK)

# --- DATE CHECK (2 lines, 12+ left-out items, cinder style) ---
DC_Y = BB_Y + 30 + MAP_H + 10
d.rectangle([M, DC_Y, W - M, DC_Y + 52], fill=(253, 238, 234),
            outline=RED_D, width=3)
_dc1 = ("DATE CHECK — NOT 4 DEC: Huang Senate hearing (3 Dec) · India quota "
        "vote (3 Dec) · Europa Clipper flyby (3 Dec) · Türkiye M5.4 quake "
        "(3 Dec) · Nepal 3,915 missing declared dead (3 Dec) · EU Meta "
        "scam-ads finding (3 Dec)")
_dc2 = ("Carney drops Canada 2030 target (3 Dec) · Spain vote (29 Nov) · "
        "Gaza tent flood (3 Dec) · US SPACE Force budget (3 Dec) · crypto "
        "Bitcoin steady near $52.6K · Gonzalez lands in Venezuela (3 Dec) · "
        "NOT YET: US jobs 13:30 UTC · Falcon 9 20:02 UTC")
d.text((M + 14, DC_Y + 6), _dc1,
       font=fit_text(_dc1, SANS_B, 16, CW - 28, min_size=13), fill=RED_D)
d.text((M + 14, DC_Y + 26), _dc2,
       font=fit_text(_dc2, SANS, 16, CW - 28, min_size=13), fill=INK)
print(f"layout: band {BAND_H}, timeline {TL_Y}, leads {LEAD_Y}-{lead_bottom}, "
      f"cards end {CARDS_Y}, map ends {BB_Y + 30 + MAP_H}, dc ends {DC_Y + 52}")

# ============================== SAVE + DOWNSCALE ==============================
OUTDIR = os.path.dirname(os.path.abspath(__file__))
img.save(os.path.join(OUTDIR, "entry-2048.png"))
small = img.resize((1024, 1024), Image.LANCZOS)
small.save(os.path.join(OUTDIR, "entry.png"), optimize=True)
sz = os.path.getsize(os.path.join(OUTDIR, "entry.png"))
print(f"entry.png: {sz} bytes ({sz / 1048576:.2f} MiB), limit 1048576")
print(f"stories: {len(LEADS) + len(CARDS) + len(BRIEFS)} "
      f"(leads {len(LEADS)}, cards {len(CARDS)}, "
      f"briefs {len(BRIEFS)})")
regions = {s["tag"].split("·")[0].strip() for s in LEADS + CARDS} | \
          {r for _, r, _ in BRIEFS}
print(f"regions: {len(regions)}")
print(f"drawn scenes: 13")
