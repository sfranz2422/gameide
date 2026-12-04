#!/usr/bin/env python3
"""
Cuts the teacher's Gemini pictures (raw/01 … raw/09, PROMPTS.md) into art/ for the build:

    zone_<key>.png   1-8, each fitted to one screen (1280 × 720), and the seams between
                     neighbours eased: Gemini can't match one picture's top to the next one's
                     bottom, so the last SEAM rows of each fade into the colours they meet.
    pip_0..3.png     9, the goat's four poses: magenta keyed out, cut apart by the gaps
                     between them, and each fitted into 160 × 200, feet on the bottom.

    python3 showcase/thinair/cut_sheets.py
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW, ART = HERE / "raw", HERE / "art"
RULES = {}
exec((HERE / "game" / "_1rules.py").read_text(), RULES)
ZONES, VIEW_W, VIEW_H = RULES["ZONES"], RULES["VIEW_W"], RULES["VIEW_H"]
SEAM = 90                    # rows faded at each meeting of two zones
PIP = (160, 200)


def raw(n):
    for ext in ("png", "jpeg", "jpg", "webp"):
        p = RAW / f"{n:02d}.{ext}"
        if p.exists():
            return Image.open(p).convert("RGBA")
    return None


def cover(im, w, h):
    """Scaled to cover w × h, the middle kept."""
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def row_colours(im, y):
    px = im.load()
    return [px[x, y] for x in range(im.width)]


def ease_seams(zones):
    """Each meeting of zone i (below) and zone i + 1 (above): the meeting colour is the
    average of the two edges, column by column (blurred along the row), and both pictures
    fade toward it over SEAM rows, so the climb never shows a line."""
    for low, high in zip(zones, zones[1:]):
        a = row_colours(low, 0)
        b = row_colours(high, VIEW_H - 1)
        meet = [tuple((a[x][c] + b[x][c]) // 2 for c in range(4)) for x in range(VIEW_W)]
        k = 40                    # soften the meeting row itself
        soft = []
        for x in range(VIEW_W):
            span = meet[max(0, x - k): x + k + 1]
            soft.append(tuple(sum(p[c] for p in span) // len(span) for c in range(4)))
        for im, rows in ((low, range(SEAM)), (high, range(VIEW_H - 1, VIEW_H - 1 - SEAM, -1))):
            px = im.load()
            for i, y in enumerate(rows):
                t = (1 - i / SEAM) ** 2           # all the meeting colour at the edge, none SEAM rows in
                for x in range(VIEW_W):
                    p, m = px[x, y], soft[x]
                    px[x, y] = tuple(round(p[c] + (m[c] - p[c]) * t) for c in range(4))
    return zones


def key_magenta(im):
    """Magenta (and the pinkish fringe Gemini leaves round drawings) becomes see-through."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > 150 and b > 150 and g < 110 and abs(r - b) < 80:
                px[x, y] = (0, 0, 0, 0)
            elif r > 170 and b > 150 and g < 150 and r - g > 60 and b - g > 60:
                px[x, y] = (r, g, b, 90)          # fringe: mostly gone
    return im


def split_by_gaps(im, want):
    """The drawings in a row, cut where whole columns are empty; the `want` widest."""
    alpha = im.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    w, h = im.size
    cols = [alpha.crop((x, 0, x + 1, h)).getbbox() is not None for x in range(w)]
    runs, start = [], None
    for x, on in enumerate(cols + [False]):
        if on and start is None:
            start = x
        elif not on and start is not None:
            runs.append((start, x))
            start = None
    runs = sorted(sorted(runs, key=lambda r: r[1] - r[0], reverse=True)[:want])
    out = []
    for x0, x1 in runs:
        piece = im.crop((x0, 0, x1, h))
        out.append(piece.crop(piece.getbbox()))
    return out


def fit_feet(piece, size):
    """Into size, as big as fits, middle bottom."""
    w, h = size
    k = min((w - 8) / piece.width, (h - 4) / piece.height)
    p = piece.resize((max(1, round(piece.width * k)), max(1, round(piece.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", size)
    out.alpha_composite(p, ((w - p.width) // 2, h - p.height))
    return out


def main():
    ART.mkdir(exist_ok=True)
    zones, keys = [], []
    for i, (key, _) in enumerate(ZONES):
        im = raw(i + 1)
        if im is None:
            break                    # zones are eased as a run from the meadow up
        zones.append(cover(im, VIEW_W, VIEW_H))
        keys.append(key)
    for key, im in zip(keys, ease_seams(zones)):
        im.save(ART / f"zone_{key}.png")
        print("  zone", key)
    sheet = raw(len(ZONES) + 1)
    if sheet is not None:
        poses = split_by_gaps(key_magenta(sheet), 4)
        for i, p in enumerate(poses):
            fit_feet(p, PIP).save(ART / f"pip_{i}.png")
        print(f"  pip: {len(poses)} poses")


if __name__ == "__main__":
    sys.exit(main())
