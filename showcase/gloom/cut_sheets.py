#!/usr/bin/env python3
"""
Cuts the teacher's 10 Gemini pictures for Gloomwick (PROMPTS.md, in order, copied into
raw/ as 01.jpeg … 10.jpeg) into the named pictures in art/, which build.py reads. Both
raw/ and art/ are committed, so the art can't be lost.

    python3 showcase/gloom/cut_sheets.py

What came back differed from the prompts in two places:
- Sheet 2 has candle flames poking up from the bottom edge under the cards: anything
  touching the sheet's edge is left out.
- Sheet 5 (asked: four Wardens, two by two) came back as six pictures of mixed sizes: a
  tall abbess, two hounds, the hollow king, a small bell and a tall bell-ringer. The
  red-eyed hound and the tall bell-ringer are used; the pale hound and the small bell
  are kept aside (warden_extra_*). Tall ones are cut square about the face (`FACE_AT`).
Portraits come in a thin black frame of Gemini's; it's trimmed (`TRIM`), as the build
frames them itself.
"""
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image

HERE = Path(__file__).resolve().parent
RAW, ART = HERE / "raw", HERE / "art"
CAP = 640               # cut pictures are kept at most this many pixels across
BACKGROUND = (1376, 768)  # the wide scenes, kept at half of what Gemini made
TRIM = 0.035            # the share of each side of a portrait that is Gemini's black frame

SHEETS = {
    # sheet: the names of its drawings in reading order (by rows, then left to right)
    "01": ["suit_candles", "suit_bones", "suit_keys", "suit_crows"],
    "02": ["card_back", "card_blank"],
    "03": ["face_candles_11", "face_candles_12", "face_candles_13", "face_bones_11", "face_bones_12", "face_bones_13"],
    "04": ["face_keys_11", "face_keys_12", "face_keys_13", "face_crows_11", "face_crows_12", "face_crows_13"],
    "06": ["warden_choir", "warden_lantern", "warden_mire"],
    "07": ["door_hall", "door_crypt", "door_warden", "candlestick"],
}
# Phase 2's icon sheets are cut by a grid, not by drawings: many of their drawings are in
# pieces (three knucklebones, two coffins, a bowl and its loose coins, flakes of gold leaf),
# so each piece goes to the cell its middle is in. Rows: how many icons each row has.
GRIDS = {
    # the relics in RELICS' order, then the tome; the rites in RITES' order, then the camp's
    "11": ["relic_tallow_idol", "relic_cracked_skull", "relic_ember_censer", "relic_ossuary_charm",
           "relic_jailers_ring", "relic_crows_eye", "relic_twin_coffins", "relic_three_nails",
           "relic_pilgrims_road", "relic_stained_glass", "relic_gilt_mask", "relic_odd_bones"],
    "12": ["relic_even_wax", "relic_blood_chalice", "relic_black_mirror", "relic_last_rites",
           "relic_hungry_jar", "relic_severed_hand", "relic_grave_spade", "relic_bone_satchel",
           "relic_beggars_cup", "relic_saints_ash", "relic_tooth_rosary", "tome"],
    "13": ["rite_gilding", "rite_waxing", "rite_blooding", "rite_burning",
           "rite_mirroring", "rite_raising", "rite_candlemass", "rite_alms",
           "camp_rest", "camp_study", "camp_scavenge"],
}
GRID_ROWS = {"11": [4, 4, 4], "12": [4, 4, 4], "13": [4, 4, 3]}
SHEETS["14"] = ["peddler"]
# phase 3: the Lightless One, then the Greater Wardens in GREATER's order (two rows of three)
SHEETS["17"] = ["warden_lightless", "warden_bride", "warden_tithe", "warden_twins", "warden_worm", "warden_saint"]
# omens in OMENS' order; scars in SCARS'; resolves in RESOLVES'
GRIDS["18"] = ["omen_draught", "omen_shadows", "omen_rats", "omen_rot", "omen_silence", "omen_gutter",
               "trait_paranoid", "trait_hopeless", "trait_shaking", "trait_haunted",
               "trait_steadfast", "trait_clear", "trait_fervent"]
GRID_ROWS["18"] = [6, 4, 3]
# phase 4: the pilgrims in PILGRIMS' order; relics 24-35 in RELICS' order; the award seal
# Sheet 20 came back as two rows of four: a fourth traveller nobody asked for, and the
# Heretic twice (the second without the brand). Those two are kept aside, as sheet 5's were.
SHEETS["20"] = ["pilgrim_lamplighter", "pilgrim_gravedigger", "pilgrim_thief", "pilgrim_extra_wanderer",
                "pilgrim_penitent", "pilgrim_alchemist", "pilgrim_heretic", "pilgrim_extra_heretic"]
GRIDS["21"] = ["relic_wax_seal", "relic_bone_lantern", "relic_gamblers_die", "relic_ledger",
               "relic_death_mask", "relic_headsman_hood", "relic_fear_eater", "relic_raven_quill",
               "relic_twin_candles", "relic_burial_shroud", "relic_myrrh_censer", "relic_lucky_coin"]
GRID_ROWS["21"] = [4, 4, 4]
SHEETS["22"] = ["award"]
# Sheet 18's icons are bunched to the left, not spread across: its rows are split where the
# drawings leave a gap, not into equal columns.
BY_GAPS = {"18"}
# Sheet 21's censer smoke reaches up into the quill's cell: there, a piece under 1% of the
# cell's biggest is someone else's.
TIDY = {"21"}
# The censer's smoke is pale and took on the magenta it was painted over: made grey.
GREY_SMOKE = {"relic_myrrh_censer"}
PORTRAITS = ("face_", "warden_", "peddler", "pilgrim_")
# Sheet 5, by column then top to bottom (its layout isn't rows): the left tall one, the two
# in the second column, the two in the third, the right tall one.
SHEET_5 = ["warden_abbess", "warden_hound", "warden_king", "warden_extra_hound", "warden_extra_bell", "warden_bell"]
# A tall Warden is cut square about its face: how far down the picture the face is.
FACE_AT = {"warden_abbess": 0.3, "warden_bell": 0.42}
WHOLE = {"08": "table", "09": "title_art", "10": "path_art", "15": "shop_art", "16": "camp_art", "19": "victory_art"}


def raw(n):
    return Image.open(RAW / f"{n}.jpeg").convert("RGB")


def key_out(im):
    """The magenta behind the drawings (read from the sheet's corner: it's never quite
    #FF00FF) made see-through, with a soft edge and the pink taken back out of it, as in
    Stack Shack's cutter."""
    p = np.asarray(im).astype(np.float64)
    bg = p[4:24, 4:24].reshape(-1, 3).mean(axis=0)
    d = np.sqrt(((p - bg) ** 2).sum(axis=2))
    a = np.clip((d - 34) / 36, 0, 1)
    safe = np.where(a > 0, a, 1)[..., None]
    rgb = np.clip((p - (1 - a[..., None]) * bg) / safe, 0, 255)
    edge = ndimage.binary_dilation(a < 0.5, iterations=6) & (a > 0)
    spill = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1], 0, None)
    for c in (0, 2):
        rgb[..., c] = np.where(edge, rgb[..., c] - spill * 0.85, rgb[..., c])
    out = np.dstack([rgb, a * 255]).round().astype(np.uint8)
    out[a == 0] = 0
    return Image.fromarray(out, "RGBA")


def drawings(im):
    """Each drawing's box (x0, y0, x1, y1): patches of solid pixels big enough to be one,
    not touching the sheet's edge (sheet 2's stray flames)."""
    a = np.asarray(im.getchannel("A")) > 128
    a = ndimage.binary_closing(a, iterations=3)
    labels, _ = ndimage.label(a)
    h, w = a.shape
    boxes = []
    for i, sl in enumerate(ndimage.find_objects(labels), start=1):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (x1 - x0) * (y1 - y0) < w * h * 0.004:
            continue
        if y0 <= 2 or x0 <= 2 or y1 >= h - 2 or x1 >= w - 2:
            continue
        boxes.append((x0, y0, x1, y1, i))
    return boxes, labels


def reading_order(boxes):
    """By rows (a box starts a new row once its top is below the row's middle), then
    left to right."""
    boxes = sorted(boxes, key=lambda b: b[1])
    rows = []
    for b in boxes:
        if rows and b[1] < (rows[-1][0][1] + rows[-1][0][3]) / 2:
            rows[-1].append(b)
        else:
            rows.append([b])
    return [b for r in rows for b in sorted(r, key=lambda b: b[0])]


def part_of(im, labels, b):
    """Just this drawing: its own patch, nothing of a neighbour's."""
    x0, y0, x1, y1, i = b
    mine = ndimage.binary_dilation(labels[y0:y1, x0:x1] == i, iterations=3)
    out = np.asarray(im.crop((x0, y0, x1, y1))).copy()
    out[..., 3] = np.where(mine, out[..., 3], 0)
    return Image.fromarray(out, "RGBA")


def trimmed(part):
    w, h = part.size
    dx, dy = round(w * TRIM), round(h * TRIM)
    return part.crop((dx, dy, w - dx, h - dy))


def squared(part, at):
    """A square out of a tall picture, its middle `at` of the way down."""
    w, h = part.size
    if h <= w:
        return part
    top = int(min(max(0, h * at - w / 2), h - w))
    return part.crop((0, top, w, top + w))


def card_only(part):
    """A card's own rows: Gemini's candle flames under sheet 2's cards touch them and came
    in with them. The card is the rows nearly as wide as its widest; a little is taken off
    every side too, where the magenta left a pink rim on the paper's rough edge."""
    a = np.asarray(part.getchannel("A")) > 128
    widths = a.sum(axis=1)
    rows = np.nonzero(widths > widths.max() * 0.9)[0]
    cols = np.nonzero(a[rows[0]:rows[-1] + 1].sum(axis=0) > (rows[-1] - rows[0]) * 0.9)[0]
    box = (cols[0], rows[0], cols[-1] + 1, rows[-1] + 1)
    part = part.crop(box)
    w, h = part.size
    k = 0.012
    return part.crop((round(w * k), round(h * k), w - round(w * k), h - round(h * k)))


# The candle's own outline, as shares of its picture (x, y): the flame, then the wax down
# one side and up the other. Traced by eye from raw/01.jpeg.
CANDLE = [(0.50, 0.07), (0.55, 0.14), (0.59, 0.23), (0.58, 0.31), (0.55, 0.355), (0.66, 0.36),
          (0.72, 0.39), (0.73, 0.55), (0.71, 0.75), (0.72, 0.87), (0.78, 0.92), (0.74, 0.96),
          (0.30, 0.96), (0.22, 0.93), (0.28, 0.87), (0.30, 0.70), (0.29, 0.45), (0.30, 0.39),
          (0.36, 0.36), (0.45, 0.355), (0.42, 0.30), (0.41, 0.22), (0.45, 0.13)]


def no_smoke(part):
    """The candle emblem came on a painted cloud of dark smoke that touches it (no colour
    rule could part them: the wax is in shadow below), which made a smudge of every small
    pip. So the candle is cut out along its outline (CANDLE), a little softened."""
    from PIL import ImageDraw, ImageFilter
    w, h = part.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([(x * w, y * h) for x, y in CANDLE], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2))
    a = np.minimum(np.asarray(part.getchannel("A")), np.asarray(mask))
    out = part.copy()
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out.crop(out.getchannel("A").getbbox())


def save(part, name):
    if part.width > CAP:
        part = part.resize((CAP, round(part.height * CAP / part.width)), Image.LANCZOS)
    part.save(ART / f"{name}.png", optimize=True)
    print(f"  {name}  {part.size[0]}×{part.size[1]}")


def cut(n, names):
    im = key_out(raw(n))
    boxes, labels = drawings(im)
    assert len(boxes) == len(names), f"sheet {n}: {len(boxes)} drawings, expected {len(names)}"
    order = reading_order(boxes) if n != "05" else sorted(boxes, key=lambda b: (round(b[0] / (im.width / 8)), b[1]))
    for b, name in zip(order, names):
        part = part_of(im, labels, b)
        if name in ("card_back", "card_blank"):
            part = card_only(part)
        if name == "suit_candles":
            part = no_smoke(part)
        if name.startswith(PORTRAITS):
            part = trimmed(part)
            if name.startswith("warden_"):
                part = squared(part, FACE_AT.get(name, 0.5))
        save(part, name)


def grid_cut(n, names):
    im = key_out(raw(n))
    a = np.asarray(im.getchannel("A")) > 128
    labels, count = ndimage.label(ndimage.binary_closing(a, iterations=2))
    h, w = a.shape
    rows = GRID_ROWS[n]
    cells = {}
    for i, sl in enumerate(ndimage.find_objects(labels), start=1):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (x1 - x0) * (y1 - y0) < w * h * 0.00005:
            continue            # a speck of noise
        cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        r = min(len(rows) - 1, int(cy / (h / len(rows))))
        if n in BY_GAPS:
            cells.setdefault((r, "all"), []).append((x0, x1, i))
            continue
        c = min(rows[r] - 1, int(cx / (w / rows[r])))
        cells.setdefault((r, c), []).append(i)
    if n in BY_GAPS:
        for r, cols in enumerate(rows):
            groups = []
            for x0, x1, i in sorted(cells.pop((r, "all"), [])):
                if groups and x0 < groups[-1][1] + w * 0.006:
                    groups[-1][1] = max(groups[-1][1], x1)
                    groups[-1][2].append(i)
                else:
                    groups.append([x0, x1, [i]])
            assert len(groups) == cols, f"sheet {n} row {r + 1}: {len(groups)} drawings, expected {cols}"
            for c, (_, _, ids) in enumerate(groups):
                cells[(r, c)] = ids
    k = 0
    for r, cols in enumerate(rows):
        for c in range(cols):
            ids = cells.get((r, c), [])
            assert ids, f"sheet {n}: nothing in row {r + 1}, column {c + 1}"
            if n in TIDY:
                sizes = {i: int((labels == i).sum()) for i in ids}
                ids = [i for i in ids if sizes[i] >= 0.01 * max(sizes.values())]
            mine = ndimage.binary_dilation(np.isin(labels, ids), iterations=3)
            ys, xs = np.nonzero(mine)
            box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
            out = np.asarray(im).copy()
            out[..., 3] = np.where(mine, out[..., 3], 0)
            if names[k] in GREY_SMOKE:
                rgb = out[..., :3].astype(float)
                pink = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] > 12
                pale = ((rgb.min(axis=2) > 150) | (pink & (rgb.max(axis=2) > 110)))[..., None]
                out[..., :3] = np.where(pale, rgb.mean(axis=2, keepdims=True), rgb).astype(np.uint8)
            save(Image.fromarray(out, "RGBA").crop(box), names[k])
            k += 1


def main():
    ART.mkdir(exist_ok=True)
    for n, names in SHEETS.items():
        if not (RAW / f"{n}.jpeg").exists():
            print(f"sheet {n}: not here yet")
            continue
        print(f"sheet {n}")
        cut(n, names)
    for n, names in GRIDS.items():
        if (RAW / f"{n}.jpeg").exists():
            print(f"sheet {n}")
            grid_cut(n, names)
    print("sheet 05")
    cut("05", SHEET_5)
    for n, name in WHOLE.items():
        if not (RAW / f"{n}.jpeg").exists():
            continue
        raw(n).resize(BACKGROUND, Image.LANCZOS).save(ART / f"{name}.png", optimize=True)
        print(f"  {name}  {BACKGROUND[0]}×{BACKGROUND[1]}")


if __name__ == "__main__":
    main()
