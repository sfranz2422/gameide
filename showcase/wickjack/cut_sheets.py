#!/usr/bin/env python3
"""
Cuts the teacher's Gemini pictures (raw/01.jpeg … 03.jpeg, PROMPTS.md) into art/:
the title and the table, fitted to the screen, and the coins, keyed off their magenta
and split where the gaps between them are. build.py uses what's here and Gloomwick's
pictures for the rest.

    python3 showcase/wickjack/cut_sheets.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
RAW, ART = HERE / "raw", HERE / "art"
SCREEN = (1024, 576)


def raw(n):
    return Image.open(RAW / f"{n:02d}.jpeg").convert("RGB")


def screen(n):
    im = raw(n)
    k = max(SCREEN[0] / im.width, SCREEN[1] / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - SCREEN[0]) // 2, (im.height - SCREEN[1]) // 2
    return im.crop((x, y, x + SCREEN[0], y + SCREEN[1]))


def key_magenta(im):
    """Magenta out, the colour taken back out of soft edges so there's no pink rim."""
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = np.clip((np.minimum(r, b) - g - 60) / 90, 0, 1)        # 1 on the background
    alpha = 1 - pink
    out = a.copy()
    keep = alpha > 0.01
    for c in (0, 2):                                               # take the magenta's share back out
        out[..., c] = np.where(keep, np.clip((a[..., c] - 255 * pink) / np.maximum(alpha, 0.01), 0, 255), 0)
    rgba = np.dstack([out, alpha * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def pieces(im):
    """The things in a row, cut where whole columns are clear, each trimmed to itself."""
    a = np.asarray(im)[..., 3] > 40
    cols = a.any(axis=0)
    out, x = [], 0
    while x < len(cols):
        if cols[x]:
            x0 = x
            while x < len(cols) and cols[x]:
                x += 1
            if x - x0 > 20:
                out.append(im.crop((x0, 0, x, im.height)).crop(im.crop((x0, 0, x, im.height)).getbbox()))
        x += 1
    return out


def main():
    ART.mkdir(exist_ok=True)
    screen(1).save(ART / "title_art.png")
    screen(2).save(ART / "table.png")
    stack, one, purse = pieces(key_magenta(raw(3)))
    for name, im in (("coin", stack), ("coin_one", one), ("purse", purse)):
        im.thumbnail((128, 128), Image.LANCZOS)
        im.save(ART / f"{name}.png")
    print(f"{len(list(ART.glob('*.png')))} pictures in {ART}")


if __name__ == "__main__":
    main()
