#!/usr/bin/env python3
"""
Cuts the teacher's Gemini sheets (raw/NN.jpeg, PROMPTS.md's numbers) into art/.

    python3 showcase/rivet/cut_sheets.py

The sheets came on flat dark blue, not magenta: the backdrop is keyed by its distance from
the sheet's border colour (outlines are true black, well clear of it), gaps enclosed by a
drawing included. A sheet's drawings share one scale and stand on the bottom middle of
their frame. Gemini drew machines facing right; the game's face left, so they're turned.
The pipe was drawn green and one shell-bot crimson: both recoloured (copper, amber), so
the game keeps a look of its own. The mainspring's middle had come out like a question
mark: a brass hub covers it.
"""
import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE / "art"


def load(n):
    return Image.open(HERE / "raw" / f"{n:02d}.jpeg").convert("RGB")


def keyed(n):
    im = load(n)
    a = np.asarray(im).astype(int)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    solid = ndimage.binary_opening(np.abs(a - bg).max(axis=2) > 14, iterations=1)
    empty, k = ndimage.label(~solid)
    sizes = ndimage.sum(~solid, empty, range(1, k + 1))
    clear = np.isin(empty, [i + 1 for i, s in enumerate(sizes) if s > 150])
    return Image.fromarray(np.dstack([a, np.where(clear, 0, 255)]).astype(np.uint8), "RGBA")


def shrink(im, size):
    """Smaller, with hard edges: averaged with the see-through left out."""
    a = np.asarray(im).astype(float)
    a[..., :3] *= a[..., 3:] / 255
    chans = [Image.fromarray(a[..., i].astype(np.float32), "F").resize(size, Image.BOX) for i in range(4)]
    out = np.dstack([np.asarray(c) for c in chans])
    rgb = out[..., :3] / np.maximum(out[..., 3:], 1) * 255
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.where(out[..., 3] > 115, 255, 0)]).astype(np.uint8), "RGBA")


def recolour(im, hue, sat=1.0):
    """Every strongly coloured pixel to one hue, its shading kept."""
    a = np.asarray(im).copy()
    for y, x in zip(*np.nonzero(a[..., 3])):
        h, s, v = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255))
        if s > 0.25:
            a[y, x, :3] = [round(c * 255) for c in colorsys.hsv_to_rgb(hue, min(1, s * sat), v)]
    return Image.fromarray(a, "RGBA")


def strip(name, n, boxes, scale, canvas, flip=False, hue=None, middle=False):
    im = keyed(n) if isinstance(n, int) else n
    out = Image.new("RGBA", (canvas[0] * len(boxes), canvas[1]), (0, 0, 0, 0))
    for i, (x, y, w, h) in enumerate(boxes):
        part = shrink(im.crop((x, y, x + w, y + h)), (max(1, round(w * scale)), max(1, round(h * scale))))
        if flip:
            part = part.transpose(Image.FLIP_LEFT_RIGHT)
        if hue is not None:
            part = recolour(part, hue)
        assert part.width <= canvas[0] and part.height <= canvas[1], (name, i, part.size, canvas)
        top = (canvas[1] - part.height) // 2 if middle else canvas[1] - part.height
        out.alpha_composite(part, (i * canvas[0] + (canvas[0] - part.width) // 2, top))
    out.save(ART / f"{name}.png", optimize=True)


def rivet(n, form, boxes, scale, canvas):
    """idle, walk × 3, jump, skid, then (big forms) crouch, throw or (small) dead."""
    im = keyed(n)
    groups = [("idle", boxes[:1]), ("walk", boxes[1:4]), ("jump", boxes[4:5]), ("skid", boxes[5:6])]
    groups += [("dead", boxes[6:7]), ("throw", boxes[:1])] if form == "small" else [("crouch", boxes[6:7]), ("throw", boxes[7:8])]
    for anim, b in groups:
        strip(f"rivet_{form}_{anim}", im, b, scale, canvas)


def tile(name, im, box, solid=False):
    x, y, w, h = box
    part = shrink(im.crop((x, y, x + w, y + h)), (32, 32))
    if solid:                    # mortar the colour of the backdrop was keyed out with it
        part = Image.alpha_composite(Image.new("RGBA", part.size, (28, 26, 34, 255)), part)
    part.save(ART / f"{name}.png", optimize=True)


def main():
    ART.mkdir(exist_ok=True)
    rivet(1, "small", [(158, 424, 219, 556), (535, 414, 327, 566), (1019, 404, 219, 576), (1375, 414, 339, 566),
                       (1803, 266, 368, 585), (2201, 404, 370, 576), (2620, 464, 427, 516)], 40 / 556, (48, 48))
    rivet(2, "big", [(148, 378, 240, 617), (520, 366, 341, 629), (986, 357, 213, 637), (1322, 366, 348, 628),
                     (1745, 206, 342, 623), (2107, 376, 395, 619), (2584, 496, 273, 499), (2954, 405, 330, 590)], 60 / 617, (64, 72))
    rivet(3, "spark", [(149, 364, 239, 631), (520, 343, 341, 652), (987, 335, 213, 660), (1322, 359, 348, 636),
                       (1745, 177, 341, 652), (2108, 358, 394, 637), (2584, 479, 274, 516), (2954, 389, 330, 606)], 60 / 617, (64, 72))
    # Propeller Rivet: the geared one in blue, a propeller on his antenna
    for anim, n in (("idle", 1), ("walk", 3), ("jump", 1), ("skid", 1), ("crouch", 1), ("throw", 1)):
        im = recolour(Image.open(ART / f"rivet_big_{anim}.png").convert("RGBA"), 0.6)
        w = im.width // n
        for i in range(n):
            part = np.asarray(im.crop((i * w, 0, (i + 1) * w, im.height)))[..., 3]
            y = int(np.nonzero(part.any(axis=1))[0][0])
            x = i * w + int(np.nonzero(part[y])[0].mean())
            ImageDraw.Draw(im).rectangle((x - 13, max(0, y - 1), x + 13, max(0, y - 1) + 3), fill=(199, 211, 224, 255), outline=(20, 16, 28, 255))
        im.save(ART / f"rivet_prop_{anim}.png", optimize=True)
    k = 48 / 482
    strip("rustbug_walk", 4, [(137, 120, 425, 276), (791, 120, 425, 276)], k, (56, 48), flip=True)
    for name, y, dy, hue in (("shellbot", 590, 69, None), ("shellbot_red", 1106, 91, 0.11)):
        strip(f"{name}_walk", 4, [(126, y, 482, 322), (814, y, 482, 322)], k, (56, 48), flip=True, hue=hue)
        strip(f"{name}_shell", 4, [(1513, y + dy, 403, 243), (2201, y + dy, 403, 243)], k, (56, 48), flip=True, hue=hue)
    strip("hopper", 5, [(206, 154, 219, 437), (665, 280, 230, 311), (1112, 85, 219, 506)], 0.1, (32, 56), flip=True)
    strip("spikeball_walk", 5, [(1605, 166, 402, 425), (2178, 166, 403, 425)], 34 / 402, (40, 40), flip=True)
    strip("gremlin", 5, [(126, 854, 539, 562), (791, 854, 517, 562)], 70 / 562, (80, 80), flip=True)
    strip("nut", 5, [(x, 1163, 231, 242) for x in (1444, 1754, 2064, 2385)], 20 / 242, (24, 24), middle=True)
    things = keyed(6)
    crate, spent, brick = (131, 128, 422, 421), (707, 128, 422, 421), (1283, 128, 410, 421)
    out = Image.new("RGBA", (192, 32), (0, 0, 0, 0))
    for i, b in enumerate((crate, crate, crate, crate, spent, brick)):
        part = shrink(things.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])), (32, 32))
        if 1 <= i <= 3:                       # the glint: a bright slanting band crossing
            d = ImageDraw.Draw(part, "RGBA")
            d.line((i * 9 - 6, 28, i * 9 + 4, 4), fill=(255, 250, 220, 255), width=2)
        out.alpha_composite(part, (i * 32, 0))
    out.save(ART / "block.png", optimize=True)
    items = Image.new("RGBA", (96, 32), (0, 0, 0, 0))
    for i, (b, h) in enumerate((((131, 692, 422, 445), 30), ((827, 642, 170, 507), 32), ((1379, 739, 217, 350), 30))):
        part = shrink(things.crop((b[0], b[1], b[0] + b[2], b[1] + b[3])), (round(b[2] * h / b[3]), h))
        items.alpha_composite(part, (i * 32 + (32 - part.width) // 2, 32 - h))
    items.save(ART / "items.png", optimize=True)
    spring = shrink(things.crop((1871, 715, 1871 + 386, 715 + 398)), (30, 30))
    ImageDraw.Draw(spring).ellipse((10, 10, 19, 19), fill=(207, 154, 62, 255), outline=(60, 34, 12, 255))
    turned = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
    for i in range(4):
        turned.alpha_composite(spring.rotate(-90 * i), (i * 32 + 1, 2))
    turned.save(ART / "mainspring.png", optimize=True)
    strip("bolt", things, [(131, 1339, 313, 326), (563, 1339, 266, 326), (1007, 1339, 110, 326), (1308, 1339, 120, 326)], 24 / 326, (32, 32), middle=True)
    strip("checkpoint", things, [(1619, 1303, 314, 373), (2003, 1303, 314, 373)], 60 / 373, (64, 64))
    tile("t_metal", things, (1847, 128, 421, 421))

    g = keyed(7)
    for r, (y, row) in enumerate(((127, "tl t tr"), (522, "l m r"), (906, "bl b br"))):
        for x, piece in zip((155, 586, 1414), row.split()):
            tile(f"t_meadow_g_{piece}", g, (x + 3, y, 381, 358))
    for piece, box in (("ct", (1848, 127, 421, 376)), ("cm", (1908, 522, 301, 365)), ("cb", (1896, 906, 324, 375)), ("one", (1871, 1339, 386, 361))):
        tile(f"t_meadow_g_{piece}", g, box)
    for piece, x, w in (("l_l", 143, 399), ("l_m", 590, 385), ("l_r", 1414, 387)):
        part = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        part.alpha_composite(shrink(g.crop((x, 1459, x + w, 1459 + 158)), (32, 13)))
        part.save(ART / f"t_{piece}.png", optimize=True)

    b = keyed(8)
    for piece, x, y in (("pipe_tl", 156, 284), ("pipe_tr", 408, 284), ("pipe_l", 156, 600), ("pipe_r", 408, 600)):
        recolour(shrink(b.crop((x, y, x + 252, y + 252)), (32, 32)), 0.07).save(ART / f"t_{piece}.png", optimize=True)
    tile("t_bush_m", b, (767, 367, 590, 518))
    tile("t_flowers", b, (1439, 575, 338, 310))
    tile("t_lava_top", b, (1882, 521, 364, 365))
    tile("t_lava", b, (1882, 1038, 364, 400))

    s = keyed(9)
    for theme, cols, last in (("cave", (80, 285, 490, 693), 5), ("ice", (979, 1185, 1385, 1592), 4), ("tower", (1874, 2075, 2274, 2480), 5)):
        for r, pieces in ((0, "tl t tr ct"), (2, "l m r cm"), (last, "bl b br cb")):
            for x, piece in zip(cols, pieces.split()):
                x = cols[0] if theme == "cave" and piece == "m" else x      # the boiler's middle is too busy to repeat
                tile(f"t_{theme}_g_{piece}", s, (x, 99 + round(223.6 * r), 186, 212), theme != "ice" and not piece.startswith("c"))
        tile(f"t_{theme}_g_one", s, (cols[1], 99, 186, 212), theme != "ice")

    scenes = load(10)
    for i, name in enumerate(("bg_meadow", "bg_cave", "bg_ice", "bg_tower")):
        band = scenes.crop((0, i * 384 + 6, 1376, (i + 1) * 384 - 6)).resize((1548, 432), Image.LANCZOS)
        # hazed, so what Rivet stands on stays in front of it
        haze = {"bg_meadow": (200, 236, 246), "bg_cave": (26, 20, 32), "bg_ice": (214, 236, 250), "bg_tower": (36, 28, 42)}[name]
        band = Image.blend(band, Image.new("RGB", band.size, haze), 0.42)
        out = Image.new("RGB", (3096, 432))          # with its mirror image, so the ends always meet
        out.paste(band, (0, 0))
        out.paste(band.transpose(Image.FLIP_LEFT_RIGHT), (1548, 0))
        out.quantize(128).convert("RGB").save(ART / f"{name}.png", optimize=True)

    m = keyed(11)
    strip("map_nodes", m, [(1007, 740, 422, 349), (168, 223, 277, 266), (599, 223, 290, 266), (1079, 139, 277, 374),
                           (1535, 139, 290, 374), (168, 619, 277, 505), (599, 619, 278, 505)], 0.11, (56, 56), middle=True)
    strip("map_tree", m, [(1499, 632, 374, 457)], 0.1, (48, 48))
    strip("map_rock", m, [(1967, 811, 278, 265)], 0.1, (48, 48))
    strip("rivet_map", m, [(239, 1255, 134, 337), (636, 1255, 192, 325)], 40 / 337, (40, 44))
    load(12).resize((768, 432), Image.LANCZOS).save(ART / "title_art.png", optimize=True)
    print(f"{len(list(ART.glob('*.png')))} pictures in {ART}")


if __name__ == "__main__":
    main()
