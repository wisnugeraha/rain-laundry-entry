#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

Draws a single 1024x1024 PNG with Pillow only: fresh laundry just hung on
the line, one smug storm cloud parked exactly above it, the first fat
raindrops splashing onto the white shirt, and the owner frozen mid-step
with the empty basket, realizing the sky waited for this moment.
Sunshine everywhere else.

Output: /output/entry.png (override with $OUTPUT_DIR or argv[1]).
"""

import math
import os
import sys

from PIL import Image, ImageDraw

W = H = 1024
S = 2  # supersample factor, downscaled at the end for smooth edges

INK = (38, 42, 66)
SKY_TOP = (84, 178, 245)
SKY_BOT = (196, 236, 255)
SUN = (255, 205, 45)
SUN_EDGE = (245, 158, 28)
CLOUD = (74, 84, 112)
CLOUD_DARK = (54, 63, 90)
CLOUD_LIGHT = (104, 116, 146)
RAIN = (52, 140, 235)
RAIN_LIGHT = (140, 205, 255)
GRASS = (92, 196, 96)
GRASS_DARK = (62, 164, 76)
WOOD = (146, 96, 58)
SKIN = (255, 199, 155)
HAIR = (70, 44, 30)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), SKY_BOT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=5):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def poly(self, seq, fill, outline=INK, width=5, joint="curve"):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=sc(width), joint=joint)

    def line(self, seq, fill=INK, width=5, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint=joint)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, width=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, width=5):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))


def sky(c):
    for y in range(H):
        t = y / H
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        c.d.line([(0, sc(y)), (sc(W), sc(y))], fill=col, width=sc(1) + 1)
    # sun, top-left, shining happily on everywhere except the laundry
    cx, cy, r = 128, 128, 74
    for i in range(12):
        a = i * math.pi / 6 + 0.26
        x0, y0 = cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14)
        x1, y1 = cx + math.cos(a) * (r + 46), cy + math.sin(a) * (r + 46)
        c.line([(x0, y0), (x1, y1)], fill=SUN_EDGE, width=13)
    c.circle(cx, cy, r, SUN, outline=SUN_EDGE, width=6)
    # sun's cheerful closed-eye smile (it saw nothing)
    c.arc(cx - 44, cy - 26, cx - 8, cy + 8, 15, 165, fill=(150, 90, 10), width=6)
    c.arc(cx + 8, cy - 26, cx + 44, cy + 8, 15, 165, fill=(150, 90, 10), width=6)
    c.arc(cx - 26, cy + 2, cx + 26, cy + 44, 20, 160, fill=(150, 90, 10), width=6)
    c.circle(cx - 48, cy + 18, 11, (255, 160, 90), outline=None)
    c.circle(cx + 48, cy + 18, 11, (255, 160, 90), outline=None)
    # two innocent white clouds far from the crime scene
    for (x, y, s) in [(330, 92, 0.62), (905, 300, 0.55)]:
        for dx, dy, r in [(-58, 10, 40), (0, -14, 54), (58, 10, 42), (0, 16, 48)]:
            c.circle(x + dx * s, y + dy * s, r * s, (255, 255, 255),
                     outline=None)
    # birds fleeing the one bad neighbourhood of sky
    for (x, y, s) in [(268, 210, 1.0), (330, 252, 0.75)]:
        c.arc(x - 26 * s, y - 14 * s, x, y + 12 * s, 200, 340, width=5)
        c.arc(x, y - 14 * s, x + 26 * s, y + 12 * s, 200, 340, width=5)


def ground(c):
    c.poly([(0, 812), (300, 782), (640, 800), (1024, 776), (1024, 1024),
            (0, 1024)], GRASS, outline=None)
    c.line([(0, 812), (300, 782), (640, 800), (1024, 776)],
           fill=GRASS_DARK, width=7)
    # dry sunny grass tufts + flowers on the left, where it is NOT raining
    for x, y in [(60, 920), (150, 970), (90, 860), (210, 900), (40, 990)]:
        for dx in (-12, 0, 12):
            c.line([(x, y), (x + dx, y - 30)], fill=GRASS_DARK, width=6)
    for x, y, col in [(120, 900, (255, 105, 150)), (190, 945, (255, 255, 255)),
                      (70, 955, (255, 214, 64))]:
        for i in range(5):
            a = i * 2 * math.pi / 5
            c.circle(x + math.cos(a) * 12, y + math.sin(a) * 12, 10, col,
                     outline=None)
        c.circle(x, y, 8, SUN, outline=None)


def storm_cloud(c):
    # rain shaft: only under the cloud, only over the laundry
    c.poly([(470, 250), (880, 250), (920, 700), (430, 700)],
           (90, 140, 200, 26), outline=None)
    # the one guilty cloud, parked dead-centre over the line
    blobs = [(520, 205, 92), (620, 150, 118), (735, 140, 122),
             (840, 195, 95), (680, 215, 110), (575, 235, 80), (790, 238, 82)]
    for x, y, r in blobs:
        c.circle(x, y, r, CLOUD, outline=None)
    # outline the silhouette with a darker under-belly
    c.ellipse(452, 196, 908, 318, CLOUD_DARK, outline=None)
    for x, y, r in blobs:
        c.circle(x, y - 14, r - 12, CLOUD, outline=None)
    for x, y, r in [(585, 105, 34), (712, 92, 30), (822, 140, 24)]:
        c.circle(x, y, r, CLOUD_LIGHT, outline=None)
    # smug face: half-lidded eyes looking down at the laundry, sly grin.
    # The sky waited all morning for this.
    for ex in (612, 748):
        c.ellipse(ex - 40, 190, ex + 40, 246, (255, 255, 255), width=6)
        c.circle(ex, 230, 15, INK, outline=None)          # pupils down
        c.circle(ex + 6, 224, 5, (255, 255, 255), outline=None)
        c.line([(ex - 44, 200), (ex + 44, 193)], width=10)  # heavy lids
        c.line([(ex - 44, 166), (ex + 36, 180)], width=9)   # raised brow
    grin = (226, 236, 252)
    c.arc(614, 216, 750, 312, 22, 132, fill=grin, width=10)  # sly grin
    c.line([(748, 266), (768, 248)], fill=grin, width=10)    # grin hook


def drop(c, x, y, size, tilt=4):
    """One fat teardrop, leaning as it falls."""
    w, h = size * 0.62, size
    shape = []
    for i in range(25):
        t = i / 24 * 2 * math.pi
        # teardrop: round bottom, pointy top
        rx = math.sin(t) * w * (0.72 + 0.28 * math.cos(t))
        ry = -math.cos(t) * h
        shape.append((x + rx + tilt * (-ry / h), y + ry))
    c.poly(shape, RAIN, width=4)
    c.ellipse(x - w * 0.42, y + h * 0.18, x - w * 0.05, y + h * 0.62,
              RAIN_LIGHT, outline=None)


def splash(c, x, y, size=30):
    """Crown splash where a drop just landed."""
    for dx, dy, r in [(-size, -size * 0.5, 8), (-size * 0.45, -size, 9),
                      (0, -size * 1.25, 10), (size * 0.45, -size, 9),
                      (size, -size * 0.5, 8)]:
        c.line([(x, y), (x + dx, y + dy)], fill=RAIN, width=7)
        c.circle(x + dx, y + dy, r, RAIN, outline=None)
    c.ellipse(x - size * 1.15, y - 9, x + size * 1.15, y + 11,
              (120, 190, 245, 170), outline=None)


def pin(c, x, y, col=(240, 90, 90)):
    c.rrect(x - 8, y - 26, x + 8, y + 16, 6, col, width=4)
    c.line([(x - 8, y - 2), (x + 8, y - 2)], width=4)


def laundry(c):
    # poles
    for x in (96, 946):
        c.rrect(x - 11, 330, x + 11, 830, 9, WOOD, width=5)
        c.line([(x - 46, 362), (x + 46, 362)], fill=WOOD, width=13)
        c.line([(x - 46, 362), (x + 46, 362)], width=4)
    # sagging line (two rows feel: one hero row is enough)
    line_pts = []
    for i in range(41):
        t = i / 40
        x = 96 + t * (946 - 96)
        y = 352 + math.sin(t * math.pi) * 34
        line_pts.append((x, y))
    c.line(line_pts, width=6)

    def line_y(x):
        t = (x - 96) / (946 - 96)
        return 352 + math.sin(t * math.pi) * 34

    # yellow towel (left, still dry and hopeful)
    x0, x1 = 150, 268
    y0, y1 = line_y(150), 560
    c.rrect(x0, y0, x1, y1, 10, (255, 214, 64), width=6)
    for i, yy in enumerate(range(int(y0) + 44, int(y1) - 30, 46)):
        c.line([(x0 + 8, yy), (x1 - 8, yy)],
               fill=(255, 150, 60) if i % 2 else (255, 240, 170), width=13)
    pin(c, x0 + 22, y0, (90, 170, 255))
    pin(c, x1 - 22, y0, (90, 170, 255))

    # blue trousers
    x0, x1 = 292, 424
    y0 = line_y(358)
    c.poly([(x0, y0), (x1, y0), (x1 - 14, 612), (x1 - 58, 612),
            (358, 478), (x0 + 58, 612), (x0 + 14, 612)],
           (66, 120, 220), width=6)
    c.line([(x0 + 6, y0 + 34), (x1 - 6, y0 + 34)], width=5)
    c.rrect(336, y0 + 6, 380, y0 + 30, 5, (255, 205, 45), width=4)
    pin(c, x0 + 24, y0)
    pin(c, x1 - 24, y0)

    # HERO: the just-hung white shirt, centre stage under the cloud
    cx, top = 585, line_y(585)
    shirt = [(cx - 78, top + 6), (cx - 150, top + 62), (cx - 118, top + 128),
             (cx - 82, top + 104), (cx - 82, top + 252), (cx + 82, top + 252),
             (cx + 82, top + 104), (cx + 118, top + 128), (cx + 150, top + 62),
             (cx + 78, top + 6), (cx + 34, top + 30), (cx - 34, top + 30)]
    c.poly(shirt, (255, 255, 255), width=7)
    c.arc(cx - 36, top - 2, cx + 36, top + 58, 15, 165, width=6)  # collar
    # fresh-laundry sparkles, already losing the argument
    for x, y in [(cx - 118, top + 170), (cx + 122, top + 196)]:
        c.poly([(x, y - 20), (x + 6, y - 6), (x + 20, y), (x + 6, y + 6),
                (x, y + 20), (x - 6, y + 6), (x - 20, y), (x - 6, y - 6)],
               (255, 225, 90), width=3)
    # wet blotches spreading where the first drops landed
    for x, y, r in [(cx - 30, top + 100, 24), (cx + 44, top + 154, 19),
                    (cx - 52, top + 198, 15), (cx + 8, top + 218, 13)]:
        c.circle(x, y, r, (178, 212, 244, 170), outline=None)
        c.circle(x + r * 0.5, y + r * 0.4, r * 0.55, (178, 212, 244, 170),
                 outline=None)
    pin(c, cx - 62, top, (240, 90, 90))
    pin(c, cx + 62, top, (240, 90, 90))
    splash(c, cx - 30, top + 86, 27)
    splash(c, cx + 46, top + 140, 22)

    # red dress, next in line for the same fate
    x0, x1 = 762, 878
    y0 = line_y(820)
    c.poly([(795, y0), (845, y0), (862, y0 + 92), (892, y0 + 238),
            (748, y0 + 238), (778, y0 + 92)], (240, 82, 100), width=6)
    for x, y in [(800, y0 + 150), (845, y0 + 185), (788, y0 + 205),
                 (858, y0 + 130)]:
        c.circle(x, y, 11, (255, 255, 255), outline=None)
    c.line([(782, y0 + 92), (858, y0 + 92)], fill=(255, 214, 64), width=12)
    pin(c, 800, y0, (90, 200, 140))
    pin(c, 842, y0, (90, 200, 140))
    splash(c, 820, y0 + 120, 24)

    # one lonely sock at the far end, already dripping
    x, y0 = 916, line_y(916)
    c.poly([(x - 17, y0), (x + 17, y0), (x + 17, y0 + 66),
            (x + 40, y0 + 92), (x + 34, y0 + 122), (x - 17, y0 + 104)],
           (160, 110, 235), width=5)
    c.line([(x - 17, y0 + 22), (x + 17, y0 + 22)], fill=(255, 255, 255),
           width=9)
    pin(c, x, y0, (255, 170, 40))
    drop(c, x + 6, y0 + 152, 17, tilt=0)


def rain(c):
    # first fat drops: sparse, huge, unmistakably ONLY over the laundry
    drops = [(492, 330, 30), (542, 348, 34), (648, 366, 30), (736, 352, 36),
             (788, 336, 30), (858, 306, 34), (524, 438, 26), (676, 452, 28),
             (822, 446, 25), (604, 262, 24), (752, 258, 26)]
    for x, y, s in drops:
        # motion streak above each drop
        c.line([(x + 13, y - s - 30), (x + 9, y - s - 8)],
               fill=RAIN_LIGHT, width=7)
        drop(c, x, y, s)


def owner(c):
    # frozen owner, bottom-left foreground, empty basket in one hand,
    # other hand still raised from clipping the last pin.
    # legs / shoes
    c.poly([(238, 856), (292, 856), (288, 972), (240, 972)], (58, 74, 120),
           width=6)
    c.poly([(308, 856), (362, 856), (378, 972), (322, 972)], (58, 74, 120),
           width=6)
    c.ellipse(216, 958, 306, 1000, (240, 82, 100), width=6)
    c.ellipse(318, 958, 408, 1000, (240, 82, 100), width=6)
    # torso: teal tee
    c.poly([(232, 690), (368, 690), (384, 872), (216, 872)], (28, 178, 170),
           width=7)
    c.line([(224, 828), (376, 828)], fill=(255, 255, 255), width=12)
    # raised arm reaching toward the shirt, fingers still pinching air
    c.line([(356, 716), (452, 612), (508, 512)], fill=SKIN, width=42)
    c.line([(356, 716), (452, 612), (508, 512)], width=5)
    c.circle(516, 500, 27, SKIN, width=6)
    for dx, dy in [(-16, -30), (2, -38), (20, -30)]:
        c.line([(516, 486), (516 + dx, 486 + dy)], fill=SKIN, width=15)
        c.line([(516, 486), (516 + dx, 486 + dy)], width=4)
    # sleeve on raised arm
    c.poly([(330, 684), (398, 660), (430, 724), (362, 756)], (28, 178, 170),
           width=6)
    # other arm down, holding the now-pointless empty basket
    c.line([(240, 716), (168, 806), (150, 884)], fill=SKIN, width=42)
    c.line([(240, 716), (168, 806), (150, 884)], width=5)
    c.poly([(206, 684), (268, 700), (252, 770), (192, 752)], (28, 178, 170),
           width=6)
    # basket
    c.poly([(52, 884), (252, 884), (228, 1002), (78, 1002)],
           (245, 176, 84), width=7)
    for yy in (916, 948, 978):
        c.line([(60 + (yy - 884) * 0.18, yy), (244 - (yy - 884) * 0.18, yy)],
               fill=(196, 124, 48), width=8)
    for xx in (96, 132, 168, 204):
        c.line([(xx, 888), (xx - 6, 998)], fill=(196, 124, 48), width=8)
    c.rrect(42, 862, 262, 896, 14, (255, 205, 110), width=6)
    c.circle(150, 884, 24, SKIN, width=6)  # gripping hand over the rim
    # one forgotten sock left in the basket, the only survivor
    c.poly([(196, 868), (228, 868), (228, 906), (250, 926), (242, 948),
            (196, 934)], (255, 255, 255), width=5)

    # HEAD: big, tilted up at the cloud, realization landing
    hx, hy, hr = 300, 584, 108
    c.circle(hx, hy, hr, SKIN, width=7)
    # hair swoop
    c.poly([(hx - 104, hy - 30), (hx - 92, hy - 96), (hx - 20, hy - 118),
            (hx + 66, hy - 104), (hx + 104, hy - 44), (hx + 62, hy - 66),
            (hx + 6, hy - 50), (hx - 52, hy - 70), (hx - 88, hy - 44)],
           HAIR, width=5)
    # ears
    c.circle(hx - 106, hy + 16, 20, SKIN, width=6)
    c.circle(hx + 106, hy + 16, 20, SKIN, width=6)
    # huge eyes staring UP at the cloud
    for ex in (hx - 44, hx + 46):
        c.ellipse(ex - 30, hy - 38, ex + 30, hy + 30, (255, 255, 255),
                  width=6)
        c.circle(ex + 10, hy - 20, 13, INK, outline=None)
        c.circle(ex + 15, hy - 26, 4, (255, 255, 255), outline=None)
    # brows shot up in disbelief, one higher than the other
    c.line([(hx - 76, hy - 58), (hx - 16, hy - 72)], width=10)
    c.line([(hx + 18, hy - 80), (hx + 78, hy - 64)], width=10)
    # nose
    c.line([(hx + 4, hy + 6), (hx - 4, hy + 30), (hx + 12, hy + 34)],
           width=6)
    # mouth: small round "oh." of a man who just understood everything
    c.ellipse(hx - 20, hy + 52, hx + 24, hy + 96, (122, 44, 44), width=6)
    c.ellipse(hx - 8, hy + 76, hx + 14, hy + 94, (240, 120, 130), outline=None)
    # sweat / first drop landing on his forehead
    drop(c, hx + 88, hy - 92, 20, tilt=4)
    c.circle(hx - 78, hy + 44, 15, (255, 150, 130, 160), outline=None)
    c.circle(hx + 80, hy + 44, 15, (255, 150, 130, 160), outline=None)


def cat(c):
    # the cat knew. The cat has a tiny umbrella. The cat is smug.
    x, y = 856, 918
    c.ellipse(x - 62, y - 8, x + 62, y + 78, (250, 160, 70), width=6)  # body
    c.circle(x - 52, y - 34, 42, (250, 160, 70), width=6)              # head
    c.poly([(x - 88, y - 58), (x - 80, y - 96), (x - 52, y - 68)],
           (250, 160, 70), width=5)
    c.poly([(x - 40, y - 70), (x - 22, y - 98), (x - 12, y - 58)],
           (250, 160, 70), width=5)
    for ex in (x - 68, x - 38):  # unimpressed half-lidded eyes
        c.line([(ex - 11, y - 36), (ex + 11, y - 36)], width=7)
        c.circle(ex, y - 28, 5, INK, outline=None)
    c.poly([(x - 58, y - 18), (x - 46, y - 18), (x - 52, y - 10)],
           (240, 110, 130), width=3)
    c.arc(x - 66, y - 22, x - 38, y + 2, 20, 150, width=5)
    # tail curling dryly
    c.arc(x + 30, y - 30, x + 116, y + 62, 300, 130, width=17)
    c.arc(x + 30, y - 30, x + 116, y + 62, 300, 130, fill=(250, 160, 70),
          width=10)
    # tiny umbrella, already up
    c.line([(x - 6, y + 30), (x - 30, y - 128)], width=8)
    c.poly([(x - 148, y - 118), (x - 96, y - 168), (x - 30, y - 182),
            (x + 38, y - 168), (x + 88, y - 118), (x + 44, y - 134),
            (x, y - 118), (x - 46, y - 134), (x - 96, y - 118)],
           (240, 82, 100), width=6)
    c.line([(x - 30, y - 182), (x - 30, y - 206)], width=7)
    drop(c, x - 118, y - 96, 15)
    drop(c, x + 66, y - 92, 13)
    # dry patch of grass under the cat, wet ring around it
    c.ellipse(x - 130, y + 62, x + 140, y + 104, (70, 130, 110, 120),
              outline=None)


def puddles(c):
    # first puddle forming under the laundry, ripples starting
    for cx, cy, rx in [(585, 884, 150), (820, 838, 96)]:
        c.ellipse(cx - rx, cy - 20, cx + rx, cy + 24, (120, 190, 245, 200),
                  outline=None)
        for r in (26, 48, 72):
            c.arc(cx - r, cy - r * 0.24, cx + r, cy + r * 0.24, 0, 360,
                  fill=(255, 255, 255, 190), width=4)


def main():
    c = Canvas()
    sky(c)
    storm_cloud(c)
    ground(c)
    puddles(c)
    laundry(c)
    rain(c)
    owner(c)
    cat(c)
    img = c.img.resize((W, H), Image.LANCZOS)

    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("OUTPUT_DIR"):
        out = os.path.join(os.environ["OUTPUT_DIR"], "entry.png")
    else:
        out = "/output/entry.png"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
