import math
import os
import random

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def glow(size=256):
    img = Image.new("RGBA", (size, size))
    px = img.load()
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            r = min(1.0, math.hypot(x - c, y - c) / c)
            a = (1 - r) ** 2.2
            mix = min(1.0, r * 1.4)
            color = (255, int(236 - 66 * mix), int(170 - 130 * mix))
            px[x, y] = (*color, int(255 * a))
    img.save(os.path.join(HERE, "glow.png"))


def rays(size=512):
    random.seed(11)
    centers = [math.radians(40 + i * 12.5 + random.uniform(-3, 3)) for i in range(9)]
    widths = [math.radians(random.uniform(1.6, 4.2)) for _ in centers]
    amps = [random.uniform(0.55, 1.0) for _ in centers]
    img = Image.new("RGBA", (size, size))
    px = img.load()
    ox, oy = size / 2, size - 1
    for y in range(size):
        for x in range(size):
            dx, dy = x - ox, oy - y
            if dy <= 0:
                px[x, y] = (255, 224, 140, 0)
                continue
            r = min(1.0, math.hypot(dx, dy) / (size - 1))
            ang = math.atan2(dy, dx)
            streak = sum(a * math.exp(-0.5 * ((ang - c) / w) ** 2) for c, w, a in zip(centers, widths, amps))
            fan = max(0.0, math.sin((ang - math.radians(25)) / math.radians(130) * math.pi))
            alpha = ((1 - r) ** 1.7) * min(1.0, 0.1 * fan + 0.9 * streak) * 0.9
            px[x, y] = (255, 228, 150, int(255 * max(0.0, min(1.0, alpha))))
    img.save(os.path.join(HERE, "rays.png"))


glow()
rays()
