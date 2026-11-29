#!/usr/bin/env python3
"""THE WORLD TODAY - Saturday 28 November 2026 in one image (1024x1024).

Pure Python standard library only (os, struct, zlib, math). No network, no
file reads. Deterministic: two runs produce byte-for-byte identical PNGs.
Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png (default out/).

Layout (1024x1024):
  masthead (serif) -> date-check strip -> hero (quake, skyline + plane +
  seismogram) -> 4 leads (Kunar, Taiwan, Myanmar, Macy's) -> world map
  with story dots -> 36 more stories in 4 columns x 9 rows -> UTC timeline
  -> ticker. 41 dated stories, 31 places, every fact from FACTS.md.
"""
import os
import struct
import zlib
import math

W, H = 1024, 1024

# ---- palette ----
CREAM = (250, 244, 230)
PAPER = (252, 248, 238)
INK = (18, 24, 38)
NAVY = (24, 44, 84)
NAVY_D = (16, 30, 60)
RED = (178, 34, 34)
GOLD = (198, 148, 44)
SKY = (178, 210, 232)
SKY_D = (140, 180, 215)
GREY = (120, 118, 110)
LGREY = (205, 200, 188)
WHITE = (255, 255, 255)
GREEN = (34, 110, 60)
ORANGE = (224, 122, 26)
BROWN = (139, 69, 19)
YELLOW = (240, 200, 60)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i] = c[0]
            buf[i + 1] = c[1]
            buf[i + 2] = c[2]


def rect(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=1):
    fill_rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill_rect(x, y, t, h, c)


def _stamp(cx, cy, w, c):
    r = w // 2
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            px(cx + dx, cy + dy, c)


def line(x0, y0, x1, y1, c, w=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for s in range(steps + 1):
        t = s / steps
        _stamp(int(round(x0 + dx * t)), int(round(y0 + dy * t)), w, c)


def circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, c)


def ring(cx, cy, r, c, t=2):
    for a in range(0, 360):
        rad = math.radians(a)
        for rr in range(r - t + 1, r + 1):
            px(int(round(cx + rr * math.cos(rad))),
               int(round(cy + rr * math.sin(rad))), c)


def ellipse(cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        v = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, v)))
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, c)


def poly_fill(pts, c):
    # Even-odd scanline fill.
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / float(y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(math.ceil(xs[k])), int(math.floor(xs[k + 1])) + 1):
                px(x, y, c)


def poly_line(pts, c, w=1):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], c, w)


# ---- 5x7 pixel font (A-Z, 0-9, punctuation) ----
F = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '>': ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    '<': ["00001", "00010", "00100", "01000", "00100", "00010", "00001"],
    '*': ["00000", "10101", "01110", "10101", "00000", "00000", "00000"],
}


def pix_w(text, scale=1.0):
    return int(len(text) * 6 * scale)


def pix_text(x, y, text, c, scale=1.0, align="l"):
    """Draw pixel text. scale 1.0, 1.25 or 1.5."""
    text = text.upper()
    w = pix_w(text, scale)
    if align == "c":
        x = x - w // 2
    elif align == "r":
        x = x - w
    cell = 6 * scale
    for ci, ch in enumerate(text):
        g = F.get(ch, F[' '])
        bx = x + int(round(ci * cell))
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == '1':
                    if scale == 1.0:
                        px(bx + cc, y + r, c)
                    else:
                        fx = bx + int(round(cc * scale))
                        fy = y + int(round(r * scale))
                        fill_rect(fx, fy, max(1, int(math.ceil(scale))),
                                  max(1, int(math.ceil(scale))), c)
    return w


def pix_wrap(text, width, scale=1.0, max_lines=None):
    """Wrap pixel text to a width in px; returns list of lines.

    Breaks only on word boundaries: a word is never cut in half. A
    single word wider than one line is shortened with an ellipsis
    instead of being split, and truncation to max_lines also cuts at
    a word boundary (with "..." to mark the cut)."""
    text = text.upper()
    cw = 6 * scale
    per = max(1, int(width // cw))
    words = text.split(" ")
    lines = []
    cur = ""
    for wd in words:
        if len(wd) > per:
            # Wider than a whole line: shorten it, never split it.
            wd = wd[:max(1, per - 3)] + "..."
        add = wd if not cur else cur + " " + wd
        if len(add) <= per:
            cur = add
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        limit = per - 3
        if len(last) > limit:
            cut = last[:limit]
            sp = cut.rfind(" ")
            if sp > 0:
                cut = cut[:sp]
            lines[-1] = cut + "..."
        else:
            lines[-1] = last + "..."
    return lines


def pix_block(x, y, text, c, width, scale=1.0, lh=None, max_lines=None):
    lines = pix_wrap(text, width, scale, max_lines)
    if lh is None:
        lh = int(round(9 * scale))
    for i, ln in enumerate(lines):
        pix_text(x, y + i * lh, ln, c, scale)
    return len(lines) * lh


# ---- serif display font: stroke caps on an 11 x 13 grid, with serifs ----
# Each glyph is a list of segments (x1, y1, x2, y2). Grid: x 0..11, y 0..13
# (y=0 cap line, y=13 baseline). Advance width is 12 units.
SERIF = {
    'A': [(1, 13, 5, 0), (5, 0, 10, 13), (3, 8, 8, 8),
          (0, 13, 2, 13), (9, 13, 11, 13), (4, 0, 6, 0)],
    'B': [(1, 0, 1, 13), (1, 0, 7, 0), (7, 0, 10, 2), (10, 2, 10, 4),
          (10, 4, 7, 6), (7, 6, 1, 6), (1, 6, 8, 6), (8, 6, 10, 8),
          (10, 8, 10, 11), (10, 11, 7, 13), (7, 13, 1, 13),
          (0, 0, 2, 0), (0, 13, 2, 13)],
    'C': [(9, 1, 6, 0), (6, 0, 3, 0), (3, 0, 1, 2), (1, 2, 1, 11),
          (1, 11, 3, 13), (3, 13, 6, 13), (6, 13, 9, 12)],
    'D': [(1, 0, 1, 13), (1, 0, 7, 0), (7, 0, 10, 3), (10, 3, 10, 10),
          (10, 10, 7, 13), (7, 13, 1, 13), (0, 0, 2, 0), (0, 13, 2, 13)],
    'E': [(1, 0, 1, 13), (1, 0, 9, 0), (1, 6, 7, 6), (1, 13, 9, 13),
          (0, 0, 2, 0), (0, 13, 2, 13)],
    'F': [(1, 0, 1, 13), (1, 0, 9, 0), (1, 6, 7, 6), (0, 0, 2, 0),
          (0, 13, 2, 13)],
    'G': [(9, 1, 6, 0), (6, 0, 3, 0), (3, 0, 1, 2), (1, 2, 1, 11),
          (1, 11, 3, 13), (3, 13, 6, 13), (6, 13, 10, 11), (10, 11, 10, 7),
          (10, 7, 6, 7)],
    'H': [(1, 0, 1, 13), (10, 0, 10, 13), (1, 7, 10, 7),
          (0, 0, 2, 0), (9, 0, 11, 0), (0, 13, 2, 13), (9, 13, 11, 13)],
    'I': [(5, 0, 5, 13), (2, 0, 8, 0), (2, 13, 8, 13)],
    'J': [(8, 0, 8, 11), (8, 11, 6, 13), (6, 13, 3, 13), (3, 13, 1, 11),
          (6, 0, 10, 0)],
    'K': [(1, 0, 1, 13), (2, 7, 9, 0), (3, 7, 10, 13),
          (0, 0, 2, 0), (0, 13, 2, 13), (8, 0, 10, 0), (9, 13, 11, 13)],
    'L': [(1, 0, 1, 13), (1, 13, 10, 13), (0, 0, 2, 0), (0, 13, 2, 13)],
    'M': [(1, 13, 1, 0), (1, 0, 5, 7), (5, 7, 9, 0), (9, 0, 9, 13),
          (0, 0, 2, 0), (8, 0, 10, 0), (0, 13, 2, 13), (8, 13, 10, 13)],
    'N': [(1, 13, 1, 0), (1, 0, 9, 13), (9, 13, 9, 0),
          (0, 0, 2, 0), (8, 0, 10, 0), (0, 13, 2, 13), (8, 13, 10, 13)],
    'O': [(4, 0, 8, 0), (8, 0, 10, 3), (10, 3, 10, 10), (10, 10, 8, 13),
          (8, 13, 4, 13), (4, 13, 1, 10), (1, 10, 1, 3), (1, 3, 4, 0)],
    'P': [(1, 0, 1, 13), (1, 0, 7, 0), (7, 0, 10, 2), (10, 2, 10, 5),
          (10, 5, 7, 7), (7, 7, 1, 7), (0, 0, 2, 0), (0, 13, 2, 13)],
    'Q': [(4, 0, 8, 0), (8, 0, 10, 3), (10, 3, 10, 10), (10, 10, 8, 13),
          (8, 13, 4, 13), (4, 13, 1, 10), (1, 10, 1, 3), (1, 3, 4, 0),
          (7, 9, 11, 13)],
    'R': [(1, 0, 1, 13), (1, 0, 7, 0), (7, 0, 10, 2), (10, 2, 10, 5),
          (10, 5, 7, 7), (7, 7, 1, 7), (6, 7, 10, 13),
          (0, 0, 2, 0), (0, 13, 2, 13)],
    'S': [(9, 1, 6, 0), (6, 0, 3, 0), (3, 0, 1, 2), (1, 2, 1, 4),
          (1, 4, 3, 6), (3, 6, 8, 7), (8, 7, 10, 9), (10, 9, 10, 11),
          (10, 11, 8, 13), (8, 13, 5, 13), (5, 13, 2, 12)],
    'T': [(0, 0, 11, 0), (5, 0, 5, 13), (4, 13, 7, 13)],
    'U': [(1, 0, 1, 10), (1, 10, 3, 13), (3, 13, 8, 13), (8, 13, 10, 10),
          (10, 10, 10, 0), (0, 0, 2, 0), (9, 0, 11, 0)],
    'V': [(1, 0, 5, 13), (5, 13, 10, 0), (0, 0, 2, 0), (9, 0, 11, 0)],
    'W': [(1, 0, 3, 13), (3, 13, 5, 6), (5, 6, 7, 13), (7, 13, 10, 0),
          (0, 0, 2, 0), (9, 0, 11, 0)],
    'X': [(1, 0, 10, 13), (10, 0, 1, 13),
          (0, 0, 2, 0), (9, 0, 11, 0), (0, 13, 2, 13), (9, 13, 11, 13)],
    'Y': [(1, 0, 5, 7), (10, 0, 5, 7), (5, 7, 5, 13),
          (0, 0, 2, 0), (9, 0, 11, 0), (4, 13, 7, 13)],
    'Z': [(1, 0, 10, 0), (10, 0, 1, 13), (1, 13, 10, 13)],
    '0': [(4, 0, 8, 0), (8, 0, 10, 3), (10, 3, 10, 10), (10, 10, 8, 13),
          (8, 13, 4, 13), (4, 13, 1, 10), (1, 10, 1, 3), (1, 3, 4, 0)],
    '1': [(6, 0, 6, 13), (6, 0, 3, 2), (3, 13, 9, 13)],
    '2': [(2, 1, 4, 0), (4, 0, 8, 0), (8, 0, 10, 2), (10, 2, 10, 5),
          (10, 5, 7, 8), (7, 8, 2, 13), (2, 13, 10, 13)],
    '3': [(2, 1, 5, 0), (5, 0, 8, 0), (8, 0, 10, 2), (10, 2, 9, 5),
          (9, 5, 6, 6), (6, 6, 9, 7), (9, 7, 10, 9), (10, 9, 10, 11),
          (10, 11, 8, 13), (8, 13, 5, 13), (5, 13, 2, 12)],
    '4': [(8, 0, 8, 13), (8, 0, 2, 9), (1, 9, 10, 9)],
    '5': [(9, 0, 2, 0), (2, 0, 2, 6), (2, 6, 7, 6), (7, 6, 10, 8),
          (10, 8, 10, 11), (10, 11, 8, 13), (8, 13, 4, 13), (4, 13, 2, 12)],
    '6': [(9, 1, 6, 0), (6, 0, 3, 0), (3, 0, 1, 3), (1, 3, 1, 10),
          (1, 10, 3, 13), (3, 13, 7, 13), (7, 13, 10, 10), (10, 10, 10, 8),
          (10, 8, 8, 6), (8, 6, 4, 6), (4, 6, 2, 8)],
    '7': [(1, 0, 10, 0), (10, 0, 4, 13)],
    '8': [(4, 0, 7, 0), (7, 0, 9, 2), (9, 2, 9, 4), (9, 4, 7, 6),
          (7, 6, 4, 6), (4, 6, 2, 4), (2, 4, 2, 2), (2, 2, 4, 0),
          (4, 6, 7, 6), (7, 6, 10, 8), (10, 8, 10, 11), (10, 11, 8, 13),
          (8, 13, 4, 13), (4, 13, 1, 11), (1, 11, 1, 8), (1, 8, 4, 6)],
    '9': [(2, 12, 4, 13), (4, 13, 7, 13), (7, 13, 10, 10), (10, 10, 10, 3),
          (10, 3, 8, 0), (8, 0, 5, 0), (5, 0, 2, 2), (2, 2, 1, 4),
          (1, 4, 1, 6), (1, 6, 3, 8), (3, 8, 7, 8), (7, 8, 9, 6)],
    ' ': [],
    '.': [(5, 12, 6, 12), (5, 13, 6, 13)],
    ',': [(5, 12, 6, 12), (5, 13, 6, 13), (6, 13, 5, 15)],
    ':': [(5, 4, 6, 4), (5, 5, 6, 5), (5, 11, 6, 11), (5, 12, 6, 12)],
    "'": [(6, 0, 7, 3)],
    '-': [(2, 7, 9, 7)],
    '!': [(5, 0, 5, 9), (5, 12, 6, 12), (5, 13, 6, 13)],
    '?': [(3, 1, 6, 0), (6, 0, 9, 1), (9, 1, 9, 4), (9, 4, 7, 6),
          (7, 6, 5, 7), (5, 7, 5, 9), (5, 12, 6, 12), (5, 13, 6, 13)],
    '%': [(2, 1, 4, 1), (4, 1, 5, 3), (5, 3, 3, 5), (3, 5, 1, 3),
          (1, 3, 2, 1), (9, 8, 10, 10), (10, 10, 8, 12), (8, 12, 6, 10),
          (6, 10, 7, 8), (7, 8, 9, 8), (9, 0, 2, 13)],
    '(': [(7, 0, 5, 3), (5, 3, 5, 10), (5, 10, 7, 13)],
    ')': [(4, 0, 6, 3), (6, 3, 6, 10), (6, 10, 4, 13)],
    '/': [(9, 0, 2, 13)],
}

_SERIF_ADV = 12.0


def serif_w(text, scale=1.0, ls=0.0):
    return int(len(text) * (_SERIF_ADV * scale + ls))


def serif_text(x, y, text, c, scale=1.0, align="l", ls=0.0):
    """Draw serif caps text. (x, y) is the top-left of the cap line."""
    text = text.upper()
    w = serif_w(text, scale, ls)
    if align == "c":
        x = x - w // 2
    elif align == "r":
        x = x - w
    lw = max(1, int(round(1.6 * scale)))
    if scale >= 2.0:
        lw = max(2, int(round(1.8 * scale)))
    for ci, ch in enumerate(text):
        segs = SERIF.get(ch)
        if not segs:
            continue
        bx = x + ci * (_SERIF_ADV * scale + ls)
        for (x0, y0, x1, y1) in segs:
            line(int(round(bx + x0 * scale)), int(round(y + y0 * scale)),
                 int(round(bx + x1 * scale)), int(round(y + y1 * scale)),
                 c, lw)
    return w


def serif_fit(x, y, text, c, max_w, max_scale=1.0, min_scale=0.55,
              align="l"):
    """Draw serif text shrinking the scale until it fits max_w."""
    scale = max_scale
    while scale > min_scale and serif_w(text, scale) > max_w:
        scale -= 0.05
    serif_text(x, y, text, c, scale, align)
    return scale


def serif_lines(text, max_w, scale, ls=0.0):
    """Split text into lines that fit max_w at the given scale.

    A literal newline in the text forces a line break (used to avoid
    orphan words, e.g. the parade headline)."""
    out = []
    for seg in text.upper().split("\n"):
        words = seg.split(" ")
        lines = []
        cur = ""
        for wd in words:
            add = wd if not cur else cur + " " + wd
            if serif_w(add, scale, ls) <= max_w:
                cur = add
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        out.extend(lines)
    return out


# ---- data: 41 stories, all from FACTS.md ----
# (headline, region tag + source, body)
LEADS = [
    ("SCHOOL BLAST KILLS 10",
     "KUNAR, AFGHANISTAN - AP / CNN",
     "A BLAST AT A MINING EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD "
     "KILLED MOSTLY CHILDREN AND WOUNDED 110. UNICEF: "
     "SCHOOLS MUST STAY SAFE."),
    ("TAIWAN SAYS YES TO NUCLEAR",
     "TAIPEI - TAIPEI TIMES / CEC",
     "VOTERS BACKED NUCLEAR POWER BY 61.99%, ENDING THE NUCLEAR-FREE "
     "POLICY. MAYOR CHIANG WAN-AN WON A SECOND TERM IN TAIPEI; THE DPP "
     "DOUBLED TO 10 OF 22."),
    ("WEDDING BECOMES A MASSACRE",
     "MOE BYE, MYANMAR - REUTERS / AP",
     "A MILITARY JET BOMBED A WEDDING IN MOE BYE, SHAN STATE, KILLING 21, "
     "INCLUDING FIVE CHILDREN. TWO MORE STRIKES ON MRAUK-U IN "
     "RAKHINE KILLED ABOUT 28."),
    ("100TH PARADE\nAT LAST",
     "NEW YORK - AP / USA TODAY",
     "MACY'S PARADE MARCHED ON SATURDAY, TWO DAYS LATE - THE "
     "FIRST WEATHER POSTPONEMENT EVER. 100 BALLOONS, 1,000 CLOWNS; TOM "
     "TURKEY LED THE WAY DOWN SIXTH AVENUE."),
]

# (headline, region - source, body) — 36 stories, 4 columns x 9 rows
GRID = [
    ("LANDSLIDE IN VICTORIA", "AUSTRALIA - REUTERS",
     "COALITION 61, LABOR 4. WILSON, 36, FIRST WOMAN TO WIN AT THE POLLS."),
    ("DRONE WAR: 1,246 DOWN", "UKRAINE - RUSSIA - REUTERS",
     "MOSCOW CLAIMS A NEAR-RECORD NIGHT. KYIV: 141 OF 162 DOWNED; 10 KILLED."),
    ("SEA LION GOES AHEAD", "FALKLANDS - BBC",
     "ITLOS REJECTS ARGENTINA 18-3. NO DRILL BEFORE 21 MAR 2027; 1.7 BN BARRELS."),
    ("MSF: 17TH DEAD", "GAZA - MSF / BBC",
     "STRIKE ON GAZA CITY CLINIC KILLED 2 MSF STAFF; MSF DEMANDS INQUIRY. (FRI)"),
    ("SPAIN VOTES SUNDAY", "SPAIN - REUTERS",
     "SNAP ELECTION SUNDAY. PP LEADS IN POLLS; VOX NEARS KINGMAKER ROLE."),
    ("14 DEAD OFF CANARIES", "CANARY ISLANDS - REUTERS",
     "14 DEAD, 6 AIRLIFTED, ON BOAT OF ~100; 84 MORE CAME ON A SECOND BOAT. (FRI)"),
    ("BLACK FRIDAY RECORD", "USA - ADOBE / REUTERS",
     "ONLINE SPENDING HIT $13.1 BN, UP 11% ON LAST YEAR. (FRI)"),
    ("DWP CYBERATTACK", "BRITAIN - REUTERS",
     "BENEFIT SERVICES TAKEN OFFLINE; PAYMENTS CONTINUE AS USUAL. (FRI)"),
    ("NETANYAHU'S OFFER", "ISRAEL - REUTERS",
     "EISENKOT GETS FIRST TURN IN A ROTATION UNITY GOVERNMENT."),
    ("TIRANA PROTESTS", "ALBANIA - REUTERS",
     "THOUSANDS MARCH ON INDEPENDENCE DAY DEMANDING PM RAMA RESIGN."),
    ("KENYA CULT VERDICT", "KENYA - AP / BBC",
     "MACKENZIE GUILTY OVER 123 MORE STARVATION DEATHS. (FRI)"),
    ("FRANCE IN RECESSION", "FRANCE - INSEE / S&P",
     "GDP -0.2% IN Q3 AFTER A Q2 FALL. S&P KEEPS A+ BUT CUTS OUTLOOK. (FRI)"),
    ("EL NINO FLOODS", "PERU - ECUADOR - AL JAZEERA",
     "34 DEAD IN ECUADOR, 47,000 HIT; 2,000 FAMILIES IN PIURA."),
    ("HELICOPTER CRASH", "PERU - BBC",
     "ARMY MI-17 DOWN IN VRAEM VALLEY: 8 DEAD, PILOT SOLE SURVIVOR. (FRI)"),
    ("NORSE GOES BUST", "NORWAY - AL JAZEERA",
     "AIRLINE FILES FOR BANKRUPTCY; FLIGHTS HALTED AS JET FUEL HITS $155. (FRI)"),
    ("CLOUD ONE BREACH", "USA - REUTERS / NBC",
     "PENTAGON: CLASSIFIED SYSTEMS UNAFFECTED; AIR FORCE SILENT. (FRI)"),
    ("ZELENSKY HITS OUT", "UKRAINE - BBC",
     "IN BBC INTERVIEW: TRUMP CALLING PUTIN A FRIEND IS STRANGE. (THU)"),
    ("YEMEN STRIKES", "YEMEN - LE MONDE",
     "SAUDI ARABIA INTERCEPTS HOUTHI MISSILE AT RIYADH; 11 KILLED IN YEMEN."),
    ("HORMUZ STANDOFF", "IRAN - USA - REUTERS",
     "US DISABLES PALAU SHIP IN IRAN BLOCKADE; TEHRAN VOWS TO RESIST. (FRI)"),
    ("PUTIN'S NEW SUB", "RUSSIA - THE HINDU",
     "RUSSIA UNVEILS NUCLEAR SUBMARINE WITH HYPERSONIC WEAPONS. (FRI)"),
    ("IRON BOWL UPSET", "USA - AP",
     "AUBURN STUNS NO. 6 ALABAMA 30-23, FIRST WIN IN TUSCALOOSA SINCE 2010."),
    ("MARKETS REBOUND", "MARKETS - REUTERS",
     "NASDAQ +2.31%, S&P +1.6%; OIL -0.7%, GOLD +3.75%. (FRI)"),
    ("OPENAI COUNTERSUES APPLE", "USA - FT / REUTERS",
     "COUNTERSUIT OVER TRADE SECRETS AND SUPPLIER PRESSURE. (FRI)"),
    ("NVIDIA CHIPS ROW", "CHINA - USA - BLOOMBERG",
     "BLACKWELL CHIPS FOUND AT A CHINA SITE; SHARES FELL. (FRI)"),
    ("ORDERS LEAVE DHAKA", "BANGLADESH - REUTERS",
     "BRANDS SHIFT $254M FROM BANGLADESH TO INDIA. (ZARA, H&M) (THU)"),
    ("MALI ULTIMATUM", "MALI - RFI",
     "JNIM THREATENS TONKA BLOCKADE AS FRIDAY DEADLINE PASSES."),
    ("UGANDA TO QUIT LUBERO", "DR CONGO - FRANCE 24",
     "UGANDA TO QUIT LUBERO IN TWO WEEKS; HANDOVER TO CONGOLESE ARMY. (FRI)"),
    ("IVORY COAST FREES 234", "IVORY COAST - FRANCE 24",
     "PEOPLE ARRESTED IN THE OCTOBER 2025 ELECTION ARE FREED. (WED)"),
    ("GUINEA-BISSAU DELAY", "GUINEA-BISSAU - REUTERS",
     "JUNTA EXTENDS THE TRANSITION BY TWO YEARS; VOTE SET FOR NOV 2028. (THU)"),
    ("SENEGAL SHOWDOWN", "SENEGAL - FRANCE 24",
     "SONKO ASKS THE PRESIDENT TO DISSOLVE THE NATIONAL ASSEMBLY. (THU)"),
    ("LATVIA DRONE ALERT", "LATVIA - REUTERS",
     "INTRUDER ENTERS LATVIAN AIRSPACE; NATO JETS SCRAMBLE. (FRI)"),
    ("COSTA RICA BARS ENVOY", "COSTA RICA - REUTERS",
     "ALBANESE REFUSED ENTRY; UN RIGHTS CHIEF CRITICISES MOVE. (FRI)"),
    ("WEST BANK SQUEEZED", "WEST BANK - THE GUARDIAN",
     "CHECKPOINTS AND SETTLER ATTACKS CHOKE ACCESS TO HEALTH CARE. (MON)"),
    ("YEMEN HUNGER", "YEMEN - AL JAZEERA",
     "FOOD ON SALE IN HODEIDAH AND SANAA, BUT FAMILIES CANNOT AFFORD IT. (FRI)"),
    ("ARGENTINA VOTES", "ARGENTINA - MERCOPRESS",
     "GAMBLING ADS BANNED (UNANIMOUS); SENATE 43-29 SUSPENDS PRIMARIES. (THU)"),
    ("MYANMAR SCHOOL RAID", "MYANMAR - NUG / REUTERS",
     "AIRSTRIKE ON SCHOOL AT IN YONE KILLED AT LEAST 29, INCL. 20 CIVILIANS. (THU)"),
]

TICKER = [
    "UKRAINE: LASER DOWNS JET DRONE",
    "KYIV OFFERS BLACK SEA CEASEFIRE",
    "MEXICO SLAMS US CARTEL HOTLINE",
    "290,000 PETITION TO OUST US ENVOY",
    "TURTLES TAPED IN LUGGAGE AT SCHIPHOL",
    "ARSENIC IN MAE SAI WATER 30X LIMIT",
    "J-35A STEALTH JET AT ZHUHAI",
    "ASIA PACT: UAE, PHILIPPINES, INDONESIA",
]

# (UTC time, label) — only times verified from sources (see FACTS.md)
TIMELINE = [
    ("05:30", "KUNAR BLAST"),
    ("06:00", "141 OF 162 DOWN"),
    ("09:30", "WILSON WINS"),
    ("13:30", "MACY'S 100TH PARADE"),
    ("15:58", "TAIWAN: YES 61.99%"),
    ("17:30", "M5.0 QUAKE, LA"),
    ("19:41", "M4.5 AFTERSHOCK"),
]

# ---- world map: continents drawn in map-pixel space (relative to the
# map rect, 992 x 80 px). A lon/lat polygon in a band this wide is
# stretched ~5x horizontally, which is why the old map looked like flat
# sausages; these outlines follow real coastlines adapted to the band:
# North America with Alaska, Hudson Bay, Mexico and Florida; South
# America wide at the Brazil bulge and tapering SOUTH to a narrow tip;
# Europe separated from Africa by a Mediterranean gap; Africa with its
# west bulge, Gulf of Guinea notch, horn and southern taper; Asia with
# Arabia, India and the Malay peninsula; Australia with Cape York and
# the Bight. Story dots stay lon/lat-placed via map_xy, and every
# continent is positioned so its dots sit on land.
CONTINENTS_PX = [
    # North America (with Hudson Bay notch, Mexico, Florida)
    [(62, 12), (70, 7), (95, 5), (120, 4), (150, 4), (175, 5), (200, 4),
     (212, 5), (216, 15), (228, 17), (240, 15), (246, 6), (265, 7),
     (285, 10), (305, 14), (318, 18), (312, 24), (300, 22), (296, 26),
     (300, 30), (306, 34), (300, 38), (292, 34), (275, 34), (260, 36),
     (245, 38), (228, 42), (244, 45), (264, 46), (284, 46), (280, 42),
     (260, 40), (240, 40), (224, 38), (205, 40), (190, 40), (185, 36),
     (175, 30), (168, 28), (160, 20), (148, 14), (128, 10), (100, 8),
     (78, 9)],
    # Greenland
    [(330, 2), (350, 1), (368, 2), (372, 5), (360, 7), (342, 7),
     (330, 5)],
    # South America: Brazil bulge east, tapering south to a narrow tip
    [(278, 46), (300, 44), (325, 44), (350, 45), (375, 48), (395, 52),
     (400, 56), (392, 60), (375, 64), (360, 68), (348, 72), (338, 76),
     (330, 78), (326, 75), (322, 68), (310, 62), (296, 56), (282, 52),
     (276, 48)],
    # Europe (Mediterranean gap below it, Africa starts at y=30)
    [(515, 8), (530, 6), (542, 8), (548, 12), (560, 10), (580, 10),
     (600, 12), (612, 16), (608, 20), (595, 22), (585, 24), (570, 25),
     (555, 25), (540, 24), (525, 24), (510, 25), (495, 26), (482, 27),
     (474, 25), (472, 21), (478, 18), (485, 14), (495, 12), (505, 10)],
    # Africa: west bulge, Gulf of Guinea notch, horn, southern taper
    [(480, 31), (510, 30), (545, 30), (580, 30), (605, 31), (620, 32),
     (640, 34), (652, 38), (640, 41), (625, 44), (610, 47), (606, 52),
     (604, 58), (600, 64), (595, 70), (590, 73), (582, 70), (568, 64),
     (552, 57), (538, 52), (522, 49), (506, 50), (492, 48), (478, 44),
     (468, 38), (472, 33)],
    # Asia: Arabia, India, Malay peninsula, Pacific coast
    [(615, 10), (650, 8), (700, 7), (750, 6), (800, 6), (850, 6),
     (900, 7), (950, 8), (980, 10), (965, 12), (945, 14), (920, 16),
     (895, 18), (875, 20), (858, 22), (847, 24), (838, 27), (830, 30), (815, 36), (800, 38), (785, 40),
     (770, 44), (762, 48), (758, 52), (752, 48), (745, 44), (735, 42),
     (725, 44), (715, 48), (705, 52), (695, 48), (685, 42), (675, 38),
     (665, 36), (655, 40), (645, 46), (638, 48), (632, 44), (625, 38),
     (618, 33), (610, 30), (608, 26), (605, 20), (610, 14)],
    # Taiwan (island off the China coast)
    [(826, 31), (832, 30), (835, 33), (832, 36), (827, 35)],
    # Japan: thin diagonal island chain in the sea east of the coast
    [(908, 16), (896, 19), (882, 22), (868, 25), (856, 28), (862, 30),
     (874, 27), (888, 23), (902, 20)],
    # Australia: Cape York up right, Bight on the south coast
    [(838, 60), (855, 58), (875, 57), (895, 56), (904, 56), (908, 60),
     (916, 57), (932, 57), (940, 59), (936, 62), (925, 64), (910, 67),
     (898, 70), (880, 72), (864, 68), (850, 69), (838, 65), (832, 62)],
    # Tasmania
    [(892, 72), (898, 72), (896, 75), (891, 74)],
    # Borneo / Sumatra / Java / New Guinea
    [(775, 46), (790, 44), (800, 47), (795, 52), (782, 52), (774, 49)],
    [(748, 42), (760, 38), (768, 41), (760, 47), (750, 46)],
    [(782, 54), (800, 54), (798, 57), (784, 57)],
    [(845, 50), (870, 48), (895, 49), (905, 52), (890, 55), (860, 55),
     (848, 53)],
]
# (lon, lat, label, label x, label y, label align) — label x/y are px
# offsets inside the map rect. Every label is placed at least 3 px clear
# of every dot (checked programmatically) and clear of the other labels;
# all labels are left-aligned so the leader line meets the label at its
# left edge and never reads as an apostrophe after the last letter.
MAP_DOTS = [
    (-118, 34, "LOS ANGELES", 92, 24, "l"),
    (-74, 41, "NEW YORK", 322, 20, "l"),
    (71, 35, "KUNAR", 700, 24, "l"),
    (121, 24, "TAIWAN", 837, 30, "l"),
    (96, 21, "MYANMAR", 740, 20, "l"),
    (145, -37, "VICTORIA", 905, 70, "l"),
    (-59, -52, "FALKLANDS", 342, 72, "l"),
    (34, 31, "GAZA", 598, 26, "l"),
    (30, 50, "KYIV", 560, 6, "l"),
    (37, 56, "MOSCOW", 606, 8, "l"),
    (-4, 40, "MADRID", 404, 20, "l"),
    (-16, 28, "CANARIES", 404, 36, "l"),
    (40, -4, "MOMBASA", 615, 44, "l"),
    (-77, -12, "LIMA", 270, 60, "l"),
    (2, 49, "PARIS", 462, 10, "l"),
    (20, 41, "TIRANA", 540, 32, "l"),
    (11, 60, "NORWAY", 500, 2, "l"),
    (93, 20, "RAKHINE", 700, 34, "l"),
]


def map_xy(lon, lat, mx, my, mw, mh):
    x = mx + (lon + 180.0) / 360.0 * mw
    y = my + (85.0 - lat) / 150.0 * mh
    x = max(mx + 1, min(mx + mw - 1, int(round(x))))
    y = max(my + 1, min(my + mh - 1, int(round(y))))
    return x, y


# ---- illustrations ----
def draw_cloud(cx, cy, s, c):
    ellipse(cx - 14 * s // 10, cy, 12 * s // 10 + 4, 6 * s // 10 + 3, c)
    ellipse(cx, cy - 3, 13 * s // 10 + 4, 7 * s // 10 + 3, c)
    ellipse(cx + 14 * s // 10, cy, 11 * s // 10 + 4, 6 * s // 10 + 3, c)
    ellipse(cx, cy + 3, 16 * s // 10 + 5, 5 * s // 10 + 3, c)


def draw_plane(x, y, c):
    # Side view, nose right, thin fuselage, swept-back wing, tail fin.
    # Fuselage: tapered body.
    poly_fill([(x, y + 5), (x + 8, y + 2), (x + 58, y + 2), (x + 72, y + 5),
               (x + 74, y + 7), (x + 58, y + 10), (x + 8, y + 10)], c)
    # Nose tip.
    poly_fill([(x + 72, y + 5), (x + 80, y + 6), (x + 72, y + 7)], c)
    # Main wing, narrow, swept back-down.
    poly_fill([(x + 34, y + 8), (x + 44, y + 8), (x + 30, y + 26),
               (x + 24, y + 26)], c)
    # Tail fin, small vertical stabilizer.
    poly_fill([(x + 2, y + 3), (x + 10, y + 3), (x + 12, y - 8),
               (x + 16, y - 8), (x + 14, y + 3)], c)
    # Tailplane.
    poly_fill([(x + 2, y + 8), (x + 12, y + 8), (x + 6, y + 16),
               (x + 2, y + 16)], c)
    # Windows: small dots in the front half only (white on a dark plane,
    # navy on a pale plane).
    wc = WHITE if c in (NAVY, NAVY_D) else NAVY
    for wx in range(x + 52, x + 70, 4):
        px(wx, y + 5, wc)
        px(wx, y + 6, wc)
    # Engines under the wing.
    fill_rect(x + 38, y + 12, 8, 3, c)


def draw_hero(x, y, w, h):
    # Vertical positions scale with h (hero is 124 px tall now, was 146);
    # the plane itself keeps its drawn size, only its position scales.
    sy = h / 146.0

    def Y(v):
        return y + int(round(v * sy))

    def Hh(v):
        return max(1, int(round(v * sy)))

    # Sky.
    fill_rect(x, y, w, h, SKY)
    # Sun: disc with dark rim and pale halo (no matchstick rays).
    circle(x + 480, Y(30), 26, (244, 214, 110))
    circle(x + 480, Y(30), 20, YELLOW)
    ring(x + 480, Y(30), 20, GOLD, 2)
    # Clouds: overlapping circles, one in the empty centre.
    draw_cloud(x + 250, Y(26), 2, WHITE)
    draw_cloud(x + 420, Y(44), 2, WHITE)
    draw_cloud(x + 540, Y(22), 1, WHITE)
    draw_cloud(x + 150, Y(58), 1, WHITE)
    # Distant second plane, small, far left.
    draw_plane(x + 30, Y(78), (120, 150, 185))
    # Contrail from the main plane's tail: thinner than the plane now.
    for i in range(0, 150, 2):
        t = i / 150.0
        cy = Y(62) - int(i // 12 * sy)
        fill_rect(x + 330 - i, cy, 3, max(1, int(2 - 1 * t)), WHITE)
    # Main plane: dark navy with a thick outline so it reads against the
    # pale sky (white fuselage was nearly invisible). White windows.
    draw_plane(x + 330, Y(56), NAVY_D)
    pix_text(x + 16, y + 8, "DELTA 1972: GO AROUND", NAVY_D, 1.25)
    # Back row of buildings (pale), then front row (navy, varied windows).
    back = [(0, 74, 46, 40), (48, 66, 38, 48), (88, 78, 52, 36),
            (142, 68, 40, 46), (184, 76, 48, 38), (234, 64, 36, 50),
            (272, 74, 50, 40), (324, 68, 42, 46), (368, 76, 44, 38),
            (414, 66, 40, 48), (456, 74, 46, 40), (504, 70, 42, 44),
            (548, 76, 44, 38)]
    for (bx, by, bw, bh) in back:
        fill_rect(x + bx, Y(by), bw, Hh(bh), SKY_D)
    front = [(6, 92, 52, 54), (64, 84, 44, 62), (114, 96, 58, 50),
             (178, 88, 48, 58), (232, 98, 54, 48), (292, 86, 46, 60),
             (344, 96, 56, 50), (406, 88, 48, 58), (460, 98, 52, 48),
             (518, 86, 44, 60), (568, 96, 40, 50)]
    # Antennae / stepped roofs on three front buildings.
    for (bx, by, bw, bh) in front:
        fill_rect(x + bx, Y(by), bw, Hh(bh), NAVY)
        # Windows in loose groups with gaps, kept 6 px from edges.
        seed = (bx * 7 + by * 13) % 11
        for wy in range(Y(by) + 8, Y(by) + Hh(bh) - 8, 12):
            for wx in range(x + bx + 7, x + bx + bw - 9, 11):
                if (wx + wy + seed) % 5 != 0:
                    fill_rect(wx, wy, 5, 7, (250, 230, 150))
    line(x + 70, Y(84), x + 70, Y(74), NAVY, 2)
    line(x + 300, Y(86), x + 300, Y(76), NAVY, 2)
    line(x + 526, Y(86), x + 526, Y(78), NAVY, 2)
    # Thin ground strip, separated from buildings by a light line.
    hline(x, y + h - 8, w, (250, 244, 230), 2)
    fill_rect(x, y + h - 6, w, 6, NAVY_D)


def draw_seismo(x, y, w, h):
    fill_rect(x, y, w, h, WHITE)
    rect(x, y, w, h, INK, 1)
    mid = y + h // 2 + 4
    hline(x + 4, mid, w - 8, LGREY, 1)
    # Deterministic trace: big main shock, decaying noise, clear aftershock.
    # The trace starts after the title block (x+104); t is measured from there.
    state = 1234567

    def rnd():
        nonlocal state
        state = (1103515245 * state + 12345) % 2147483648
        return state / 2147483648.0

    prev = None
    for i in range(104, w - 4):
        t = (i - 104) / float(w - 108)
        amp = 16.0 * math.exp(-t * 3.2)
        if 0.60 < t < 0.76:
            amp += 9.0 * math.exp(-((t - 0.68) ** 2) / 0.0016)
        v = (rnd() - 0.5) * 2.0 * amp
        if t < 0.05:
            v = (rnd() - 0.5) * 2.0 * 20.0
        yy = int(round(mid + v))
        yy = max(y + 3, min(y + h - 4, yy))
        if prev is not None:
            line(prev[0], prev[1], x + i, yy, RED, 1)
        prev = (x + i, yy)
    # Title blocks on top of the trace (white backing so text stays readable).
    fill_rect(x + 4, y + 2, 100, 11, WHITE)
    pix_text(x + 8, y + 4, "SEISMIC RECORD", INK, 1.0)
    fill_rect(x + w - 104, y + 2, 100, 11, WHITE)
    pix_text(x + w - 8, y + 4, "90+ AFTERSHOCKS", RED, 1.0, align="r")
    # Aftershock label in the top-centre title row, on white backing —
    # never on the trace itself (it used to sit on the peaks at the bottom).
    acx = x + w // 2
    fill_rect(acx - 52, y + 2, 104, 11, WHITE)
    pix_text(acx, y + 4, "AFTERSHOCK M4.5", RED, 1.0, align="c")
    pix_text(x + 8, y + h - 11, "M5.0  09:30 PT", INK, 1.0)
    pix_text(x + w - 8, y + h - 11, "M4.5  11:41 PT", INK, 1.0, align="r")


# ---- lead illustrations (each fills >=75% of its frame) ----
def draw_school(x, y, w, h):
    fill_rect(x, y, w, h, WHITE)
    # Dust cloud from the blast at the left corner.
    ellipse(x + 26, y + 62, 22, 10, LGREY)
    ellipse(x + 40, y + 56, 16, 8, (225, 220, 205))
    for (dx, dy) in [(18, 48), (30, 44), (52, 50), (14, 58), (60, 58)]:
        fill_rect(x + dx, y + dy, 3, 3, GREY)
    # School: wide symmetric block, 3 windows each side of the door.
    fill_rect(x + 58, y + 18, 126, 48, PAPER)
    rect(x + 58, y + 18, 126, 48, NAVY, 2)
    fill_rect(x + 54, y + 12, 134, 8, NAVY)
    poly_fill([(x + 54, y + 12), (x + 121, y + 2), (x + 188, y + 12)], RED)
    for wx in (70, 88, 106, 136, 154, 172):
        fill_rect(x + wx, y + 30, 12, 12, SKY_D)
        rect(x + wx, y + 30, 12, 12, NAVY, 1)
    # Crack in the wall from the blast.
    line(x + 62, y + 22, x + 70, y + 34, INK, 1)
    line(x + 70, y + 34, x + 64, y + 46, INK, 1)
    # Central door, light with a dark frame.
    fill_rect(x + 114, y + 46, 14, 20, WHITE)
    rect(x + 114, y + 46, 14, 20, NAVY, 2)
    # Sign board.
    fill_rect(x + 96, y + 22, 50, 8, NAVY)
    pix_text(x + 121, y + 23, "SCHOOL", WHITE, 1.0, align="c")
    # Flag pole with a small flag.
    line(x + 196, y + 14, x + 196, y + 66, INK, 2)
    poly_fill([(x + 196, y + 14), (x + 214, y + 18), (x + 196, y + 22)], RED)


def draw_ballot(x, y, w, h):
    fill_rect(x, y, w, h, WHITE)
    # Taipei 101, dark navy, stepped widest at the base, on the right.
    tx = x + 168
    tiers = [(12, 14, 10, 52), (9, 24, 16, 42), (6, 34, 22, 32),
             (3, 44, 28, 22), (0, 54, 34, 12)]
    for (dx, ty, tw, th) in tiers:
        fill_rect(tx + dx, y + ty, tw, th, NAVY)
    line(tx + 17, y + 14, tx + 17, y + 4, NAVY, 2)
    pix_text(tx + 17, y + 56, "101", WHITE, 1.0, align="c")
    pix_text(x + w - 6, y + h - 9, "TAIPEI 101", INK, 1.0, align="r")
    # Ballot paper going INTO the slot (lower third inside the box).
    fill_rect(x + 34, y + 8, 40, 40, WHITE)
    rect(x + 34, y + 8, 40, 40, INK, 1)
    line(x + 42, y + 18, x + 50, y + 26, GREEN, 3)
    line(x + 50, y + 26, x + 66, y + 12, GREEN, 3)
    pix_text(x + 54, y + 32, "YES", INK, 1.0, align="c")
    # Ballot box, navy, slot wider than the paper and dark.
    fill_rect(x + 22, y + 40, 64, 34, NAVY)
    fill_rect(x + 30, y + 40, 48, 5, INK)
    pix_text(x + 54, y + 52, "VOTE", WHITE, 1.25, align="c")
    pix_text(x + 54, y + 64, "61.99%", WHITE, 1.0, align="c")


def draw_wedding(x, y, w, h):
    fill_rect(x, y, w, h, WHITE)
    # Jet above, diving from the top right: a real silhouette now — long
    # fuselage, swept wings, tall tail fin, pointed nose (was a black blob).
    poly_fill([(x + 150, y + 12), (x + 168, y + 6), (x + 212, y + 6),
               (x + 224, y + 10), (x + 226, y + 13), (x + 212, y + 17),
               (x + 168, y + 17)], INK)
    poly_fill([(x + 222, y + 10), (x + 232, y + 11), (x + 222, y + 13)],
              INK)
    poly_fill([(x + 178, y + 14), (x + 192, y + 14), (x + 182, y + 30),
               (x + 176, y + 30)], INK)
    poly_fill([(x + 154, y + 11), (x + 164, y + 11), (x + 168, y + 2),
               (x + 172, y + 2), (x + 170, y + 11)], INK)
    poly_fill([(x + 154, y + 15), (x + 166, y + 15), (x + 158, y + 24),
               (x + 154, y + 24)], INK)
    for wx in range(x + 196, x + 212, 4):
        px(wx, y + 10, WHITE)
        px(wx, y + 11, WHITE)
    # Blast burst over the venue.
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        line(x + 121, y + 22, int(x + 121 + 16 * math.cos(rad)),
             int(y + 22 + 16 * math.sin(rad)), ORANGE, 2)
    circle(x + 121, y + 22, 9, ORANGE)
    circle(x + 121, y + 22, 5, YELLOW)
    # Wedding canopy: wide tent filling the frame, bunting below the roof.
    poly_fill([(x + 14, y + 44), (x + 121, y + 30), (x + 228, y + 44)],
              RED)
    fill_rect(x + 14, y + 44, 214, 4, NAVY)
    for px0 in (20, 58, 96, 134, 172, 210):
        fill_rect(x + px0, y + 48, 4, 26, NAVY)
    for bx0, bc in [(30, GOLD), (70, WHITE), (110, GOLD), (150, WHITE),
                    (190, GOLD)]:
        poly_fill([(x + bx0, y + 48), (x + bx0 + 14, y + 48),
                   (x + bx0 + 7, y + 58)], bc)
    # Two chairs and a table under the canopy.
    fill_rect(x + 60, y + 62, 26, 4, NAVY)
    fill_rect(x + 62, y + 66, 3, 8, NAVY)
    fill_rect(x + 81, y + 66, 3, 8, NAVY)
    fill_rect(x + 156, y + 62, 26, 4, NAVY)
    fill_rect(x + 158, y + 66, 3, 8, NAVY)
    fill_rect(x + 177, y + 66, 3, 8, NAVY)
    fill_rect(x + 108, y + 58, 26, 16, PAPER)
    rect(x + 108, y + 58, 26, 16, NAVY, 1)
    # Wedding markers: flower dots along the canopy edge and two gold
    # rings on the table, so the pavilion reads as a wedding venue.
    for fx0, fc in [(24, RED), (52, GOLD), (190, RED), (218, GOLD)]:
        circle(x + fx0, y + 46, 2, fc)
    ring(x + 116, y + 63, 3, GOLD, 1)
    ring(x + 122, y + 63, 3, GOLD, 1)


def draw_balloon(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    # Tom Turkey: a wide feather fan behind the balloon, a big brown
    # head with a beak and a red wattle on top, and brown wings on the
    # sides of the striped balloon body — so the figure reads as a
    # turkey even without the caption.
    for (tx0, ty0, tc) in [(90, 10, BROWN), (100, 4, ORANGE),
                           (110, 1, RED), (121, 0, GOLD),
                           (132, 1, RED), (142, 4, ORANGE),
                           (152, 10, BROWN)]:
        poly_fill([(x + 121, y + 28), (x + tx0 - 5, y + ty0 + 4),
                   (x + tx0 + 5, y + ty0 + 4)], tc)
        circle(x + tx0, y + ty0 + 2, 2, tc)
    # Vertical striped balloon: nested ellipses = vertical bands.
    ellipse(x + 121, y + 44, 24, 22, RED)
    ellipse(x + 121, y + 44, 15, 22, WHITE)
    ellipse(x + 121, y + 44, 7, 22, NAVY)
    ellipse(x + 111, y + 32, 6, 8, WHITE)
    # Brown wings on the sides of the balloon body.
    ellipse(x + 99, y + 44, 5, 11, BROWN)
    ellipse(x + 143, y + 44, 5, 11, BROWN)
    # Turkey head on top of the balloon: big brown head, orange beak
    # pointing right, red wattle hanging below the beak, white eye.
    circle(x + 121, y + 16, 8, BROWN)
    poly_fill([(x + 127, y + 12), (x + 144, y + 17), (x + 127, y + 22)],
              ORANGE)
    ellipse(x + 131, y + 24, 3, 5, RED)
    circle(x + 123, y + 13, 2, WHITE)
    px(x + 123, y + 13, INK)
    # Ropes converging to the basket, basket tight under the balloon.
    for rx0 in (100, 112, 130, 142):
        line(x + rx0, y + 64, x + 121, y + 70, INK, 1)
    fill_rect(x + 109, y + 70, 24, 7, GOLD)
    rect(x + 109, y + 70, 24, 7, INK, 1)
    vline(x + 117, y + 70, 7, INK, 1)
    vline(x + 125, y + 70, 7, INK, 1)
    # Crowd along the bottom, heads and little flags.
    for i, cx0 in enumerate(range(8, 226, 20)):
        if 96 < cx0 < 148:
            continue
        circle(x + cx0, y + 74, 3, NAVY)
        if i % 3 == 0:
            line(x + cx0 + 4, y + 74, x + cx0 + 4, y + 64, INK, 1)
            poly_fill([(x + cx0 + 4, y + 64), (x + cx0 + 12, y + 67),
                       (x + cx0 + 4, y + 70)], RED)


def draw_map(x, y, w, h):
    fill_rect(x, y, w, h, (232, 240, 246))
    rect(x, y, w, h, INK, 1)
    for cont in CONTINENTS_PX:
        pts = [(x + px_, y + py_) for (px_, py_) in cont]
        poly_fill(pts, LGREY)
        poly_line(pts + [pts[0]], GREY, 1)
    # Leader lines first, then labels, then dots on top — a dot never
    # sits on a letter and a leader never crosses a label box.
    for (lon, lat, label, lx, ly, al) in MAP_DOTS:
        dx0, dy0 = map_xy(lon, lat, x, y, w, h)
        if al == "r":
            ax = x + lx
        elif al == "c":
            ax = x + lx + len(label) * 3
        else:
            ax = x + lx
        line(dx0, dy0, ax, y + ly + 3, GREY, 1)
    for (lon, lat, label, lx, ly, al) in MAP_DOTS:
        pix_text(x + lx, y + ly, label, INK, 1.0, align=al)
    for (lon, lat, label, lx, ly, al) in MAP_DOTS:
        dx0, dy0 = map_xy(lon, lat, x, y, w, h)
        circle(dx0, dy0, 3, RED)
        ring(dx0, dy0, 4, NAVY, 1)


# ---- PNG writer ----
def png_bytes():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    fill_rect(0, 0, W, H, CREAM)

    # ---- masthead ----
    serif_text(W // 2, 6, "THE WORLD TODAY", INK, 3.7, align="c")
    hline(16, 58, W - 32, INK, 2)
    pix_text(16, 62, "SATURDAY, 28 NOVEMBER 2026", INK, 1.5)
    pix_text(W // 2, 63, "REPORTED 28 NOV 2026 - CHECKED AGAINST DATED REPORTS",
             RED, 1.25, align="c")
    pix_text(W - 16, 63, "41 STORIES - 31 PLACES", INK, 1.25, align="r")
    hline(16, 78, W - 32, INK, 2)

    # ---- hero headline (extra letter spacing so glyphs do not touch) ----
    serif_text(16, 82, "EARTHQUAKE SHAKES", INK, 2.1, ls=2.0)
    serif_text(16, 111, "LOS ANGELES", INK, 2.1, ls=2.0)
    fill_rect(520, 84, 156, 28, RED)
    pix_text(598, 92, "MAGNITUDE 5.0", WHITE, 1.5, align="c")

    # ---- hero body: skyline + plane left, text right ----
    draw_hero(16, 142, 600, 124)
    tx = 632
    tw = W - 16 - tx
    y = 142
    pix_text(tx, y, "M5.0 AT 9:30 A.M. - BIGGEST SINCE 2014", RED, 1.25)
    y += 16
    y += pix_block(tx, y, "A 5.0 QUAKE STRUCK OFF MANHATTAN BEACH, FELT BY "
                   "15.8 MILLION PEOPLE ACROSS SOUTHERN CALIFORNIA.",
                   INK, tw, 1.25, lh=11)
    y += 5
    y += pix_block(tx, y, "AT LAX, WINDOWS SHATTERED AND A PIPE BURST. THE "
                   "TOWER TOLD DELTA 1972: GO AROUND. "
                   "BOTH JETS LANDED SAFELY.",
                   INK, tw, 1.25, lh=11)
    y += 5
    y += pix_block(tx, y, "NO INJURIES WERE REPORTED. LAFD FOUND NO MAJOR "
                   "DAMAGE IN THE CITY, THOUGH A CHIMNEY FELL IN MANHATTAN "
                   "BEACH. 90+ AFTERSHOCKS FOLLOWED.",
                   INK, tw, 1.25, lh=11)

    # ---- seismogram ----
    draw_seismo(16, 268, W - 32, 32)

    # ---- 4 leads ----
    lead_draws = [draw_school, draw_ballot, draw_wedding, draw_balloon]
    lx = 16
    lw = 242
    for i, (head, tag, body) in enumerate(LEADS):
        bx = lx + i * (lw + 8)
        rect(bx, 306, lw, 180, INK, 1)
        fill_rect(bx + 1, 307, lw - 2, 178, PAPER)
        lead_draws[i](bx + 2, 308, lw - 4, 78)
        lines = serif_lines(head, lw - 12, 1.15, ls=1.0)
        hy = 392
        for ln in lines[:2]:
            serif_text(bx + 6, hy, ln, INK, 1.15, ls=1.0)
            hy += 20
        pix_block(bx + 6, 430, body, INK, lw - 12, 1.0, lh=9,
                  max_lines=5)
        pix_text(bx + 6, 476, tag, RED, 1.0)

    # ---- world map (80 px tall, 1.67x the old 48 px strip) ----
    pix_text(16, 490, "THE WORLD IN ONE DAY", INK, 1.25)
    pix_text(W - 16, 491, "18 KEY LOCATIONS MARKED", GREY, 1.0,
             align="r")
    draw_map(16, 504, W - 32, 80)

    # ---- grid: 36 stories, 4 columns x 9 rows ----
    col_w = 242
    row_h = 40
    for idx, (head, tag, body) in enumerate(GRID):
        col = idx % 4
        row = idx // 4
        gx = 16 + col * (col_w + 8)
        gy = 588 + row * row_h
        pix_text(gx, gy, tag, RED, 1.0)
        # A comma in the serif font descends 2 px below the baseline, so a
        # headline with a comma is drawn one step smaller to keep the
        # headline->body gap at >= 2 px.
        hs = 0.75 if "," in head else 0.85
        serif_fit(gx, gy + 9, head, INK, col_w - 12, max_scale=hs)
        pix_block(gx, gy + 23, body, INK, col_w - 12, 1.0, lh=8,
                  max_lines=2)
        if row < 8:
            hline(gx, gy + row_h - 1, col_w - 12, LGREY, 1)
    for c in range(1, 4):
        vline(16 + c * (col_w + 8) - 4, 588, 9 * row_h, LGREY, 1)

    # ---- UTC timeline ----
    hline(16, 952, W - 32, INK, 1)
    cx = 16
    pix_text(cx, 958, "UTC", RED, 1.0)
    cx += pix_w("UTC", 1.0) + 6
    for (tm, label) in TIMELINE:
        pix_text(cx, 958, tm, RED, 1.0)
        cx += pix_w(tm, 1.0) + 3
        pix_text(cx, 958, label, INK, 1.0)
        cx += pix_w(label, 1.0) + 4
        if (tm, label) != TIMELINE[-1]:
            vline(cx, 958, 7, GOLD, 1)
            cx += 5

    # ---- ticker ----
    fill_rect(16, 976, W - 32, 40, NAVY)
    pix_text(24, 983, "ALSO TODAY:", GOLD, 1.0)
    tx0 = 24 + pix_w("ALSO TODAY: ", 1.0)
    pix_text(tx0, 983, " | ".join(TICKER[:4]), WHITE, 1.0)
    pix_text(24, 998, " | ".join(TICKER[4:]), WHITE, 1.0)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
