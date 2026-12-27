#!/usr/bin/env python3
"""Penguin on the night shift at the tiny lighthouse.

Draws one warm, funny picture procedurally with PIL (supersampled 2x,
downscaled to 1024x1024) and writes it to /output/entry.png.
Deterministic, no network, no external assets or fonts.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2            # supersample factor
W = H = 1024 * S


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, fill, width):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S),
           joint="curve")


def arc(d, cx, cy, rx, ry, start, end, fill, width):
    d.arc([ (cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
          start, end, fill=fill, width=int(width * S))


def main():
    rng = random.Random(1227)
    img = Image.new("RGB", (W, H), (16, 24, 64))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- sky gradient -------------------------------------------------
    top, mid, low = (13, 20, 58), (35, 48, 105), (92, 96, 150)
    for y in range(0, 700 * S):
        t = y / (700 * S)
        c = lerp(top, mid, t / 0.6) if t < 0.6 else lerp(mid, low, (t - 0.6) / 0.4)
        d.line([(0, y), (W, y)], fill=c)

    # stars
    for _ in range(260):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 620)
        r = rng.choice([1.2, 1.6, 2.2, 3.0])
        a = rng.randint(90, 255)
        ellipse(d, x * S, y * S, r * S, r * S, fill=(255, 246, 210, a))
        if r > 2.4:  # sparkle cross
            line(d, [(x - 7, y), (x + 7, y)], (255, 246, 210, 120), 1.6)
            line(d, [(x, y - 7), (x, y + 7)], (255, 246, 210, 120), 1.6)

    # crescent moon, top right, wearing a sleepy face
    ellipse(d, 872 * S, 128 * S, 62 * S, 62 * S, fill=(250, 231, 170, 255))
    ellipse(d, 905 * S, 108 * S, 54 * S, 54 * S, fill=(21, 29, 74, 255))
    arc(d, 848, 118, 13, 9, 15, 165, (150, 118, 60, 255), 4)   # closed eye
    arc(d, 842, 148, 10, 7, 20, 140, (150, 118, 60, 255), 3.5)  # smile

    # soft clouds
    for cx, cy, sc in [(150, 110, 1.0), (560, 80, 0.8), (720, 210, 0.65), (90, 260, 0.6)]:
        for dx, dy, r in [(-55, 8, 34), (0, -12, 46), (58, 6, 36), (8, 14, 40)]:
            ellipse(d, (cx + dx * sc) * S, (cy + dy * sc) * S,
                    r * sc * S, r * 0.62 * sc * S, fill=(70, 84, 140, 110))

    # ---- sea ----------------------------------------------------------
    for y in range(690 * S, H):
        t = (y - 690 * S) / (H - 690 * S)
        d.line([(0, y), (W, y)], fill=lerp((38, 74, 128), (16, 38, 82), t))
    # wave scallops
    for row in range(6):
        y0 = 716 + row * 52
        for x0 in range(-40, 1080, 92):
            off = 46 if row % 2 else 0
            arc(d, x0 + off, y0, 34, 13, 200, 340,
                (150, 196, 235, 90 - row * 8), 3.5)

    # ---- light beams (under everything solid) -------------------------
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(x * S, y * S) for x, y in
                [(330, 218), (1024, 440), (1024, 690), (330, 272)]],
               fill=(255, 214, 120, 88))
    bd.polygon([(x * S, y * S) for x, y in
                [(330, 218), (0, 400), (0, 580), (330, 272)]],
               fill=(255, 214, 120, 55))
    beam = beam.filter(ImageFilter.GaussianBlur(18 * S))
    img = Image.alpha_composite(img.convert("RGBA"), beam)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- rocky island -------------------------------------------------
    poly(d, [(70, 800), (150, 716), (300, 688), (470, 700), (560, 760),
             (600, 830), (520, 880), (180, 880), (80, 850)], fill=(52, 58, 86, 255))
    poly(d, [(150, 716), (300, 688), (470, 700), (420, 740), (220, 748)],
         fill=(74, 82, 112, 255))
    for x, y, r in [(180, 790, 26), (470, 800, 32), (330, 828, 22), (540, 780, 18)]:
        ellipse(d, x * S, y * S, r * S, r * 0.55 * S, fill=(66, 72, 100, 255))
    # foam ring
    for x0 in range(60, 620, 64):
        arc(d, x0, 872 + 10 * math.sin(x0 / 90), 30, 10, 200, 340,
            (210, 235, 255, 170), 4)

    # ---- lighthouse tower (tiny, chunky, red/white) -------------------
    tx, tw_top, tw_bot, ty_top, ty_bot = 330, 74, 108, 330, 720
    # tapered body with stripes, clipped by trapezoid mask
    tower = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tower)
    bands = [(250, 244, 230), (214, 64, 64)] * 3
    bh = (ty_bot - ty_top) / 6
    for i, c in enumerate(bands):
        td.rectangle([0, (ty_top + i * bh) * S, W, (ty_top + (i + 1) * bh) * S],
                     fill=c + (255,))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(x * S, y * S) for x, y in
                [(tx - tw_top, ty_top), (tx + tw_top, ty_top),
                 (tx + tw_bot, ty_bot), (tx - tw_bot, ty_bot)]], fill=255)
    img.paste(tower, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # shading on tower right side (overlay: PIL Draw does not alpha-composite)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.polygon([(x * S, y * S) for x, y in
                [(tx + 44, ty_top), (tx + tw_top, ty_top), (tx + tw_bot, ty_bot),
                 (tx + 58, ty_bot)]], fill=(30, 20, 60, 52))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img, "RGBA")
    line(d, [(tx - tw_top, ty_top), (tx - tw_bot, ty_bot)], (40, 34, 66, 255), 5)
    line(d, [(tx + tw_top, ty_top), (tx + tw_bot, ty_bot)], (40, 34, 66, 255), 5)
    # door + warm windows
    d.rounded_rectangle([(tx - 30) * S, 628 * S, (tx + 30) * S, 722 * S],
                        radius=28 * S, fill=(96, 58, 40, 255),
                        outline=(40, 34, 66, 255), width=4 * S)
    ellipse(d, (tx + 16) * S, 678 * S, 5 * S, 5 * S, fill=(255, 205, 110, 255))
    for wy in (430, 545):
        ellipse(d, tx * S, wy * S, 24 * S, 24 * S, fill=(255, 196, 92, 255),
                outline=(40, 34, 66, 255), width=4 * S)
        line(d, [(tx - 24, wy), (tx + 24, wy)], (40, 34, 66, 255), 3)
        line(d, [(tx, wy - 24), (tx, wy + 24)], (40, 34, 66, 255), 3)

    # gallery platform (stretched right: the penguin barely fits, that's the joke)
    d.rounded_rectangle([(tx - 118) * S, 308 * S, (tx + 292) * S, 336 * S],
                        radius=10 * S, fill=(52, 58, 92, 255),
                        outline=(30, 28, 58, 255), width=4 * S)
    for gx in list(range(tx - 108, tx - 60, 24)) + [tx + 282]:  # railing posts
        line(d, [(gx, 308), (gx, 282)], (52, 58, 92, 255), 5)
    line(d, [(tx - 112, 284), (tx - 62, 284)], (52, 58, 92, 255), 6)
    # support struts under the stretched platform
    line(d, [(tx + 270, 336), (tx + 96, 420)], (52, 58, 92, 255), 10)
    line(d, [(tx - 100, 336), (tx - 70, 410)], (52, 58, 92, 255), 10)

    # lamp room: glowing glass + big bulb
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ellipse(gd, tx * S, 238 * S, 120 * S, 104 * S, fill=(255, 196, 92, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(34 * S))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([(tx - 62) * S, 178 * S, (tx + 62) * S, 308 * S],
                        radius=14 * S, fill=(255, 222, 140, 255),
                        outline=(40, 34, 66, 255), width=5 * S)
    ellipse(d, tx * S, 243 * S, 40 * S, 46 * S, fill=(255, 246, 205, 255),
            outline=(214, 140, 40, 255), width=4 * S)
    for fx in (-40, 0, 40):  # filament squiggle / mullions
        line(d, [(tx + fx, 182), (tx + fx, 304)], (40, 34, 66, 160), 3)
    # roof
    poly(d, [(tx - 84, 184), (tx, 104), (tx + 84, 184)], fill=(214, 64, 64, 255))
    line(d, [(tx - 84, 184), (tx, 104), (tx + 84, 184)], (40, 34, 66, 255), 5)
    ellipse(d, tx * S, 100 * S, 11 * S, 11 * S, fill=(255, 205, 110, 255),
            outline=(40, 34, 66, 255), width=3 * S)

    # ---- THE PENGUIN: on the gallery, cranking the lamp ---------------
    px, py = 522, 308   # feet on the platform, right of the lamp
    # giant wind-up key on the side of the lamp room: he winds the light
    kx, ky = 442, 240
    line(d, [(tx + 56, ky), (kx, ky)], (150, 104, 52, 255), 13)
    ellipse(d, kx * S, (ky - 30) * S, 24 * S, 30 * S,
            outline=(196, 140, 64, 255), width=12 * S)
    ellipse(d, kx * S, (ky + 30) * S, 24 * S, 30 * S,
            outline=(196, 140, 64, 255), width=12 * S)
    ellipse(d, kx * S, ky * S, 13 * S, 13 * S, fill=(150, 104, 52, 255),
            outline=(40, 34, 66, 255), width=3 * S)
    hx, hy = kx, ky - 52   # top of the key, where the flipper grips

    # feet
    ellipse(d, (px - 30) * S, (py - 4) * S, 30 * S, 11 * S, fill=(245, 150, 50, 255))
    ellipse(d, (px + 34) * S, (py - 4) * S, 30 * S, 11 * S, fill=(245, 150, 50, 255))
    # body (big, round, unmistakable)
    ellipse(d, px * S, (py - 108) * S, 82 * S, 112 * S, fill=(38, 44, 74, 255),
            outline=(22, 26, 52, 255), width=4 * S)
    # left flipper reaching up to grip the wind-up key
    line(d, [(px - 66, py - 116), (hx + 2, hy + 8)], (38, 44, 74, 255), 30)
    ellipse(d, (hx + 2) * S, (hy + 6) * S, 18 * S, 15 * S, fill=(38, 44, 74, 255))
    # belly
    ellipse(d, (px - 6) * S, (py - 82) * S, 56 * S, 84 * S, fill=(252, 250, 244, 255))
    # face patch
    ellipse(d, (px - 14) * S, (py - 178) * S, 52 * S, 46 * S, fill=(252, 250, 244, 255))
    # left flipper redrawn over the belly, gripping the key's lower loop
    line(d, [(px - 52, py - 104), (kx + 6, ky + 30)], (38, 44, 74, 255), 28)
    ellipse(d, (kx + 6) * S, (ky + 30) * S, 17 * S, 14 * S, fill=(38, 44, 74, 255))
    # right flipper holding a coffee mug, clear of the scarf
    line(d, [(px + 60, py - 122), (px + 100, py - 80)], (58, 66, 104, 255), 30)
    line(d, [(px + 62, py - 136), (px + 100, py - 94)], (150, 168, 220, 255), 5)
    mx, my = px + 118, py - 72
    d.rounded_rectangle([(mx - 24) * S, (my - 20) * S, (mx + 24) * S, (my + 26) * S],
                        radius=8 * S, fill=(214, 64, 64, 255),
                        outline=(40, 34, 66, 255), width=4 * S)
    arc(d, mx + 30, my + 2, 14, 16, -80, 80, (214, 64, 64, 255), 7)
    ellipse(d, mx * S, (my - 18) * S, 22 * S, 7 * S, fill=(110, 66, 38, 255))
    for sx in (-10, 8):  # steam curls
        pts = [(mx + sx + 7 * math.sin(t / 9), my - 30 - t) for t in range(0, 44, 4)]
        line(d, pts, (235, 242, 255, 200), 4)
    # scarf (warm red, trailing up in the sea breeze, clear of the mug)
    poly(d, [(px + 52, py - 152), (px + 138, py - 176), (px + 132, py - 142),
             (px + 46, py - 120)], fill=(214, 64, 64, 255))
    for i in range(4):
        line(d, [(px + 132 - i * 3, py - 146 + i * 2), (px + 148 - i * 4, py - 128 + i * 3)],
             (214, 64, 64, 255), 5)
    d.rounded_rectangle([(px - 58) * S, (py - 156) * S, (px + 56) * S, (py - 126) * S],
                        radius=15 * S, fill=(226, 76, 76, 255),
                        outline=(150, 40, 44, 255), width=3 * S)
    for sx in range(px - 40, px + 48, 22):
        line(d, [(sx, py - 154), (sx, py - 128)], (255, 205, 110, 255), 5)
    # beak (pointing left toward the lamp, mid-yawn)
    poly(d, [(px - 54, py - 178), (px - 104, py - 162), (px - 52, py - 144)],
         fill=(245, 150, 50, 255))
    ellipse(d, (px - 60) * S, (py - 158) * S, 14 * S, 11 * S, fill=(150, 60, 60, 255))
    # eyes: one drooping shut (night shift!), one on the lamp
    arc(d, px - 34, py - 190, 13, 10, 10, 170, (30, 30, 50, 255), 5)
    ellipse(d, (px + 18) * S, (py - 192) * S, 9 * S, 12 * S, fill=(30, 30, 50, 255))
    ellipse(d, (px + 15) * S, (py - 197) * S, 3.5 * S, 4.5 * S, fill=(255, 255, 255, 255))
    # heavy eyelid + rosy cheek + head tuft
    arc(d, px + 18, py - 198, 14, 9, 180, 350, (38, 44, 74, 255), 7)
    ellipse(d, (px + 38) * S, (py - 164) * S, 13 * S, 8 * S, fill=(250, 170, 160, 190))
    line(d, [(px - 6, py - 220), (px - 16, py - 244)], (38, 44, 74, 255), 6)
    line(d, [(px + 8, py - 222), (px + 10, py - 248)], (38, 44, 74, 255), 6)

    # alarm clock on the platform: 3 a.m., still on duty
    cxk, cyk = 262, 288
    ellipse(d, cxk * S, cyk * S, 24 * S, 24 * S, fill=(252, 250, 244, 255),
            outline=(214, 64, 64, 255), width=6 * S)
    line(d, [(cxk, cyk), (cxk, cyk - 15)], (30, 30, 50, 255), 4)
    line(d, [(cxk, cyk), (cxk + 13, cyk + 4)], (30, 30, 50, 255), 4)
    ellipse(d, (cxk - 20) * S, (cyk - 24) * S, 9 * S, 9 * S, fill=(255, 205, 110, 255))
    ellipse(d, (cxk + 20) * S, (cyk - 24) * S, 9 * S, 9 * S, fill=(255, 205, 110, 255))

    # ---- sleepy boats in the beam -------------------------------------
    def boat(bx, by, sc, hull, cap):
        # hull
        poly(d, [(bx - 78 * sc, by), (bx + 78 * sc, by), (bx + 52 * sc, by + 40 * sc),
                 (bx - 52 * sc, by + 40 * sc)], fill=hull + (255,))
        line(d, [(bx - 78 * sc, by), (bx + 78 * sc, by)], (40, 34, 66, 255), 4)
        # cabin with closed-eye window face
        d.rounded_rectangle([(bx - 34 * sc) * S, (by - 52 * sc) * S,
                             (bx + 34 * sc) * S, by * S], radius=int(10 * sc * S),
                            fill=(252, 246, 230, 255), outline=(40, 34, 66, 255),
                            width=max(2, int(3.5 * S)))
        arc(d, bx - 15 * sc, by - 30 * sc, 8 * sc, 6 * sc, 10, 170, (30, 30, 50, 255), 3.5)
        arc(d, bx + 15 * sc, by - 30 * sc, 8 * sc, 6 * sc, 10, 170, (30, 30, 50, 255), 3.5)
        arc(d, bx, by - 14 * sc, 7 * sc, 5 * sc, 20, 160, (30, 30, 50, 255), 3)
        # nightcap on the cabin
        poly(d, [(bx - 36 * sc, by - 50 * sc), (bx + 30 * sc, by - 56 * sc),
                 (bx + 58 * sc, by - 30 * sc), (bx + 34 * sc, by - 44 * sc)],
             fill=cap + (255,))
        ellipse(d, (bx + 60 * sc) * S, (by - 28 * sc) * S, 10 * sc * S, 10 * sc * S,
                fill=(252, 250, 244, 255))
        # mast lantern, dim
        line(d, [(bx - 52 * sc, by), (bx - 52 * sc, by - 66 * sc)], (90, 58, 38, 255), 5)
        ellipse(d, (bx - 52 * sc) * S, (by - 74 * sc) * S, 10 * sc * S, 12 * sc * S,
                fill=(255, 214, 120, 255), outline=(40, 34, 66, 255), width=3 * S)
        # wake foam
        for dx in (-60, 0, 60):
            arc(d, bx + dx * sc, by + 48 * sc, 26 * sc, 8 * sc, 200, 340,
                (210, 235, 255, 160), 3.5)

    def zzz(x, y, sc):
        # three Z letters drawn as strokes, growing
        for i in range(3):
            zx, zy, zs = x + i * 30 * sc, y - i * 34 * sc, (13 + i * 6) * sc
            line(d, [(zx - zs, zy - zs), (zx + zs, zy - zs), (zx - zs, zy + zs),
                     (zx + zs, zy + zs)], (220, 232, 255, 235), 5.5)

    boat(745, 730, 1.25, (64, 130, 180), (120, 90, 200))
    zzz(812, 612, 0.72)
    boat(905, 852, 0.95, (90, 160, 120), (214, 120, 60))
    zzz(938, 758, 0.58)
    boat(660, 902, 0.8, (180, 90, 110), (70, 140, 190))

    # warm light pool on the water under the beam
    pool = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    ellipse(pd, 790 * S, 800 * S, 260 * S, 90 * S, fill=(255, 200, 110, 60))
    pool = pool.filter(ImageFilter.GaussianBlur(30 * S))
    img = Image.alpha_composite(img, pool)

    # vignette for warmth
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220 * S, -220 * S, W + 220 * S, H + 220 * S], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160 * S))
    dark = Image.new("RGBA", (W, H), (8, 10, 34, 255))
    img = Image.composite(img, dark, vig)

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
