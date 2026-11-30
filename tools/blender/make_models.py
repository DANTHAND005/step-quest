import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh
import bpy

from common import (
    adopt, box, cone, cylinder, darker, export, finish, half_torus, keyframe, lighter, linear, material, pivot, render, reset, sphere, torus,
)

OUT = sys.argv[sys.argv.index("--") + 1]
MODELS = os.path.join(OUT, "models")
CHARACTERS = os.path.join(OUT, "characters")

PLACES = {1: ((1.0, 0.78, 0.12), 0.9), 2: ((0.78, 0.8, 0.86), 0.6), 3: ((0.8, 0.5, 0.2), 0.4)}
PAD_TOP = 1.55
PAD_BOTTOM = -0.9
PAD_SIDE = 0.8
PODIUM_R = 0.75


def surface_y(x, z):
    inside = 1 - (x / 0.5) ** 2 - ((z - 0.52) / 0.46) ** 2
    return -0.475 * max(inside, 0.0) ** 0.5


def ribbon(a, b, mat):
    mid = ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)
    mid = (mid[0], surface_y(mid[0], mid[2]) - 0.012, mid[2])
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    angle = -math.atan2(b[1] - a[1], b[0] - a[0])
    return box(mid, (length, 0.014, 0.06), mat, rot=(0, angle, 0))


class Ctx:
    def __init__(self, rgb, rough, metal):
        self.body = material("body", rgb, rough, metal)
        self.dark = material("dark", darker(rgb), 0.35)
        self.white = material("white", (1, 1, 1), 0.15)
        self.black = material("black", (0.06, 0.08, 0.1), 0.2)
        self.pink = material("pink", (1.0, 0.55, 0.62), 0.5)
        self.gold = material("gold", (1.0, 0.82, 0.3), 0.3, 0.6)
        self.red = material("red", (0.9, 0.15, 0.15), 0.3)
        self.fixed = []

    def add(self, obj):
        self.fixed.append(obj)
        return obj

    def mat(self, rgb, rough=0.35, metal=0.0):
        return material("m", rgb, rough, metal)


def pair(c, fn):
    for s in (-1, 1):
        c.add(fn(s))


def sprout(c):
    c.add(cylinder((0, 0, 1.06), 0.02, 0.16, (0, 0, 0), c.dark))
    pair(c, lambda s: sphere((s * 0.11, 0, 1.17), 0.1, (1.3, 0.5, 0.6), c.body, rot=(0, s * -0.5, 0)))


def cat_ears(c):
    for s in (-1, 1):
        c.add(cone((s * 0.27, 0, 0.98), 0.17, 0.32, (0, s * 0.35, 0), c.body))
        c.add(cone((s * 0.27, -0.03, 0.97), 0.1, 0.24, (0, s * 0.35, 0), c.pink))
        for i, dz in enumerate((-0.04, 0.0, 0.04)):
            rot = (0.1 * (i - 1), math.pi / 2, s * 0.15 * (i - 1))
            c.add(cylinder((s * 0.42, -0.38, 0.52 + dz), 0.006, 0.26, rot, c.dark))
    c.add(sphere((0, -0.47, 0.62), 0.04, (1, 0.7, 0.7), c.pink))


def round_ears(c, color=None, inner=None, x=0.34, z=0.9, r=0.15):
    for s in (-1, 1):
        c.add(sphere((s * x, 0, z), r, (1, 0.7, 1), color or c.body))
        c.add(sphere((s * x, -0.08, z), r * 0.6, (1, 0.5, 1), inner or c.pink))


def bear_ears(c):
    round_ears(c)
    c.add(sphere((0, -0.465, 0.62), 0.05, (1, 0.7, 0.8), c.black))


def antenna(c, bulb=None):
    c.add(cylinder((0, 0, 1.06), 0.015, 0.2, (0, 0, 0), c.dark))
    c.add(sphere((0, 0, 1.18), 0.06, (1, 1, 1), bulb or c.red))
    pair(c, lambda s: cylinder((s * 0.5, 0, 0.62), 0.07, 0.1, (0, math.pi / 2, 0), c.gold))


def horns(c, color=None):
    pair(c, lambda s: cone((s * 0.24, 0, 1.0), 0.07, 0.26, (0, s * 0.4, 0), color or c.gold))


def wings(c, color=None, scale=(0.15, 1, 1.1), r=0.2, y=0.28):
    pair(c, lambda s: sphere((s * 0.44, y, 0.62), r, scale, color or c.dark, rot=(0, 0, s * 0.5)))


def tail(c, color=None):
    c.add(cone((0, 0.5, 0.2), 0.05, 0.28, (-math.pi / 2.5, 0, 0), color or c.dark))


def pig(c):
    pair(c, lambda s: cone((s * 0.3, 0, 0.98), 0.15, 0.24, (0.5, s * 0.6, 0), c.body))
    pair(c, lambda s: sphere((s * 0.045, -0.51, 0.52), 0.022, (0.8, 0.4, 1.4), c.black))
    c.add(cylinder((0, -0.45, 0.52), 0.14, 0.1, (math.pi / 2, 0, 0), c.dark))


def bunny(c):
    for s in (-1, 1):
        c.add(sphere((s * 0.15, 0, 1.2), 0.1, (0.6, 0.4, 2.2), c.body, rot=(0, s * 0.12, 0)))
        c.add(sphere((s * 0.15, -0.03, 1.2), 0.06, (0.5, 0.4, 2.0), c.pink, rot=(0, s * 0.12, 0)))
    c.add(sphere((0, -0.47, 0.62), 0.04, (1, 0.7, 0.7), c.pink))


def frog(c):
    pair(c, lambda s: sphere((s * 0.22, -0.1, 0.95), 0.14, mat=c.body))


def beak(c, color):
    c.add(cone((0, -0.5, 0.55), 0.07, 0.14, (math.pi / 2, 0, 0), color))


def tuft(c):
    c.add(cone((0, 0, 1.03), 0.06, 0.18, (0, 0, 0), c.body))


def fox(c):
    for s in (-1, 1):
        c.add(cone((s * 0.27, 0, 1.0), 0.15, 0.4, (0, s * 0.3, 0), c.body))
        c.add(cone((s * 0.27, -0.03, 0.98), 0.08, 0.25, (0, s * 0.3, 0), c.black))
    c.add(sphere((0, 0.48, 0.28), 0.18, (0.8, 1.4, 0.8), c.body))
    c.add(sphere((0, 0.64, 0.28), 0.1, (0.9, 1.1, 0.9), c.white))
    c.add(sphere((0, -0.47, 0.6), 0.04, (1, 0.7, 0.7), c.black))


def patches(c, color, scale=(1, 0.3, 1.2)):
    pair(c, lambda s: sphere((s * 0.17, -0.41, 0.68), 0.15, scale, color))


def panda(c):
    round_ears(c, c.black, c.black, 0.36, 0.88)
    patches(c, c.black)
    c.add(sphere((0, -0.465, 0.6), 0.04, (1, 0.7, 0.8), c.black))


def penguin(c):
    c.add(sphere((0, -0.14, 0.42), 0.4, (0.95, 0.6, 1.0), c.white))
    beak(c, c.mat((1.0, 0.6, 0.15)))


def owl(c):
    pair(c, lambda s: cone((s * 0.27, 0, 0.98), 0.1, 0.26, (0, s * 0.35, 0), c.dark))
    pair(c, lambda s: sphere((s * 0.17, -0.37, 0.68), 0.19, (1, 0.35, 1), c.white))
    c.add(cone((0, -0.5, 0.55), 0.06, 0.13, (math.pi / 2, 0, 0), c.mat((1.0, 0.6, 0.15))))


def koala(c):
    round_ears(c, c.body, c.white, 0.4, 0.88, 0.2)
    c.add(sphere((0, -0.47, 0.6), 0.07, (1, 0.7, 1.3), c.black))


def raccoon(c):
    patches(c, c.black, (1.2, 0.3, 1.0))
    pair(c, lambda s: cone((s * 0.3, 0, 0.97), 0.13, 0.28, (0, s * 0.4, 0), c.body))
    c.add(sphere((0, 0.5, 0.28), 0.2, (0.8, 1.4, 0.8), c.dark))
    c.add(sphere((0, -0.47, 0.6), 0.04, (1, 0.7, 0.7), c.black))


def lion(c):
    mane = c.mat((0.7, 0.4, 0.1), 0.6)
    for k in range(12):
        a = k * math.pi / 6
        c.add(sphere((0.5 * math.cos(a), -0.12, 0.52 + 0.5 * math.sin(a)), 0.15, mat=mane))
    round_ears(c, c.body, c.pink, 0.3, 0.97, 0.1)
    c.add(sphere((0, -0.47, 0.6), 0.045, (1, 0.7, 0.8), c.black))


def mouse(c):
    round_ears(c, c.body, c.pink, 0.4, 0.88, 0.22)
    c.add(sphere((0, -0.47, 0.6), 0.04, (1, 0.7, 0.8), c.pink))
    c.add(cone((0, 0.5, 0.2), 0.04, 0.4, (-math.pi / 2.5, 0, 0), c.pink))


def dino(c):
    for z, y, r in ((1.03, 0.0, 0.1), (0.96, 0.2, 0.09), (0.82, 0.36, 0.08)):
        c.add(cone((0, y, z), r, 0.2, (-0.3, 0, 0), c.dark))
    tail(c, c.body)


def bee(c):
    for z in (0.34, 0.64):
        c.add(torus((0, 0, z), 0.48, 0.035, (0, 0, 0), c.black))
    pair(c, lambda s: sphere((s * 0.22, 0.3, 0.98), 0.2, (0.35, 1, 0.5), c.white, rot=(0, 0, s * 0.4)))
    for s in (-1, 1):
        c.add(cylinder((s * 0.12, 0, 1.08), 0.012, 0.18, (0, s * 0.3, 0), c.black))
        c.add(sphere((s * 0.18, 0, 1.18), 0.04, mat=c.black))


def ghost(c):
    c.add(sphere((0, -0.47, 0.5), 0.06, (1, 0.35, 1.4), c.black))


def unicorn(c):
    c.add(cone((0, -0.06, 1.18), 0.06, 0.36, (0, 0, 0), c.gold))
    mane = c.mat((1.0, 0.55, 0.8), 0.5)
    for y, z, r in ((0.12, 1.0, 0.14), (0.3, 0.92, 0.14), (0.42, 0.78, 0.13)):
        c.add(sphere((0, y, z), r, mat=mane))
    pair(c, lambda s: cone((s * 0.26, 0, 0.97), 0.08, 0.2, (0, s * 0.35, 0), c.body))


def dragon(c):
    horns(c, c.white)
    wings(c, c.dark, (0.1, 1, 1.2), 0.25, 0.3)
    tail(c)
    for z, y in ((0.98, 0.1), (0.85, 0.3), (0.6, 0.46)):
        c.add(cone((0, y, z), 0.06, 0.16, (-0.4, 0, 0), c.gold))


def alien(c):
    for s in (-1, 1):
        c.add(cylinder((s * 0.15, 0, 1.06), 0.012, 0.2, (0, s * 0.3, 0), c.dark))
        c.add(sphere((s * 0.22, 0, 1.17), 0.05, mat=c.pink))


def wizard(c):
    blue = c.mat((0.25, 0.3, 0.75), 0.5)
    c.add(cylinder((0, 0, 0.98), 0.3, 0.04, (0, 0, 0), blue))
    c.add(cone((0, 0, 1.22), 0.2, 0.5, (0.05, 0, 0), blue))
    c.add(sphere((0, -0.2, 1.1), 0.04, mat=c.gold))
    c.add(sphere((0, -0.38, 0.26), 0.22, (0.8, 0.4, 1.1), c.white))


def pirate(c):
    c.add(cylinder((0, 0, 1.0), 0.36, 0.06, (0, 0, 0), c.black))
    c.add(sphere((0, 0, 1.06), 0.26, (1, 1, 0.7), c.black))
    c.add(sphere((0, -0.25, 1.06), 0.05, (1, 0.5, 1), c.white))
    c.add(sphere((0.17, -0.45, 0.68), 0.13, (1, 0.3, 1.1), c.black))


def halo(c, z=1.25):
    c.add(torus((0, 0, z), 0.22, 0.025, (0, 0, 0), c.gold))


def crystal(c):
    ice = c.mat((0.7, 0.95, 1.0), 0.05)
    for x, z, h in ((0, 1.0, 0.3), (-0.2, 0.96, 0.22), (0.2, 0.96, 0.22)):
        c.add(cone((x, 0, z + h / 2), 0.09, h, (0, x, 0), ice, verts=6))


def phoenix(c):
    flame = c.mat((1.0, 0.75, 0.1), 0.4)
    for x, h in ((0, 0.4), (-0.12, 0.3), (0.12, 0.3)):
        c.add(cone((x, 0, 1.0 + h / 2), 0.08, h, (0, x * 2, 0), flame))
    wings(c, flame, (0.1, 1, 1.3), 0.25, 0.25)
    for x in (-0.12, 0, 0.12):
        c.add(cone((x, 0.52, 0.25), 0.05, 0.3, (-math.pi / 2.5, x, 0), flame))


def king(c):
    c.add(cylinder((0, 0, 1.0), 0.26, 0.1, (0, 0, 0), c.gold))
    gems = [c.mat(g, 0.1) for g in ((0.9, 0.1, 0.2), (0.2, 0.5, 1.0), (0.2, 0.85, 0.4), (0.7, 0.3, 0.9), (1, 0.6, 0.1))]
    for k in range(5):
        a = k * 2 * math.pi / 5
        x, y = 0.22 * math.cos(a), 0.22 * math.sin(a)
        c.add(cone((x, y, 1.15), 0.06, 0.2, (0, 0, 0), c.gold))
        c.add(sphere((x, y, 1.27), 0.04, mat=gems[k]))
    c.add(sphere((0, 0.42, 0.5), 0.55, (1, 0.14, 1.0), c.red))


def angel(c):
    halo(c)
    wings(c, c.white, (0.12, 1, 1.4), 0.3, 0.25)


def cosmic(c):
    star = c.mat((1.0, 0.95, 0.7), 0.2, 0.5)
    for x, z in ((-0.3, 0.3), (0.35, 0.38), (-0.12, 0.2), (0.15, 0.82), (-0.35, 0.78), (0.05, 0.28), (0.4, 0.62), (-0.42, 0.55)):
        c.add(sphere((x, -0.42, z), 0.03, mat=star))
    c.add(torus((0, 0, 0.52), 0.72, 0.02, (0.25, 0, 0.1), c.gold))
    halo(c, 1.22)
    pair(c, lambda s: sphere((s * 0.4, -0.3, 1.0), 0.05, mat=star))


def golden(c):
    antenna(c, c.white)
    halo(c)


FEATURES = {
    "sprout": sprout, "cat": cat_ears, "bear": bear_ears, "antenna": antenna, "imp": lambda c: (horns(c), wings(c), tail(c)),
    "pig": pig, "bunny": bunny, "frog": frog, "chick": lambda c: (beak(c, c.mat((1.0, 0.6, 0.15))), tuft(c)),
    "fox": fox, "panda": panda, "penguin": penguin, "owl": owl, "koala": koala, "raccoon": raccoon, "lion": lion,
    "mouse": mouse, "dino": dino, "bee": bee, "ghost": ghost, "unicorn": unicorn, "dragon": dragon, "alien": alien,
    "wizard": wizard, "pirate": pirate, "golden": golden, "crystal": crystal, "phoenix": phoenix, "king": king,
    "angel": angel, "cosmic": cosmic,
}

SPECS = {
    "blob": ((0.40, 0.73, 0.42), {}),
    "cat": ((1.00, 0.65, 0.15), {}),
    "bear": ((0.55, 0.43, 0.37), {}),
    "robot": ((0.47, 0.56, 0.61), {"feature": "antenna"}),
    "imp": ((0.56, 0.14, 0.67), {}),
    "piglet": ((0.96, 0.56, 0.69), {"feature": "pig", "smile": False}),
    "bunny": ((0.97, 0.95, 0.95), {}),
    "frog": ((0.55, 0.85, 0.3), {}),
    "chick": ((1.0, 0.88, 0.25), {"smile": False}),
    "fox": ((0.95, 0.45, 0.12), {}),
    "panda": ((0.97, 0.97, 0.97), {}),
    "penguin": ((0.18, 0.22, 0.38), {"smile": False}),
    "owl": ((0.62, 0.42, 0.25), {"smile": False}),
    "koala": ((0.62, 0.65, 0.7), {}),
    "raccoon": ((0.55, 0.57, 0.62), {}),
    "lion": ((0.98, 0.72, 0.25), {}),
    "mouse": ((0.82, 0.82, 0.86), {}),
    "dino": ((0.35, 0.72, 0.5), {}),
    "bee": ((1.0, 0.82, 0.1), {}),
    "ghost": ((0.93, 0.95, 1.0), {"smile": False}),
    "unicorn": ((0.96, 0.9, 1.0), {}),
    "dragon": ((0.85, 0.2, 0.22), {}),
    "alien": ((0.55, 0.85, 0.4), {}),
    "wizard": ((0.6, 0.45, 0.85), {}),
    "pirate": ((0.3, 0.5, 0.8), {}),
    "golden": ((1.0, 0.8, 0.25), {"rough": 0.2, "metal": 0.85}),
    "crystal": ((0.5, 0.82, 1.0), {"rough": 0.08}),
    "phoenix": ((0.95, 0.3, 0.1), {}),
    "king": ((0.3, 0.35, 0.8), {}),
    "angel": ((1.0, 0.97, 0.85), {}),
    "cosmic": ((0.2, 0.16, 0.5), {"rough": 0.2, "metal": 0.5}),
}


def character(kind, place=None):
    rgb, opts = SPECS[kind]
    c = Ctx(rgb, opts.get("rough", 0.28), opts.get("metal", 0.0))
    body_m, dark_m, white, black, pink = c.body, c.dark, c.white, c.black, c.pink
    c.add(sphere((0, 0, 0.52), 0.5, (1, 0.95, 0.92), body_m))
    arms = []
    for s in (-1, 1):
        c.add(sphere((s * 0.22, -0.1, 0.09), 0.15, (1.1, 1.5, 0.65), dark_m))
        c.add(sphere((s * 0.17, -0.38, 0.68), 0.12, (1, 0.55, 1.1), white))
        c.add(sphere((s * 0.17, -0.44, 0.68), 0.065, (1, 0.6, 1.1), black))
        c.add(sphere((s * 0.195, -0.49, 0.715), 0.022, (1, 1, 1), white))
        c.add(sphere((s * 0.3, -0.37, 0.53), 0.08, (1, 0.3, 0.7), pink))
        arms.append((s, sphere((s * 0.5, -0.02, 0.42), 0.13, (0.8, 0.9, 1.5), body_m, rot=(0, s * 0.45, 0))))
    if opts.get("smile", True):
        c.add(half_torus((0, -0.462, 0.56), 0.1, 0.02, black))
    FEATURES[opts.get("feature", kind if kind in FEATURES else "sprout")](c)
    medal = []
    if place:
        rgb = PLACES[place][0]
        strap = material("strap", (0.85, 0.12, 0.2), 0.5)
        disc = material("medal", rgb, 0.25, 0.8)
        edge = material("medal_edge", darker(rgb, 0.8), 0.3, 0.8)
        ink = material("medal_ink", (1.0, 0.97, 0.85), 0.5)
        medal.append(ribbon((-0.38, 0.46), (0, 0.3), strap))
        medal.append(ribbon((0.38, 0.46), (0, 0.3), strap))
        medal.append(cylinder((0, -0.495, 0.2), 0.12, 0.035, (math.pi / 2, 0, 0), disc))
        medal.append(cylinder((0, -0.515, 0.2), 0.085, 0.012, (math.pi / 2, 0, 0), edge))
        bpy.ops.object.text_add(rotation=(math.pi / 2, 0, 0))
        text = bpy.context.active_object
        text.data.body = str(place)
        text.data.extrude = 0.012
        text.data.size = 0.1
        text.data.align_x = "CENTER"
        text.data.align_y = "CENTER"
        bpy.ops.object.convert(target="MESH")
        text.location = (0, -0.53, 0.2)
        medal.append(finish(text, ink, smooth=False))
    return c.fixed, arms, medal


def laurel(cz, radius, mat):
    for s in (-1, 1):
        for k in range(10):
            phi = -1.2 + k * 0.27
            for off, tilt in ((0.0, 0.5), (0.05, -0.5)):
                r = radius + off * radius * 3
                x = s * r * math.cos(phi)
                z = cz + r * math.sin(phi)
                tx, tz = -s * math.sin(phi), math.cos(phi)
                angle = -math.atan2(tz, tx) + tilt * s * 0.6
                y = -math.sqrt(max(PODIUM_R**2 - x * x, 0.01)) - 0.004
                sphere((x, y, z), radius * 0.2, (1.6, 0.35, 0.7), mat, rot=(0, angle, 0), seg=16)


def podium_block(place):
    rgb, h = PLACES[place]
    metal = material("block", rgb, 0.3, 0.7)
    cap = material("cap", lighter(rgb), 0.22, 0.7)
    ink = material("ink", darker(rgb, 0.6), 0.4, 0.6)
    cylinder((0, 0, -h / 2), PODIUM_R, h, (0, 0, 0), metal, verts=64)
    cylinder((0, 0, -0.008), PODIUM_R + 0.01, 0.02, (0, 0, 0), cap, verts=64)
    cz = -h / 2
    laurel(cz, h * 0.36, ink)
    bpy.ops.object.text_add(rotation=(math.pi / 2, 0, 0))
    text = bpy.context.active_object
    text.data.body = str(place)
    text.data.extrude = 0.03
    text.data.size = h * 0.42
    text.data.align_x = "CENTER"
    text.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    text.location = (0, -PODIUM_R - 0.005, cz)
    finish(text, ink, smooth=False)


def pads():
    for x in (-PAD_SIDE, PAD_SIDE):
        for z in (PAD_BOTTOM, PAD_TOP):
            box((x, 0, z), (0.002, 0.002, 0.002), None)


def build_podium(kind, place):
    reset()
    fixed, arms, medal = character(kind, place)
    holder = pivot("Bob", (0, 0, 0))
    for obj in fixed:
        adopt(obj, holder)
    sway = pivot("Medal", (0, -0.4, 0.5))
    adopt(sway, holder)
    for obj in medal:
        adopt(obj, sway)
    arm_pivots = []
    for s, arm in arms:
        p = pivot("Arm", (s * 0.46, -0.02, 0.56))
        adopt(p, holder)
        adopt(arm, p)
        arm_pivots.append((s, p))
    frames = (1, 13, 25, 37, 49)
    bounce = {1: 0.14, 2: 0.07, 3: 0.05}[place]
    for i, f in enumerate(frames):
        high = i % 2 == 1
        keyframe(holder, f, loc_z=bounce if high else 0, rot_z=(0, 0.06, 0, -0.06, 0)[i])
        keyframe(sway, f, rot_x=(0, 0.12, 0, -0.12, 0)[i])
        for s, p in arm_pivots:
            if place == 1:
                angle = -s * (2.9 if high else 2.3)
            elif place == 2:
                angle = -(2.5 if high else 1.9) if s == 1 else 0.2
            else:
                angle = -s * (0.55 if high == (s == 1) else 0.2)
            keyframe(p, f, rot_y=angle)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 49
    bpy.context.scene.render.fps = 24
    podium_block(place)
    pads()
    export(os.path.join(MODELS, f"podium{place}_{kind}.glb"))


def dome(loc, radius, length, mat, squash=0.85):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=length, location=(0, 0, 0))
    obj = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(
        bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_inner=True
    )
    bm.to_mesh(obj.data)
    bm.free()
    obj.scale = (squash, 1, 1)
    obj.rotation_euler = (0, math.pi / 2, 0)
    obj.location = loc
    return finish(obj, mat)


CRATE_SCALE = 1.3


def glow_material(rgb, strength):
    mat = material("glow", rgb, 0.4)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (*linear(rgb), 1)
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert("scale", frame=frame)


def hero_track():
    tau = 2 * math.pi
    track = [
        (1, 0, 0.2, 0, 0, 0.5, 0.5, 0.5),
        (46, 0, 0.2, 0, 0, 0.5, 0.5, 0.5),
        (56, 0, 0.8, 0, 0, 0.52, 0.52, 0.52),
        (60, 0, 0.91, 0, -0.25, 0.55, 0.55, 0.5),
        (64, 0, 0.95, 0, 0.25, 0.5, 0.55, 0.58),
        (68, 0, 0.97, 0, -0.2, 0.56, 0.56, 0.56),
        (74, -0.1, 1.05, 0.25, 0, 0.58, 0.58, 0.58),
        (80, -0.55, 1.2, 0.55, 0, 0.6, 0.6, 0.6),
        (86, -0.8, 1.17, 0, 0, 0.64, 0.64, 0.5),
        (92, -1.1, 1.8, 1.7, 0, 0.78, 0.78, 0.86),
        (98, -1.35, 1.8, 3.6, 0, 0.9, 0.9, 0.9),
        (104, -1.6, 0.42, tau, 0, 1.15, 1.15, 0.8),
        (108, -1.6, 0.58, tau, 0, 0.95, 0.95, 1.1),
        (112, -1.6, 0.5, tau, 0, 1, 1, 1),
        (118, -1.6, 0.95, tau, 0.25, 1, 1, 1),
        (124, -1.6, 0.45, tau, 0, 1.1, 1.1, 0.88),
        (130, -1.6, 0.5, tau, 0, 1, 1, 1),
    ]
    for k in range(16):
        f = 140 + k * 24
        track.append((f, -1.6, 0.5, tau, 0.06 if k % 2 else -0.06, 1, 1, 1))
        track.append((f + 12, -1.6, 0.58, tau, 0, 1.02, 1.02, 1.02))
    track.append((700, -1.6, 0.5, tau, 0, 1, 1, 1))
    return track


def hero(kind):
    fixed, arms, _ = character(kind)
    holder = pivot("Hero", (0, 0, 0.5))
    for obj in fixed:
        adopt(obj, holder)
    arm_pivots = []
    for s, arm in arms:
        p = pivot("Arm", (s * 0.46, -0.02, 0.56))
        adopt(p, holder)
        adopt(arm, p)
        arm_pivots.append((s, p))
    for f, y, z, rx, rz, sx, sy, sz in hero_track():
        key(holder, f, loc=(0, y, z), rot=(rx, 0, rz), scale=(sx, sy, sz))
    for s, p in arm_pivots:
        keyframe(p, 1, rot_y=0)
        keyframe(p, 88, rot_y=0)
        keyframe(p, 92, rot_y=-s * 2.6)
        keyframe(p, 104, rot_y=-s * 2.4)
        for k in range(24):
            keyframe(p, 116 + k * 12, rot_y=-s * (2.9 if k % 2 else 2.3))
        keyframe(p, 700, rot_y=-s * 2.3)


HERE = os.path.dirname(os.path.abspath(__file__))


def light_material(name, file, strength):
    mat = material(name, (1, 1, 1), 1.0)
    mat.surface_render_method = "BLENDED"
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, file))
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def sprite(loc, w, h, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.active_object
    obj.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return obj


def wood_material(name, rough=0.8):
    mat = material(name, (1, 1, 1), rough)
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wood.png"))
    mat.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    return mat


COIN_SPOTS = (
    (-0.3, 0.05, 0.4), (0.25, -0.1, -0.5), (0.05, 0.25, 0.2), (-0.12, -0.25, -0.3), (0.32, 0.2, 0.6),
    (-0.32, -0.15, 0.5), (0.12, -0.3, -0.2), (-0.05, 0.05, 0.1), (0.38, -0.2, 0.3), (-0.2, 0.3, -0.4),
)


def build_crate(gold, path, kind=None):
    reset()
    hold = 700 if kind else 66
    if gold:
        wood = material("body", (0.92, 0.64, 0.14), 0.3, 0.9)
        lid = material("lid", (0.97, 0.72, 0.2), 0.28, 0.9)
        trim = material("trim", (0.52, 0.28, 0.05), 0.4, 0.7)
        rivet = material("rivet", (1.0, 0.86, 0.4), 0.2, 1.0)
    else:
        wood = wood_material("body")
        lid = wood_material("lid")
        trim = material("trim", (0.13, 0.13, 0.15), 0.4, 0.8)
        rivet = material("rivet", (1.0, 0.78, 0.25), 0.25, 1.0)
    light = (1.0, 0.8, 0.28)
    groove = material("groove", (0.1, 0.055, 0.02), 0.9)
    plate = material("plate", (0.95, 0.72, 0.2), 0.28, 1.0)
    dark = material("dark", (0.04, 0.04, 0.05), 0.4)
    gem = material("gem", (0.65, 0.2, 0.95), 0.1)
    coin = material("coin", (1.0, 0.78, 0.18), 0.22, 1.0)
    coin_lit = glow_material((1.0, 0.7, 0.1), 0.8)
    pile = glow_material((0.9, 0.5, 0.05), 0.3)
    top = glow_material((1.0, 0.55, 0.05), 0.6)
    rays_mat = light_material("rays", "rays.png", 2.5)
    glow_mat = light_material("glow_soft", "glow.png", 2.5)
    halo_mat = light_material("halo", "glow.png", 1.2)

    parts = [box((0, 0, 0.34), (1, 1, 0.68), wood, 0.05)]
    for sx in (-1, 1):
        parts.append(box((sx * 0.31, 0, 0.34), (0.11, 1.05, 0.7), trim, 0.015))
        for sy in (-1, 1):
            parts.append(box((sx * 0.49, sy * 0.49, 0.34), (0.11, 0.11, 0.72), plate, 0.02))
        for z in (0.14, 0.54):
            parts.append(sphere((sx * 0.31, -0.535, z), 0.032, (1, 0.6, 1), rivet, seg=10))
    parts.append(box((0, 0, 0.07), (1.05, 1.05, 0.1), trim, 0.02))
    parts.append(box((0, -0.5, 0.67), (1.04, 0.06, 0.05), trim, 0.01))
    for x in (-0.12, 0.12):
        parts.append(box((x, -0.503, 0.34), (0.012, 0.01, 0.62), groove))
    for y in (-0.17, 0.17):
        parts.append(box((0.503, y, 0.34), (0.01, 0.012, 0.62), groove))
        parts.append(box((-0.503, y, 0.34), (0.01, 0.012, 0.62), groove))
    parts.append(box((0, 0, 0.69), (0.94, 0.94, 0.02), top))
    parts.append(sphere((0, 0, 0.68), 0.5, (0.92, 0.92, 0.5), pile))
    for x, y, tilt in COIN_SPOTS:
        parts.append(cylinder((x, y, 0.86 - (abs(x) + abs(y)) * 0.12), 0.1, 0.035, (tilt, tilt * 0.6, 0), coin_lit))
    for x, y in ((-0.2, 0.1), (0.15, 0.18), (0.0, -0.18), (0.3, -0.05)):
        parts.append(cylinder((x, y, 0.93), 0.09, 0.035, (0.3 * x, 0.4, 0), coin))
    for x, y, c in ((0.0, -0.05, (0.9, 0.15, 0.3)), (-0.3, -0.15, (0.2, 0.55, 1.0)), (0.32, 0.05, (0.3, 0.85, 0.45))):
        parts.append(cone((x, y, 0.95), 0.09, 0.12, (0, 0, 0), material("g", c, 0.1), r2=0.04, verts=6))

    clasp = [
        box((0, -0.53, 0.5), (0.24, 0.05, 0.36), plate, 0.02),
        cylinder((0, -0.562, 0.54), 0.03, 0.02, (math.pi / 2, 0, 0), dark),
        box((0, -0.562, 0.46), (0.025, 0.02, 0.09), dark),
    ]

    lid_parts = [dome((0, 0, 0.73), 0.55, 1.08, lid), box((0, 0, 0.745), (1.08, 1.08, 0.05), lid, 0.02)]
    for x in (-0.33, 0.33):
        lid_parts.append(dome((x, 0, 0.73), 0.575, 0.12, trim))
        lid_parts.append(sphere((x, -0.6, 0.86), 0.032, (1, 0.6, 1), rivet, seg=10))
    lid_parts.append(box((0, -0.55, 0.79), (0.2, 0.08, 0.16), plate, 0.02))
    if gold:
        for x in (-0.15, 0.0, 0.15):
            lid_parts.append(sphere((x, -0.36, 0.99 - abs(x) * 0.4), 0.06, (1, 1, 1), gem, seg=12))

    fan_a = pivot("FanA", (0, -0.1, 0.8))
    fan_b = pivot("FanB", (0, -0.05, 0.8))
    ray_a = sprite((0, -0.1, 1.7), 2.3, 1.8, rays_mat)
    ray_b = sprite((0, -0.05, 1.6), 1.9, 1.6, rays_mat)
    core = sprite((0, -0.12, 0.95), 1.5, 1.2, glow_mat)
    halo = sprite((0, 0.3, 1.15), 3.2, 2.8, halo_mat)
    leak = sprite((0, -0.56, 0.74), 1.3, 0.3, glow_mat)
    flyers = [cylinder((x, y, 0.9), 0.09, 0.03, (tilt, 0, 0), coin) for x, y, tilt in COIN_SPOTS[:8]]

    holder = pivot("Shake", (0, 0, 0))
    for obj in parts + [core, halo, leak] + flyers:
        adopt(obj, holder)
    for fan, ray in ((fan_a, ray_a), (fan_b, ray_b)):
        adopt(fan, holder)
        adopt(ray, fan)
    pop = pivot("Clasp", (0, -0.53, 0.5))
    adopt(pop, holder)
    for obj in clasp:
        adopt(obj, pop)
    hinge = pivot("Lid", (0, 0.54, 0.73))
    adopt(hinge, holder)
    for obj in lid_parts:
        adopt(obj, hinge)
    holder.scale = (CRATE_SCALE, CRATE_SCALE, CRATE_SCALE)

    shake = (
        (1, 0, 0, 0), (4, 0.03, 0.05, 0.03), (8, 0, -0.06, -0.03), (12, 0.04, 0.07, 0.04),
        (16, 0, -0.08, -0.04), (20, 0.06, 0.09, 0.05), (24, 0, -0.1, -0.05), (28, 0.08, 0.11, 0.06),
        (31, 0, -0.1, -0.05), (34, 0, 0, 0), (hold, 0, 0, 0),
    )
    for f, z, rz, ry in shake:
        keyframe(holder, f, loc_z=z, rot_z=rz, rot_y=ry)
    rattle = ((1, 0), (10, 0.03), (14, 0), (20, 0.05), (24, 0), (30, 0.07), (33, 0.01), (36, 0.05), (44, -2.1), (50, -1.85), (54, -1.95), (hold, -1.95))
    for f, angle in rattle:
        keyframe(hinge, f, rot_x=angle)
    for f, size in ((1, 0.01), (8, 0.4), (20, 0.8), (34, 1), (37, 0.01), (hold, 0.01)):
        key(leak, f, scale=(size, size, 1))
    for f, y, z, rx, sc in ((1, 0, 0, 0, 1), (33, 0, 0, 0, 1), (37, -0.2, 0.35, -0.9, 1), (42, -0.35, 0.1, -1.6, 0.5), (46, -0.4, -0.2, -2.2, 0.01), (hold, -0.4, -0.2, -2.2, 0.01)):
        key(pop, f, loc=(0, y, z), rot=(rx, 0, 0), scale=(sc, sc, sc))
    key(core, 1, scale=(0.01, 0.01, 0.01))
    key(core, 37, scale=(0.01, 0.01, 0.01))
    key(core, 41, scale=(1.4, 1.4, 1.4))
    key(core, 56, scale=(1, 1, 1))
    for k in range(60, hold, 24):
        key(core, k, scale=(0.9, 0.9, 0.9))
        key(core, k + 12, scale=(1.05, 1.05, 1.05))
    key(halo, 1, scale=(0.01, 0.01, 0.01))
    key(halo, 38, scale=(0.01, 0.01, 0.01))
    key(halo, 60, scale=(1, 1, 1))
    key(halo, hold, scale=(1, 1, 1))
    for fan, amp, grow in ((fan_a, 0.06, 56), (fan_b, -0.05, 62)):
        key(fan, 1, rot=(0, 0, 0), scale=(0.01, 0.01, 0.01))
        key(fan, 38, rot=(0, 0, 0), scale=(0.01, 0.01, 0.01))
        key(fan, grow, rot=(0, amp, 0), scale=(1, 1, 1))
        for k in range(grow + 36, hold, 72):
            key(fan, k, rot=(0, -amp, 0), scale=(1, 1, 1))
            key(fan, k + 36, rot=(0, amp, 0), scale=(1, 1, 1))
    for i, c in enumerate(flyers):
        x, y, _ = COIN_SPOTS[i]
        t0 = 38 + i
        peak = 0.9 + 0.7 + (i % 3) * 0.25
        key(c, 1, loc=(x, y, 0.9), scale=(0.01, 0.01, 0.01))
        key(c, t0, loc=(x, y, 0.9), rot=(0, 0, 0), scale=(0.01, 0.01, 0.01))
        key(c, t0 + 2, loc=(x, y, 0.95), rot=(0, 0, 0), scale=(1, 1, 1))
        key(c, t0 + 10, loc=(x * 1.8, y * 1.8, peak), rot=(3 + i, 2, 1), scale=(1, 1, 1))
        key(c, t0 + 22, loc=(x * 2.4, y * 2.4, 0.95), rot=(7 + i, 5, 2), scale=(1, 1, 1))
        key(c, t0 + 24, loc=(x * 2.4, y * 2.4, 0.95), scale=(0.01, 0.01, 0.01))
        key(c, hold, loc=(x * 2.4, y * 2.4, 0.95), scale=(0.01, 0.01, 0.01))
    if kind:
        hero(kind)
        for z in (-0.05, 2.45):
            box((0.95, -1.7, z), (0.002, 0.002, 0.002), None)
            box((-0.95, -1.7, z), (0.002, 0.002, 0.002), None)
    for z in (-0.05, 2.45):
        box((0.95, 0, z), (0.002, 0.002, 0.002), None)
        box((-0.95, 0, z), (0.002, 0.002, 0.002), None)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = hold
    bpy.context.scene.render.fps = 24
    export(path)


def build_thumbnail(kind, path):
    reset()
    character(kind)
    render(path)


os.makedirs(MODELS, exist_ok=True)
os.makedirs(CHARACTERS, exist_ok=True)
for kind in SPECS:
    for place in PLACES:
        build_podium(kind, place)
    build_thumbnail(kind, os.path.join(CHARACTERS, f"{kind}.png"))
    for gold in (False, True):
        build_crate(gold, os.path.join(MODELS, f"hatch_{kind}_{'gold' if gold else 'wood'}.glb"), kind)
print("models done")
