#!/usr/bin/env python3
"""
Cuts the teacher's Gemini pictures (raw/01 … raw/09, PROMPTS.md) into art/ for the build:

    zone_<key>.png   1-8, each fitted to one screen (1280 × 720), and the seams between
                     neighbours eased: Gemini can't match one picture's top to the next one's
                     bottom, so the last SEAM rows of each fade into the colours they meet.
    pip_0..3.png     9, the goat's four poses: magenta keyed out, cut apart by shape, and each fitted into 160 × 200, feet on the bottom.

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
SEAM = 140                   # rows faded at each meeting of two zones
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
    """The magenta background becomes see-through: magenta-ish pixels JOINED TO THE EDGE of
    the sheet (Pip's pink scarf and balloon are near enough magenta that keying by colour alone
    ate holes in them), with a soft fringe where the drawing meets it."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(im.convert("RGBA")).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dist = np.sqrt((r - 255) ** 2 + g ** 2 + (b - 255) ** 2)
    # the background, and the darker magenta ground shadow Gemini drew under each pose
    near = dist < 150
    labels, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))) - {0}
    back = np.isin(labels, list(edge)) | (dist < 60)    # pure magenta anywhere: between balloon strings
    # a pixel beside the background, still magenta-tinged, is a fringe: fade it by how magenta it is
    rim = ndimage.binary_dilation(back, iterations=2) & ~back & (dist < 220)
    alpha = np.where(back, 0, 255)
    alpha = np.where(rim, np.clip((dist - 150) / 70 * 255, 0, 255), alpha)
    a[..., 3] = alpha
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def no_shadow(piece, band=0.12):
    """The dark magenta shadow Gemini drew under each pose's feet: in the bottom `band` of the
    piece only, any magenta-tinted pixel goes. (Everywhere, the same test ate Pip's outlines.)"""
    import numpy as np
    a = np.asarray(piece).copy()
    r, g, b = (a[..., i].astype(np.int32) for i in range(3))
    lo, hi = np.minimum(r, b), np.maximum(r, b)
    hue = (g < 0.6 * lo) & (lo > 45) & (abs(r - b) < 0.35 * hi)
    rows = np.arange(a.shape[0])[:, None] >= a.shape[0] * (1 - band)
    a[..., 3] = np.where(hue & rows, 0, a[..., 3])
    out = Image.fromarray(a, "RGBA")
    return out.crop(out.getbbox())


def split_by_shapes(im, want):
    """The drawings, left to right: the `want` biggest shapes, each with the smaller pieces
    nearest it (a balloon whose string doesn't quite touch). Cutting at empty columns failed:
    Pip's balloons reach over the rocket's columns."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(im)
    solid = ndimage.binary_dilation(a[..., 3] > 40, iterations=3)
    labels, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, labels, range(1, n + 1))
    order = sorted(range(1, n + 1), key=lambda k: -sizes[k - 1])
    bodies = order[:want]
    boxes = {k: ndimage.find_objects((labels == k).astype(int))[0] for k in order if sizes[k - 1] > sizes[order[0] - 1] * 0.005}
    mid = lambda k: (boxes[k][1].start + boxes[k][1].stop) / 2
    groups = {k: [k] for k in bodies}
    for k in boxes:
        if k not in bodies:
            groups[min(bodies, key=lambda b: abs(mid(b) - mid(k)))].append(k)
    out = []
    for k in sorted(bodies, key=mid):
        keep = np.isin(labels, groups[k]) & (a[..., 3] > 0)
        piece = a.copy()
        piece[..., 3] = np.where(keep, a[..., 3], 0)
        p = Image.fromarray(piece, "RGBA")
        out.append(p.crop(p.getbbox()))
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
        poses = split_by_shapes(key_magenta(sheet), 4)
        for i, p in enumerate(poses):
            fit_feet(no_shadow(p), PIP).save(ART / f"pip_{i}.png")
        print(f"  pip: {len(poses)} poses")


if __name__ == "__main__":
    sys.exit(main())
