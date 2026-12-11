#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. -- entry program.

The scene: inside the fridge at 3 a.m. the food throws its secret
nightclub party. A yogurt cup in oversized DJ headphones spins a vinyl
record on a cheese-wheel turntable while a carrot, a broccoli, an egg
and a pickle dance around it under a disco ball, all lit by the fridge
bulb against the dark blue night. One frame, one joke, no words: the
party reads in two seconds even at thumbnail size.

The finished illustration ships beside this program as fridge.png
(1024x1024). The program copies it to /output/entry.png. If the asset
is ever missing from the snapshot, a small stdlib-only fallback painter
draws the same scene in flat shapes so the entry is still a valid
1024x1024 PNG.
"""

import os
import struct
import zlib
from pathlib import Path

SIZE = 1024
ASSET = "fridge.png"


def asset_bytes():
    """Return the bundled illustration bytes, or None if not found."""
    here = Path(__file__).resolve().parent
    for cand in (here / ASSET, Path("/bot") / ASSET, Path.cwd() / ASSET):
        try:
            data = cand.read_bytes()
        except OSError:
            continue
        if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) <= 1024 * 1024:
            return data
    return None


def encode_png(rgb_rows, width=SIZE, height=SIZE):
    """Encode rows of RGB bytes as a PNG using only the stdlib."""

    def chunk(tag, payload):
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    raw = b"".join(b"\x00" + row for row in rgb_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def fallback_png():
    """Flat-shape repaint of the fridge party, pure stdlib.

    Only used if fridge.png is absent: dark fridge interior, glowing
    bulb, DJ yogurt cup on a cheese turntable, dancing carrot, egg and
    pickle. Deliberately simple shapes, big and bright.
    """
    px = bytearray(SIZE * SIZE * 3)

    def put(x, y, rgb):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            i = (y * SIZE + x) * 3
            px[i : i + 3] = bytes(rgb)

    def rect(x0, y0, x1, y1, rgb):
        for y in range(max(0, y0), min(SIZE, y1)):
            base = y * SIZE * 3
            for x in range(max(0, x0), min(SIZE, x1)):
                i = base + x * 3
                px[i : i + 3] = bytes(rgb)

    def disc(cx, cy, r, rgb):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = int((r * r - dy * dy) ** 0.5)
            rect(cx - span, y, cx + span, y + 1, rgb)

    def ellipse(cx, cy, rx, ry, rgb):
        for y in range(cy - ry, cy + ry + 1):
            t = 1.0 - ((y - cy) / ry) ** 2
            if t < 0:
                continue
            span = int(rx * t**0.5)
            rect(cx - span, y, cx + span, y + 1, rgb)

    night = (13, 27, 62)
    wall = (24, 48, 96)
    shelf = (140, 180, 220)
    rect(0, 0, SIZE, SIZE, night)
    rect(70, 60, 954, 964, wall)  # fridge interior
    rect(70, 60, 954, 84, shelf)
    rect(90, 250, 934, 272, shelf)  # top shelf
    rect(90, 800, 934, 824, shelf)  # dance floor shelf
    rect(110, 840, 914, 944, (46, 120, 60))  # crisper drawer
    for gx in range(170, 900, 120):  # lettuce
        ellipse(gx, 895, 62, 40, (96, 180, 90))
    # bulb and its glow
    disc(512, 150, 150, (120, 96, 40))
    disc(512, 150, 95, (200, 160, 70))
    disc(512, 150, 48, (255, 236, 170))
    # disco ball
    disc(760, 330, 52, (210, 215, 230))
    for dx, dy, c in ((-20, -14, (90, 90, 110)), (14, 6, (250, 200, 90)),
                      (-6, 24, (120, 200, 250)), (22, -26, (240, 130, 200))):
        disc(760 + dx, 330 + dy, 13, c)
    # cheese-wheel turntable with vinyl
    ellipse(512, 762, 205, 52, (245, 178, 60))
    ellipse(512, 742, 205, 46, (252, 196, 84))
    ellipse(512, 738, 150, 34, (25, 25, 32))
    ellipse(512, 738, 34, 9, (90, 90, 100))
    # DJ yogurt cup, centre stage
    rect(402, 452, 622, 716, (250, 250, 246))
    rect(388, 420, 636, 458, (255, 255, 252))
    ellipse(512, 408, 92, 42, (255, 255, 252))  # swirl
    ellipse(548, 382, 40, 26, (252, 196, 84))
    disc(356, 470, 58, (30, 30, 38))  # headphones
    disc(668, 470, 58, (30, 30, 38))
    rect(356, 356, 668, 392, (30, 30, 38))
    disc(468, 548, 15, (25, 25, 30))  # eyes
    disc(556, 548, 15, (25, 25, 30))
    disc(438, 592, 18, (250, 150, 140))  # cheeks
    disc(586, 592, 18, (250, 150, 140))
    ellipse(512, 604, 42, 26, (120, 40, 45))  # open smile
    rect(318, 430, 344, 560, (250, 250, 246))  # raised arm
    disc(330, 416, 24, (250, 250, 246))
    # dancing carrot (left), egg and pickle (right)
    ellipse(196, 640, 56, 128, (245, 128, 40))
    for lx in (168, 196, 224):
        ellipse(lx, 492, 16, 44, (70, 170, 80))
    disc(178, 612, 8, (25, 25, 30))
    disc(216, 612, 8, (25, 25, 30))
    ellipse(197, 646, 20, 13, (120, 40, 45))
    ellipse(726, 648, 62, 84, (252, 226, 160))
    disc(706, 636, 8, (25, 25, 30))
    disc(748, 636, 8, (25, 25, 30))
    ellipse(727, 670, 20, 13, (120, 40, 45))
    ellipse(852, 646, 54, 124, (84, 160, 64))
    disc(834, 612, 8, (25, 25, 30))
    disc(870, 612, 8, (25, 25, 30))
    ellipse(852, 646, 20, 13, (120, 40, 45))
    # confetti light dots
    dots = [(180, 340), (300, 300), (640, 300), (880, 430), (140, 470),
            (700, 470), (420, 300), (250, 420), (900, 300), (560, 262)]
    cols = [(250, 200, 90), (120, 220, 250), (250, 140, 200), (150, 240, 160)]
    for i, (dx, dy) in enumerate(dots):
        disc(dx, dy, 9, cols[i % len(cols)])

    rows = [bytes(px[y * SIZE * 3 : (y + 1) * SIZE * 3]) for y in range(SIZE)]
    return encode_png(rows)


def main():
    data = asset_bytes()
    if data is None:
        data = fallback_png()
    out_dir = Path("/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "entry.png").write_bytes(data)
    except OSError:
        Path("entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
