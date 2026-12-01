"""Builds thumbnail.png (144 x 144, shown in Factorio's mod list and on the mod portal):
a spaceship seen from above with a plated hull, shrugging off an asteroid.

Usage: python3 dev/make_thumbnail.py OUTPUT.png     (needs `pip install pillow`)
"""
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

SIZE, S = 144, 4                       # final size, supersampling
W, H = 15, 19                          # ship size in tiles
T = 6.4 * S                            # pixels per tile at the supersampled size
ox = (SIZE * S - W * T) / 2 + 6 * S
oy = (SIZE * S - H * T) / 2 + 2 * S

FLOOR = (62, 68, 84, 255)
PLATING = (124, 126, 132, 255)         # hull plating: grey
REINFORCED = (44, 45, 51, 255)         # reinforced plating: off-black
RIVET = (20, 21, 26, 255)


def half_width(y):
    if y < 5:
        return 2.5 + y * 1.0
    return 7.5


def inside(x, y):
    return 0 <= y < H and abs(x + 0.5 - W / 2) < half_width(y)


img = Image.new("RGBA", (SIZE * S, SIZE * S), (18, 20, 28, 255))
d = ImageDraw.Draw(img)
random.seed(7)
for _ in range(70):
    x, y, b = random.random() * SIZE * S, random.random() * SIZE * S, random.randint(70, 190)
    r = random.choice([1, 1, 1, 2]) * S / 3
    d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 30), 255))


def box(x, y, w, h, inset=0.0):
    return [ox + x * T + inset, oy + y * T + inset, ox + (x + w) * T - inset - 1, oy + (y + h) * T - inset - 1]


# Engine exhaust behind the hull.
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for ex in (4.0, 7.5, 11.0):
    cx, top = ox + ex * T, oy + H * T
    gd.polygon([(cx - 1.2 * T, top), (cx + 1.2 * T, top), (cx, top + 3.4 * T)], fill=(255, 150, 40, 255))
    gd.polygon([(cx - 0.6 * T, top), (cx + 0.6 * T, top), (cx, top + 2.0 * T)], fill=(255, 240, 200, 255))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(2.0 * S)))

# The flash where an asteroid breaks against the plating, top left of the nose.
flash = Image.new("RGBA", img.size, (0, 0, 0, 0))
fd = ImageDraw.Draw(flash)
ix, iy = ox + 2.6 * T, oy + 2.6 * T
fd.ellipse([ix - 3.2 * T, iy - 3.2 * T, ix + 3.2 * T, iy + 3.2 * T], fill=(255, 190, 90, 150))
fd.ellipse([ix - 1.5 * T, iy - 1.5 * T, ix + 1.5 * T, iy + 1.5 * T], fill=(255, 245, 215, 230))
img.alpha_composite(flash.filter(ImageFilter.GaussianBlur(1.8 * S)))
d = ImageDraw.Draw(img)

# Hull: floor inside, plating on the edge. The nose is reinforced.
for y in range(H):
    for x in range(W):
        if not inside(x, y):
            continue
        edge = not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if not edge:
            d.rectangle(box(x, y, 1, 1), fill=FLOOR)
            continue
        colour = REINFORCED if y < 6 else PLATING
        d.rectangle(box(x, y, 1, 1), fill=colour)
        edge_colour = tuple(min(255, int(c * 1.5) + 30) for c in colour[:3]) if colour == REINFORCED else tuple(int(c * 0.72) for c in colour[:3])
        d.rectangle(box(x, y, 1, 1, inset=0.9 * S), outline=edge_colour + (255,), width=S // 2)
        cx, cy = ox + (x + 0.5) * T, oy + (y + 0.5) * T
        d.ellipse([cx - 0.7 * S, cy - 0.7 * S, cx + 0.7 * S, cy + 0.7 * S], fill=RIVET if colour == PLATING else (120, 122, 130, 255))

# Console and engines, for scale.
d.rectangle(box(6, 8, 3, 3, inset=S), fill=(70, 140, 215, 255))
for ex in (4.0, 7.5, 11.0):
    d.rectangle(box(ex - 1.5, H - 2.4, 3, 2.4, inset=S), fill=(200, 66, 66, 255))

# Asteroid fragments flying off the impact.
random.seed(3)
for _ in range(9):
    a, dist, r = random.uniform(2.2, 4.4), random.uniform(1.6, 3.6) * T, random.uniform(0.25, 0.6) * T
    import math
    fx, fy = ix + math.cos(a) * dist, iy + math.sin(a) * dist
    shade = random.randint(90, 140)
    d.polygon([(fx - r, fy), (fx - r * 0.2, fy - r), (fx + r, fy - r * 0.3), (fx + r * 0.5, fy + r), (fx - r * 0.5, fy + r * 0.8)],
              fill=(shade, shade - 12, shade - 26, 255))

img.resize((SIZE, SIZE), Image.LANCZOS).convert("RGB").save(sys.argv[1])
