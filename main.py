#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Draws one original 1024x1024 PNG with Pillow: a cheerful corgi in a tiny
spacesuit floating beside a big round spacecraft window overlooking Earth,
slurping instant ramen whose noodles spiral through zero gravity.
Rendered at 2x supersample, then downscaled for smooth edges.
Deterministic: all randomness is seeded.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersample factor
W = 1024                    # final size
S = W * SS                  # working canvas size
rng = random.Random(20261223)


def sc(v):
    """Scale a coordinate from 1024-space to the working canvas."""
    return v * SS


def box(cx, cy, rx, ry):
    return [sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)]


def ellipse(d, cx, cy, rx, ry, fill=None, outline=None, width=1):
    d.ellipse(box(cx, cy, rx, ry), fill=fill, outline=outline,
              width=max(1, int(sc(width))))


def circle(d, cx, cy, r, fill=None, outline=None, width=1):
    ellipse(d, cx, cy, r, r, fill, outline, width)


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill,
              outline=outline, width=max(1, int(sc(width))))


def line(d, pts, fill, width=4):
    """Thick polyline with round joints and caps."""
    p = [(sc(x), sc(y)) for x, y in pts]
    d.line(p, fill=fill, width=max(1, int(sc(width))), joint="curve")
    r = width / 2.0
    for x, y in pts:
        ellipse(d, x, y, r, r, fill=fill)


def rrect(d, x0, y0, x1, y1, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle([sc(x0), sc(y0), sc(x1), sc(y1)],
                        radius=sc(rad), fill=fill, outline=outline,
                        width=max(1, int(sc(width))))


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def blob_pts(cx, cy, rx, ry, wobble=0.25, n=14, seed=1):
    r = random.Random(seed)
    phases = [r.uniform(0, math.tau) for _ in range(3)]
    pts = []
    for i in range(n * 3):
        a = math.tau * i / (n * 3)
        f = 1.0 + wobble * 0.5 * math.sin(3 * a + phases[0]) \
            + wobble * 0.3 * math.sin(5 * a + phases[1]) \
            + wobble * 0.2 * math.sin(8 * a + phases[2])
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts


def sparkle(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    poly(d, pts, fill=fill)


# ---------------------------------------------------------------- palette
INK = (58, 38, 46)
SPACE_TOP = (16, 18, 52)
SPACE_BOT = (38, 30, 86)
ORANGE = (238, 142, 60)
ORANGE_D = (205, 105, 38)
CREAM = (255, 244, 224)
SUIT = (245, 247, 252)
SUIT_SH = (198, 208, 230)
SUIT_D = (120, 134, 168)
RED = (226, 72, 66)
TEAL = (46, 178, 178)
GOLD = (250, 196, 66)
NOODLE = (252, 214, 120)
NOODLE_D = (222, 164, 62)


def draw_background(img):
    d = ImageDraw.Draw(img)
    for y in range(S):
        t = y / S
        c = tuple(int(SPACE_TOP[i] + (SPACE_BOT[i] - SPACE_TOP[i]) * t)
                  for i in range(3))
        d.line([(0, y), (S, y)], fill=c)
    # soft nebula glows
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for cx, cy, rx, ry, col in [
            (180, 180, 300, 170, (90, 60, 170, 70)),
            (880, 860, 330, 200, (40, 110, 190, 60)),
            (120, 880, 260, 160, (170, 60, 130, 45))]:
        gd.ellipse(box(cx, cy, rx, ry), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(sc(70)))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    # stars
    for _ in range(340):
        x, y = rng.uniform(0, W), rng.uniform(0, W)
        r = rng.choice([1.2, 1.6, 2.0, 2.6, 3.4])
        a = rng.randint(90, 255)
        col = (255, 250, 230, a) if rng.random() < 0.7 else (190, 220, 255, a)
        ellipse(d, x, y, r, r, fill=col)
    for cx, cy, r in [(120, 120, 13), (930, 130, 11), (90, 520, 10),
                      (950, 560, 9), (210, 300, 8)]:
        sparkle(d, cx, cy, r, (255, 240, 190, 220))


def draw_window(img):
    """Big round spacecraft window with Earth behind it (right side)."""
    cx, cy, r_out, r_in = 688, 362, 324, 288
    d = ImageDraw.Draw(img)
    # wall panel hint around window
    circle(d, cx, cy, r_out + 26, fill=(52, 58, 96, 255))
    circle(d, cx, cy, r_out + 26, outline=(30, 32, 66, 255), width=4)
    # Earth clipped to inner circle
    earth = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ed = ImageDraw.Draw(earth)
    ex, ey, er = 716, 396, 284
    circle(ed, ex, ey, er, fill=(52, 130, 226, 255))
    # ocean shading (opaque pre-blended tones; ImageDraw replaces alpha)
    ellipse(ed, ex - 80, ey - 100, 220, 180, fill=(72, 152, 240, 255))
    ellipse(ed, ex + 150, ey + 190, 190, 150, fill=(42, 106, 204, 255))
    # continents
    for (bx, by, brx, bry, seed) in [(640, 300, 120, 82, 11),
                                     (830, 250, 92, 64, 22),
                                     (880, 470, 110, 88, 33),
                                     (660, 540, 84, 60, 44),
                                     (790, 390, 52, 40, 55)]:
        poly(ed, blob_pts(bx, by, brx * 0.86, bry * 0.86, 0.34, seed=seed),
             fill=(84, 190, 110, 255))
        poly(ed, blob_pts(bx - brx * 0.25, by - bry * 0.3,
                          brx * 0.55, bry * 0.5, 0.34, seed=seed + 7),
             fill=(150, 214, 120, 255))
    # polar cap + clouds
    ellipse(ed, ex - 30, ey - er + 14, 96, 30, fill=(240, 250, 255, 255))
    for (bx, by, brx, bry, seed) in [(620, 380, 130, 34, 61),
                                     (820, 330, 150, 38, 62),
                                     (740, 500, 170, 42, 63),
                                     (900, 580, 120, 32, 64),
                                     (600, 600, 110, 30, 65)]:
        poly(ed, blob_pts(bx, by, brx, bry * 0.72, 0.22, seed=seed),
             fill=(248, 252, 255, 255))
    # gentle night-side shading hugging the limb
    ellipse(ed, ex + er * 1.12, ey + 30, er * 0.5, er * 1.05,
            fill=(30, 66, 140, 255))
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(cx, cy, r_in, r_in), fill=255)
    # clip Earth to the glass, preserving its own alpha so shading blends
    from PIL import ImageChops
    earth.putalpha(ImageChops.darker(earth.split()[3], mask))
    img.alpha_composite(earth)
    d = ImageDraw.Draw(img)
    # atmosphere rim glow inside glass
    d.arc(box(cx, cy, r_in - 4, r_in - 4), start=95, end=300,
          fill=(150, 220, 255, 200), width=int(sc(7)))
    # metal rim + bolts
    d.ellipse(box(cx, cy, r_out, r_out), outline=(150, 162, 196, 255),
              width=int(sc(38)))
    d.ellipse(box(cx, cy, r_out + 17, r_out + 17), outline=INK + (255,),
              width=int(sc(5)))
    d.ellipse(box(cx, cy, r_in + 2, r_in + 2), outline=INK + (255,),
              width=int(sc(5)))
    d.arc(box(cx, cy, r_out, r_out), start=110, end=250,
          fill=(225, 233, 250, 255), width=int(sc(14)))
    for i in range(12):
        a = math.tau * i / 12 + 0.13
        bx, by = cx + (r_out) * math.cos(a), cy + (r_out) * math.sin(a)
        circle(d, bx, by, 10, fill=(96, 108, 146, 255), outline=INK + (255,), width=3)
        circle(d, bx - 3, by - 3, 3.4, fill=(230, 238, 255, 255))
    # glass shine
    shine = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.polygon([(sc(560), sc(120)), (sc(660), sc(100)),
                (sc(500), sc(560)), (sc(430), sc(520))],
               fill=(255, 255, 255, 34))
    shine.putalpha(Image.composite(shine.split()[3],
                                   Image.new("L", (S, S), 0), mask))
    img.alpha_composite(shine)


def draw_corgi(img):
    d = ImageDraw.Draw(img)
    ink = INK + (255,)

    # ---- backpack with oxygen tanks (behind body, left) ----
    rrect(d, 150, 500, 300, 790, 46, fill=(178, 190, 220, 255),
          outline=ink, width=6)
    for tx in (196, 252):
        rrect(d, tx - 30, 452, tx + 30, 640, 30, fill=TEAL + (255,),
              outline=ink, width=5)
        ellipse(d, tx - 10, 520, 8, 60, fill=(190, 245, 245, 200))
        rrect(d, tx - 14, 428, tx + 14, 458, 8, fill=GOLD + (255,),
              outline=ink, width=4)
    circle(d, 225, 700, 30, fill=RED + (255,), outline=ink, width=5)
    circle(d, 225, 700, 13, fill=CREAM + (255,))
    # hose from backpack to chest
    line(d, bezier((300, 560), (380, 520), (430, 600), (470, 660)),
         (90, 100, 140, 255), width=17)
    line(d, bezier((300, 560), (380, 520), (430, 600), (470, 660)),
         (150, 164, 200, 255), width=9)

    # ---- stubby tail ----
    ellipse(d, 238, 782, 52, 44, fill=ORANGE + (255,), outline=ink, width=6)
    ellipse(d, 222, 770, 26, 22, fill=CREAM + (255,))

    # ---- kicking short legs + boots ----
    def limb(p0, p1, wdt, fill):
        line(d, [p0, p1], ink, width=wdt + 11)
        line(d, [p0, p1], fill, width=wdt)

    limb((338, 792), (272, 868), 66, SUIT + (255,))
    limb((520, 800), (596, 862), 66, SUIT + (255,))
    # boots
    for bx, by, flip in [(252, 892, -1), (622, 884, 1)]:
        poly(d, [(bx - 34 * flip, by - 34), (bx + 44 * flip, by - 26),
                 (bx + 58 * flip, by + 16), (bx + 30 * flip, by + 34),
                 (bx - 40 * flip, by + 30)],
             fill=RED + (255,), outline=ink, width=6)
        line(d, [(bx - 38 * flip, by + 30), (bx + 34 * flip, by + 34)],
             ink, width=10)
        ellipse(d, bx + 18 * flip, by - 8, 20, 10, fill=(255, 170, 150, 255))

    # ---- waving left arm ----
    limb((268, 640), (196, 556), 58, SUIT + (255,))
    circle(d, 188, 540, 40, fill=ORANGE + (255,), outline=ink, width=6)
    for dx, dy in [(-26, -26), (0, -36), (26, -24)]:
        circle(d, 188 + dx, 540 + dy, 15, fill=ORANGE + (255,),
               outline=ink, width=4)
    ellipse(d, 188, 548, 20, 16, fill=(255, 190, 170, 255))

    # ---- suit body (big round belly) ----
    ellipse(d, 428, 688, 208, 192, fill=SUIT + (255,), outline=ink, width=7)
    ellipse(d, 428, 726, 150, 138, fill=CREAM + (255,))
    ellipse(d, 428, 726, 150, 138, outline=(226, 200, 170, 255), width=4)
    # suit shading crescent
    d.arc(box(428, 688, 196, 180), start=18, end=128,
          fill=SUIT_SH + (255,), width=int(sc(26)))
    # belt
    d.arc(box(428, 700, 204, 186), start=24, end=156,
          fill=TEAL + (255,), width=int(sc(30)))
    rrect(d, 398, 852, 458, 892, 10, fill=GOLD + (255,), outline=ink, width=5)
    circle(d, 428, 872, 11, fill=RED + (255,), outline=ink, width=3)
    # chest control panel
    rrect(d, 452, 600, 560, 690, 18, fill=(70, 84, 128, 255),
          outline=ink, width=5)
    for i, col in enumerate([RED, GOLD, (96, 220, 140), TEAL]):
        circle(d, 480 + i * 24, 628, 9, fill=col + (255,), outline=ink, width=3)
    rrect(d, 468, 650, 544, 674, 8, fill=(170, 230, 255, 255), outline=ink, width=3)
    line(d, [(476, 662), (496, 656), (512, 666), (536, 658)],
         (40, 120, 200, 255), width=4)
    # mission patch: tiny planet + star (no words)
    circle(d, 322, 656, 34, fill=(52, 64, 140, 255), outline=GOLD + (255,), width=5)
    circle(d, 322, 658, 15, fill=(86, 168, 244, 255))
    poly(d, blob_pts(316, 652, 9, 7, 0.3, seed=3), fill=(110, 210, 130, 255))
    sparkle(d, 340, 640, 8, (255, 240, 180, 255))
    # zipper
    line(d, [(428, 542), (428, 594)], SUIT_D + (255,), width=6)
    rrect(d, 420, 588, 436, 606, 5, fill=GOLD + (255,), outline=ink, width=3)

    # ---- ears (behind head) ----
    for pts, inner in [
            ([(312, 352), (282, 212), (402, 272)], [(312, 326), (300, 252), (368, 284)]),
            ([(488, 338), (522, 206), (412, 262)], [(484, 312), (502, 244), (442, 272)])]:
        poly(d, pts, fill=ORANGE + (255,), outline=ink, width=7)
        poly(d, inner, fill=(255, 178, 168, 255))
    # ---- head ----
    ellipse(d, 402, 428, 158, 142, fill=ORANGE + (255,), outline=ink, width=7)
    # white blaze + muzzle
    poly(d, blob_pts(448, 470, 96, 82, 0.10, seed=8), fill=CREAM + (255,))
    ellipse(d, 402, 340, 34, 58, fill=CREAM + (255,))
    # cheek fluff
    for fx, fy in [(268, 470), (290, 516)]:
        poly(d, blob_pts(fx, fy, 42, 34, 0.3, seed=fx), fill=ORANGE + (255,))
    ellipse(d, 402, 428, 158, 142, outline=ink, width=7)
    # rosy cheeks
    ellipse(d, 316, 486, 30, 19, fill=(255, 150, 140, 170))
    ellipse(d, 520, 472, 26, 17, fill=(255, 150, 140, 170))
    # joyful eyes (happy arcs + shine dots)
    for ex, ey in [(356, 424), (462, 416)]:
        d.arc(box(ex, ey, 30, 26), start=195, end=345, fill=ink,
              width=int(sc(11)))
    # brows raised
    line(d, bezier((330, 382), (352, 368), (378, 368), (392, 380)), ink, width=7)
    line(d, bezier((436, 374), (458, 360), (484, 362), (496, 376)), ink, width=7)
    # nose
    ellipse(d, 492, 466, 27, 20, fill=(52, 34, 40, 255))
    ellipse(d, 483, 458, 9, 6, fill=(255, 255, 255, 220))
    # open slurping mouth + tongue
    ellipse(d, 470, 522, 40, 34, fill=(120, 44, 52, 255), outline=ink, width=5)
    ellipse(d, 470, 540, 27, 18, fill=(255, 128, 150, 255))
    line(d, [(470, 528), (470, 550)], (226, 92, 116, 255), width=5)
    # little fang
    poly(d, [(442, 498), (456, 498), (449, 518)], fill=(255, 255, 255, 255),
         outline=ink, width=3)

    # ---- helmet bubble over head ----
    hx, hy, hr = 402, 412, 216
    bubble = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bubble)
    bd.ellipse(box(hx, hy, hr, hr), fill=(190, 230, 255, 36))
    img.alpha_composite(bubble)
    d = ImageDraw.Draw(img)
    d.ellipse(box(hx, hy, hr, hr), outline=(205, 228, 250, 255),
              width=int(sc(9)))
    d.ellipse(box(hx, hy, hr + 5, hr + 5), outline=ink, width=int(sc(4)))
    # neck ring
    d.arc(box(hx, hy + 6, hr - 6, hr - 6), start=38, end=142,
          fill=GOLD + (255,), width=int(sc(24)))
    d.arc(box(hx, hy + 6, hr + 4, hr + 4), start=42, end=138,
          fill=ink, width=int(sc(4)))
    # glass highlights
    d.arc(box(hx, hy, hr - 34, hr - 34), start=150, end=235,
          fill=(255, 255, 255, 235), width=int(sc(13)))
    d.arc(box(hx, hy, hr - 58, hr - 58), start=168, end=215,
          fill=(255, 255, 255, 160), width=int(sc(8)))
    sparkle(d, 252, 300, 15, (255, 255, 255, 230))

    # ---- right arm reaching to chopsticks ----
    limb((566, 648), (606, 586), 58, SUIT + (255,))
    circle(d, 618, 578, 38, fill=ORANGE + (255,), outline=ink, width=6)
    ellipse(d, 618, 586, 19, 15, fill=(255, 190, 170, 255))
    for dx, dy in [(-24, -20), (2, -30), (26, -16)]:
        circle(d, 618 + dx, 578 + dy, 14, fill=ORANGE + (255,),
               outline=ink, width=4)


def draw_ramen(img):
    d = ImageDraw.Draw(img)
    ink = INK + (255,)
    # ---- floating ramen cup (front, lower right) ----
    cx, top, bot = 786, 616, 812
    # peeled foil lid flapping behind
    poly(d, [(cx - 110, top - 4), (cx - 122, top - 116), (cx - 38, top - 138),
             (cx - 10, top - 20)], fill=(196, 206, 228, 255), outline=ink, width=5)
    poly(d, [(cx - 110, top - 4), (cx - 104, top - 96), (cx - 46, top - 112)],
         fill=(232, 238, 250, 255))
    # foil crinkle folds
    for fx0, fy0, fx1, fy1 in [(cx - 108, top - 30, cx - 52, top - 104),
                               (cx - 96, top - 8, cx - 30, top - 84),
                               (cx - 116, top - 66, cx - 64, top - 126)]:
        line(d, [(fx0, fy0), (fx1, fy1)], (150, 162, 196, 255), width=4)
    # cup body
    poly(d, [(cx - 128, top), (cx + 128, top), (cx + 92, bot), (cx - 92, bot)],
         fill=(255, 250, 238, 255), outline=ink, width=7)
    # red band + wave pattern
    poly(d, [(cx - 121, top + 58), (cx + 121, top + 58),
             (cx + 112, top + 118), (cx - 112, top + 118)], fill=RED + (255,))
    for i in range(6):
        wx = cx - 100 + i * 40
        d.arc(box(wx, top + 88, 21, 15), start=180, end=360,
              fill=(255, 240, 220, 255), width=int(sc(6)))
    # little corgi-face logo on cup (no words)
    circle(d, cx, top + 152, 30, fill=ORANGE + (255,), outline=ink, width=4)
    poly(d, [(cx - 26, top + 138), (cx - 34, top + 112), (cx - 8, top + 128)],
         fill=ORANGE + (255,), outline=ink, width=3)
    poly(d, [(cx + 26, top + 138), (cx + 34, top + 112), (cx + 8, top + 128)],
         fill=ORANGE + (255,), outline=ink, width=3)
    ellipse(d, cx, top + 160, 17, 13, fill=CREAM + (255,))
    circle(d, cx - 11, top + 148, 3.6, fill=ink)
    circle(d, cx + 11, top + 148, 3.6, fill=ink)
    ellipse(d, cx, top + 156, 5, 4, fill=ink)
    # cup shading + rim
    poly(d, [(cx + 60, top + 4), (cx + 128, top), (cx + 92, bot), (cx + 48, bot)],
         fill=(230, 214, 196, 120))
    ellipse(d, cx, top, 128, 34, fill=(255, 226, 160, 255), outline=ink, width=6)
    ellipse(d, cx, top, 110, 26, fill=(250, 196, 96, 255))
    # noodle surface swirls in cup
    for (sx, sy, sr) in [(cx - 58, top - 4, 30), (cx + 8, top + 6, 36),
                         (cx + 66, top - 6, 28), (cx - 6, top - 14, 26)]:
        d.arc(box(sx, sy, sr, sr * 0.42), start=15, end=330,
              fill=NOODLE_D + (255,), width=int(sc(6)))
        d.arc(box(sx, sy, sr * 0.6, sr * 0.26), start=200, end=520,
              fill=NOODLE + (255,), width=int(sc(5)))
    # egg half + narutomaki in cup
    ellipse(d, cx + 74, top - 16, 30, 22, fill=(255, 252, 244, 255),
            outline=ink, width=4)
    circle(d, cx + 74, top - 18, 12, fill=(252, 170, 44, 255), outline=ink, width=3)
    circle(d, cx - 84, top - 12, 21, fill=(255, 252, 248, 255),
           outline=ink, width=4)
    d.arc(box(cx - 84, top - 12, 12, 12), start=0, end=300,
          fill=(244, 120, 160, 255), width=int(sc(6)))
    # steam curls (drifting sideways in zero-g)
    for sx, sy in [(cx + 96, top - 50), (cx + 126, top - 34)]:
        pts = [(sx + 15 * math.sin(t * 2.6), sy - t * 58) for t in
               [i / 24 for i in range(25)]]
        line(d, pts, (255, 255, 255, 185), width=8)

    # ---- chopsticks gripped by the paw, tips lifting noodles ----
    line(d, [(548, 556), (744, 602)], (146, 92, 52, 255), width=13)
    line(d, [(560, 526), (754, 584)], (182, 120, 68, 255), width=13)
    # toes wrapping over the sticks to show the grip
    for tx, ty in [(626, 556), (642, 578)]:
        circle(d, tx, ty, 15, fill=ORANGE + (255,), outline=ink, width=4)

    # ---- strands hanging from chopstick tips back into the cup ----
    for k, x0 in enumerate([726, 742, 758]):
        pts = [(x0 + 13 * math.sin(t * 5.2 + k * 2.1), 592 + t * 52)
               for t in [i / 30 for i in range(31)]]
        line(d, pts, NOODLE_D + (255,), width=10)
        line(d, pts, NOODLE + (255,), width=7)

    # ---- zero-g slurp: elegant wavy arcs from bundle to mouth ----
    mouth = (496, 518)
    for k, (off, col, wdt) in enumerate([
            (0, NOODLE_D, 14), (-16, NOODLE, 11), (16, NOODLE, 11),
            (-30, (255, 234, 168), 8), (30, (255, 234, 168), 8),
            (-8, (255, 244, 196), 7), (8, (255, 244, 196), 7)]):
        base = bezier((738, 590), (700, 438), (566, 414), mouth, n=110)
        pts = []
        for i, (x, y) in enumerate(base):
            t = i / 110
            sway = math.sin(t * math.pi)          # 0 at both ends
            wig = 13 * sway * math.sin(t * math.pi * 6 + k * 1.7)
            pts.append((x + wig * 0.55 + off * sway * 0.8,
                        y + wig + off * sway * 0.55))
        line(d, pts, col + (255,), width=wdt)
    # one playful noodle spiral drifting above the arc
    loop = []
    for i in range(81):
        a = math.tau * 2.2 * i / 80
        rad = 6 + 30 * i / 80
        loop.append((640 + rad * math.cos(a), 366 + rad * 0.78 * math.sin(a)))
    line(d, loop, NOODLE_D + (255,), width=9)
    line(d, loop, NOODLE + (255,), width=6)

    # ---- floating droplets, fish cake, egg, peas ----
    for (dx, dy, dr) in [(560, 330, 13), (648, 470, 10), (700, 420, 8),
                         (540, 640, 11), (880, 700, 12), (640, 760, 9)]:
        ellipse(d, dx, dy, dr, dr * 1.25, fill=(250, 200, 100, 235),
                outline=NOODLE_D + (255,), width=3)
        ellipse(d, dx - dr * 0.35, dy - dr * 0.45, dr * 0.32, dr * 0.32,
                fill=(255, 255, 255, 230))
    # floating narutomaki
    circle(d, 612, 268, 26, fill=(255, 252, 248, 255), outline=ink, width=5)
    d.arc(box(612, 268, 15, 15), start=20, end=330,
          fill=(244, 120, 160, 255), width=int(sc(8)))
    # floating egg slice
    ellipse(d, 884, 884, 34, 26, fill=(255, 252, 244, 255), outline=ink, width=5)
    circle(d, 884, 882, 14, fill=(252, 170, 44, 255), outline=ink, width=3)
    for px, py in [(700, 880), (736, 906), (668, 912)]:
        circle(d, px, py, 11, fill=(96, 205, 110, 255), outline=ink, width=3)
        ellipse(d, px - 4, py - 4, 4, 4, fill=(220, 255, 220, 255))
    sparkle(d, 566, 240, 14, (255, 240, 180, 255))
    sparkle(d, 920, 420, 12, (255, 240, 180, 255))
    sparkle(d, 150, 700, 12, (255, 240, 180, 220))


def main():
    img = Image.new("RGBA", (S, S), SPACE_TOP + (255,))
    draw_background(img)
    draw_window(img)
    draw_corgi(img)
    draw_ramen(img)
    out = img.convert("RGB").resize((W, W), Image.LANCZOS)
    # guarantee <= 1 MiB: flat-color art compresses well; step quality via
    # palette reduction only if ever needed
    import io
    buf = io.BytesIO()
    out.save(buf, "PNG", optimize=True)
    data = buf.getvalue()
    if len(data) > 1024 * 1024:
        out = out.quantize(colors=256, method=Image.MEDIANCUT).convert("RGB")
        buf = io.BytesIO()
        out.save(buf, "PNG", optimize=True)
        data = buf.getvalue()
    target = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(data)
    except OSError:
        target = os.path.join(os.getcwd(), "entry.png")
        with open(target, "wb") as fh:
            fh.write(data)
    print(f"wrote {target}: {out.size[0]}x{out.size[1]}, {len(data)} bytes")


if __name__ == "__main__":
    main()
