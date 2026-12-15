#!/usr/bin/env python3
"""
Cuts the teacher's Gemini pictures (raw/01.jpeg … 20.jpeg, PROMPTS.md) into art/, which
build.py uses in place of its stand-ins.

    python3 showcase/rattletrap/cut_sheets.py && python3 showcase/rattletrap/build.py

The magenta came back dull (about 200, 60, 120), near enough to Bandit's red seat and the
balloon that color alone can't tell them apart at their edges, so what's cleared is what
joins the edge of the sheet, plus flat patches of it shut inside a drawing (between the
spokes, through the steel frame). Everything here has a dark outline to stop at.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ART = HERE / "art"


def raw(n):
    return Image.open(HERE / "raw" / f"{n:02d}.jpeg").convert("RGB")


def key_magenta(im, near=46, flat=30, least=60):
    """The picture with its magenta cleared. The background is measured for each part of
    the sheet (it's a little lighter in the middle)."""
    a = np.asarray(im).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    magenta = (b - g > 25) & (r - b > 20) & (r > 150) & (g < 130)
    if not magenta.any() or (np.minimum(r, b) - g > 150).mean() > 0.1:
        magenta = np.minimum(r, b) - g > 90                    # pictures 10 on came on pure magenta
        near = 130
    back = np.median(a[magenta], axis=0)
    off = np.sqrt(((a - back) ** 2).sum(-1))
    like = magenta & (off < near)
    ids, n = ndimage.label(like)
    edge = set(np.unique(np.concatenate([ids[0], ids[-1], ids[:, 0], ids[:, -1]]))) - {0}
    size = np.bincount(ids.ravel())
    mean = ndimage.mean(off, ids, range(n + 1))
    clear = np.isin(ids, [i for i in range(1, n + 1) if i in edge or (size[i] >= least and mean[i] < flat)])
    clear = ndimage.binary_dilation(clear, iterations=3)       # the soft rim the JPEG left
    alpha = Image.fromarray(np.where(clear, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    # Magenta seen through something (the fan's blurred blades) goes grey.
    pink = np.clip((np.minimum(r, b) - g - 8) / 30, 0, 1)[..., None]
    grey = (a.mean(-1, keepdims=True) * 0.85 + 40) * np.array([0.94, 1.0, 1.0])
    out = Image.fromarray((a * (1 - pink) + grey * pink).clip(0, 255).astype("uint8")).convert("RGBA")
    out.putalpha(alpha)
    return out


def crop(im):
    """Without the empty edge (or specks of a few pixels)."""
    solid = np.asarray(im.getchannel("A")) > 128
    ids, n = ndimage.label(solid)
    size = np.bincount(ids.ravel())
    keep = np.isin(ids, [i for i in range(1, n + 1) if size[i] > 400])
    ys, xs = np.where(keep)
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def cells(n, across, down):
    im = key_magenta(raw(n))
    w, h = im.width / across, im.height / down
    return [crop(im.crop((round(c * w), round(r * h), round((c + 1) * w), round((r + 1) * h)))) for r in range(down) for c in range(across)]


def fit(im, w, h, size, at="middle", stretch=False):
    """The picture w × h (or as big as fits in that) on an empty canvas of this size. Saved
    at 4 times the game's pixels, so the build can shrink it once, from something sharp."""
    k = min(w / im.width, h / im.height)
    to = (w, h) if stretch else (im.width * k, im.height * k)
    small = im.resize((round(to[0] * 4), round(to[1] * 4)), Image.LANCZOS)
    box = Image.new("RGBA", (size[0] * 4, size[1] * 4), (0, 0, 0, 0))
    x = (box.width - small.width) // 2
    y = box.height - small.height if at == "foot" else (box.height - small.height) // 2
    box.paste(small, (x, max(0, y)))
    return box


def save(name, im):
    im.save(ART / f"{name}.png")


def whole_wheel(im):
    """The cart wheel came with the bracket that holds it, which would go round with it.
    One clean fifth of it (there are five spokes), from the side away from the bracket,
    makes the other four."""
    # The bracket sticks up and to the right, so the wheel is what touches the left and bottom.
    a = np.asarray(im)
    solid = a[..., 3] > 128
    h, w = solid.shape
    rows = np.where(solid[:, :6].any(1))[0]
    cols = np.where(solid[-6:].any(0))[0]
    cy, cx = rows.mean(), cols.mean()
    r = (cx + (h - cy)) / 2
    n = round(r * 2)
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2
    ang, far = np.degrees(np.arctan2(yy, xx)), np.hypot(xx, yy)
    # Angles go round from the right, down: the clean fifth is centred on straight down-left.
    middle = 126
    turn = np.round((ang - middle) / 72) * 72
    src = np.radians(ang - turn)
    sx, sy = cx + far * np.cos(src), cy + far * np.sin(src)
    f = a.astype(float)
    out = np.stack([ndimage.map_coordinates(f[..., c], [sy, sx], order=1, mode="constant") for c in range(4)], -1)
    out[..., 3][far > r - 1] = 0
    return Image.fromarray(out.clip(0, 255).astype("uint8"))


def running(im, inset, down):
    """The same picture with what's inside its frame shaken down a little."""
    w, h = im.size
    i = round(w * inset)
    inner = im.crop((i, i, w - i, h - i - down))
    out = im.copy()
    out.paste(Image.new("RGBA", (w - 2 * i, down), (0, 0, 0, 0)), (i, i))
    out.paste(inner, (i, i + down))
    return out


def flag_on_a_pole(im):
    """The flag stood straight, on a pole long enough to see from far off: Gemini's leans."""
    im = crop(im.rotate(-6.8, Image.BICUBIC, expand=True))
    a = np.asarray(im)[..., 3] > 128
    foot = np.where(a[int(im.height * 0.93)])[0]
    x1, x2 = int(foot.min()) - 2, int(foot.max()) + 3
    k = 58 * 4 / im.width
    flag = im.resize((58 * 4, round(im.height * k)), Image.LANCZOS)
    x1, x2 = round(x1 * k), round(x2 * k)
    y = round(flag.height * 0.9)
    bit = flag.crop((x1, y - 24, x2, y))
    out = Image.new("RGBA", (72 * 4, 132 * 4), (0, 0, 0, 0))
    left = 12 * 4 - (x1 + x2) // 2                # the pole's middle on the sprite's origin
    for yy in range(y - 24, out.height, 24):
        out.paste(bit, (left + x1, yy))
    top = flag.crop((0, 0, flag.width, y))
    out.paste(top, (left, 0))
    return out


def ball(im):
    """The round part of the buoy, without the ring on its top: physics has it as a circle."""
    w = im.width
    im = im.crop((0, im.height - w, w, im.height))
    yy, xx = np.mgrid[0:w, 0:w] - (w - 1) / 2
    a = np.asarray(im).copy()
    a[..., 3][np.hypot(xx, yy) > w / 2] = 0
    return Image.fromarray(a)


def place(art, first, far_haze, near_haze, dirt_to, near_foot=300):
    """The four pictures of one of the other places: sky, far, near and ground, in that order."""
    save("sky" + art, raw(first).resize((960, 540), Image.LANCZOS))
    far = key_magenta(raw(first + 1))
    far = loop(haze(far, *far_haze), 200).resize((960, round(960 * far.height / (far.width - 200))), Image.LANCZOS)
    save("far" + art, standing(far, 420, 360))
    near = key_magenta(raw(first + 2))
    near = loop(haze(near, *near_haze), 120).resize((960, round(960 * near.height / (near.width - 120))), Image.LANCZOS)
    save("near" + art, standing(near, 410, near_foot))
    save("dirt" + art, ground(first + 3, dirt_to))


def standing(im, high, foot):
    """The strip with its bottom at `foot` on a canvas this high, and its own ground under it."""
    out = Image.new("RGBA", (im.width, foot))
    out.paste(im, (0, foot - im.height))
    return deeper(out, high - foot)


def haze(im, colour, much):
    """Further away: everything nearer one color, so it stays behind the car."""
    rgb = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, colour), much).convert("RGBA")
    rgb.putalpha(im.getchannel("A"))
    return rgb


def deeper(im, rows):
    """More of the strip's own ground under it, so a pit in the road never shows its end."""
    out = Image.new("RGBA", (im.width, im.height + rows))
    out.paste(im, (0, 0))
    out.paste(Image.new("RGBA", (im.width, rows), im.crop((0, im.height - 3, im.width, im.height)).resize((1, 1), Image.BOX).getpixel((0, 0))[:3] + (255,)), (0, im.height))
    k = 24           # its last rows fade into that
    a = np.asarray(out).astype(float)
    t = np.linspace(0, 1, k)[:, None, None]
    a[im.height - k:im.height] = a[im.height - k:im.height] * (1 - t) + a[im.height + 1] * t
    return Image.fromarray(a.astype("uint8"))


def loop(im, over):
    """Makes a strip's right end run into its left one, fading over this many pixels."""
    a = np.asarray(im).astype(float)
    w = im.width - over
    k = np.linspace(0, 1, over)[None, :, None]
    a[:, :over] = a[:, :over] * k + a[:, w:] * (1 - k)
    return Image.fromarray(a[:, :w].clip(0, 255).astype("uint8"))


def ground(n=7, quiet=(96, 58, 40)):
    """Earth 512 wide that repeats: the picture at a quarter size, beside itself the other
    way round, so both ends meet. Below the picture it goes on as its darkest earth."""
    im = raw(n)
    im = im.crop((0, round(im.height * 0.12), im.width, im.height))      # not the line of rocks at the top
    im = Image.blend(im, Image.new("RGB", im.size, quiet), 0.25)   # quieter than the car
    one = im.resize((512, round(im.height * 512 / im.width)), Image.LANCZOS)
    wide = Image.new("RGB", (1024, one.height))
    wide.paste(one, (0, 0))
    wide.paste(one.transpose(Image.FLIP_LEFT_RIGHT), (512, 0))
    out = Image.new("RGB", (1024, 1240), wide.resize((1, 1), box=(0, one.height - 12, 1024, one.height)).getpixel((0, 0)))
    out.paste(wide, (0, 0))
    k = 60
    base = np.asarray(out).astype(float)
    t = np.linspace(0, 1, k)[:, None, None]
    base[one.height - k:one.height] = base[one.height - k:one.height] * (1 - t) + base[one.height + 1] * t
    return Image.fromarray(base.astype("uint8"))


def phase_2():
    """Pictures 10-20: the new parts and junk, the snow, the marsh, and the postcards."""
    cell = (64, 64)
    spring, shut, wide, snow, drum, paddle = cells(10, 3, 2)
    save("part_spring", fit(spring, 64, 64, cell, stretch=True))
    save("part_umbrella_0", fit(shut, 64, 64, cell))
    save("part_umbrella_1", fit(wide, 64, 64, cell))
    save("part_snow", fit(snow, 63, 63, cell, stretch=True))
    save("part_drum", fit(drum, 64, 64, cell, stretch=True))
    save("part_paddle", fit(paddle, 63, 63, cell, stretch=True))
    snowball, ice, snowman, buoy, log, crate = cells(11, 3, 2)
    save("snowball", fit(snowball, 62, 62, cell, stretch=True))
    save("ice_block", fit(ice, 64, 64, cell, stretch=True))
    save("snowman", fit(snowman, 100, 100, (100, 100), "foot", stretch=True))
    save("buoy", fit(ball(buoy), 61, 61, cell, stretch=True))
    save("log", fit(log, 62, 62, cell, stretch=True))
    save("fish_crate", fit(crate, 64, 64, cell, stretch=True))
    place("_1", 12, ((176, 200, 214), 0.35), ((150, 172, 192), 0.55), (52, 66, 84))
    place("_2", 16, ((206, 212, 190), 0.3), ((166, 174, 146), 0.5), (70, 52, 32), 245)      # a flatter strip: raised, or the road hides it
    for k, card in enumerate(cells(20, 3, 1)):
        save(f"postcard_{k}", fit(card, 118, 90, (118, 90), stretch=True))


def main():
    ART.mkdir(exist_ok=True)
    for f in ART.glob("*.png"):
        f.unlink()
    cell = (64, 64)
    crate, steel, *faces = cells(1, 3, 2)
    save("part_crate", fit(crate, 64, 64, cell, stretch=True))
    save("part_steel", fit(steel, 64, 64, cell, stretch=True))
    for k, im in enumerate(faces):          # smiling, scared, cheering, dizzy: the seat in one place in all four
        save(f"part_driver_{k}", fit(im, 64, 64 * im.height / im.width, cell, "foot"))
    motor, still, blur, full, empty, balloon = cells(2, 3, 2)
    save("part_motor_0", fit(motor, 64, 64, cell, stretch=True))
    save("part_motor_1", fit(running(motor, 0.13, 12), 64, 64, cell, stretch=True))
    save("part_fan_0", fit(still, 64, 64, cell, stretch=True))
    save("part_fan_1", fit(blur, 64, 64, cell, stretch=True))
    save("part_fan_2", fit(running(blur, 0.13, 8), 64, 64, cell, stretch=True))
    save("part_rocket_0", fit(full, 64, 64, cell))
    save("part_rocket_1", fit(empty, 64, 64, cell))
    balloon = crop(balloon.crop((0, 0, balloon.width, round(balloon.height * 0.86))))     # the game draws the string
    save("part_balloon", fit(balloon, 64, 62, cell))
    wheel, tire, barrel, box, fridge, plank = cells(3, 3, 2)
    save("part_wheel", fit(whole_wheel(wheel), 49, 49, cell))
    save("part_tire", fit(tire, 62, 62, cell, stretch=True))
    save("barrel", fit(barrel, 61, 61, cell, stretch=True))
    save("box", fit(box, 64, 60, (64, 60), stretch=True))
    save("fridge", fit(fridge, 72, 116, (72, 116), stretch=True))
    save("plank", fit(plank, 96, 20, (96, 20), stretch=True))
    sky = raw(4).resize((960, 540), Image.LANCZOS)
    save("sky", sky)
    far = haze(key_magenta(raw(5)), (226, 186, 148), 0.5)
    save("far", deeper(loop(far, 200).resize((960, 360), Image.LANCZOS), 60))
    near = haze(key_magenta(raw(6)), (206, 158, 122), 0.62)
    save("near", deeper(loop(near, 120).resize((960, 300), Image.LANCZOS), 110))
    save("dirt", ground())
    save("title", raw(8).resize((960, 540), Image.LANCZOS))
    flag, star, gone = cells(9, 3, 1)
    save("flag", flag_on_a_pole(flag))
    save("star_0", fit(star, 64, 64, cell))
    save("star_1", fit(gone, 64, 64, cell))
    phase_2()
    print(f"{len(list(ART.glob('*.png')))} pictures in {ART}")


if __name__ == "__main__":
    main()
