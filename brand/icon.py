"""Renders the Expulsion icons: a circuit-trace E on a gold-ringed coin (avatars) and on a chip (app icons, favicon).

    py -I -X utf8 brand/icon.py

Writes PNGs at every size in SIZES and a multi-size favicon.ico to assets/icon/. Needs Pillow.
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "icon")
SIZES = (16, 32, 48, 64, 128, 256, 512, 1024)
FAVICON_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]

SS = 4
N = 512 * SS
GOLD_TOP, GOLD_BOT = (255, 214, 82), (236, 168, 24)
DARK, DARK_2 = (18, 18, 18), (30, 30, 30)
CHIP_TOP, CHIP_BOT = (40, 40, 42), (28, 28, 30)

# The E as one trace: top pad, left along the top, 45-degree bend, down the spine, bend, out to the bottom pad.
# The middle trace branches off the spine and ends in its own pad.
E_MAIN = [(340, 140), (200, 140), (170, 170), (170, 342), (200, 372), (340, 372)]
E_MID = [(170, 256), (296, 256)]
E_PADS = [(340, 140), (340, 372), (300, 256)]
E_CENTER = (260, 256)

# Faint traces on the coin's board, routed around the E from the edges inward.
BG_TRACES = [
    [(-10, 214), (84, 214), (112, 242), (112, 300)],
    [(-10, 336), (62, 336), (90, 364)],
    [(522, 176), (432, 176), (406, 202), (406, 262)],
    [(522, 318), (420, 318)],
    [(196, -10), (196, 54), (222, 80), (300, 80)],
    [(318, 522), (318, 460), (292, 434), (226, 434)],
    [(522, 420), (470, 420), (440, 450), (440, 522)],
]


def s(v):
    return round(v * SS)


def gradient(top, bottom, y0=0, y1=512):
    g = Image.new("RGBA", (N, N))
    d = ImageDraw.Draw(g)
    for y in range(N):
        t = min(max((y / SS - y0) / (y1 - y0), 0), 1)
        d.line([(0, y), (N, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g


def gold(y0=0, y1=512):
    return gradient(GOLD_TOP, GOLD_BOT, y0, y1)


def blank():
    return Image.new("L", (N, N), 0)


def trace(d, points, width, fill=255):
    pts = [(s(x), s(y)) for x, y in points]
    d.line(pts, fill=fill, width=s(width), joint="curve")
    r = s(width) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def pad(d, x, y, r, hole, fill=255):
    d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=fill)
    d.ellipse([s(x - hole), s(y - hole), s(x + hole), s(y + hole)], fill=0)


def mark_mask(scale):
    m = blank()
    d = ImageDraw.Draw(m)

    def p(pt):
        return (256 + (pt[0] - E_CENTER[0]) * scale, 256 + (pt[1] - E_CENTER[1]) * scale)

    trace(d, [p(q) for q in E_MAIN], 34 * scale)
    trace(d, [p(q) for q in E_MID], 34 * scale)
    for q in E_PADS:
        pad(d, *p(q), 30 * scale, 12 * scale)
    return m


def circle_mask(r):
    m = blank()
    ImageDraw.Draw(m).ellipse([s(256 - r), s(256 - r), s(256 + r), s(256 + r)], fill=255)
    return m


def background_mask(alpha, clip):
    m = blank()
    d = ImageDraw.Draw(m)
    for t in BG_TRACES:
        trace(d, t, 9, alpha)
        pad(d, *t[-1], 11, 4.5, alpha)
    return Image.composite(m, blank(), clip)


def coin():
    """Dark board in a gold ring, faint traces behind the E. Round, for avatars."""
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    img.paste(gold(), (0, 0), circle_mask(252))
    img.paste(gradient(DARK_2, DARK), (0, 0), circle_mask(230))
    img.paste(gold(), (0, 0), background_mask(46, circle_mask(222)))
    img.paste(gold(110, 400), (0, 0), mark_mask(0.98))
    return img


def chip():
    """The E on a chip with four pins a side, on a rounded dark tile. Square, for app icons and the favicon."""
    lo, hi, pin_w, inset = 104, 408, 30, 48
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    tile = blank()
    ImageDraw.Draw(tile).rounded_rectangle([0, 0, N - 1, N - 1], s(112), fill=255)
    img.paste(gradient(DARK, DARK_2), (0, 0), tile)
    pins = blank()
    d = ImageDraw.Draw(pins)
    step, h = (hi - lo) / 5, pin_w / 2
    for i in range(1, 5):
        c = lo + step * i
        for box in ([c - h, inset, c + h, lo + 10], [c - h, hi - 10, c + h, 512 - inset],
                    [inset, c - h, lo + 10, c + h], [hi - 10, c - h, 512 - inset, c + h]):
            d.rounded_rectangle([s(v) for v in box], s(h * 0.45), fill=255)
    img.paste(gold(), (0, 0), pins)
    body = blank()
    ImageDraw.Draw(body).rounded_rectangle([s(lo), s(lo), s(hi), s(hi)], s(28), fill=255)
    img.paste(gradient(CHIP_TOP, CHIP_BOT, lo, hi), (0, 0), body)
    edge = blank()
    ImageDraw.Draw(edge).rounded_rectangle([s(lo), s(lo), s(hi), s(hi)], s(28), outline=120, width=s(4))
    img.paste(gold(), (0, 0), edge)
    img.paste(gold(lo + 30, hi - 30), (0, 0), mark_mask(0.9))
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, make in (("coin", coin), ("chip", chip)):
        master = make()
        for size in SIZES:
            master.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f"expulsion-{name}-{size}.png"))
        if name == "chip":
            master.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, "favicon.ico"), sizes=FAVICON_SIZES)
        print("rendered", name)
