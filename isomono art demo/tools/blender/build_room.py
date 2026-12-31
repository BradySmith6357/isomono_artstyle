"""Builds art/room.blend and assets/models/room.glb from nothing.

    Blender -b --python-exit-code 1 -P tools/blender/build_room.py

To shape the room by hand instead, edit art/room.blend and run export_room.py.
"""
import math, os, random, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *
ROOT = os.path.dirname(os.path.dirname(HERE))

W = 3.5        # half the room's width
H = 3.0        # wall height
T = 0.22       # wall thickness
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)

# --- floor, with a line around every tile
b = Builder()
for i in range(7):
    for j in range(7):
        b.box((i - 3, -0.05, j - 3), (1, 0.1, 1), part=1 + 3 * ((i + j) % 2))
b.finish("Floor")

# --- the two back walls, the left one with a window
b = Builder()
Z0, Z1, Y0, Y1 = -0.35, 1.45, 0.95, 2.45         # window opening on the x = -W wall
x = -W - T / 2
b.box((x, Y0 / 2, 0), (T, Y0, 2 * W), part=2)
b.box((x, (Y1 + H) / 2, 0), (T, H - Y1, 2 * W), part=2)
b.box((x, (Y0 + Y1) / 2, (-W + Z0) / 2), (T, Y1 - Y0, Z0 + W), part=2)
b.box((x, (Y0 + Y1) / 2, (Z1 + W) / 2), (T, Y1 - Y0, W - Z1), part=2)
b.box((-T / 2, H / 2, -W - T / 2), (2 * W + T, H, T), part=2)
b.box((-W + 0.03, 0.09, 0), (0.06, 0.18, 2 * W), part=9)          # skirting
b.box((0, 0.09, -W + 0.03), (2 * W, 0.18, 0.06), part=9)
for y, z in [(2.62, -2.2), (2.3, -1.5), (0.62, -0.6), (0.7, 2.5), (2.55, 2.4), (1.6, 2.9), (1.2, -1.2)]:
    b.box((-W + 0.006, y, z), (0.012, 0.16, 0.42), part=7)        # a few bare bricks
for x_, y in [(-1.3, 2.5), (-0.75, 2.2), (0.4, 2.6), (1.35, 2.3), (0.95, 1.95), (3.0, 2.72)]:
    b.box((x_, y, -W + 0.006), (0.42, 0.16, 0.012), part=7)
b.finish("Walls")

b = Builder()
zc, yc = (Z0 + Z1) / 2, (Y0 + Y1) / 2
f = 0.09
for y in (Y0, Y1):
    b.box((-W - 0.03, y, zc), (0.32, f, Z1 - Z0 + 2 * f), part=12)
for z in (Z0, Z1):
    b.box((-W - 0.03, yc, z), (0.32, Y1 - Y0, f), part=12)
b.box((-W - T / 2, yc, zc), (0.05, Y1 - Y0, 0.05), part=12)
b.box((-W - T / 2, yc, zc), (0.05, 0.05, Z1 - Z0), part=12)
b.box((-W + 0.12, Y0 - 0.02, zc), (0.26, 0.05, 2.1), part=5)      # sill
b.finish("Window")

# --- the slab it all stands on, with panels, pipes and drips
b = Builder()
A = ALWAYS
far, near = -W - T, W
mid, span = (far + near) / 2, near - far
b.box((mid, -0.18, mid), (span + 0.16, 0.16, span + 0.16), kind=A, part=3)
b.box((mid, -0.62, mid), (span, 0.75, span), kind=A, part=8)
b.box((mid, -1.03, mid), (span + 0.10, 0.10, span + 0.10), kind=A, part=13)
E0 = near
for k, (at, wide, tall) in enumerate([(-2.4, 1.3, 0.42), (-0.7, 0.8, 0.42), (2.3, 1.5, 0.42)]):
    b.box((at, -0.62, E0 + 0.02), (wide, tall, 0.04), kind=A, part=1)
    for n in range(3):
        b.box((at, -0.5 - n * 0.12, E0 + 0.05), (wide * 0.7, 0.035, 0.03), kind=A, part=6)
for at in (-2.6, 1.2):
    b.box((E0 + 0.02, -0.62, at), (0.04, 0.46, 1.1), kind=A, part=1)
b.tube((E0 + 0.05, -0.62, 2.5), 0.24, 0.24, 0.1, 20, (0, 0, 90), kind=A, part=11)       # vent
for a in (0, 60, 120):
    b.box((E0 + 0.11, -0.62, 2.5), (0.03, 0.42, 0.04), (a, 0, 0), kind=A, part=4)
b.tube((E0 + 0.1, -0.62, -0.55), 0.06, 0.06, 0.95, 10, kind=A, part=5)
b.tube((E0 + 0.1, -0.62, -0.82), 0.06, 0.06, 0.95, 10, kind=A, part=10)
for _ in range(26):
    along, drop = random.uniform(-W, W), random.choice([0.12, 0.2, 0.3, 0.5, 0.75])
    p = (along, -1.08 - drop / 2, E0 - 0.02) if random.random() < 0.5 else (E0 - 0.02, -1.08 - drop / 2, along)
    b.box(p, (0.035, drop, 0.035), kind=A, part=15)
for side in (-0.2, 0.2):
    b.box((1.0 + side, -1.0, E0 + 0.12), (0.05, 2.0, 0.05), kind=A, part=2)      # ladder down
for n in range(8):
    b.box((1.0, -0.15 - n * 0.24, E0 + 0.12), (0.4, 0.045, 0.05), kind=A, part=7)
b.finish("Base")

# --- stove in the back corner; its pipe climbs out over the wall
b = Builder()
sx, sz = -2.75, -2.75
for dx in (-0.3, 0.3):
    for dz in (-0.3, 0.3):
        b.box((sx + dx, 0.08, sz + dz), (0.1, 0.16, 0.1), part=3)
b.box((sx, 0.6, sz), (0.86, 0.88, 0.86), part=8)
b.box((sx, 1.08, sz), (0.98, 0.1, 0.98), part=14)
b.box((sx, 0.62, sz + 0.44), (0.56, 0.46, 0.05), part=1)
b.box((sx, 0.62, sz + 0.47), (0.4, 0.28, 0.03), glow=1.6, part=11)
for n in (-0.1, 0.0, 0.1):
    b.box((sx + n, 0.62, sz + 0.5), (0.03, 0.28, 0.03), part=4)
b.tube((sx, 1.18, sz), 0.2, 0.16, 0.12, 18, part=5)
b.tube((sx, 2.5, sz), 0.13, 0.13, 2.6, 18, part=10)
for y in (1.75, 2.75, 3.7):
    b.tube((sx, y, sz), 0.17, 0.17, 0.09, 18, part=2)
b.tube((sx, 3.98, sz), 0.24, 0.05, 0.16, 18, part=6)
b.finish("Stove")

# --- desk with papers and a lamp, and a stool
b = Builder()
dx, dz = -0.1, -2.98
b.box((dx, 0.86, dz), (1.9, 0.08, 0.86), part=12)
for ex in (-0.86, 0.86):
    for ez in (-0.34, 0.34):
        b.box((dx + ex, 0.41, dz + ez), (0.08, 0.82, 0.08), part=4)
b.box((dx + 0.55, 0.66, dz + 0.02), (0.55, 0.3, 0.74), part=9)
b.box((dx + 0.55, 0.66, dz + 0.4), (0.16, 0.04, 0.05), part=2)
b.box((dx - 0.1, 0.91, dz + 0.12), (0.42, 0.015, 0.3), (0, 14, 0), kind=SOLID, part=7)
b.box((dx + 0.6, 0.93, dz - 0.05), (0.34, 0.07, 0.24), (0, -10, 0), part=15)
b.box((dx + 0.6, 0.99, dz - 0.05), (0.3, 0.05, 0.22), (0, 6, 0), part=3)
lx = dx - 0.62
b.tube((lx, 0.93, dz - 0.1), 0.14, 0.12, 0.05, 18, part=1)
b.tube((lx, 1.2, dz - 0.1), 0.022, 0.022, 0.55, 8, part=6)
b.tube((lx, 1.53, dz - 0.1), 0.24, 0.1, 0.24, 20, kind=SOLID, part=11)
b.tube((lx, 1.4, dz - 0.1), 0.19, 0.19, 0.03, 20, glow=2.0, part=4)
b.tube((dx, 0.5, dz + 0.95), 0.23, 0.23, 0.07, 18, part=13)
for a in (45, 135, 225, 315):
    c, s = math.cos(math.radians(a)) * 0.15, math.sin(math.radians(a)) * 0.15
    b.box((dx + c, 0.23, dz + 0.95 + s), (0.045, 0.47, 0.045), part=2)
b.finish("Desk")

# --- bookshelf
b = Builder()
bx, bz, bw, bh = 2.45, -3.2, 1.5, 2.2
for s in (-1, 1):
    b.box((bx + s * (bw / 2 - 0.03), bh / 2, bz), (0.06, bh, 0.46), part=5)
b.box((bx, bh / 2, bz - 0.2), (bw, bh, 0.05), part=10)
for n in range(5):
    y = 0.06 + n * (bh - 0.09) / 4
    b.box((bx, y, bz), (bw, 0.06, 0.48), part=12)
    if n == 4:
        break
    at = bx - bw / 2 + 0.1
    while at < bx + bw / 2 - 0.16:
        wide, tall = random.uniform(0.07, 0.13), random.uniform(0.28, 0.42)
        if random.random() < 0.8:
            b.box((at + wide / 2, y + 0.03 + tall / 2, bz + 0.04), (wide - 0.008, tall, 0.28),
                kind=SOLID if random.random() < 0.22 else LINES, part=random.randrange(16))
        at += wide
b.finish("Shelf")

# --- crates under the wall by the window
b = Builder()
def crate(cx, cy, cz, s, turn):
    b.box((cx, cy + s / 2, cz), (s, s, s), (0, turn, 0), part=3)
    c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    def put(ox, oy, oz, size):
        b.box((cx + ox * c + oz * d, cy + s / 2 + oy, cz - ox * d + oz * c), size, (0, turn, 0), part=12)
    e, h = 0.07, s / 2
    for v in (-1, 1):
        put(0, v * (h - e / 2), h, (s, e, 0.05)); put(v * (h - e / 2), 0, h, (e, s, 0.05))
        put(h, v * (h - e / 2), 0, (0.05, e, s)); put(h, 0, v * (h - e / 2), (0.05, s, e))
crate(-2.85, 0, 2.75, 0.95, 4)
crate(-2.9, 0.95, 2.7, 0.62, -16)
crate(-1.95, 0, 2.95, 0.6, 22)
b.finish("Crates")

# --- potted plant and rug
b = Builder()
px, pz = 2.9, -1.75
b.tube((px, 0.24, pz), 0.2, 0.3, 0.48, 18, part=8)
b.tube((px, 0.49, pz), 0.33, 0.33, 0.08, 18, part=2)
b.tube((px, 0.535, pz), 0.27, 0.27, 0.02, 18, part=14)
for n in range(9):
    a = n * 2.399
    up, out = (0.95, 0.30) if n < 5 else (0.62, 0.52)
    c, s = math.cos(a), math.sin(a)
    def at(o, h, side):
        return (px + c * o - s * side, 0.5 + h, pz + s * o + c * side)
    b.poly([at(0.02, 0, 0), at(out * 0.45, up * 0.5, 0.11), at(out * 0.8, up * 0.86, 0.07), at(out * 1.15, up, 0),
        at(out * 0.8, up * 0.86, -0.07), at(out * 0.45, up * 0.5, -0.11)], 0.012, kind=SOLID, part=n + 1)
b.finish("Plant")

b = Builder()
b.tube((0.75, 0.012, 0.7), 1.35, 1.35, 0.024, 48, part=2)
b.tube((0.75, 0.016, 0.7), 1.2, 1.2, 0.026, 48, part=7)
b.tube((0.75, 0.020, 0.7), 0.75, 0.75, 0.028, 40, part=12)
b.tube((0.75, 0.024, 0.7), 0.62, 0.62, 0.030, 40, part=5)
b.finish("Rug")

# --- a puff of smoke, used by the game
b = Builder()
b.ball((0, 0, 0), 1.0, kind=SOLID, part=0)
b.finish("Puff").hide_render = False

# --- unseen: collision, and the roof that keeps moonlight to the window
blocker("floor", (0, -0.25, 0), (2 * W + 1, 0.5, 2 * W + 1))
for n, (p, s) in enumerate([((-W - 0.2, 1, 0), (0.4, 2, 8)), ((W + 0.2, 1, 0), (0.4, 2, 8)),
        ((0, 1, -W - 0.2), (8, 2, 0.4)), ((0, 1, W + 0.2), (8, 2, 0.4)),
        ((sx, 0.6, sz), (1.0, 1.2, 1.0)), ((dx, 0.6, dz), (1.9, 1.2, 0.9)), ((dx, 0.3, dz + 0.95), (0.4, 0.6, 0.4)),
        ((bx, 1, bz), (1.5, 2, 0.5)), ((-2.85, 0.6, 2.75), (1.05, 1.2, 1.05)), ((-1.95, 0.3, 2.95), (0.75, 0.6, 0.75)),
        ((px, 0.4, pz), (0.6, 0.8, 0.6))]):
    blocker("block%d" % n, p, s)
b = Builder()
b.box((0, H + 0.05, 0), (2 * W + 2 * T + 0.04, 0.1, 2 * W + 2 * T + 0.04))
b.finish("ShadowRoof").display_type = "WIRE"

os.makedirs(os.path.join(ROOT, "art"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "art", "room.blend"), check_existing=False)
export(os.path.join(ROOT, "assets", "models", "room.glb"))
print("ROOM done")
