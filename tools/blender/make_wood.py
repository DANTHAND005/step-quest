import os
import random

from PIL import Image, ImageDraw, ImageFilter

SIZE = 512
PLANKS = 4
BASES = ((138, 84, 42), (124, 74, 36), (150, 93, 47), (131, 79, 39))

random.seed(7)
img = Image.new("RGB", (SIZE, SIZE))
draw = ImageDraw.Draw(img)
width = SIZE // PLANKS

for i in range(PLANKS):
    x0 = i * width
    base = BASES[i % len(BASES)]
    draw.rectangle((x0, 0, x0 + width, SIZE), fill=base)
    for _ in range(46):
        x = x0 + random.randint(6, width - 6)
        wobble = random.uniform(-3, 3)
        shade = random.choice((-34, -22, 18))
        color = tuple(max(0, min(255, c + shade)) for c in base)
        pts = [(x + wobble * (y / 90.0 % 2 - 1), y) for y in range(0, SIZE + 40, 40)]
        draw.line(pts, fill=color, width=random.choice((1, 1, 2)))
    for _ in range(random.randint(1, 2)):
        cx = x0 + random.randint(30, width - 30)
        cy = random.randint(60, SIZE - 60)
        for r, shade in ((22, -30), (14, -46), (7, -62)):
            color = tuple(max(0, c + shade) for c in base)
            draw.ellipse((cx - r * 0.7, cy - r * 1.4, cx + r * 0.7, cy + r * 1.4), outline=color, width=2)

img = img.filter(ImageFilter.GaussianBlur(0.8))
draw = ImageDraw.Draw(img)
for i in range(PLANKS):
    x0 = i * width
    draw.rectangle((x0, 0, x0 + 3, SIZE), fill=(36, 20, 9))
    draw.rectangle((x0 + 4, 0, x0 + 8, SIZE), fill=(176, 112, 60))
    draw.rectangle((x0 + width - 7, 0, x0 + width - 3, SIZE), fill=(88, 52, 24))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wood.png")
img.save(out)
