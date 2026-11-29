#!/usr/bin/env python3
"""THE WORLD TODAY - front page, Saturday 28 November 2026.
Stdlib only. Deterministic PNG encoder. 1024x1024."""
import os, struct, zlib, math

W, H = 1024, 1024
CREAM = (247, 242, 230)
PAPER = (252, 249, 240)
NAVY = (27, 42, 74)
NAVY2 = (43, 66, 110)
RED = (176, 42, 42)
BLACK = (20, 20, 20)
GREY = (110, 108, 100)
LGREY = (205, 200, 185)
BLUE = (70, 110, 150)
GOLD = (190, 150, 60)
GREEN = (40, 120, 70)
WHITE = (255, 255, 255)

px = bytearray(CREAM[0] * 1 for _ in range(0))  # placeholder replaced below
# image buffer: list of rows of RGB tuples via bytearray
buf = bytearray(W * H * 3)
def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i+1], buf[i+2] = c
def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i], buf[i+1], buf[i+2] = c
def hline(x, y, w, c):
    fill_rect(x, y, w, 1, c)
def vline(x, y, h, c):
    fill_rect(x, y, 1, h, c)
def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x0 += sx
        if e2 < dx:
            err += dx; y0 += sy
def rect_outline(x, y, w, h, c, t=1):
    for k in range(t):
        hline(x, y + k, w, c); hline(x, y + h - 1 - k, w, c)
        vline(x + k, y, h, c); vline(x + w - 1 - k, y, h, c)
def circle(xc, yc, r, c, fill=False):
    for yy in range(yc - r, yc + r + 1):
        for xx in range(xc - r, xc + r + 1):
            d = (xx - xc) ** 2 + (yy - yc) ** 2
            if fill:
                if d <= r * r: set_px(xx, yy, c)
            else:
                if abs(d - r * r) <= r * 2: set_px(xx, yy, c)
def ellipse(xc, yc, rx, ry, c, fill=True):
    for yy in range(yc - ry, yc + ry + 1):
        for xx in range(xc - rx, xc + rx + 1):
            v = ((xx - xc) / rx) ** 2 + ((yy - yc) / ry) ** 2
            if fill:
                if v <= 1: set_px(xx, yy, c)
            else:
                if abs(v - 1) < 0.12: set_px(xx, yy, c)
def poly(points, c):
    # scanline fill
    if not points: return
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]; x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k+1]) + 1):
                set_px(x, y, c)

# ---- 5x7 font ----
F = {}
def _g(ch, rows):
    F[ch] = rows
_g('A', ["01110","10001","10001","11111","10001","10001","10001"])
_g('B', ["11110","10001","10001","11110","10001","10001","11110"])
_g('C', ["01110","10001","10000","10000","10000","10001","01110"])
_g('D', ["11110","10001","10001","10001","10001","10001","11110"])
_g('E', ["11111","10000","10000","11110","10000","10000","11111"])
_g('F', ["11111","10000","10000","11110","10000","10000","10000"])
_g('G', ["01110","10001","10000","10111","10001","10001","01111"])
_g('H', ["10001","10001","10001","11111","10001","10001","10001"])
_g('I', ["01110","00100","00100","00100","00100","00100","01110"])
_g('J', ["00111","00010","00010","00010","00010","10010","01100"])
_g('K', ["10001","10010","10100","11000","10100","10010","10001"])
_g('L', ["10000","10000","10000","10000","10000","10000","11111"])
_g('M', ["10001","11011","10101","10101","10001","10001","10001"])
_g('N', ["10001","11001","10101","10011","10001","10001","10001"])
_g('O', ["01110","10001","10001","10001","10001","10001","01110"])
_g('P', ["11110","10001","10001","11110","10000","10000","10000"])
_g('Q', ["01110","10001","10001","10001","10101","10010","01101"])
_g('R', ["11110","10001","10001","11110","10100","10010","10001"])
_g('S', ["01111","10000","10000","01110","00001","00001","11110"])
_g('T', ["11111","00100","00100","00100","00100","00100","00100"])
_g('U', ["10001","10001","10001","10001","10001","10001","01110"])
_g('V', ["10001","10001","10001","10001","10001","01010","00100"])
_g('W', ["10001","10001","10001","10101","10101","11011","10001"])
_g('X', ["10001","10001","01010","00100","01010","10001","10001"])
_g('Y', ["10001","10001","01010","00100","00100","00100","00100"])
_g('Z', ["11111","00001","00010","00100","01000","10000","11111"])
_g('0', ["01110","10001","10011","10101","11001","10001","01110"])
_g('1', ["00100","01100","00100","00100","00100","00100","01110"])
_g('2', ["01110","10001","00001","00110","01000","10000","11111"])
_g('3', ["11111","00010","00100","00010","00001","10001","01110"])
_g('4', ["00010","00110","01010","10010","11111","00010","00010"])
_g('5', ["11111","10000","11110","00001","00001","10001","01110"])
_g('6', ["00110","01000","10000","11110","10001","10001","01110"])
_g('7', ["11111","00001","00010","00100","01000","01000","01000"])
_g('8', ["01110","10001","10001","01110","10001","10001","01110"])
_g('9', ["01110","10001","10001","01111","00001","00010","01100"])
_g(' ', ["00000"]*7)
_g('.', ["00000","00000","00000","00000","00000","01100","01100"])
_g(',', ["00000","00000","00000","00000","01100","00100","01000"])
_g("'", ["00100","00100","01000","00000","00000","00000","00000"])
_g('-', ["00000","00000","00000","01110","00000","00000","00000"])
_g(':', ["00000","01100","01100","00000","01100","01100","00000"])
_g(';', ["00000","01100","01100","00000","01100","00100","01000"])
_g('!', ["00100","00100","00100","00100","00100","00000","00100"])
_g('?', ["01110","10001","00001","00110","00100","00000","00100"])
_g('(', ["00010","00100","01000","01000","01000","00100","00010"])
_g(')', ["01000","00100","00010","00010","00010","00100","01000"])
_g('/', ["00001","00010","00010","00100","01000","01000","10000"])
_g('$', ["00100","01111","10100","01110","00101","11110","00100"])
_g('%', ["11001","11010","00010","00100","01000","01011","10011"])
_g('&', ["01100","10010","10100","01000","10101","10010","01101"])
_g('"', ["01010","01010","00000","00000","00000","00000","00000"])
_g('+', ["00000","00100","00100","11111","00100","00100","00000"])
_g('=', ["00000","00000","11111","00000","11111","00000","00000"])
_g('*', ["00000","10101","01110","11111","01110","10101","00000"])
_g('|', ["00100","00100","00100","00100","00100","00100","00100"])

def text_w(s, scale, spacing=None):
    sp = spacing if spacing is not None else (1 if scale == 1 else 2)
    return int(len(s) * (5 * scale + sp) - sp) if s else 0
def draw_text(x, y, s, scale, color, spacing=None):
    s = s.upper()
    sp = spacing if spacing is not None else (1 if scale == 1 else 2)
    # float scale (e.g. 1.5) renders each source pixel as a ceil(scale) block
    blk = int(math.ceil(scale))
    cx = float(x)
    for ch in s:
        g = F.get(ch, F['?'])
        for r in range(7):
            row = g[r]
            for cidx in range(5):
                if row[cidx] == '1':
                    fill_rect(int(cx) + int(cidx * scale), y + int(r * scale), blk, blk, color)
        cx += 5 * scale + sp
    return int(cx)
def text_center(x, y, w, s, scale, color):
    tw = text_w(s, scale)
    draw_text(x + (w - tw) // 2, y, s, scale, color)
def wrap(s, max_chars):
    s = s.upper()
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        if not cur:
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur += ' ' + wd
        else:
            lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines
def draw_wrapped(x, y, w, s, scale, color, line_h=None, spacing=None):
    sp = spacing if spacing is not None else (1 if scale == 1 else 2)
    cw = 5 * scale + sp
    max_chars = max(1, int(w // cw))
    lines = wrap(s, max_chars)
    lh = line_h or (7 * scale + 4)
    for i, ln in enumerate(lines):
        draw_text(x, y + int(i * lh), ln, scale, color, spacing=spacing)
    return y + len(lines) * lh

# ---- page background ----
fill_rect(0, 0, W, H, CREAM)
fill_rect(0, 0, W, 6, NAVY)
fill_rect(0, H - 6, W, 6, NAVY)

# ---- masthead ----
text_center(32, 22, 960, "THE WORLD TODAY", 7, NAVY)
hline(32, 86, 960, NAVY); hline(32, 89, 960, NAVY)
text_center(32, 98, 960, "SATURDAY, 28 NOVEMBER 2026  |  WORLD NEWS IN ONE PAGE  |  PRICE: ONE DAY OF HISTORY", 1, BLACK)
hline(32, 116, 960, BLACK)

# ---- hero headline ----
draw_text(32, 128, "EARTHQUAKE SHAKES", 4, BLACK)
draw_text(32, 160, "LOS ANGELES", 4, RED)
# red M5.0 badge on right of headline
fill_rect(760, 128, 232, 62, RED)
text_center(760, 140, 232, "MAGNITUDE", 2, WHITE)
text_center(760, 162, 232, "5.0", 3, WHITE)

# ---- hero illustration: sky, skyline, plane, seismograph strip ----
HX, HY, HW, HH = 32, 200, 960, 252
fill_rect(HX, HY, HW, HH, (214, 228, 238))  # pale sky
# sun / haze disc: strong gold with rays so it reads on the pale sky
SUN = (245, 190, 40)
circle(922, 228, 22, SUN, fill=True)
circle(922, 228, 22, (200, 150, 30), fill=False)
for _ang in range(0, 360, 45):
    _a = math.radians(_ang)
    line(922 + int(26 * math.cos(_a)), 228 + int(26 * math.sin(_a)),
         922 + int(33 * math.cos(_a)), 228 + int(33 * math.sin(_a)), SUN)
# clouds to fill the empty sky
def cloud(cx0, cy0, s):
    ellipse(cx0, cy0, int(30 * s), int(8 * s), WHITE, fill=True)
    ellipse(cx0 - int(18 * s), cy0 + int(3 * s), int(18 * s), int(6 * s), WHITE, fill=True)
    ellipse(cx0 + int(20 * s), cy0 + int(3 * s), int(20 * s), int(6 * s), WHITE, fill=True)
cloud(150, 246, 1.0)
cloud(400, 222, 0.9)
cloud(560, 214, 0.8)
# skyline silhouettes (navy, varied heights, windows)
buildings = [(0, 120, 70, 150), (70, 90, 60, 180), (130, 140, 80, 130), (210, 70, 55, 200),
             (265, 110, 70, 160), (335, 150, 60, 120), (395, 95, 65, 175), (460, 130, 55, 140),
             (515, 80, 70, 190), (585, 135, 60, 135), (645, 100, 65, 170), (710, 145, 60, 125),
             (770, 85, 70, 185), (840, 125, 60, 145), (900, 105, 60, 165)]
base = HY + 170
for bx, bh, bw, _ in [(b[0], b[1], b[2], b[3]) for b in buildings]:
    pass
for (ox, top, bw, _h) in buildings:
    fill_rect(HX + ox, HY + top, bw, base - (HY + top), NAVY)
    # windows: small cream dots in grid
    for wy in range(HY + top + 10, base - 8, 16):
        for wx in range(HX + ox + 8, HX + ox + bw - 6, 14):
            fill_rect(wx, wy, 4, 6, (240, 235, 210))
# ground
fill_rect(HX, base, HW, 12, NAVY2)
# plane on final approach, horizontal, nose right, slight descent
# fuselage: clean horizontal body
poly([(668, 238), (838, 238), (852, 246), (838, 254), (668, 254)], WHITE)
poly([(668, 238), (676, 218), (688, 218), (692, 238)], WHITE)  # tail fin
poly([(742, 254), (772, 282), (788, 282), (768, 254)], WHITE)  # single wing, down
fill_rect(838, 242, 12, 8, NAVY)  # nose
for wx in range(700, 830, 13):
    fill_rect(wx, 243, 5, 3, NAVY)
# single clean contrail streaming back from the tail: thin tapering wedge
poly([(668, 243), (545, 233), (545, 235), (668, 247)], (228, 236, 244))
# label for plane, top-left of sky so it never overlaps buildings
fill_rect(44, 208, 250, 18, WHITE)
rect_outline(44, 208, 250, 18, NAVY, 1)
draw_text(50, 212, "DELTA 1972: GO AROUND", 1, NAVY)
# seismograph strip at bottom of hero
SY = HY + 182
fill_rect(HX, SY, HW, HH - 182, WHITE)
rect_outline(HX, SY, HW, HH - 182, NAVY, 1)
for gy in range(SY + 14, SY + 62, 14):
    hline(HX + 1, gy, HW - 2, LGREY)
draw_text(HX + 10, SY + 6, "SEISMIC RECORD  -  9:30 A.M. PT  -  EPICENTRE 6 KM WSW OF MANHATTAN BEACH", 1, NAVY)
# red seismic wave: jagged, irregular record (deterministic LCG noise),
# sharp first shock, decaying envelope, aftershock bump near i=650
_state = 1234567
def _noise():
    global _state
    _state = (_state * 1103515245 + 12345) & 0x7fffffff
    return _state / 0x7fffffff * 2 - 1
prev = None
for i in range(0, HW - 20):
    xx = HX + 10 + i
    amp = 22 * math.exp(-i / 260.0)
    # sharp first shock
    amp += 8 * math.exp(-((i - 18) / 14.0) ** 2)
    # aftershock bump around i=650
    amp += 6 * math.exp(-((i - 650) / 90.0) ** 2)
    yy = SY + 42 + int(amp * (0.62 * _noise() + 0.38 * math.sin(i * 0.5)))
    if prev is not None:
        line(prev[0], prev[1], xx, yy, RED)
    prev = (xx, yy)
# label clear of the wave: white backing, top-right of the strip
fill_rect(HX + 786, SY + 4, 104, 13, WHITE)
draw_text(HX + 790, SY + 6, "40+ AFTERSHOCKS", 1, RED)

# ---- hero body: 3 columns ----
HY2 = 466
cols = [
    "A 5.0 QUAKE STRUCK OFF MANHATTAN BEACH AT 9:30 A.M. WINDOWS SHATTERED AT LAX, BUT FLIGHTS KEPT MOVING.",
    "THE TOWER ORDERED DELTA 1972 TO GO AROUND AS THE GROUND SHOOK. A SECOND JET DID THE SAME. BOTH LANDED SAFELY.",
    "NO INJURIES AND NO MAJOR DAMAGE WERE REPORTED. FIRE CREWS SURVEYED THE CITY FROM ALL 106 FIRE STATIONS.",
]
cx = 32
for t in cols:
    draw_wrapped(cx, HY2, 300, t, 1.5, BLACK, line_h=15, spacing=1)
    if cx < 700:
        vline(cx + 312, HY2, 62, LGREY)
    cx += 330
hline(32, 540, 960, BLACK)

# ---- six small stories: 3 cols x 2 rows ----
stories = [
    ("NEW YORK", "PARADE, AT LAST", "PARADE", "THE 100TH MACY'S PARADE MARCHED SATURDAY, TWO DAYS LATE - FIRST WEATHER DELAY IN 102 YEARS. 100 BALLOONS, 1,000 CLOWNS."),
    ("TAIWAN", "KMT KEEPS TAIPEI", "BALLOT", "MAYOR CHIANG WAN-AN WON A SECOND TERM IN TAIPEI. THE DPP MADE GAINS ELSEWHERE. CHINA CALLED AGAIN FOR REUNIFICATION."),
    ("AUSTRALIA", "VICTORIA TURNS", "PARLIAMENT", "THE COALITION WON VICTORIA, ENDING 12 YEARS OF LABOR RULE. JESS WILSON IS SET TO BE THE FIRST WOMAN ELECTED PREMIER."),
    ("FALKLANDS", "OIL DRILLING STAYS", "RIG", "A TRIBUNAL REJECTED ARGENTINA'S BID TO HALT UK OIL DRILLING NEAR THE FALKLAND ISLANDS. THE SOVEREIGNTY DISPUTE REMAINS."),
    ("GAZA", "MSF DEMANDS INQUIRY", "CROSS", "DOCTORS WITHOUT BORDERS SAYS TWO OF ITS STAFF WERE KILLED IN A STRIKE ON ITS GAZA CITY CLINIC. IT DEMANDS AN INQUIRY."),
    ("ECONOMY", "BLACK FRIDAY RECORD", "CHART", "US ONLINE SPENDING ROSE 11% TO A RECORD $13.1 BILLION ON BLACK FRIDAY, ADOBE ANALYTICS REPORTED."),
]

def draw_illus(kind, x, y, w, h):
    # All drawing must stay above y+44; caption sits at y+h-14 (y+48).
    fill_rect(x, y, w, h, WHITE)
    rect_outline(x, y, w, h, NAVY, 1)
    if kind == "PARADE":
        # big balloon, ~2x the old one, with strops, basket and houses below
        ellipse(x + w//2, y + 18, 80, 18, RED, fill=True)
        ellipse(x + w//2, y + 18, 80, 18, NAVY, fill=False)
        ellipse(x + w//2, y + 18, 52, 18, (200, 70, 70), fill=True)
        ellipse(x + w//2, y + 18, 52, 18, NAVY, fill=False)
        line(x + w//2 - 62, y + 30, x + w//2 - 8, y + 39, NAVY)
        line(x + w//2 + 62, y + 30, x + w//2 + 8, y + 39, NAVY)
        line(x + w//2, y + 36, x + w//2, y + 39, NAVY)
        fill_rect(x + w//2 - 10, y + 39, 20, 7, GOLD)
        rect_outline(x + w//2 - 10, y + 39, 20, 7, NAVY, 1)
        # houses / crowd silhouettes along the bottom, clear of the caption
        for _hx in (x + 8, x + 34, x + w - 52, x + w - 26):
            fill_rect(_hx, y + 36, 18, 10, NAVY)
            poly([(_hx, y + 36), (_hx + 9, y + 29), (_hx + 18, y + 36)], NAVY)
        draw_text(x + 8, y + h - 14, "100TH PARADE", 1, NAVY)
    elif kind == "BALLOT":
        # Taipei 101 pale stepped silhouette behind, on the right
        fill_rect(x + 240, y + 30, 26, 16, (170, 190, 210))
        fill_rect(x + 244, y + 18, 18, 12, (170, 190, 210))
        fill_rect(x + 248, y + 8, 10, 10, (170, 190, 210))
        fill_rect(x + 251, y + 2, 4, 6, (170, 190, 210))
        # big ballot paper with a bold tick, dropping into the slot
        fill_rect(x + 122, y + 0, 58, 23, WHITE)
        rect_outline(x + 122, y + 0, 58, 23, NAVY, 1)
        for _dx, _dy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)):
            line(x + 130 + _dx, y + 11 + _dy, x + 140 + _dx, y + 19 + _dy, GREEN)
            line(x + 140 + _dx, y + 19 + _dy, x + 172 + _dx, y + 5 + _dy, GREEN)
        # ballot box, nearly full frame height; slot wider than the paper
        fill_rect(x + 78, y + 20, 144, 26, NAVY)
        fill_rect(x + 114, y + 20, 74, 4, CREAM)  # slot
        fill_rect(x + 88, y + 30, 124, 3, (120, 140, 170))
        draw_text(x + 8, y + h - 14, "VOTE COUNTED", 1, NAVY)
    elif kind == "PARLIAMENT":
        # bigger pediment + columns + steps, flag on a pole rising from the roof
        poly([(x+30, y+14), (x+w//2, y+2), (x+w-30, y+14)], NAVY)
        fill_rect(x + 34, y + 14, w - 68, 4, NAVY)
        for i in range(6):
            cx0 = x + 44 + i * 38
            fill_rect(cx0, y + 18, 10, 24, NAVY)
        fill_rect(x + 34, y + 42, w - 68, 3, NAVY)
        fill_rect(x + 28, y + 45, w - 56, 2, NAVY)
        # flagpole from the roof, flag attached to the building
        vline(x + w - 44, y + 2, 13, NAVY)
        fill_rect(x + w - 44, y + 2, 20, 9, RED)
        draw_text(x + 8, y + h - 14, "FIRST WOMAN ELECTED PREMIER", 1, NAVY)
    elif kind == "RIG":
        # offshore platform on legs in the sea, triangular lattice derrick, waves
        # sea
        fill_rect(x, y + 32, w, 14, (180, 210, 225))
        for _wx in range(x + 4, x + w - 4, 18):
            line(_wx, y + 38, _wx + 9, y + 35, NAVY)
            line(_wx + 9, y + 35, _wx + 18, y + 38, NAVY)
        for _wx in range(x + 12, x + w - 4, 18):
            line(_wx, y + 43, _wx + 9, y + 40, NAVY)
            line(_wx + 9, y + 40, _wx + 18, y + 43, NAVY)
        # legs standing in the sea
        for _lx in (x + 78, x + 118, x + 186, x + 226):
            fill_rect(_lx, y + 28, 5, 16, NAVY)
        # deck
        fill_rect(x + 66, y + 24, 172, 6, NAVY)
        fill_rect(x + 66, y + 30, 172, 2, NAVY2)
        # triangular lattice derrick rising from the deck
        line(x + 112, y + 24, x + 152, y + 2, NAVY)
        line(x + 192, y + 24, x + 152, y + 2, NAVY)
        line(x + 140, y + 8, x + 164, y + 8, NAVY)
        line(x + 130, y + 14, x + 174, y + 14, NAVY)
        line(x + 121, y + 19, x + 183, y + 19, NAVY)
        line(x + 140, y + 8, x + 174, y + 14, NAVY)
        line(x + 164, y + 8, x + 130, y + 14, NAVY)
        # flare stack with a small flame on the deck
        fill_rect(x + 214, y + 12, 4, 12, NAVY)
        poly([(x + 212, y + 12), (x + 220, y + 12), (x + 216, y + 3)], (230, 140, 40))
        # crane arm on the left of the deck
        line(x + 70, y + 24, x + 70, y + 10, NAVY)
        line(x + 70, y + 10, x + 100, y + 10, NAVY)
        line(x + 100, y + 10, x + 100, y + 18, NAVY)
        draw_text(x + 8, y + h - 14, "PROJECT GOES AHEAD", 1, NAVY)
    elif kind == "CROSS":
        # neutral medical illustration: clinic building with a plain cross
        # on its facade (no Red Cross emblem, no circle)
        fill_rect(x + 72, y + 8, 160, 38, WHITE)
        rect_outline(x + 72, y + 8, 160, 38, NAVY, 2)
        fill_rect(x + 72, y + 8, 160, 4, NAVY)  # roof band
        # plain red cross on the facade, not circled
        fill_rect(x + w//2 - 5, y + 15, 10, 22, RED)
        fill_rect(x + w//2 - 14, y + 22, 28, 9, RED)
        # windows and door
        for _wx in (x + 84, x + 104, x + 184, x + 204):
            fill_rect(_wx, y + 18, 12, 10, NAVY2)
        fill_rect(x + w//2 - 9, y + 36, 18, 10, NAVY)
        # low annex on the right
        fill_rect(x + 232, y + 28, 48, 18, WHITE)
        rect_outline(x + 232, y + 28, 48, 18, NAVY, 1)
        fill_rect(x + 244, y + 34, 10, 12, NAVY2)
        draw_text(x + 8, y + h - 14, "DOCTORS WITHOUT BORDERS", 1, NAVY)
    elif kind == "CHART":
        vals = [13, 19, 26, 33, 41]
        for i, v in enumerate(vals):
            bx = x + 32 + i * 48
            fill_rect(bx, y + 45 - v, 34, v, NAVY if i < 4 else RED)
        hline(x + 20, y + 45, w - 40, BLACK)
        draw_text(x + 8, y + h - 14, "$13.1 BN  +11%", 1, RED)

gx, gy = 32, 552
cell_w, cell_h = 304, 178
for idx, (kicker, head, kind, body) in enumerate(stories):
    col, row = idx % 3, idx // 3
    x = gx + col * (cell_w + 24)
    y = gy + row * (cell_h + 14)
    draw_text(x, y, kicker, 1, RED)
    draw_wrapped(x, y + 12, cell_w, head, 2, NAVY, line_h=18)
    # headline is 1-2 lines; illustration fixed below headline area (reserve 34px)
    draw_illus(kind, x, y + 48, cell_w, 62)
    draw_wrapped(x, y + 118, cell_w, body, 1.5, BLACK, line_h=14, spacing=1)
    hline(x, y + cell_h - 6, cell_w, LGREY)

# ---- ticker ----
TY = 938
fill_rect(32, TY, 960, 62, NAVY)
draw_text(44, TY + 6, "ALSO TODAY:", 1, (255, 210, 120))
draw_wrapped(44, TY + 20, 936, "UK PENSIONS DEPT CYBERATTACK  |  NETANYAHU OFFERS EISENKOT FIRST TURN  |  THOUSANDS PROTEST IN TIRANA", 1.5, WHITE, line_h=15, spacing=1)
draw_wrapped(44, TY + 38, 936, "UKRAINE: 162 DRONES OVERNIGHT  |  ESA'S HERA FINDS CRATER ON DIMORPHOS  |  FRANCE IN TECHNICAL RECESSION", 1.5, WHITE, line_h=15, spacing=1)

# ---- PNG encoder ----
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    return c
raw = b""
for yy in range(H):
    raw += b"\x00" + bytes(buf[yy * W * 3:(yy + 1) * W * 3])
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")
outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
os.makedirs(outdir, exist_ok=True)
with open(os.path.join(outdir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote", os.path.join(outdir, "entry.png"), len(png), "bytes")
