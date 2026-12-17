#!/usr/bin/env python3
"""Tiny flour-dusted robot proudly holding a lopsided sourdough loaf.

Deterministic, stdlib-only 1024x1024 PNG renderer (zlib + struct).
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

# palette
CREAM = (255, 243, 214)
WALL = (255, 214, 165)
WALL2 = (250, 183, 120)
TEAL = (24, 138, 145)
TEAL_D = (13, 92, 102)
TEAL_L = (120, 220, 205)
CORAL = (244, 96, 84)
CORAL_D = (196, 58, 52)
GOLD = (245, 176, 65)
BREAD = (222, 145, 58)
BREAD_D = (166, 94, 34)
BREAD_L = (250, 199, 110)
BROWN = (94, 52, 32)
DARK = (43, 36, 48)
WHITE = (255, 252, 245)
PINK = (255, 150, 150)
SKY = (168, 224, 240)
WOOD = (154, 92, 52)
WOOD_D = (112, 62, 36)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, yy, dx * 2 + 1, 1, c)


def ring(cx, cy, r, thick, c):
    for yy in range(int(cy - r - thick), int(cy + r + thick) + 1):
        for xx in range(int(cx - r - thick), int(cx + r + thick) + 1):
            d = math.hypot(xx - cx, yy - cy)
            if r - thick / 2 <= d <= r + thick / 2:
                px(xx, yy, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], yy, xs[i + 1] - xs[i] + 1, 1, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, c)


FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    'E': ("11111", "10000", "10000", "11100", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11100", "10000", "10000", "10000"),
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
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    'Y': ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ' ': ("00000",) * 7,
}


def text(s, cx, y, scale, c, shadow=None):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    if shadow:
        text(s, cx + scale, y + scale, scale, shadow)
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale, scale, scale, c)
        x += 6 * scale
    return w


def sparkle(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
          (cx + r * .22, cy + r * .22), (cx, cy + r),
          (cx - r * .22, cy + r * .22), (cx - r, cy),
          (cx - r * .22, cy - r * .22)], c)


def steam(cx, cy, scale, c):
    for i in range(46):
        t = i / 45
        x = cx + math.sin(t * 5.2) * 20 * scale
        y = cy - t * 118 * scale
        circle(x, y, (7 - 3 * t) * scale, c)


def jar(x, y, w, h, body, lid):
    rrect(x, y, w, h, 14, body)
    rrect(x + 6, y - 18, w - 12, 24, 8, lid)
    rect(x + 12, y + 16, w - 24, 12, WHITE)
    circle(x + w / 2, y + h * .62, w * .2, WHITE)


def draw():
    # warm kitchen wall, layered bands + tiles
    for yy in range(H):
        t = yy / H
        rect(0, yy, W, 1, (int(255 - 18 * t), int(222 - 46 * t), int(175 - 55 * t)))
    for x in range(0, W, 128):
        rect(x, 0, 3, 760, (245, 196, 145))
    for y in range(0, 760, 128):
        rect(0, y, W, 3, (245, 196, 145))
    # arched window left with morning sky + sun
    rrect(56, 92, 286, 400, 90, WOOD_D)
    rrect(76, 112, 246, 360, 76, SKY)
    circle(150, 205, 52, GOLD)
    circle(150, 205, 40, (255, 214, 92))
    ellipse(252, 196, 62, 26, WHITE)
    ellipse(220, 214, 52, 22, WHITE)
    poly([(76, 472), (170, 350), (262, 472)], (116, 196, 130))
    poly([(190, 472), (282, 380), (322, 472)], (86, 170, 112))
    rect(190, 112, 12, 360, WOOD_D)
    rect(76, 282, 246, 12, WOOD_D)
    # shelf right with jars + plant
    rect(668, 300, 308, 22, WOOD)
    rect(668, 322, 308, 10, WOOD_D)
    jar(692, 196, 72, 104, (255, 240, 205), CORAL)
    jar(786, 176, 84, 124, (214, 238, 220), TEAL)
    jar(892, 210, 64, 90, (255, 225, 190), GOLD)
    rect(724, 470, 252, 20, WOOD)
    jar(748, 384, 66, 86, (240, 220, 255), CORAL_D)
    jar(838, 368, 78, 102, (255, 243, 214), TEAL_D)
    ellipse(950, 430, 34, 42, CORAL)
    for dx, dy in ((-28, -52), (0, -72), (30, -50), (-14, -86), (18, -84)):
        ellipse(950 + dx, 430 + dy, 16, 30, (62, 168, 96))
    # hanging lamps
    for cx in (430, 610):
        rect(cx - 4, 0, 8, 92, DARK)
        poly([(cx - 66, 158), (cx + 66, 158), (cx + 30, 88), (cx - 30, 88)], TEAL)
        circle(cx, 166, 26, (255, 226, 130))
        ellipse(cx, 196, 92, 30, (255, 236, 170))
    # bunting
    line(40, 44, 984, 30, 5, BROWN)
    cols = [CORAL, GOLD, TEAL, PINK, TEAL_L]
    for i in range(11):
        x = 70 + i * 88
        y = 42 - i * 1.2
        poly([(x, y), (x + 58, y - 2), (x + 29, y + 62)], cols[i % 5])
    # counter
    rect(0, 792, W, 232, WOOD)
    rect(0, 792, W, 30, (196, 126, 72))
    for x in range(40, W, 170):
        rect(x, 850, 8, 174, WOOD_D)
    ellipse(512, 838, 330, 34, (90, 48, 28))
    # flour sack left on counter
    poly([(96, 792), (112, 668), (236, 668), (254, 792)], CREAM)
    poly([(112, 668), (236, 668), (226, 624), (124, 624)], (238, 220, 185))
    ellipse(175, 630, 52, 20, WHITE)
    text("FLOUR", 175, 710, 5, BREAD_D)
    circle(128, 772, 16, WHITE)
    circle(222, 778, 13, WHITE)
    # mixing bowl right + rolling pin
    ellipse(856, 782, 118, 34, TEAL_D)
    poly([(742, 772), (970, 772), (922, 848), (790, 848)], TEAL)
    ellipse(856, 770, 104, 26, CREAM)
    line(918, 716, 866, 792, 16, WOOD)
    circle(918, 716, 15, CORAL)
    line(96, 884, 286, 884, 30, (222, 170, 110))
    line(52, 884, 100, 884, 18, WOOD_D)
    line(282, 884, 326, 884, 18, WOOD_D)
    # ---- robot shadow + feet / legs ----
    ellipse(492, 916, 238, 40, (84, 44, 26))
    rrect(392, 842, 76, 62, 24, TEAL_D)
    rrect(532, 842, 76, 62, 24, TEAL_D)
    ellipse(420, 916, 62, 24, CORAL_D)
    ellipse(584, 916, 62, 24, CORAL_D)
    ellipse(420, 906, 58, 20, CORAL)
    ellipse(584, 906, 58, 20, CORAL)
    # body: round belly, apron
    ellipse(502, 700, 196, 196, TEAL_D)
    ellipse(502, 690, 188, 188, TEAL)
    ellipse(502, 716, 140, 148, CREAM)
    poly([(412, 606), (592, 606), (622, 820), (382, 820)], WHITE)
    poly([(412, 606), (592, 606), (600, 668), (404, 668)], (255, 236, 210))
    line(430, 610, 392, 540, 18, CORAL)
    line(574, 610, 612, 540, 18, CORAL)
    rrect(452, 730, 104, 76, 16, (255, 226, 190))
    rect(452, 730, 104, 12, GOLD)
    circle(502, 654, 17, CORAL)
    circle(502, 654, 9, GOLD)
    # flour dust on body/apron
    for cx, cy, r in ((420, 700, 30), (586, 760, 24), (470, 800, 20),
                      (560, 640, 16), (408, 790, 17)):
        circle(cx, cy, r, WHITE)
        circle(cx + r, cy + 8, r * .55, WHITE)
    # arms raised holding the loaf tray (drawn before loaf)
    line(356, 656, 252, 540, 54, TEAL_D)
    line(356, 656, 252, 540, 42, TEAL)
    line(648, 656, 764, 528, 54, TEAL_D)
    line(648, 656, 764, 528, 42, TEAL)
    circle(244, 532, 42, TEAL_L)
    circle(772, 520, 42, TEAL_L)
    for cx, cy in ((218, 506), (246, 494), (272, 508)):
        circle(cx, cy, 17, TEAL_L)
    for cx, cy in ((746, 494), (774, 482), (800, 496)):
        circle(cx, cy, 17, TEAL_L)
    # head
    ellipse(502, 430, 196, 168, TEAL_D)
    rrect(322, 286, 360, 292, 118, TEAL)
    rrect(350, 312, 304, 238, 96, CREAM)
    # ear dials + antenna
    circle(318, 438, 38, CORAL_D)
    circle(318, 438, 27, GOLD)
    circle(686, 438, 38, CORAL_D)
    circle(686, 438, 27, GOLD)
    line(502, 292, 502, 222, 14, TEAL_D)
    circle(502, 206, 28, CORAL)
    circle(492, 196, 10, (255, 190, 180))
    # chef hat, tilted, flour-dusted
    ellipse(430, 258, 96, 66, WHITE)
    ellipse(522, 232, 108, 78, WHITE)
    ellipse(604, 262, 82, 58, WHITE)
    poly([(382, 300), (634, 272), (640, 330), (388, 356)], WHITE)
    poly([(382, 300), (634, 272), (636, 296), (386, 324)], (240, 230, 214))
    circle(470, 238, 22, (250, 240, 220))
    circle(566, 262, 16, (250, 240, 220))
    # face: big eyes looking up-right at loaf, proud grin
    ellipse(430, 438, 46, 58, WHITE)
    ellipse(576, 438, 46, 58, WHITE)
    circle(446, 420, 25, DARK)
    circle(592, 420, 25, DARK)
    circle(455, 410, 9, WHITE)
    circle(601, 410, 9, WHITE)
    arc(430, 388, 48, 205, 330, 13, BROWN)
    arc(576, 388, 48, 210, 335, 13, BROWN)
    ellipse(382, 508, 38, 22, PINK)
    ellipse(626, 508, 38, 22, PINK)
    arc(502, 486, 58, 18, 162, 15, BROWN)
    poly([(474, 532), (530, 532), (502, 566)], CORAL)
    # flour splats on face + hat brim
    for cx, cy, r in ((386, 356, 24), (620, 368, 18), (502, 340, 15),
                      (356, 486, 16), (648, 492, 14)):
        circle(cx, cy, r, WHITE)
        circle(cx + r * .9, cy + 6, r * .5, WHITE)
    # ---- the lopsided loaf on a tray, held high right ----
    ellipse(768, 560, 222, 38, (120, 122, 140))
    ellipse(768, 550, 222, 38, (196, 200, 214))
    ellipse(768, 544, 198, 30, (226, 230, 240))
    # loaf body: one huge slumped side, one tiny side (comic tilt)
    ellipse(792, 452, 158, 104, BREAD_D)
    ellipse(782, 438, 158, 104, BREAD)
    ellipse(862, 404, 104, 92, BREAD)
    ellipse(700, 478, 82, 66, BREAD)
    ellipse(800, 382, 138, 64, BREAD_L)
    ellipse(878, 356, 68, 46, BREAD_L)
    # droopy drip of dough over tray edge
    ellipse(656, 522, 38, 52, BREAD)
    ellipse(656, 560, 26, 30, BREAD_L)
    # scoring slashes
    for x, y in ((712, 404), (792, 374), (868, 352)):
        line(x - 36, y + 20, x + 36, y - 20, 18, CREAM)
        line(x - 36, y + 20, x + 36, y - 20, 9, WHITE)
    # toasted spots + flour dusting on crust
    for cx, cy, r in ((726, 462, 18), (832, 448, 15), (912, 418, 13),
                      (760, 336, 20), (864, 326, 15)):
        ellipse(cx, cy, r, r * .6, BREAD_D if r < 18 else WHITE)
    steam(716, 306, 0.95, WHITE)
    steam(828, 288, 1.1, WHITE)
    steam(928, 318, 0.8, WHITE)
    # sparkles + title banner
    for cx, cy, r in ((150, 560, 30), (916, 150, 34), (862, 620, 24),
                      (96, 150, 22), (330, 150, 20)):
        sparkle(cx, cy, r, GOLD)
    rrect(232, 928, 560, 72, 34, CORAL_D)
    rrect(232, 920, 560, 72, 34, CORAL)
    text("TA-DA! FRESH!", 512, 940, 6, WHITE, shadow=CORAL_D)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))


def main():
    draw()
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    with open(path, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (1024, 1024), (w, h)
    print(f"wrote {path}: {w}x{h}, {len(png)} bytes")


if __name__ == "__main__":
    main()
