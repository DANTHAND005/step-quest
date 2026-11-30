import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy

from common import box, cone, cylinder, darker, material, render, reset, sphere, torus

OUT = os.path.join(sys.argv[sys.argv.index("--") + 1], "badges")
FACE_ROT = (math.pi / 2, 0, 0)
Y = -0.12


def m(rgb, rough=0.35, metal=0.0):
    return material("m", rgb, rough, metal)


def disc(rim, face):
    cylinder((0, 0, 0), 1.0, 0.16, FACE_ROT, m(rim, 0.25, 0.7))
    cylinder((0, -0.04, 0), 0.86, 0.12, FACE_ROT, m(face, 0.45))
    torus((0, -0.1, 0), 0.88, 0.04, FACE_ROT, m(darker(rim), 0.3, 0.7))


def foot(x, tilt):
    sole = m((0.2, 0.55, 0.9))
    sphere((x, Y, -0.1), 0.17, (0.8, 0.35, 1.3), sole, rot=(0, tilt, 0))
    for k, dx in enumerate((-0.09, -0.03, 0.03, 0.09)):
        sphere((x + dx + tilt * 0.2, Y, 0.2 - abs(dx) * 0.6), 0.05, (1, 0.5, 1), sole)


def first_steps():
    foot(-0.2, 0.15)
    foot(0.2, -0.15)


def goal_once():
    for r, c in ((0.55, (0.9, 0.15, 0.2)), (0.4, (1, 1, 1)), (0.26, (0.9, 0.15, 0.2)), (0.12, (1, 1, 1))):
        cylinder((0, Y - (0.55 - r) * 0.1, 0), r, 0.05, FACE_ROT, m(c, 0.4))
    cylinder((0.3, Y - 0.1, 0.3), 0.025, 0.7, (0, math.pi / 2.7, 0), m((0.45, 0.3, 0.15)))


def streak_3():
    flame = m((1.0, 0.45, 0.1), 0.4)
    sphere((0, Y, -0.15), 0.34, (1, 0.5, 1.1), flame)
    cone((0, Y, 0.2), 0.3, 0.8, (0, 0, 0), flame, verts=24)
    sphere((0, Y - 0.1, -0.15), 0.18, (1, 0.4, 1), m((1.0, 0.85, 0.2), 0.4))


def streak_7():
    steel = m((0.55, 0.6, 0.7), 0.3, 0.8)
    for s in (-1, 1):
        box((0, Y, 0), (0.12, 0.06, 1.2), steel, 0.02, (0, s * math.pi / 4, 0))
        box((s * 0.28, Y - 0.04, -0.3), (0.3, 0.07, 0.07), m((0.9, 0.7, 0.2), 0.3, 0.8), 0.02, (0, s * math.pi / 4, 0))


def streak_30():
    gold = m((1.0, 0.8, 0.25), 0.25, 0.8)
    cylinder((0, Y, -0.25), 0.42, 0.3, (0, 0, 0), gold)
    for k in range(5):
        x = -0.36 + k * 0.18
        cone((x, Y, 0.1 + (0.12 if k % 2 == 0 else 0)), 0.1, 0.45, (0, 0, 0), gold)
        sphere((x, Y, 0.34 + (0.12 if k % 2 == 0 else 0)), 0.06, (1, 1, 1), m((0.9, 0.15, 0.25), 0.1))


def day_10k():
    bpy.ops.object.text_add(rotation=FACE_ROT)
    t = bpy.context.active_object
    t.data.body = "10K"
    t.data.extrude = 0.08
    t.data.size = 0.62
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    t.location = (0, Y - 0.04, 0)
    t.data.materials.append(m((0.15, 0.45, 0.85), 0.35))
    bpy.ops.object.shade_smooth()


def total_50k():
    cylinder((-0.25, Y, 0), 0.03, 1.1, (0, 0, 0), m((0.5, 0.35, 0.2)))
    box((0.05, Y, 0.3), (0.55, 0.05, 0.4), m((0.9, 0.2, 0.25)), 0.02)
    sphere((-0.25, Y, 0.58), 0.06, (1, 1, 1), m((1, 0.8, 0.25), 0.2, 0.8))
    sphere((0, Y, -0.45), 0.3, (1.6, 0.4, 0.35), m((0.35, 0.65, 0.3)))


def total_250k():
    rock = m((0.45, 0.5, 0.6), 0.6)
    snow = m((1, 1, 1), 0.3)
    cone((-0.2, Y, -0.05), 0.5, 0.95, (0, 0, 0), rock)
    cone((0.3, Y - 0.05, -0.2), 0.38, 0.65, (0, 0, 0), rock)
    cone((-0.2, Y - 0.1, 0.3), 0.17, 0.3, (0, 0, 0), snow)


def collector():
    gem = m((0.55, 0.3, 0.95), 0.05)
    cone((0, Y, 0.2), 0.38, 0.3, (0, 0, 0), gem, r2=0.2, verts=6)
    cone((0, Y, -0.16), 0.38, 0.42, (math.pi, 0, 0), gem, verts=6)
    sphere((-0.12, Y - 0.1, 0.25), 0.06, (1, 0.5, 1), m((1, 1, 1), 0.1))


def lucky():
    leaf = m((0.2, 0.7, 0.3), 0.4)
    for dx, dz in ((-0.2, 0.2), (0.2, 0.2), (-0.2, -0.15), (0.2, -0.15)):
        sphere((dx, Y, dz), 0.22, (1, 0.5, 1), leaf)
    cylinder((0.12, Y, -0.45), 0.03, 0.5, (0, 0.5, 0), m((0.25, 0.5, 0.2)))


BADGES = {
    "first_steps": ((0.25, 0.65, 0.95), (0.88, 0.95, 1.0), first_steps),
    "goal_once": ((0.9, 0.25, 0.3), (1.0, 0.92, 0.9), goal_once),
    "streak_3": ((1.0, 0.55, 0.15), (1.0, 0.93, 0.8), streak_3),
    "streak_7": ((0.6, 0.62, 0.75), (0.92, 0.93, 1.0), streak_7),
    "streak_30": ((1.0, 0.8, 0.25), (1.0, 0.95, 0.75), streak_30),
    "day_10k": ((0.2, 0.5, 0.9), (0.9, 0.95, 1.0), day_10k),
    "total_50k": ((0.35, 0.7, 0.35), (0.9, 1.0, 0.88), total_50k),
    "total_250k": ((0.45, 0.5, 0.65), (0.88, 0.94, 1.0), total_250k),
    "collector": ((0.6, 0.35, 0.9), (0.95, 0.9, 1.0), collector),
    "lucky": ((0.2, 0.7, 0.4), (0.88, 1.0, 0.9), lucky),
}

os.makedirs(OUT, exist_ok=True)
for name, (rim, face, build) in BADGES.items():
    reset()
    disc(rim, face)
    build()
    render(os.path.join(OUT, f"{name}.png"), target=(0, 0, 0), cam=(0, -4.6, 0), size=240)
print("badges done")
