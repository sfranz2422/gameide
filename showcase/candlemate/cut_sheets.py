"""Cuts the teacher's Gemini pictures (raw/, made from PROMPTS.md) into art/, which the
build reads: the two rows of pieces, the board, the title and the room.

    python3 showcase/candlemate/cut_sheets.py

Rerun it when a picture in raw/ changes, then the build.
"""
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).parent
RAW = HERE / "raw"
ART = HERE / "art"

# Gloomwick's cutter keys magenta the way these sheets need (its soft edge, the pink taken back out)
_spec = importlib.util.spec_from_file_location("gloom_cut", HERE.parent / "gloom" / "cut_sheets.py")
GC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GC)



def raw(n):
    """Candlemate's own sheet (Gloomwick's raw() reads its own folder)."""
    return Image.open(RAW / f"{n}.jpeg").convert("RGB")


KINDS = ["pawn", "knight", "bishop", "rook", "queen", "king"]
PIECE = 128            # the build's frame for a piece, drawn at half size on a 64-pixel square
# How tall each piece stands in its frame. Gemini drew them as tall statues: at one scale a pawn was
# 18 pixels wide on the board and hard to tell from a bishop, so each kind is cut to a height of its
# own, still in chess's order of height.
HEIGHT = {"pawn": 88, "knight": 104, "bishop": 110, "rook": 98, "queen": 116, "king": 122}

# The board: where the 8 × 8 squares are in raw/03.jpeg (the dark line inside the frame, measured on
# both axes), and the frame the game wants round them (24 of 512, as build.py's board).
GRID = (155, 1889)
FRAME = 24


def pieces(n, colour):
    """One row of six pieces, each standing on the frame's bottom, in the middle."""
    im = GC.key_out(raw(n))
    boxes, labels = GC.drawings(im)
    boxes = sorted(boxes, key=lambda b: b[0])
    assert len(boxes) == 6, f"sheet {n}: {len(boxes)} pieces, wanted 6"
    for kind, b in zip(KINDS, boxes):
        part = GC.part_of(im, labels, b)
        part = part.crop(part.getchannel("A").getbbox())
        h = HEIGHT[kind]
        w = round(part.width * h / part.height)
        if w > PIECE - 12:                      # a wide piece (the knight's head) fits across, too
            w, h = PIECE - 12, round(h * (PIECE - 12) / w)
        small = part.resize((w, h), Image.LANCZOS)
        if colour == "white":
            small = outlined(small, (34, 22, 14))
        else:                                   # an ember line: dark iron vanished on the dark squares
            small = outlined(small, (176, 52, 34), 2)
        frame = Image.new("RGBA", (PIECE, PIECE), (0, 0, 0, 0))
        frame.alpha_composite(shadowed(small), ((PIECE - small.width) // 2 - 2, PIECE - 2 - small.height))
        name = f"piece_{colour}_{kind}"
        frame.save(ART / f"{name}.png", optimize=True)
        print(f"  {name}  {w}×{h}")


def outlined(part, colour, width=3):
    """An ink line round a pale piece, so it reads on the pale squares."""
    pad = width + 1
    big = Image.new("RGBA", (part.width + 2 * pad, part.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(part, (pad, pad))
    a = np.asarray(big.getchannel("A")) > 90
    ring = ndimage.binary_dilation(a, iterations=width)
    line = Image.new("RGBA", big.size, colour + (0,))
    line.putalpha(Image.fromarray((ring * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
    line.alpha_composite(big)
    return line


def shadowed(part):
    """A soft shadow down and to the right, as from the candle: the piece stands off the stone."""
    pad = 6
    out = Image.new("RGBA", (part.width + 2 * pad, part.height + pad), (0, 0, 0, 0))
    shadow = Image.new("RGBA", part.size, (0, 0, 0, 0))
    shadow.putalpha(part.getchannel("A").point(lambda v: v * 0.55))
    out.alpha_composite(shadow, (pad + 3, 4))
    out = out.filter(ImageFilter.GaussianBlur(2.5))
    out.alpha_composite(part, (pad, 0))
    return out


def board():
    im = raw("03")
    g0, g1 = GRID
    pad = (g1 - g0) / 512 * FRAME
    box = tuple(round(v) for v in (g0 - pad, g0 - pad, g1 + pad, g1 + pad))
    im.crop(box).resize((560, 560), Image.LANCZOS).convert("RGBA").save(ART / "board.png", optimize=True)
    print("  board  560×560")


def whole(n, name):
    im = raw(n).resize((1024, 576), Image.LANCZOS)
    im.convert("RGBA").save(ART / f"{name}.png", optimize=True)
    print(f"  {name}  1024×576")


def main():
    ART.mkdir(exist_ok=True)
    pieces("01", "white")
    pieces("02", "black")
    board()
    whole("04", "title_art")
    whole("05", "room_art")


if __name__ == "__main__":
    main()
