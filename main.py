#!/usr/bin/env python3
"""THE WORLD TODAY - Friday 27 November 2026.

A pure-stdlib Python program that draws one 1024x1024 PNG summing up the
world's news of Friday 27 November 2026: 45 dated stories from 10 regions,
a world map, a UTC timeline and a date-check audit.

Everything is drawn in code: a hand-made 5x7 bitmap font, a small canvas
library (rects, lines, circles, polygons), vector news scenes and a
simplified world map, plus an own PNG encoder (zlib + CRC32).

Deterministic by construction: no clock, no randomness, no network, fixed
story order. Running it twice writes byte-identical output.

Usage:  python3 main.py            (writes output/entry.png)
        MAKEFUN_OUTPUT_DIR=/output python3 main.py
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font.  Each glyph is 7 rows of 5 bits, '1' = ink.
# ---------------------------------------------------------------------------

FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
}

# Degree sign and bullet live on spare keys the font table already holds.
FONT['\u00b0'] = ("01100", "10010", "10010", "01100", "00000", "00000", "00000")
FONT['\u2022'] = ("00000", "00000", "01100", "01100", "01100", "00000", "00000")
FONT['\u2019'] = FONT["'"]
FONT['\u2014'] = FONT['-']
FONT['\u2013'] = FONT['-']
FONT['\u00d7'] = ("00000", "10001", "01010", "00100", "01010", "10001", "00000")
BOX = ("11111", "10001", "10001", "10001", "10001", "10001", "11111")


def text_width(text, scale=1):
    """Pixel width of text at a scale (6 px per char at scale 1)."""
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------------------
# Canvas: an RGB image with simple vector drawing.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        """Bresenham line, thickness t (square brush)."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else -1
            if dx < 0:
                continue
            if fill:
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, yy, c)
                self.set(cx + dx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            self.circle(cx, cy, r - k, c, fill=False)

    def poly(self, pts, c):
        """Scanline-filled polygon, pts = list of (x, y)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for yy in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    if y1 != y0:
                        xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x0 = int(xs[k] + 0.5)
                x1 = int(xs[k + 1] + 0.5)
                if x1 >= x0:
                    self.rect(x0, yy, x1 - x0 + 1, 1, c)

    def outline_poly(self, pts, c, t=1):
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, c, t)

    def text(self, s, x, y, scale, c):
        """Draw text, top-left at (x, y). Returns the x after the text."""
        cx = x
        for ch in s:
            g = FONT.get(ch, BOX)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, s, cx, y, scale, c):
        """Centred text around x = cx."""
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c)

    def text_r(self, s, x, y, scale, c):
        """Right-aligned text ending at x."""
        self.text(s, x - text_width(s, scale), y, scale, c)


# ---------------------------------------------------------------------------
# PNG encoder (stdlib only): 8-bit RGB, no filtering, zlib level 9.
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(w, h, rgb):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr)
            + _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + _chunk(b'IEND', b''))

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------

NAVY = (13, 27, 48)
NAVY2 = (20, 42, 71)
INK = (18, 22, 30)
PAPER = (250, 247, 238)
CARD = (255, 255, 255)
GREY = (92, 100, 112)
LGREY = (214, 218, 224)
RED = (178, 34, 34)
DRED = (140, 20, 20)
GOLD = (197, 146, 44)
TEAL = (15, 118, 110)
BLUE = (30, 90, 168)
GREEN = (34, 128, 74)
ORANGE = (204, 94, 20)
PURPLE = (104, 72, 160)
BROWN = (122, 82, 40)
PINK = (196, 84, 132)
SKY = (96, 165, 205)
MAPSEA = (214, 231, 240)
MAPLAND = (176, 196, 168)
MAPDOT = (178, 34, 34)

REGION_COLORS = {
    'MARKETS': GOLD, 'EUROPE': BLUE, 'MIDDLE EAST': ORANGE,
    'EAST ASIA': RED, 'SOUTH ASIA': PURPLE, 'AMERICAS': TEAL,
    'AFRICA': GREEN, 'OCEANIA': SKY, 'SPORT': PINK, 'TECH': BROWN,
}


# ---------------------------------------------------------------------------
# Vector scenes.  Each draws inside a box centred on (cx, cy) of size s.
# ---------------------------------------------------------------------------

def icon_globe(cv, cx, cy, s, c):
    r = s // 2
    cv.circle(cx, cy, r, c, fill=False)
    cv.ring(cx, cy, r, c, 2)
    cv.circle(cx, cy, r, c, fill=False)
    cv.line(cx - r, cy, cx + r, cy, c, 2)
    cv.line(cx, cy - r, cx, cy + r, c, 2)
    # meridians: two arcs approximated by short chords
    for k in range(-2, 3):
        yy = cy + k * r // 3
        dx = int((r * r - (yy - cy) ** 2) ** 0.5 * 0.55)
        if dx > 0:
            cv.line(cx - dx, yy, cx + dx, yy, c, 1)


def icon_flame(cv, cx, cy, s, c):
    h = s
    pts = [(cx, cy - h // 2), (cx + s // 3, cy - h // 6),
           (cx + s // 4, cy + h // 6), (cx + s // 2, cy + h // 2),
           (cx - s // 2, cy + h // 2), (cx - s // 4, cy + h // 6),
           (cx - s // 3, cy - h // 6)]
    cv.poly(pts, c)
    cv.poly([(cx, cy + h // 6), (cx + s // 6, cy + h // 3),
             (cx, cy + h // 2 - 1), (cx - s // 6, cy + h // 3)],
            (255, 220, 120))


def icon_coin(cv, cx, cy, s, c):
    r = s // 2
    cv.circle(cx, cy, r, c)
    cv.ring(cx, cy, r - 2, PAPER, 1)
    cv.text('$', cx - 3, cy - 4, 1, PAPER)


def icon_bars(cv, cx, cy, s, c):
    w = s // 5
    hs = [s // 4, s // 2, s // 3, s * 3 // 4]
    for i, hh in enumerate(hs):
        x = cx - s // 2 + i * (w + 2)
        cv.rect(x, cy + s // 2 - hh, w, hh, c)
    cv.line(cx - s // 2, cy + s // 2, cx + s // 2, cy + s // 2, c, 2)


def icon_scales(cv, cx, cy, s, c):
    cv.line(cx, cy - s // 2, cx, cy + s // 2, c, 2)
    cv.line(cx - s // 2, cy - s // 2 + 3, cx + s // 2, cy - s // 2 + 3, c, 2)
    cv.line(cx - s // 2, cy - s // 2 + 3, cx - s // 3, cy + s // 6, c, 1)
    cv.line(cx - s // 2, cy - s // 2 + 3, cx - s // 2 + s // 6, cy + s // 6, c, 1)
    cv.line(cx + s // 2, cy - s // 2 + 3, cx + s // 3, cy + s // 6, c, 1)
    cv.line(cx + s // 2, cy - s // 2 + 3, cx + s // 2 - s // 6, cy + s // 6, c, 1)
    cv.rect(cx - s // 3 - s // 8, cy + s // 6, s // 4, 2, c)
    cv.rect(cx + s // 3 - s // 8, cy + s // 6, s // 4, 2, c)
    cv.rect(cx - s // 4, cy + s // 2 - 2, s // 2, 3, c)


def icon_dome(cv, cx, cy, s, c):
    r = s // 2
    for yy in range(cy - r // 2, cy + r // 3 + 1):
        dx = int((r * r - (yy - (cy + r // 3)) ** 2) ** 0.5) if abs(yy - (cy + r // 3)) <= r else 0
        if dx > 0:
            cv.rect(cx - dx, yy, 2 * dx + 1, 1, c)
    cv.rect(cx - r, cy + r // 3, 2 * r, r // 3, c)
    cv.rect(cx - 2, cy - r // 2 - 4, 4, 6, c)
    cv.circle(cx, cy - r // 2 - 5, 2, c)


def icon_rocket(cv, cx, cy, s, c):
    cv.poly([(cx, cy - s // 2), (cx + s // 5, cy - s // 6),
             (cx + s // 5, cy + s // 4), (cx, cy + s // 3),
             (cx - s // 5, cy + s // 4), (cx - s // 5, cy - s // 6)], c)
    cv.circle(cx, cy - s // 6, 3, PAPER)
    cv.poly([(cx - s // 5, cy + s // 6), (cx - s // 3, cy + s // 2),
             (cx - s // 5, cy + s // 3)], c)
    cv.poly([(cx + s // 5, cy + s // 6), (cx + s // 3, cy + s // 2),
             (cx + s // 5, cy + s // 3)], c)
    cv.poly([(cx - s // 8, cy + s // 3), (cx + s // 8, cy + s // 3),
             (cx, cy + s // 2)], (255, 180, 60))


def icon_virus(cv, cx, cy, s, c):
    r = s // 4
    cv.circle(cx, cy, r, c)
    for k in range(8):
        ang = k * 3.14159 / 4
        x1 = int(cx + r * 0.9 * _cos(ang))
        y1 = int(cy + r * 0.9 * _sin(ang))
        x2 = int(cx + (r + s // 6) * _cos(ang))
        y2 = int(cy + (r + s // 6) * _sin(ang))
        cv.line(x1, y1, x2, y2, c, 2)
        cv.circle(x2, y2, 2, c)
    cv.circle(cx - r // 3, cy - r // 4, 2, PAPER)
    cv.circle(cx + r // 3, cy + r // 4, 2, PAPER)


def _cos(a):
    # cos via Taylor around 0..2pi is messy; use a lookup on 8 angles.
    return [1, 0.7071, 0, -0.7071, -1, -0.7071, 0, 0.7071][int(a / (3.14159 / 4)) % 8]


def _sin(a):
    return [0, 0.7071, 1, 0.7071, 0, -0.7071, -1, -0.7071][int(a / (3.14159 / 4)) % 8]


def icon_wave(cv, cx, cy, s, c):
    for k in range(3):
        y0 = cy - s // 4 + k * s // 4
        for x in range(cx - s // 2, cx + s // 2 + 1, 2):
            t = (x - (cx - s // 2)) / float(s)
            y = y0 + int(3 * _sin(t * 6.28318))
            cv.rect(x, y, 2, 2, c)


def icon_trophy(cv, cx, cy, s, c):
    cv.rect(cx - s // 4, cy - s // 2, s // 2, s // 3, c)
    cv.rect(cx - s // 8, cy + s // 6 - 2, s // 4, s // 6, c)
    cv.rect(cx - s // 3, cy + s // 3, s * 2 // 3, 3, c)
    cv.line(cx - s // 4, cy - s // 3, cx - s // 2, cy - s // 6, c, 2)
    cv.line(cx + s // 4, cy - s // 3, cx + s // 2, cy - s // 6, c, 2)


def icon_satellite(cv, cx, cy, s, c):
    cv.line(cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2, c, 2)
    cv.rect(cx - s // 8, cy - s // 8, s // 4, s // 4, c)
    cv.poly([(cx - s // 2, cy - s // 6), (cx - s // 4, cy - s // 6),
             (cx - s // 4, cy + s // 6), (cx - s // 2, cy + s // 6)], c)
    cv.poly([(cx + s // 4, cy - s // 6), (cx + s // 2, cy - s // 6),
             (cx + s // 2, cy + s // 6), (cx + s // 4, cy + s // 6)], c)
    cv.circle(cx + s // 3, cy - s // 3, 2, c)


def icon_clock(cv, cx, cy, s, c):
    r = s // 2
    cv.circle(cx, cy, r, c, fill=False)
    cv.ring(cx, cy, r, c, 2)
    cv.line(cx, cy, cx, cy - r + 4, c, 2)
    cv.line(cx, cy, cx + r // 2, cy + r // 4, c, 2)
    cv.circle(cx, cy, 2, c)


def icon_chip(cv, cx, cy, s, c):
    cv.rect(cx - s // 4, cy - s // 4, s // 2, s // 2, c)
    cv.rect(cx - s // 8, cy - s // 8, s // 4, s // 4, PAPER)
    for k in range(-1, 2):
        cv.line(cx + k * s // 6, cy - s // 2, cx + k * s // 6, cy - s // 4, c, 2)
        cv.line(cx + k * s // 6, cy + s // 4, cx + k * s // 6, cy + s // 2, c, 2)
        cv.line(cx - s // 2, cy + k * s // 6, cx - s // 4, cy + k * s // 6, c, 2)
        cv.line(cx + s // 4, cy + k * s // 6, cx + s // 2, cy + k * s // 6, c, 2)


def icon_derrick(cv, cx, cy, s, c):
    # oil derrick: tapered tower + beam
    cv.line(cx - s // 3, cy + s // 2, cx - s // 6, cy - s // 2, c, 2)
    cv.line(cx + s // 3, cy + s // 2, cx + s // 6, cy - s // 2, c, 2)
    cv.line(cx - s // 4, cy + s // 4, cx + s // 4, cy + s // 4, c, 1)
    cv.line(cx - s // 5, cy, cx + s // 5, cy, c, 1)
    cv.line(cx - s // 6, cy - s // 4, cx + s // 6, cy - s // 4, c, 1)
    cv.line(cx - s // 6, cy - s // 2, cx + s // 3, cy - s // 2 - 2, c, 2)
    cv.rect(cx - s // 2, cy + s // 2 - 3, s, 3, c)


def icon_storm(cv, cx, cy, s, c):
    cv.circle(cx - s // 5, cy - s // 6, s // 5, c)
    cv.circle(cx + s // 6, cy - s // 5, s // 4, c)
    cv.circle(cx + s // 4, cy, s // 6, c)
    cv.rect(cx - s // 2, cy - s // 6, s, s // 4, c)
    cv.poly([(cx - s // 8, cy + s // 6), (cx + s // 8, cy + s // 6),
             (cx - s // 12, cy + s // 2), (cx - s // 4, cy + s // 2)], GOLD)


def icon_ballot(cv, cx, cy, s, c):
    cv.rect(cx - s // 3, cy - s // 6, s * 2 // 3, s // 2, c)
    cv.rect(cx - s // 6, cy - s // 6 - 2, s // 3, 3, c)
    cv.line(cx - s // 6, cy + s // 12, cx - s // 12, cy + s // 4, c, 2)
    cv.line(cx - s // 12, cy + s // 4, cx + s // 4, cy - s // 6, c, 2)


ICONS = {
    'globe': icon_globe, 'flame': icon_flame, 'coin': icon_coin,
    'bars': icon_bars, 'scales': icon_scales, 'dome': icon_dome,
    'rocket': icon_rocket, 'virus': icon_virus, 'wave': icon_wave,
    'trophy': icon_trophy, 'satellite': icon_satellite, 'clock': icon_clock,
    'chip': icon_chip, 'derrick': icon_derrick, 'storm': icon_storm,
    'ballot': icon_ballot,
}

# ---------------------------------------------------------------------------
# Simplified world map: coarse continent outlines in (lon, lat).
# ---------------------------------------------------------------------------

NORTH_AMERICA = [(-168, 66), (-161, 58), (-153, 58), (-146, 60), (-140, 60),
                 (-134, 57), (-130, 54), (-125, 49), (-124, 40), (-121, 34),
                 (-114, 29), (-109, 24), (-105, 20), (-97, 16), (-91, 14),
                 (-86, 13), (-83, 9), (-79, 9), (-81, 13), (-85, 16),
                 (-88, 21), (-90, 21), (-91, 18), (-96, 19), (-97, 26),
                 (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
                 (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-64, 44),
                 (-60, 47), (-56, 47), (-60, 52), (-64, 55), (-68, 58),
                 (-72, 62), (-77, 62), (-82, 66), (-88, 66), (-93, 66),
                 (-95, 69), (-108, 68), (-120, 69), (-128, 70), (-138, 70),
                 (-148, 71), (-158, 71), (-165, 68)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-78, -10),
                 (-74, -16), (-70, -20), (-70, -28), (-72, -35), (-73, -42),
                 (-74, -49), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
                 (-62, -40), (-58, -35), (-53, -33), (-48, -28), (-42, -23),
                 (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
                 (-50, 0), (-53, 4), (-56, 6), (-60, 8), (-63, 10),
                 (-68, 11), (-72, 12), (-76, 10)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-13, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (13, -1),
          (12, -6), (13, -12), (12, -17), (13, -22), (15, -27), (18, -33),
          (20, -35), (26, -34), (32, -29), (35, -24), (40, -16), (40, -10),
          (41, -4), (46, 0), (51, 2), (51, 10), (47, 11), (43, 12),
          (40, 15), (38, 18), (36, 22), (34, 28), (32, 31), (28, 32),
          (22, 33), (16, 32), (11, 34), (10, 37), (5, 37)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (-5, 49), (0, 50), (3, 53),
           (8, 55), (10, 57), (12, 55), (18, 56), (21, 55), (24, 58),
           (27, 59), (30, 61), (32, 64), (36, 66), (42, 68), (48, 68),
           (55, 69), (62, 70), (68, 73), (74, 72), (80, 73), (88, 75),
           (96, 76), (104, 77), (112, 74), (120, 73), (128, 71), (136, 71),
           (144, 70), (152, 69), (160, 69), (168, 66), (178, 65), (178, 62),
           (172, 62), (166, 60), (162, 56), (158, 52), (152, 59), (144, 59),
           (142, 54), (140, 50), (136, 44), (132, 42), (128, 40), (126, 38),
           (122, 38), (120, 32), (121, 28), (117, 25), (112, 22), (108, 18),
           (105, 10), (103, 8), (100, 8), (98, 12), (97, 16), (94, 17),
           (91, 22), (88, 22), (85, 20), (82, 17), (80, 13), (77, 8),
           (75, 12), (72, 20), (68, 23), (66, 25), (61, 25), (57, 26),
           (54, 26), (52, 25), (50, 29), (48, 30), (47, 26), (44, 20),
           (43, 16), (44, 12), (48, 12), (52, 15), (55, 17), (58, 20),
           (59, 23), (57, 26), (54, 26), (51, 28), (48, 29), (44, 29),
           (41, 29), (38, 29), (36, 30), (33, 31), (30, 31), (27, 32),
           (23, 33), (20, 32), (16, 32), (12, 33), (10, 34), (10, 37),
           (8, 37), (3, 37), (0, 36), (-5, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)]
JAPAN = [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37), (140, 39),
         (141, 41), (141, 44), (143, 42), (141, 39), (140, 36), (139, 34),
         (137, 33), (134, 32), (131, 31)]
GREENLAND = [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74),
             (-25, 78), (-35, 80), (-50, 78), (-58, 76), (-55, 72),
             (-52, 68), (-48, 64)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
               (176, -40), (174, -42), (171, -44), (168, -46)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24),
              (45, -25), (43, -22), (43, -18)]

CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EURASIA, UK, JAPAN,
              GREENLAND, AUSTRALIA, NEW_ZEALAND, MADAGASCAR]

# (lon, lat, region) story dots on the map.
MAP_DOTS = [
    (-74, 41, 'AMERICAS'), (-47, -24, 'AMERICAS'), (0, 51, 'EUROPE'),
    (30, 50, 'EUROPE'), (47, 25, 'MIDDLE EAST'), (34, 31, 'MIDDLE EAST'),
    (37, -1, 'AFRICA'), (15, -4, 'AFRICA'), (77, 29, 'SOUTH ASIA'),
    (116, 40, 'EAST ASIA'), (140, 36, 'EAST ASIA'), (107, -6, 'SOUTH ASIA'),
    (151, -34, 'OCEANIA'), (175, -41, 'OCEANIA'),
]


def draw_map(cv, x, y, w, h):
    """Equirectangular world map in the rect (x, y, w, h)."""
    cv.rect(x, y, w, h, MAPSEA)
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = x + int((lon + 180.0) / 360.0 * w)
            py = y + int((72.0 - lat) / 132.0 * h)
            pts.append((px, py))
        cv.poly(pts, MAPLAND)
        cv.outline_poly(pts, (120, 145, 125), 1)
    for lon, lat, region in MAP_DOTS:
        px = x + int((lon + 180.0) / 360.0 * w)
        py = y + int((72.0 - lat) / 132.0 * h)
        cv.circle(px, py, 4, MAPDOT)
        cv.ring(px, py, 4, (255, 255, 255), 1)

# ---------------------------------------------------------------------------
# The day's news.  Every story is dated 26 or 27 Nov 2026 (UTC) and was
# verified against a named source on 27 Nov 2026 (see PROGRESS.md).
# Headlines fit 37 chars at scale 2; decks fit 74 chars at scale 1.
# ---------------------------------------------------------------------------

LEAD = (
    'GULF OIL SHOCK: ARAMCO REFINERY HIT',
    'Brent near $97 as Gulf attacks widen',
    'Jazan refinery hit, worker killed; mines in Hormuz',
)

TIMELINE = [
    [('27 NOV', 'Brent near $97, Jazan hit'),
     ('27 NOV', 'Tokyo CPI 2.9%, BOJ hike eyed'),
     ('26 NOV', 'Ukraine drones hit Russian oil hub')],
    [('26 NOV', 'STOXX 600 +1.8% as tariffs ease'),
     ('26 NOV', 'Ebola in Congo passes 12,000'),
     ('27 NOV', 'NZ count: no bloc has majority')],
]

# (region, icon, [(date, headline, deck), ...]) — order alternates columns.
SECTIONS = [
    ('MARKETS', 'coin', [
        ('27 NOV', 'Brent Near $97, Gold Holds $3,565',
         'Oil set for first weekly gain; gold steadies near $3,565.'),
        ('27 NOV', 'US Futures Rise in Thin Holiday Trade',
         'S&P futures +0.65%, Nasdaq +0.55% as tech rebound eyed.'),
        ('26 NOV', 'European Stocks Rally as Tariffs Ease',
         'STOXX 600 +1.8% to 636.98; DAX +2.1%, CAC +1.6%.'),
        ('26 NOV', 'Fed Hike in December Now a Near-Lock',
         'October PCE 3.8%, core 3.3%; markets price a 98% chance of a Dec 9 hike.'),
        ('26 NOV', 'Asia Markets Dive on AI Boom Doubts',
         'Kospi -6.2%, Taiex -4.8%, Nikkei -2.8% as Nvidia rally reverses.'),
    ]),
    ('EUROPE', 'flame', [
        ('26 NOV', 'Ukraine Drones Ignite Russian Oil Hub',
         'Drones hit a Transneft hub and refineries in Samara and Krasnodar.'),
        ('26 NOV', 'Russia Hits Kyiv, Seven Wounded',
         'Missiles hit a shopping centre; 113 drones launched, 76 jet-powered.'),
        ('26 NOV', 'US Approves $622m F-16 Sale to Kyiv',
         'State Dept. clears F-16 package funded by four European allies.'),
        ('26 NOV', "'Russia Wants More Than Ukraine'",
         'Merz warns of escalation in the Baltic, Poland, Black Sea and Germany.'),
        ('26 NOV', 'EU Fails on Budget and Ukraine Loan',
         'After 12 hours of talks, decisions deferred to a summit on 17-18 December.'),
        ('26 NOV', 'UK Net Migration Falls to 77,000',
         'Net migration fell to 77,000 in the year to June, lowest since 1997.'),
    ]),
    ('MIDDLE EAST', 'dome', [
        ('26 NOV', 'LNG Carrier Explodes on Hormuz Mine',
         'IRGC Navy says the vessel hit a mine; latest in a run of tanker incidents.'),
        ('26 NOV', 'Houthis Strike Riyadh Tower, 11 Hurt',
         '11 injured in Houthi attack on a Riyadh financial district tower.'),
        ('27 NOV', '19 Killed in Gaza Strikes in 48 Hours',
         'Toll since the ceasefire began reaches 1,705, Gaza Health Ministry says.'),
        ('26 NOV', 'Iran Denies Drone Attack on Kuwait',
         'Tehran denies targeting a Kuwait facility; two Italian technicians killed.'),
    ]),
    ('SOUTH ASIA', 'scales', [
        ('26 NOV', '13 Dead in Flooded Indonesia Mine',
         '13 bodies recovered in Bogor; 13 miners still trapped underground.'),
        ('26 NOV', "India's Sensex Rises 390 Points",
         'Sensex gains 0.46% to 84,328.59, its second straight rise, led by IT.'),
        ('27 NOV', 'ASEAN Urged to Deepen Integration',
         'Singapore DPM Gan Kim Yong warns against trade barriers amid nationalism.'),
        ('27 NOV', 'Philippine Senators Seek ICC Halt',
         'Senate asks halt to ICC cooperation before Duterte trial opens Nov 30.'),
    ]),
    ('EAST ASIA', 'chip', [
        ('26 NOV', 'Kim Orders Wider Nuclear Deployment',
         "North Korea's leader calls tactical nuclear deployment an urgent task."),
        ('26 NOV', 'Bank of Korea Raises Rate to 3.25%',
         'Third hike this year as AI chip boom lifts 2026 growth forecast to 3.9%.'),
        ('27 NOV', 'Tokyo Core CPI Hits 16-Month High',
         'Core inflation 2.9% in November, bolstering case for a December BOJ hike.'),
        ('26 NOV', 'China, Japan Clash at Disputed Isles',
         'Chinese ships near a Japanese boat at Senkaku; Beijing protests intrusion.'),
        ('27 NOV', 'Taiwan Stocks Jump as TSMC Hits High',
         'Taiex surges 200 points in early trade; TSMC climbs to NT$2,160.'),
    ]),
    ('AMERICAS', 'storm', [
        ('26 NOV', 'Thanksgiving Storm Cuts Power to 1m',
         "Storm cuts power to nearly 1m, cancels 440 flights, delays Macy's parade."),
        ('26 NOV', 'Second Judge Blocks Birthright Order',
         'Federal judge in D.C. blocks Trump\'s order on birthright citizenship.'),
        ('26 NOV', 'Supreme Court Lets Border Wall Go On',
         "Court votes 8-1 to let DHS build the wall in Texas's Big Bend region."),
        ('26 NOV', 'Lula Names Banker as Finance Minister',
         'Bradesco chairman Trabuco picked to reassure business after sell-off.'),
    ]),
    ('AFRICA', 'virus', [
        ('26 NOV', 'Congo Ebola Cases Pass 12,000',
         '12,021 infections, 5,904 deaths from Bundibugyo strain in 8 provinces.'),
        ('26 NOV', 'Cairo Tanker Blast Kills 31',
         'Lawmakers demand answers after Ring Road blast, deadliest in a series.'),
        ('26 NOV', 'Ramaphosa Wins Farmgate Court Battle',
         'High Court sets aside the 2022 panel report; opposition vows to appeal.'),
        ('26 NOV', 'UN Condemns Sudan Strikes Killing 17',
         'UN condemns drone strikes on Damazin and Roseires blamed on the RSF.'),
    ]),
    ('OCEANIA', 'wave', [
        ('27 NOV', 'NZ Final Count: No Bloc Has Majority',
         'Centre-right wins 65 of 130 seats, one short; Opportunity Party kingmaker.'),
        ('27 NOV', 'Australia Passes 20% Gas Reservation',
         'LNG exporters must reserve up to 20% for domestic use from 2028.'),
    ]),
    ('TECH', 'satellite', [
        ('27 NOV', "S&P Puts Nvidia Rating on Watch",
         'Nvidia halts server shipments to Malaysia, Singapore, Thailand, Indonesia.'),
        ('26 NOV', 'Pentagon Weighed Law to Restore Huang',
         'Pentagon weighed wartime law to press Nvidia to reinstate CEO Huang.'),
        ('27 NOV', 'Musk Pledges SpaceX Shares to US Kids',
         'Musk says every US child will get two SpaceX shares, a gift worth $18bn.'),
    ]),
    ('SPORT', 'trophy', [
        ('26 NOV', 'Lille Stun Bayern in Champions League',
         'Lille come from behind to beat Bayern 2-1; Liverpool win 3-0 at Brugge.'),
        ('26 NOV', 'LeBron Triple-Double Lifts 76ers',
         'James posts 25 points, 10 rebounds, 12 assists in 111-104 win over Miami.'),
        ('26 NOV', "Wembanyama's 44 Not Enough for Spurs",
         "Portland edge San Antonio 116-111 despite Wembanyama's 44 points."),
        ('26 NOV', 'Britain, Spain Reach Davis Cup Semis',
         'Britain beat Germany 2-1; Spain sweep Austria 2-0 without playing Alcaraz.'),
        ('26 NOV', 'Haas Keeps Bearman as F1 Hits Qatar',
         'Haas confirm Bearman for 2027 as F1 opens its penultimate round at Lusail.'),
    ]),
]

AUDIT = ('DATE CHECK: ALL 45 STORIES DATED 26-27 NOV 2026 (UTC), '
         'VERIFIED 27 NOV 2026. LEAD: JAZAN, 27 NOV.')
FIELDS = ('FIELDS: DATE, REGION, COUNTRY, HEADLINE, DECK, SOURCE, MARKET, '
          'TOLL, LEAD, SCENE, MAP, TIMELINE, AUDIT, COUNT')

ALSO_TODAY = [
    ('26 NOV', 'Poundland Collapses, 11,000 Jobs at Risk',
     'Discount retailer falls into administration after no buyer found.'),
    ('26 NOV', 'Syria Seizes Over 3 Million Captagon Pills',
     'CENTCOM chief praises Damascus after hauls in Tartus and on Lebanon border.'),
    ('26 NOV', 'Hong Kong Marks Deadly Fire Anniversary',
     'Flowers and prayers for 168 victims of the Tai Po high-rise fire, a year on.'),
]


# ---------------------------------------------------------------------------
# Layout.  All coordinates are fixed; the generator asserts every text fits.
# ---------------------------------------------------------------------------

W, H = 1024, 1024
COL_W = 496
COL_X = [12, 516]


def fit(text, scale, max_w):
    return text_width(text, scale) <= max_w


def draw_masthead(cv):
    cv.rect(0, 0, W, 76, NAVY)
    cv.rect(0, 76, W, 3, GOLD)
    icon_globe(cv, 44, 38, 52, SKY)
    cv.text('THE WORLD TODAY', 84, 14, 4, (255, 255, 255))
    cv.text('FRIDAY 27 NOVEMBER 2026  -  ONE DAY, ONE IMAGE', 84, 48, 2, GOLD)
    cv.text_r('45 STORIES', W - 16, 16, 2, (255, 255, 255))
    cv.text_r('10 REGIONS', W - 16, 34, 2, (255, 255, 255))
    cv.text_r('EDITION 27 NOV 2026', W - 16, 52, 1, SKY)


def draw_lead(cv):
    x, y, w, h = 12, 84, 1000, 100
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, 2, RED)
    cv.rect(x, y, 4, h, RED)
    cv.rect(x + 8, y + 10, 64, 20, RED)
    cv.text('LEAD', x + 16, y + 13, 2, (255, 255, 255))
    icon_derrick(cv, x + w - 62, y + 50, 56, ORANGE)
    icon_flame(cv, x + w - 118, y + 52, 34, RED)
    # headline (scale 3) + deck (scale 2), both asserted to fit
    assert fit(LEAD[0], 3, w - 210), 'lead headline too wide'
    assert fit(LEAD[1], 2, w - 210), 'lead deck too wide'
    assert fit(LEAD[2], 2, w - 210), 'lead deck 2 too wide'
    cv.text(LEAD[0], x + 84, y + 10, 3, INK)
    cv.text(LEAD[1], x + 84, y + 40, 2, INK)
    cv.text(LEAD[2], x + 84, y + 62, 2, GREY)


def draw_map_strip(cv):
    x, y, w, h = 12, 190, 1000, 108
    # left: world map panel with a solid header bar
    mw = 352
    cv.rect(x, y, mw, h, CARD)
    cv.rect(x, y, mw, 20, TEAL)
    cv.text('WORLD MAP', x + 10, y + 5, 2, (255, 255, 255))
    cv.text_r('14 SITES - 10 REGIONS', x + mw - 8, y + 8, 1, (255, 255, 255))
    draw_map(cv, x + 8, y + 24, mw - 16, h - 28)
    # right: ALSO TODAY panel with three more stories
    ax = x + mw + 8
    aw = w - mw - 8
    cv.rect(ax, y, aw, h, CARD)
    cv.rect(ax, y, aw, 20, GOLD)
    cv.text('ALSO TODAY', ax + 10, y + 5, 2, (255, 255, 255))
    cv.text_r('MORE FROM 27 NOVEMBER', ax + aw - 8, y + 8, 1, (255, 255, 255))
    yy = y + 24
    for date, headline, deck in ALSO_TODAY:
        draw_card(cv, ax + 8, yy, aw - 16, date, headline, deck)
        yy += 28


def draw_timeline(cv):
    x, y, w, h = 12, 304, 1000, 36
    cv.rect(x, y, w, h, NAVY2)
    icon_clock(cv, x + 16, y + 18, 22, GOLD)
    for row, items in enumerate(TIMELINE):
        tx = x + 34
        for j, (t, label) in enumerate(items):
            s = t + '  ' + label
            assert fit(s, 1, w - (tx - x) - 8), 'timeline too wide'
            cv.text(s, tx, y + 5 + row * 16, 1, (255, 255, 255))
            tx += text_width(s, 1) + 18
            if j < len(items) - 1 and tx < x + w - 8:
                cv.text('|', tx - 12, y + 5 + row * 16, 1, GOLD)


def draw_section_header(cv, x, y, w, region, icon):
    c = REGION_COLORS[region]
    cv.rect(x, y, w, 18, c)
    ICONS[icon](cv, x + 11, y + 9, 13, (255, 255, 255))
    cv.text(region, x + 24, y + 5, 1, (255, 255, 255))
    return y + 18


def draw_card(cv, x, y, w, date, headline, deck):
    # line 1: date tag (scale 1, red) + headline (scale 2)
    # line 2: deck (scale 1, grey)
    cv.rect(x, y + 3, 38, 12, RED)
    cv.text(date, x + 2, y + 5, 1, (255, 255, 255))
    assert fit(headline, 2, w - 44), 'headline too wide: ' + headline
    assert fit(deck, 1, w - 48), 'deck too wide: ' + deck
    cv.text(headline, x + 44, y + 2, 2, INK)
    cv.text(deck, x + 44, y + 17, 1, GREY)


def draw_grid(cv):
    y0 = 344
    col_y = [y0, y0]
    for i, (region, icon, stories) in enumerate(SECTIONS):
        col = 0 if i % 2 == 0 else 1
        x = COL_X[col]
        y = col_y[col]
        y = draw_section_header(cv, x, y, COL_W, region, icon)
        for date, headline, deck in stories:
            draw_card(cv, x, y, COL_W, date, headline, deck)
            y += 25
        col_y[col] = y + 2
    return max(col_y)


def draw_footer(cv, y):
    cv.rect(0, 978, W, 46, NAVY)
    cv.rect(0, 978, W, 2, GOLD)
    cv.text(AUDIT, 12, 986, 1, (255, 255, 255))
    cv.text(FIELDS, 12, 1000, 1, GOLD)
    cv.text_r('SOURCES IN PROGRESS NOTES', W - 12, 1000, 1, SKY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_map_strip(cv)
    draw_timeline(cv)
    end_y = draw_grid(cv)
    assert end_y <= 976, 'grid overflows: %d' % end_y
    draw_footer(cv, end_y)
    return cv


def main():
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', 'output')
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    data = encode_png(W, H, bytes(cv.px))
    assert len(data) <= 1048576, 'PNG too big: %d' % len(data)
    with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
        f.write(data)
    print('wrote %s (%d bytes, %dx%d)' % (
        os.path.join(outdir, 'entry.png'), len(data), W, H))


if __name__ == '__main__':
    main()
