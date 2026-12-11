#!/usr/bin/env python3
"""
Cuts the teacher's Gemini pictures (raw/01.jpeg … 12.jpeg, in PROMPTS.md's order) into
art/, the names build.py looks for. Run it again whenever a raw picture changes:

    python3 showcase/adventure/cut_sheets.py

Pictures 13-18 are chapter two's and 19-23 chapter three's (PROMPTS.md), cut the same
ways when they're in raw/.

What came back (2026-12-10), and what that means here:
- Pictures 1-7 are two scenes each, split by a black gap near the middle (`halves`).
- 9, 10 and 11 are painted cards on magenta (each with its own backdrop, not cut-out
  figures), found by where the magenta isn't (`cards`). The game's tokens are round, 48
  pixels across: a whole body is too small to read there, so a token is a square about
  the face (`FACE`), and the heroes' tokens come from their portraits (9), not from
  their standing figures (11), which are kept as `extra_*` for the art library.
- 12 is seven tiles on a dark board, each with a black edge. A floor in the game is four
  squares to vary the ground: the four quarters of its tile. A wall square is the whole
  tile (a quarter of a gravestone or an arch doesn't read), the second frame mirrored.
"""
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
RAW, ART = HERE / "raw", HERE / "art"

SCENES = [("road", "inn"), ("square", "cottage"), ("cellar", "dawnhouse"), ("yard", "chapel"),
          ("tower", "crypt_door"), ("crypt_stair", "crypt_niche"), ("ossuary", "sexton")]
CLASSES = ["fighter", "rogue", "wizard", "cleric"]
MONSTERS = ["giant_rat", "zombie", "skeleton", "skeleton_archer", "shadow", "hollow_sexton"]
FLOORS = ["cellar", "grass", "flagstone"]
WALLS = ["brick", "grave", "crypt", "bones"]

# chapter two (pictures 13-18), cut when they're there
SCENES_TWO = [("forge", "mill"), ("marsh", "island"), ("folds", "wood"), ("kilns", "den")]
MONSTERS_TWO = ["giant_frog", "will_o_wisp", "wolf", "dire_wolf", "giant_spider"]
FLOORS_TWO = ["mud", "forest"]
WALLS_TWO = ["water", "stones", "trees"]

# chapter three (pictures 19-23), cut when they're there
SCENES_THREE = [("vale_road", "vale_village"), ("foundry", "foundry_hall"), ("bell_pit", "dawn")]
MONSTERS_THREE = ["specter", "animated_armor", "wight", "bellfounder"]
FLOORS_THREE = ["ash", "foundry"]
WALLS_THREE = ["ruins", "moulds"]

# Where a token's square is in its card, as shares of the card: (middle x, middle y, side).
FACE = {
    "fighter": (0.45, 0.30, 0.62), "rogue": (0.50, 0.30, 0.62), "wizard": (0.48, 0.32, 0.62),
    "cleric": (0.50, 0.30, 0.62),
    "giant_rat": (0.55, 0.47, 0.80), "zombie": (0.45, 0.22, 0.46), "skeleton": (0.50, 0.22, 0.46),
    "skeleton_archer": (0.50, 0.20, 0.46), "shadow": (0.50, 0.25, 0.50), "hollow_sexton": (0.50, 0.22, 0.46),
    # chapter two (picture 17), measured on its cards
    "giant_frog": (0.50, 0.42, 0.72), "will_o_wisp": (0.50, 0.48, 0.64), "wolf": (0.30, 0.31, 0.46),
    "dire_wolf": (0.68, 0.35, 0.50), "giant_spider": (0.50, 0.55, 0.78),
    # chapter three (picture 22, tall cards), measured on its cards
    "specter": (0.50, 0.19, 0.62), "animated_armor": (0.52, 0.17, 0.60), "wight": (0.50, 0.14, 0.60),
    "bellfounder": (0.46, 0.22, 0.56),
}


def raw(n):
    return Image.open(RAW / f"{n:02d}.jpeg").convert("RGB")


def have_raw(n):
    return (RAW / f"{n:02d}.jpeg").exists()


def save(im, name):
    ART.mkdir(exist_ok=True)
    im.save(ART / f"{name}.png")


def runs(flags, least):
    """[(start, end)] of the runs of True at least `least` long."""
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= least:
                out.append((start, i))
            start = None
    return out


def halves(im):
    """The two scenes either side of the dark gap nearest the middle."""
    g = im.convert("L")
    w, h = g.size
    dark = [sum(g.getpixel((x, y)) for y in range(0, h, 8)) / len(range(0, h, 8)) < 30
            for x in range(w)]
    gaps = [r for r in runs(dark, 4) if w * 0.35 < r[0] < w * 0.65]
    a, b = min(gaps, key=lambda r: abs((r[0] + r[1]) / 2 - w / 2))
    trim = 6            # the painted edge next to the gap is often a little ragged
    return im.crop((trim, trim, a - trim, h - trim)), im.crop((b + trim, trim, w - trim, h - trim))


def magenta(p):
    r, g, b = p
    return r > 150 and g < 90 and b > 60 and r - g > 120


def cards(im):
    """The painted rectangles on a magenta sheet, row by row, left to right."""
    small = im.resize((im.width // 4, im.height // 4))
    w, h = small.size
    px = small.load()
    inside = [[not magenta(px[x, y]) for x in range(w)] for y in range(h)]
    rows = runs([sum(r) > w * 0.08 for r in inside], 20)
    out = []
    for y0, y1 in rows:
        cols = runs([sum(inside[y][x] for y in range(y0, y1)) > (y1 - y0) * 0.5 for x in range(w)], 20)
        for x0, x1 in cols:
            k = 4
            pad = 3         # into the card, past the soft edge where magenta bled in
            out.append(im.crop(((x0 + pad) * k, (y0 + pad) * k, (x1 - pad) * k, (y1 - pad) * k)))
    return out


def face(card, kind):
    mx, my, side = FACE[kind]
    s = side * card.width
    x, y = mx * card.width - s / 2, my * card.height - s / 2
    x = max(0, min(card.width - s, x))
    y = max(0, min(card.height - s, y))
    return card.crop((round(x), round(y), round(x + s), round(y + s)))


def tiles(im, counts=(3, 4)):
    """The ground tiles: the board's colour is its corner's, a row of tiles is anything
    else, and a row's tiles are the same size, so it's split evenly. (The black lines
    between them were too faint and broken to cut by: tiles came out in odd slices.)"""
    small = im.resize((im.width // 4, im.height // 4))
    w, h = small.size
    px = small.load()
    bg = px[4, 4]
    off = lambda p: sum(abs(p[i] - bg[i]) for i in range(3)) > 30
    rows = runs([sum(off(px[x, y]) for x in range(w)) > w * 0.2 for y in range(h)], 30)
    assert len(rows) == len(counts), f"{len(rows)} rows of tiles, not {len(counts)}"
    out = []
    for (y0, y1), n in zip(rows, counts):
        # a tile's dark patches look like the board, so a row's ends are its outermost
        # columns that are mostly not board
        cols = [x for x in range(w) if sum(off(px[x, y]) for y in range(y0, y1)) > (y1 - y0) * 0.3]
        x0, x1 = cols[0], cols[-1] + 1
        step = (x1 - x0) / n
        pad = 4     # inside each tile's black edge
        for i in range(n):
            out.append(im.crop((round((x0 + i * step + pad) * 4), (y0 + pad) * 4,
                                round((x0 + (i + 1) * step - pad) * 4), (y1 - pad) * 4)))
    return out


def strip(frames):
    w, h = frames[0].size
    out = Image.new("RGB", (w * len(frames), h))
    for i, f in enumerate(frames):
        out.paste(f.resize((w, h)), (i * w, 0))
    return out


def main():
    for n, (left, right) in enumerate(SCENES, 1):
        a, b = halves(raw(n))
        save(a, f"scene_{left}")
        save(b, f"scene_{right}")
    save(raw(8), "title_art")

    portraits = cards(raw(9))
    assert len(portraits) == 4, f"picture 9: {len(portraits)} portraits, not 4"
    for cls, p in zip(CLASSES, portraits):
        save(p, f"portrait_{cls}")
        save(face(p, cls), f"token_{cls}")

    foes = cards(raw(10))
    assert len(foes) == 6, f"picture 10: {len(foes)} monsters, not 6"
    for kind, p in zip(MONSTERS, foes):
        save(face(p, kind), f"token_{kind}")
        save(p, f"extra_monster_{kind}")

    standing = cards(raw(11))
    assert len(standing) == 4, f"picture 11: {len(standing)} figures, not 4"
    for cls, p in zip(CLASSES, standing):
        save(p, f"extra_standing_{cls}")

    ts = tiles(raw(12))
    assert len(ts) == 7, f"picture 12: {len(ts)} tiles, not 7"
    for name, t in zip(FLOORS, ts[:3]):
        w, h = t.size
        save(strip([t.crop((i % 2 * w // 2, i // 2 * h // 2, (i % 2 + 1) * w // 2, (i // 2 + 1) * h // 2))
                    for i in range(4)]), f"floor_{name}")
    for name, t in zip(WALLS, ts[3:]):
        save(strip([t, ImageOps.mirror(t), t, ImageOps.mirror(t)]), f"wall_{name}")

    for n, (left, right) in enumerate(SCENES_TWO, 13):
        if have_raw(n):
            a, b = halves(raw(n))
            save(a, f"scene_{left}")
            save(b, f"scene_{right}")
    if have_raw(17):
        foes = cards(raw(17))
        assert len(foes) == 5, f"picture 17: {len(foes)} creatures, not 5"
        for kind, p in zip(MONSTERS_TWO, foes):
            save(face(p, kind), f"token_{kind}")
            save(p, f"extra_monster_{kind}")
    if have_raw(18):
        ts = tiles(raw(18), (2, 3))
        for name, t in zip(FLOORS_TWO, ts[:2]):
            w, h = t.size
            save(strip([t.crop((i % 2 * w // 2, i // 2 * h // 2, (i % 2 + 1) * w // 2, (i // 2 + 1) * h // 2))
                        for i in range(4)]), f"floor_{name}")
        for name, t in zip(WALLS_TWO, ts[2:]):
            save(strip([t, ImageOps.mirror(t), t, ImageOps.mirror(t)]), f"wall_{name}")

    for n, (left, right) in enumerate(SCENES_THREE, 19):
        if have_raw(n):
            a, b = halves(raw(n))
            save(a, f"scene_{left}")
            save(b, f"scene_{right}")
    if have_raw(22):
        foes = cards(raw(22))
        assert len(foes) == 4, f"picture 22: {len(foes)} figures, not 4"
        for kind, p in zip(MONSTERS_THREE, foes):
            save(face(p, kind), f"token_{kind}")
            save(p, f"extra_monster_{kind}")
    if have_raw(23):
        ts = tiles(raw(23), (4,))
        for name, t in zip(FLOORS_THREE, ts[:2]):
            w, h = t.size
            save(strip([t.crop((i % 2 * w // 2, i // 2 * h // 2, (i % 2 + 1) * w // 2, (i // 2 + 1) * h // 2))
                        for i in range(4)]), f"floor_{name}")
        for name, t in zip(WALLS_THREE, ts[2:]):
            save(strip([t, ImageOps.mirror(t), t, ImageOps.mirror(t)]), f"wall_{name}")
    print(f"cut {len(list(ART.glob('*.png')))} pictures into art/")


if __name__ == "__main__":
    main()
