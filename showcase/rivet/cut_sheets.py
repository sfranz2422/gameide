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


def ground(theme, n, rows=((127, 375), (522, 364), (906, 375)), foot=(1896, 906, 324, 374), one=(1872, 1340, 385, 358)):
    """A theme's ground, laid out as sheet 7's."""
    g = keyed(n)
    for (y, h), pieces in zip(rows, ("tl t tr", "l m r", "bl b br")):
        for x, piece in zip((156, 586, 1414), pieces.split()):
            tile(f"t_{theme}_g_{piece}", g, (x + 3, y, 381, h - 14 if h > 300 else h))
    for piece, box in (("ct", (1848, 127, 420, 375)), ("cm", (1906, 522, 302, 364)), ("cb", foot), ("one", one)):
        tile(f"t_{theme}_g_{piece}", g, box)
    return g


def backdrops(n, names):
    """Strips one under the other: the left half of each, with its mirror image, hazed."""
    scenes = load(n)
    high = scenes.height // len(names)
    for i, (name, haze) in enumerate(names):
        wide = round(1376 * 432 / (high - 12))
        band = scenes.crop((0, i * high + 6, 1376, (i + 1) * high - 6)).resize((wide, 432), Image.LANCZOS)
        band = Image.blend(band, Image.new("RGB", band.size, haze), 0.38)
        out = Image.new("RGB", (wide * 2, 432))
        out.paste(band, (0, 0))
        out.paste(band.transpose(Image.FLIP_LEFT_RIGHT), (wide, 0))
        out.quantize(128).convert("RGB").save(ART / f"{name}.png", optimize=True)


def fitted(name, im, box, size):
    x, y, w, h = box
    shrink(im.crop((x, y, x + w, y + h)), size).save(ART / f"{name}.png", optimize=True)


def no_pink(name):
    """Stray pixels of the asked-for magenta, turned brass."""
    im = Image.open(ART / f"{name}.png").convert("RGBA")
    a = np.asarray(im).copy()
    rgb = a[..., :3].astype(int)
    pink = (np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] > 60) & (a[..., 3] > 0)
    a[pink, :3] = (207, 154, 62)
    Image.fromarray(a, "RGBA").save(ART / f"{name}.png", optimize=True)


def whole(name, colour=(30, 26, 40)):
    """No pinholes: what's enclosed by a drawing and was keyed out with the backdrop is dark."""
    im = Image.open(ART / f"{name}.png").convert("RGBA")
    a = np.asarray(im).copy()
    solid = a[..., 3] > 0
    framed = np.pad(solid, 1, constant_values=True) if name.startswith("t_") else np.pad(solid, 1)
    filled = ndimage.binary_fill_holes(framed)[1:-1, 1:-1]
    if name.startswith("t_"):                      # a tile: all but a rounded corner's outside
        empty, k = ndimage.label(~solid)
        sizes = ndimage.sum(~solid, empty, range(1, k + 1))
        filled = solid | np.isin(empty, [i + 1 for i, n in enumerate(sizes) if n < 30])
    a[filled & ~solid] = (*colour, 255)
    Image.fromarray(a, "RGBA").save(ART / f"{name}.png", optimize=True)


def worlds_7_and_8():
    """Sheets 24-31. Sheet 27 came back drawn over the Baron: its
    pumpkins are cut along their outline, its block and coffin as boxes."""
    m = keyed(24)
    strip("ghost", m, [(126, 74, 253, 265), (562, 63, 241, 276)], 42 / 276, (44, 44), flip=True)
    strip("bat", m, [(46, 464, 470, 207), (539, 407, 402, 287)], 52 / 470, (56, 34), middle=True)
    strip("pumpkin", m, [(137, 820, 242, 218), (504, 830, 208, 231), (791, 842, 242, 230), (1112, 830, 207, 231)], 36 / 231, (40, 40), flip=True)
    strip("broom", m, [(172, 1106, 173, 379), (549, 1129, 265, 357)], 66 / 379, (52, 68))
    m = keyed(25)
    strip("loader", m, [(92, 85, 711, 368), (894, 85, 769, 368)], 78 / 769, (84, 44), flip=True)
    strip("magnet", m, [(172, 544, 241, 379), (617, 544, 290, 379)], 44 / 379, (48, 46))
    strip("press", m, [(1112, 533, 414, 448)], 78 / 414, (80, 86))
    out = Image.new("RGBA", (132, 96), (0, 0, 0, 0))
    for i, x in enumerate((126, 642, 1204)):
        w = (379, 436, 436)[i]
        out.alpha_composite(shrink(m.crop((x, 1095, x + w, 1485)), (44, 96)), (i * 44, 0))
    out.save(ART / "wire.png", optimize=True)
    strip("baron", 26, [(160, 97, 1079, 1354), (1548, 97, 1078, 1354)], 100 / 1354, (88, 104), flip=True)
    m = keyed(27)
    out = Image.new("RGBA", (80, 40), (0, 0, 0, 0))
    for i, (x0, x1, stem) in enumerate(((146, 510, (276, 356)), (606, 1000, (700, 940)))):
        mask = Image.new("L", m.size, 0)
        d = ImageDraw.Draw(mask)
        d.ellipse((x0, 660, x1, 956), fill=255)
        d.rectangle((stem[0], 600, stem[1], 690), fill=255)
        part = Image.new("RGBA", m.size, (0, 0, 0, 0))
        part.paste(m, (0, 0), mask)
        out.alpha_composite(shrink(part.crop((x0, 600, x1, 956)), (38, 36)), (i * 40 + 1, 4))
    out.save(ART / "lamp.png", optimize=True)
    fitted("crumble", m, (1136, 580, 420, 374), (32, 32))
    fitted("coffin", m, (1744, 590, 868, 364), (64, 26))
    for name in ("ghost", "bat", "pumpkin", "broom", "loader", "magnet", "press", "wire", "baron", "lamp", "crumble", "coffin"):
        no_pink(name)
    for name in ("baron", "press", "coffin", "crumble"):
        whole(name)
    ground("keep", 28)
    ground("scrap", 29)
    backdrops(30, (("bg_keep", (26, 16, 40)), ("bg_scrap", (90, 70, 60))))
    # the goal: two posts, as one picture, apart as the game stands them (the left post at x 12,
    # the right at 72); its key turning; the spark
    m = keyed(31)
    posts = Image.new("RGBA", (96, 192), (0, 0, 0, 0))
    for at, x in ((12, 183), (72, 699)):
        posts.alpha_composite(shrink(m.crop((x, 177, x + 162, 958)), (24, 192)), (at - 12, 0))
    posts.save(ART / "goal_posts.png", optimize=True)
    strip("goal_key", m, [(1066, 647, 322, 196), (1513, 601, 253, 265), (1903, 601, 230, 311), (2293, 647, 299, 219)], 32 / 311, (40, 36), middle=True)
    strip("spark", m, [(255, 1139, 174, 186), (583, 1094, 256, 267)], 20 / 267, (24, 24), middle=True)
    for name in ("goal_posts", "goal_key", "spark"):
        no_pink(name)
    for piece in ("bl", "br"):                     # its own are black inside
        Image.open(ART / "t_keep_g_b.png").save(ART / f"t_keep_g_{piece}.png")
    for piece in "tl t tr l m r bl b br one".split():
        whole(f"t_keep_g_{piece}")


def worlds_2_to_6():
    m = keyed(13)
    strip("crab", m, [(114, 51, 345, 253), (596, 120, 390, 184)], 46 / 345, (56, 40))
    strip("fish", m, [(126, 361, 333, 218), (596, 361, 344, 218)], 42 / 333, (48, 32), flip=True)
    strip("soldier", m, [(125, 613, 220, 299), (607, 613, 225, 299)], 46 / 299, (40, 48), flip=True)
    strip("drone", m, [(126, 946, 276, 230), (608, 934, 264, 253)], 38 / 276, (44, 40), flip=True)
    fitted("cart", m, (126, 1244, 655, 246), (96, 34))
    m = keyed(14)
    fitted("item_prop", m, (126, 636, 287, 241), (32, 27))
    strip("map_shop", m, [(481, 464, 459, 482), (1020, 453, 448, 493)], 56 / 482, (60, 60), middle=True)
    strip("dome", m, [(1559, 647, 299, 230), (1938, 636, 298, 241), (2327, 647, 299, 230)], 64 / 299, (68, 56))
    ground("coast", 15)
    ground("train", 16)
    # the hive sheet has an extra row of things, so its last pieces sit higher
    g = ground("hive", 17, ((127, 375), (522, 364), (906, 182)), (1883, 820, 349, 172), (1871, 1016, 385, 346))
    for piece, x, y, h in (("belt_r", 144, 1400, 301), ("belt_l", 503, 1400, 301), ("honey", 863, 1399, 302), ("track", 1223, 1436, 228),
                           ("water_top", 1583, 1399, 302), ("water", 1943, 1520, 160)):      # below its bright top edge
        tile(f"t_{piece}", g, (x, y, 314, h), solid=piece.startswith("belt"))
        if piece.startswith("water"):            # seen through
            im = Image.open(ART / f"t_{piece}.png").convert("RGBA")
            im.putalpha(im.getchannel("A").point(lambda v: v * 150 // 255))
            im.save(ART / f"t_{piece}.png", optimize=True)
    backdrops(18, (("bg_coast", (206, 236, 240)), ("bg_train", (250, 214, 190)), ("bg_hive", (52, 30, 14))))

    m = keyed(19)
    strip("dancer", m, [(172, 51, 230, 356), (596, 51, 242, 356)], 46 / 356, (40, 48), flip=True)
    strip("metronome", m, [(149, 441, 276, 368)], 54 / 368, (48, 56))
    strip("plane", m, [(115, 865, 321, 173), (539, 877, 333, 160)], 42 / 321, (48, 28), flip=True)
    strip("balloon", m, [(172, 1095, 185, 390), (595, 1106, 185, 379)], 54 / 390, (36, 56))
    m = keyed(20)
    out = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
    for i, x in enumerate((171, 608, 1089, 1537)):
        out.alpha_composite(shrink(m.crop((x, 120, x + 300, 407)), (32, 32)), (i * 32, 0))
    out.save(ART / "beat_block.png", optimize=True)
    strip("drum", m, [(137, 567, 402, 402)], 128 / 402, (136, 136), middle=True)
    fitted("pin", m, (699, 728, 631, 81), (64, 16))
    fitted("chime", m, (1490, 601, 333, 334), (32, 32))
    fitted("kite", m, (103, 1150, 1066, 278), (92, 24))          # from its flat top down: where Rivet stands
    # (its string came out too thin to see: the build's is kept)
    ground("city", 21)
    ground("sky", 22)
    backdrops(23, (("bg_city", (40, 20, 48)), ("bg_sky", (214, 236, 252))))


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
    worlds_2_to_6()
    worlds_7_and_8()
    print(f"{len(list(ART.glob('*.png')))} pictures in {ART}")


if __name__ == "__main__":
    main()
