#!/usr/bin/env python3
"""One Image: A Cat Working the Night Shift at a Convenience Store.

Pure-stdlib programmatic illustration. Renders at 2x, box-downscales to
1024x1024 and writes /output/entry.png (falls back to ./entry.png when
/output is not writable, e.g. local preview).
"""
import math, os, struct, zlib

SS = 2                      # supersample factor
W = H = 1024
CW, CH = W * SS, H * SS

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

# palette
NAVY   = C("16233f"); NAVY2 = C("0e1830"); WALL = C("d9ecdf"); WALL2 = C("b7d8c8")
CREAM  = C("fff3d6"); PAPER = C("fffaf0"); INK = C("22304a")
ORANGE = C("f4a742"); ORANGE2 = C("e08a2e"); STRIPE = C("c46a1b")
MUZZLE = C("ffe9c4"); PINK = C("f28ba8"); PINK2 = C("e56b8c")
TEAL   = C("0e7c86"); TEAL2 = C("0a5c66"); TEAL3 = C("14a3ad")
RED    = C("e64545"); CORAL = C("ff7a59"); YELLOW = C("ffd23f")
GREEN  = C("57b25e"); BLUE = C("4a90d9"); PURPLE = C("8b6cc9")
GREY   = C("9aa5b1"); DGREY = C("5b6672"); BROWN = C("8a5a33")
GLASS  = C("a8d8ea"); GLASS2 = C("6fb7d6"); GOLD = C("f7c948")

class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CH * 3)

    def _row(self, y, x0, x1, col, alpha=255):
        if y < 0 or y >= CH:
            return
        x0 = max(0, x0); x1 = min(CW - 1, x1)
        if x1 < x0:
            return
        i = (y * CW + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.px[i:i + n * 3] = bytes(col) * n
        else:
            a = alpha / 255.0; b = 1.0 - a
            r, g, bl = col
            px = self.px
            for k in range(i, i + n * 3, 3):
                px[k]     = int(r * a + px[k] * b)
                px[k + 1] = int(g * a + px[k + 1] * b)
                px[k + 2] = int(bl * a + px[k + 2] * b)

    def rect(self, x, y, w, h, col, alpha=255):
        x0, y0 = int(x * SS), int(y * SS)
        x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
        for yy in range(y0, y1 + 1):
            self._row(yy, x0, x1, col, alpha)

    def vgrad(self, x, y, w, h, top, bot):
        steps = int(h * SS)
        for i in range(steps):
            t = i / max(1, steps - 1)
            col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
            self._row(int(y * SS) + i, int(x * SS), int((x + w) * SS) - 1, col)

    def ellipse(self, cx, cy, rx, ry, col, alpha=255):
        cyS, ryS = cy * SS, ry * SS
        for yy in range(int(cyS - ryS), int(cyS + ryS) + 1):
            t = (yy - cyS) / ryS
            if abs(t) > 1:
                continue
            dx = rx * SS * math.sqrt(1 - t * t)
            self._row(yy, int(cx * SS - dx), int(cx * SS + dx), col, alpha)

    def ring(self, cx, cy, rx, ry, thick, col, alpha=255):
        cyS, ryS = cy * SS, ry * SS
        irx, iry = rx - thick, ry - thick
        for yy in range(int(cyS - ryS), int(cyS + ryS) + 1):
            t = (yy - cyS) / ryS
            if abs(t) > 1:
                continue
            dx = rx * SS * math.sqrt(1 - t * t)
            ti = (yy - cyS) / (iry * SS)
            if abs(ti) < 1:
                dxi = irx * SS * math.sqrt(1 - ti * ti)
                self._row(yy, int(cx * SS - dx), int(cx * SS - dxi), col, alpha)
                self._row(yy, int(cx * SS + dxi), int(cx * SS + dx), col, alpha)
            else:
                self._row(yy, int(cx * SS - dx), int(cx * SS + dx), col, alpha)

    def rrect(self, x, y, w, h, r, col, alpha=255):
        y0, y1 = int(y * SS), int((y + h) * SS) - 1
        for yy in range(y0, y1 + 1):
            ly = yy / SS - y
            inset = 0.0
            if ly < r:
                inset = r - math.sqrt(max(0.0, r * r - (r - ly) ** 2))
            elif ly > h - r:
                d = ly - (h - r)
                inset = r - math.sqrt(max(0.0, r * r - d * d))
            self._row(yy, int((x + inset) * SS), int((x + w - inset) * SS) - 1, col, alpha)

    def poly(self, pts, col, alpha=255):
        P = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in P]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(P)):
                x1, y1 = P[i]; x2, y2 = P[(i + 1) % len(P)]
                if y1 == y2:
                    continue
                if min(y1, y2) <= yy < max(y1, y2):
                    xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(yy, int(xs[i]), int(xs[i + 1]), col, alpha)

    def line(self, p1, p2, w, col, alpha=255):
        x1, y1 = p1; x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                   (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col, alpha)
        self.ellipse(x1, y1, w / 2, w / 2, col, alpha)
        self.ellipse(x2, y2, w / 2, w / 2, col, alpha)

    def curve(self, pts, w, col, alpha=255):
        # Catmull-Rom through pts
        P = [pts[0]] + list(pts) + [pts[-1]]
        prev = None
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            for s in range(25):
                t = s / 25.0; t2, t3 = t * t, t * t * t
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                           (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                           (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                           (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                           (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                if prev:
                    self.line(prev, (x, y), w, col, alpha)
                prev = (x, y)

# ---- tiny bitmap font (5x7) ----
FONT = {
 'A':".###.#...##...#######...##...##...#",'B':"####.#...##...#####.#...##...#####.",'C':".#####....#....#....#....#.....####",'D':"###..#..#.#...##...##...##..#.###..",
 'E':"######....#....####.#....#....#####",'F':"######....#....####.#....#....#....",'G':".#####....#....#.####...##...#.##.#",'H':"#...##...##...#######...##...##...#",
 'I':".###...#....#....#....#....#...###.",'K':"#...##..#.#.#..##...#.#..#..#.#...#",'L':"#....#....#....#....#....#....#####",'M':"#...###.###.#.##.#.##...##...##...#",
 'N':"#...###..##.#.##..###...##...##...#",'O':".###.#...##...##...##...##...#.###.",'P':"####.#...##...#####.#....#....#....",'R':"####.#...##...#####.#.#..#..#.#...#",
 'S':".#####....#.....###.....#....#####.",'T':"#####..#....#....#....#....#....#..",'U':"#...##...##...##...##...##...#.###.",'V':"#...##...##...##...##...#.#.#...#..",
 'Y':"#...##...#.#.#...#....#....#....#..",'0':".###.#..###.#.###..##...##...#.###.",'2':".###.#...#....#...#...#...#...#####",'3':"#####....#...#...##.....##...#.###.",
 '4':"...#...##..#.#.#..#.#####...#....#.",'5':"######....####.....#....##...#.###.",'6':".###.#....#....####.#...##...#.###.",'7':"#####....#...#...#....#....#....#..",
 '8':".###.#...##...#.###.#...##...#.###.",'9':".###.#...##...#.####....#....#.###.",':':"......##...##........##...##.......",'.':"..........................##...##..",
 '$':"..#...#####.#...###...#.#####...#..",'!':"..#....#....#....#....#.........#..",'-':"...............#####...............","'":"..#....#...#.......................",
 '/':"....#....#...#...#...#...#....#....",' ':"...................................",
}
def text(cv, s, x, y, size, col, align="left", alpha=255, tracking=1.35):
    """size = glyph height in output px."""
    gw = size * 5 / 7
    total = len(s) * gw * tracking - gw * (tracking - 1)
    if align == "center":
        x -= total / 2
    elif align == "right":
        x -= total
    cell = size / 7
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            for cix in range(5):
                if g[r * 5 + cix] == '#':
                    cv.rect(x + cix * cell, y + r * cell, cell + 0.6, cell + 0.6, col, alpha)
        x += gw * tracking
    return total

def packet(cv, x, y, w, h, col, label_col=CREAM):
    cv.rrect(x, y, w, h, 6, col)
    cv.rect(x, y + 5, w, 4, INK, 60)
    cv.ellipse(x + w / 2, y + h * 0.42, w * 0.26, h * 0.2, label_col)
    cv.rect(x + w * 0.2, y + h * 0.72, w * 0.6, 5, label_col, 200)

def bottle(cv, x, y, w, h, col):
    cv.rrect(x, y + h * 0.18, w, h * 0.82, 7, col)
    cv.rect(x + w * 0.32, y, w * 0.36, h * 0.2, col)
    cv.rect(x + w * 0.3, y - 6, w * 0.4, 8, RED)
    cv.rect(x + 3, y + h * 0.45, w - 6, h * 0.28, PAPER, 230)
    cv.rect(x + 5, y + h * 0.24, 5, h * 0.6, PAPER, 90)

def draw(cv):
    # ---------- room ----------
    cv.vgrad(0, 0, W, H, NAVY, NAVY2)
    cv.vgrad(24, 24, W - 48, 700, WALL, WALL2)          # lit interior wall
    # wall tile lines
    for gx in range(24, W - 24, 96):
        cv.rect(gx, 24, 2, 700, INK, 26)
    for gy in range(120, 724, 96):
        cv.rect(24, gy, W - 48, 2, INK, 22)
    # fluorescent tube + glow
    cv.ellipse(512, 96, 430, 130, C("fff6c9"), 70)
    cv.rrect(322, 40, 380, 26, 13, PAPER)
    cv.rrect(322, 40, 380, 26, 13, YELLOW, 90)
    cv.rect(380, 24, 8, 18, DGREY); cv.rect(636, 24, 8, 18, DGREY)

    # ---------- neon sign ----------
    cv.rrect(56, 84, 300, 92, 18, NAVY)
    cv.rrect(56, 84, 300, 92, 18, PINK, 0)
    for (rx, ry, rw, rh, col) in [(56, 84, 300, 6, PINK2), (56, 170, 300, 6, PINK2)]:
        cv.rect(rx + 18, ry, rw - 36, rh, col)
    text(cv, "OPEN 24H", 196, 108, 36, PINK, "center")
    text(cv, "OPEN 24H", 196, 108, 36, C("ffd7e6"), "center", alpha=110)

    # ---------- clock 3:00 ----------
    cv.ellipse(892, 132, 66, 66, INK)
    cv.ellipse(892, 132, 56, 56, PAPER)
    for a in range(12):
        ang = a * math.pi / 6
        cv.ellipse(892 + 46 * math.sin(ang), 132 - 46 * math.cos(ang), 4, 4, INK)
    cv.line((892, 132), (892, 96), 9, INK)              # minute hand up
    cv.line((892, 132), (928, 132), 11, RED)            # hour hand at 3
    cv.ellipse(892, 132, 8, 8, INK)

    # ---------- left shelves ----------
    cv.rrect(40, 206, 268, 452, 12, C("2e4a5e"))
    text(cv, "SNACKS", 174, 218, 30, YELLOW, "center")
    rows = [(262, [RED, YELLOW, PURPLE, CORAL]),
            (398, [GREEN, CORAL, BLUE, YELLOW]),
            (534, [PURPLE, RED, GREEN, PINK2])]
    for ry, cols in rows:
        for i, col in enumerate(cols):
            packet(cv, 56 + i * 62, ry, 52, 96, col)
        cv.rect(48, ry + 102, 252, 12, C("f2d492"))
        cv.rect(48, ry + 114, 252, 6, INK, 70)

    # ---------- right fridge ----------
    cv.rrect(716, 206, 268, 452, 14, C("2e4a5e"))
    text(cv, "DRINKS", 850, 218, 30, GLASS, "center")
    cv.rrect(732, 258, 236, 384, 10, GLASS2)
    cv.vgrad(732, 258, 236, 384, C("cdeffb"), C("7fc4de"))
    for ry, cols in [(282, [RED, GREEN, ORANGE, BLUE]),
                     (416, [BLUE, PINK2, GREEN, YELLOW]),
                     (550, [ORANGE, BLUE, RED, PURPLE])]:
        for i, col in enumerate(cols):
            bottle(cv, 748 + i * 56, ry, 38, 92, col)
        cv.rect(740, ry + 96, 220, 8, PAPER, 170)
    cv.poly([(760, 642), (880, 258), (940, 258), (830, 642)], PAPER, 46)  # glass shine
    cv.rrect(716, 206, 268, 452, 14, INK, 0)
    cv.rect(952, 380, 10, 120, DGREY)                   # fridge handle


    # ---------- cat body / uniform ----------
    cv.poly([(356, 724), (380, 566), (452, 522), (572, 522), (644, 566), (668, 724)], TEAL)
    cv.poly([(356, 724), (380, 566), (452, 522), (512, 560), (512, 724)], TEAL2, 120)
    # collar + shirt V
    cv.poly([(462, 524), (562, 524), (512, 612)], MUZZLE)
    cv.poly([(462, 524), (512, 612), (486, 620), (440, 540)], TEAL3)
    cv.poly([(562, 524), (512, 612), (538, 620), (584, 540)], TEAL3)
    cv.rect(506, 612, 12, 112, TEAL2)
    for by in (640, 676, 706):
        cv.ellipse(512, by, 7, 7, YELLOW)
    # name tag on the chest, clear of arms and coffee
    cv.rrect(384, 568, 104, 40, 8, PAPER)
    text(cv, "MILO", 436, 575, 27, TEAL2, "center")

    # ---------- ears ----------
    cv.poly([(348, 300), (330, 128), (470, 196)], ORANGE)
    cv.poly([(676, 300), (694, 128), (554, 196)], ORANGE)
    cv.poly([(362, 272), (352, 168), (438, 210)], PINK)
    cv.poly([(662, 272), (672, 168), (586, 210)], PINK)
    cv.poly([(348, 300), (330, 128), (470, 196)], INK, 0)

    # ---------- head ----------
    cv.ellipse(512, 392, 216, 188, ORANGE)
    cv.ellipse(512, 392, 216, 188, ORANGE2, 0)
    # cheek fluff
    for sx in (-1, 1):
        cv.poly([(512 + sx * 196, 430), (512 + sx * 248, 486), (512 + sx * 188, 500)], ORANGE)
        cv.poly([(512 + sx * 200, 500), (512 + sx * 240, 548), (512 + sx * 176, 548)], ORANGE)
    # forehead stripes
    for dx, ln in [(-72, 54), (-26, 68), (26, 68), (72, 54)]:
        cv.line((512 + dx, 216), (512 + dx * 0.92, 216 + ln), 17, STRIPE)
    # side stripes
    for sx in (-1, 1):
        cv.line((512 + sx * 206, 380), (512 + sx * 160, 392), 14, STRIPE)
        cv.line((512 + sx * 200, 432), (512 + sx * 158, 436), 14, STRIPE)
    # muzzle
    cv.ellipse(512, 486, 118, 82, MUZZLE)
    cv.ellipse(452, 470, 62, 52, MUZZLE)
    cv.ellipse(572, 470, 62, 52, MUZZLE)
    # blush
    cv.ellipse(368, 478, 34, 18, PINK, 110)
    cv.ellipse(656, 478, 34, 18, PINK, 110)

    # ---------- tiny cap, tilted ----------
    cv.poly([(408, 238), (436, 168), (540, 140), (612, 196), (606, 240)], TEAL)
    cv.poly([(408, 238), (612, 196), (606, 240), (420, 268)], TEAL2)
    cv.ellipse(606, 228, 58, 20, TEAL2)                 # brim
    cv.ellipse(512, 150, 20, 14, YELLOW)                # button
    cv.ellipse(508, 196, 26, 26, PAPER)                 # badge
    cv.ellipse(508, 196, 17, 17, CORAL)
    text(cv, "24", 508, 186, 20, PAPER, "center")

    # ---------- face: bored veteran ----------
    # heavy eyelids, pupils sliding left toward the customer
    for ex in (424, 600):
        cv.ellipse(ex, 392, 52, 46, PAPER)
        cv.ellipse(ex - 18, 404, 21, 27, INK)           # pupil left+down
        cv.ellipse(ex - 25, 394, 7, 9, PAPER)
        cv.ellipse(ex, 356, 56, 34, ORANGE)             # lid
        cv.line((ex - 52, 382), (ex + 52, 376), 11, STRIPE)   # lid line
        cv.line((ex - 48, 330), (ex + 44, 338), 13, STRIPE)   # flat brow
    # eye bags
    cv.curve([(386, 448), (424, 462), (462, 448)], 7, STRIPE, 170)
    cv.curve([(562, 448), (600, 462), (638, 448)], 7, STRIPE, 170)
    # nose + flat unimpressed mouth
    cv.poly([(490, 462), (534, 462), (512, 488)], PINK2)
    cv.line((512, 488), (512, 502), 7, INK)
    cv.curve([(512, 502), (486, 514), (462, 506)], 8, INK)
    cv.curve([(512, 502), (538, 514), (562, 506)], 8, INK)
    # whiskers
    for sx in (-1, 1):
        for dy, tilt in [(-16, -22), (4, 0), (24, 22)]:
            cv.line((512 + sx * 96, 478 + dy), (512 + sx * (252 if sx < 0 else 208), 470 + dy + tilt), 6, PAPER, 220)

    # ---------- arm propping cheek (viewer right) ----------
    cv.curve([(640, 640), (700, 580), (676, 500), (648, 452)], 62, TEAL)
    cv.ellipse(646, 448, 42, 38, ORANGE)                # paw on cheek
    for dx in (-20, 0, 20):
        cv.line((646 + dx, 424), (646 + dx, 444), 6, STRIPE)

    # ---------- cat tail (behind till) ----------
    cv.curve([(648, 700), (706, 636), (692, 532), (706, 440)], 46, ORANGE)
    cv.curve([(648, 700), (706, 636), (692, 532), (706, 440)], 46, INK, 0)
    for (tx, ty) in [(702, 606), (694, 540), (700, 476)]:
        cv.line((tx - 20, ty + 8), (tx + 20, ty - 8), 13, STRIPE)

    # ---------- counter ----------
    cv.rrect(-10, 700, W + 20, 60, 10, C("f2d492"))     # counter top
    cv.rect(0, 752, W, 8, INK, 80)
    cv.vgrad(0, 760, W, H - 760, TEAL2, C("073f47"))    # counter front
    for gx in range(128, W, 170):
        cv.rect(gx, 780, 4, 220, PAPER, 36)
    cv.rrect(292, 806, 440, 96, 14, CREAM)
    text(cv, "NO REFUNDS.", 512, 818, 32, RED, "center")
    text(cv, "ONLY NAPS.", 512, 856, 32, TEAL2, "center")
    # paw print logo left of sign
    cv.ellipse(150, 878, 34, 28, CREAM, 200)
    for dx, dy in [(-44, -26), (-16, -40), (16, -40), (44, -26)]:
        cv.ellipse(150 + dx, 878 + dy, 13, 17, CREAM, 200)
    cv.ellipse(874, 878, 34, 28, CREAM, 200)
    for dx, dy in [(-44, -26), (-16, -40), (16, -40), (44, -26)]:
        cv.ellipse(874 + dx, 878 + dy, 13, 17, CREAM, 200)

    # ---------- scanner + tuna can + paw ----------
    cv.rrect(252, 676, 210, 34, 10, DGREY)
    cv.rrect(272, 682, 170, 20, 8, RED)
    cv.ellipse(357, 690, 120, 26, RED, 90)              # scanner glow
    # tuna can on scanner
    cv.rrect(452, 634, 84, 66, 8, BLUE)
    cv.ellipse(494, 636, 42, 12, GREY)
    cv.ellipse(494, 636, 30, 8, DGREY)
    text(cv, "TUNA", 494, 652, 24, PAPER, "center")
    for i in range(6):                                   # barcode
        cv.rect(466 + i * 10, 684, 4 if i % 2 else 7, 12, PAPER)
    # reaching arm + paw flat on scanner
    cv.curve([(392, 640), (330, 664), (286, 686)], 58, TEAL)
    cv.ellipse(272, 690, 46, 30, ORANGE)
    for dx in (-26, -9, 9, 26):
        cv.line((272 + dx, 668), (272 + dx, 690), 6, STRIPE)

    # ---------- till ----------
    cv.rrect(724, 640, 224, 72, 12, DGREY)              # base / drawer
    cv.rect(744, 664, 184, 10, INK, 120)
    cv.ellipse(836, 692, 26, 9, GREY)
    cv.poly([(748, 646), (772, 548), (900, 548), (924, 646)], C("3c4654"))
    for r in range(3):                                   # keys
        for cix in range(5):
            col = [CREAM, YELLOW, CREAM, GREEN, RED][cix] if r == 0 else CREAM
            cv.rrect(776 + cix * 28, 576 + r * 24, 22, 18, 4, col)
    cv.rrect(756, 446, 196, 112, 14, INK)               # screen
    cv.rrect(768, 458, 172, 88, 8, C("b8f1cc"))
    text(cv, "$3.00", 840, 478, 32, TEAL2, "center")
    text(cv, "3 AM", 840, 518, 24, TEAL2, "center")
    cv.rect(838, 558, 32, 22, DGREY)
    # curling receipt
    cv.poly([(918, 470), (962, 486), (958, 610), (930, 668), (906, 610), (912, 520)], PAPER)
    for i in range(6):
        cv.rect(922, 500 + i * 24, 26 - (i % 3) * 6, 6, GREY)

    # ---------- coffee, going cold ----------
    cv.poly([(566, 640), (622, 640), (614, 706), (574, 706)], PAPER)
    cv.rect(562, 632, 64, 14, BROWN)
    cv.rect(570, 664, 48, 22, CORAL)
    cv.curve([(584, 622), (578, 604), (588, 588)], 5, PAPER, 130)
    cv.curve([(604, 622), (598, 604), (608, 588)], 5, PAPER, 95)

    # ---------- tiny mouse customer with a giant coin ----------
    mx, my = 150, 700
    cv.curve([(mx - 34, my - 6), (mx - 84, my - 2), (mx - 104, my - 34)], 9, PINK)
    cv.ellipse(mx, my - 42, 40, 44, GREY)               # body
    cv.ellipse(mx + 6, my - 30, 26, 30, C("d7dde3"))    # belly
    cv.ellipse(mx + 16, my - 96, 34, 30, GREY)          # head
    cv.ellipse(mx - 6, my - 122, 17, 17, GREY)          # ears
    cv.ellipse(mx + 34, my - 124, 17, 17, GREY)
    cv.ellipse(mx - 6, my - 122, 10, 10, PINK)
    cv.ellipse(mx + 34, my - 124, 10, 10, PINK)
    cv.poly([(mx + 34, my - 104), (mx + 66, my - 88), (mx + 32, my - 78)], GREY)  # snout
    cv.ellipse(mx + 64, my - 89, 7, 7, PINK2)           # nose
    cv.ellipse(mx + 26, my - 102, 6, 8, INK)            # sleepy eye
    cv.line((mx + 16, my - 112), (mx + 36, my - 110), 5, DGREY)
    # giant coin held up
    cv.ellipse(mx + 92, my - 118, 40, 40, GOLD)
    cv.ring(mx + 92, my - 118, 40, 40, 7, C("d99a16"))
    text(cv, "$", mx + 92, my - 140, 44, C("a86e08"), "center")
    cv.line((mx + 30, my - 58), (mx + 66, my - 92), 15, GREY)   # arm up
    cv.ellipse(mx - 16, my - 4, 20, 9, PINK)            # feet
    cv.ellipse(mx + 26, my - 4, 20, 9, PINK)

    # ---------- night vignette + frame ----------
    for i in range(46):
        a = int(120 * (1 - i / 46))
        cv.rect(0, i, W, 1, NAVY2, a)
        cv.rect(0, H - 1 - i, W, 1, NAVY2, a)
        cv.rect(i, 0, 1, H, NAVY2, a)
        cv.rect(W - 1 - i, 0, 1, H, NAVY2, a)
    cv.rect(0, 0, W, 10, NAVY2); cv.rect(0, H - 10, W, 10, NAVY2)
    cv.rect(0, 0, 10, H, NAVY2); cv.rect(W - 10, 0, 10, H, NAVY2)

def downscale(cv):
    out = bytearray(W * H * 3)
    px = cv.px
    for y in range(H):
        r0 = (2 * y) * CW * 3; r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x; i1 = r1 + 6 * x
            out[o]     = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[o + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[o + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
            o += 3
    return out

def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    cv = Canvas()
    draw(cv)
    rgb = downscale(cv)
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        n = write_png(out, rgb)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        n = write_png(out, rgb)
    print(f"wrote {out} {W}x{H} {n} bytes")

if __name__ == "__main__":
    main()
