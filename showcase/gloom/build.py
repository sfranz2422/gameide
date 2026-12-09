#!/usr/bin/env python3
"""
Builds the showcase game "Gloomwick" as a GameIDE project zip: a poker-hand
deck-builder in the dark. Play hands to reach each chamber's score, three chambers
a floor, ever deeper; a Warden waits at the end of each floor with a curse, and
Dread burns your candle down. The board is the deepest floor reached.

    python3 showcase/gloom/build.py      # → showcase/gloom/out/Gloomwick.zip (and project.json)

The pictures are to be the teacher's Gemini art (PROMPTS.md), cut into art/ by
cut_sheets.py once they arrive. Any picture not in art/ is a stand-in drawn here,
so the game builds and plays with only this file and game/.

The cards themselves are made here either way: a blank card (art/card_blank.png or
a drawn one), the suit's emblems laid out as pips, the rank in Cinzel, and for a
Knave, Queen or King their portrait (art/face_<suit>_<rank>.png).

THE GAME IS OBJECTS: Title, Path, Table and End are the screens; a Card is a card
on the table; a Button is a button. Every number is game/_1rules.py; every rule is
game/_2cards.py.
"""
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
_tw = _load("thornwood_build", HERE.parent / "build.py")
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
VIEW_W, VIEW_H = GAME["VIEW_W"], GAME["VIEW_H"]
SUITS, RANKS, WARDENS, CHAMBERS = GAME["SUITS"], GAME["RANKS"], GAME["WARDENS"], GAME["CHAMBERS"]
SUIT_COLOURS, RANK_MARKS = GAME["SUIT_COLOURS"], GAME["RANK_MARKS"]
RELICS, RITES = GAME["RELICS"], GAME["RITES"]
ART = HERE / "art"
FONTS = HERE / "fonts"
CINZEL = FONTS / "cinzel-latin-700-normal.woff2"
ALEGREYA = FONTS / "alegreya-sans-latin-700-normal.woff2"
CARD = (168, 236)       # a card's picture; the game draws it at half this
S = 3                   # stand-ins are drawn 3 times bigger and shrunk, for smooth edges


class Gloomwick(_tw.Project):
    SMALL_PICTURES = True       # WebP where it looks the same (build.small_picture): Render's bandwidth

    def font(self, name, path):
        self.p["fonts"].append({"id": _tw.new_id(), "name": name, "asset": self.asset(path.read_bytes(), "woff2")})

    def write(self, path):
        import zipfile
        index = {i: f"assets/{i}.{ext}" for i, (_, ext) in self.assets.items()}
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("project.json", json.dumps(self.p, indent=1))
            z.writestr("assets/index.json", json.dumps(index, indent=1))
            for i, (data, ext) in self.assets.items():
                z.writestr(index[i], data)
            z.writestr("README.txt", f"{self.p['name']}\n\nA GameIDE project. To open it, go to GameIDE's front page and use Import.\n"
                       "Pictures made with Google Gemini (stand-ins drawn by its build).\n"
                       "Type: Cinzel and Alegreya Sans (SIL Open Font License 1.1, below).\n\n"
                       + (FONTS / "Cinzel-OFL.txt").read_text() + "\n\n" + (FONTS / "AlegreyaSans-OFL.txt").read_text())


def have(name):
    return (ART / f"{name}.png").exists()


def art(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


def fit_into(im, size, fill=False):
    """A picture fitted inside `size` (its shape kept), in the middle of a clear box that
    size; with `fill`, it covers the box and the overflow is cut off."""
    k = (max if fill else min)(size[0] / im.width, size[1] / im.height)
    small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.alpha_composite(small, ((size[0] - small.width) // 2, (size[1] - small.height) // 2)) if not fill else \
        out.paste(small, ((size[0] - small.width) // 2, (size[1] - small.height) // 2))
    return out


def picture(name, size, stand_in, fill=False):
    if have(name):
        return fit_into(art(name), size, fill)
    return stand_in()


def canvas(size, colour=(0, 0, 0, 0)):
    return Image.new("RGBA", (size[0] * S, size[1] * S), colour)


def done(im, size):
    return im.resize(size, Image.LANCZOS)


def B(*v):
    return tuple(x * S for x in v)


def rgb(hexcolour):
    return tuple(int(hexcolour[i:i + 2], 16) for i in (1, 3, 5))


def noise(size, seed, lo, hi):
    """Grainy stone or parchment: random specks, blurred."""
    rng = random.Random(seed)
    im = Image.new("L", size)
    im.putdata([rng.randint(lo, hi) for _ in range(size[0] * size[1])])
    return im.filter(ImageFilter.GaussianBlur(1.2))


# ---------------------------------------------------------------- emblems

def emblem_stand_in(suit, px=96):
    """A suit's emblem, drawn: a candle, a bone, a key, a crow."""
    im = canvas((px, px))
    d = ImageDraw.Draw(im)
    c = rgb(SUIT_COLOURS[suit])
    ink = (30, 22, 18)
    k = px / 96
    def P(*v):
        return tuple(round(x * k * S) for x in v)
    if suit == "candles":
        d.rounded_rectangle(P(36, 38, 60, 86), radius=4 * S, fill=(232, 222, 190), outline=ink, width=3 * S)
        d.polygon(P(48, 8, 60, 30, 48, 38, 36, 30), fill=c, outline=ink)
        d.ellipse(P(43, 20, 53, 34), fill=(255, 240, 180))
        d.rectangle(P(28, 84, 68, 90), fill=ink)
    elif suit == "bones":
        d.rounded_rectangle(P(22, 42, 74, 54), radius=5 * S, fill=c, outline=ink, width=3 * S)
        for x, y in ((18, 38), (18, 54), (78, 38), (78, 54)):
            d.ellipse(P(x - 9, y - 9, x + 9, y + 9), fill=c, outline=ink, width=3 * S)
        d.rectangle(P(24, 44, 72, 52), fill=c)
    elif suit == "keys":
        d.ellipse(P(14, 30, 46, 62), outline=c, width=7 * S)
        d.rectangle(P(44, 42, 84, 50), fill=c)
        d.rectangle(P(66, 50, 72, 62), fill=c)
        d.rectangle(P(76, 50, 82, 58), fill=c)
    else:
        d.ellipse(P(26, 36, 70, 70), fill=(40, 30, 50), outline=c, width=3 * S)
        d.ellipse(P(56, 22, 80, 46), fill=(40, 30, 50), outline=c, width=3 * S)
        d.polygon(P(78, 32, 92, 36, 78, 40), fill=c)
        d.polygon(P(28, 50, 8, 74, 40, 66), fill=(60, 44, 72), outline=c)
        d.ellipse(P(67, 29, 71, 33), fill=c)
    return done(im, (px, px))


def emblem(suit, px):
    if have(f"suit_{suit}"):
        return fit_into(art(f"suit_{suit}"), (px, px))
    return emblem_stand_in(suit, px)


# ---------------------------------------------------------------- cards

def blank_card():
    """A card with nothing on it: old bone-coloured paper in a dark frame."""
    if have("card_blank"):
        return fit_into(art("card_blank"), CARD, fill=True)
    w, h = CARD
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    paper = Image.merge("RGBA", [noise((w, h), 1, 200, 230), noise((w, h), 2, 186, 214), noise((w, h), 3, 150, 176),
                                 Image.new("L", (w, h), 255)])
    mask = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=12 * S, fill=255)
    im.paste(paper, (0, 0), mask.resize((w, h), Image.LANCZOS))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=12, outline=(40, 28, 20), width=4)
    d.rounded_rectangle((8, 8, w - 9, h - 9), radius=7, outline=(120, 92, 60), width=1)
    return im


# Where a card's pips go, as fractions of the middle box (standard playing-card spots).
PIPS = {
    2: [(0.5, 0.0), (0.5, 1.0)],
    3: [(0.5, 0.0), (0.5, 0.5), (0.5, 1.0)],
    4: [(0, 0), (1, 0), (0, 1), (1, 1)],
    5: [(0, 0), (1, 0), (0.5, 0.5), (0, 1), (1, 1)],
    6: [(0, 0), (1, 0), (0, 0.5), (1, 0.5), (0, 1), (1, 1)],
    7: [(0, 0), (1, 0), (0.5, 0.25), (0, 0.5), (1, 0.5), (0, 1), (1, 1)],
    8: [(0, 0), (1, 0), (0.5, 0.25), (0, 0.5), (1, 0.5), (0.5, 0.75), (0, 1), (1, 1)],
    9: [(0, 0), (1, 0), (0, 1 / 3), (1, 1 / 3), (0.5, 0.5), (0, 2 / 3), (1, 2 / 3), (0, 1), (1, 1)],
    10: [(0, 0), (1, 0), (0.5, 1 / 6), (0, 1 / 3), (1, 1 / 3), (0, 2 / 3), (1, 2 / 3), (0.5, 5 / 6), (0, 1), (1, 1)],
}


def face_stand_in(suit, rank, size):
    """A hooded figure in the suit's colour, for a Knave, Queen or King without its portrait."""
    w, h = size
    im = canvas(size)
    d = ImageDraw.Draw(im)
    c = rgb(SUIT_COLOURS[suit])
    dark = tuple(v // 3 for v in c)
    d.rectangle(B(0, 0, w, h), fill=(36, 28, 24))
    d.ellipse(B(w * 0.2, h * 0.55, w * 0.8, h * 1.3), fill=dark)                 # shoulders
    d.polygon(B(w * 0.5, h * 0.06, w * 0.82, h * 0.62, w * 0.18, h * 0.62), fill=c)   # hood
    d.ellipse(B(w * 0.36, h * 0.3, w * 0.64, h * 0.58), fill=(20, 14, 12))     # the face in shadow
    if rank >= 12:   # a crown for the Queen and King
        d.polygon(B(w * 0.3, h * 0.12, w * 0.38, h * 0.0, w * 0.46, h * 0.1, w * 0.54, h * 0.0,
                    w * 0.62, h * 0.1, w * 0.7, h * 0.0, w * 0.7, h * 0.14, w * 0.3, h * 0.14), fill=(220, 180, 80))
    if rank == 13:   # the King's beard
        d.polygon(B(w * 0.4, h * 0.52, w * 0.6, h * 0.52, w * 0.5, h * 0.72), fill=(200, 196, 186))
    return done(im, size)


def make_card(suit, rank):
    im = blank_card()
    w, h = CARD
    d = ImageDraw.Draw(im)
    ink = (34, 24, 18) if suit in ("bones", "crows") else tuple(int(v * 0.45) for v in rgb(SUIT_COLOURS[suit]))
    mark = RANK_MARKS.get(rank, str(rank))
    corner = ImageFont.truetype(str(CINZEL), 26 if len(mark) == 1 else 21)
    small = emblem(suit, 22)
    # the corners: rank over a small emblem, top left and (turned) bottom right
    corner_im = Image.new("RGBA", (40, 56), (0, 0, 0, 0))
    cd = ImageDraw.Draw(corner_im)
    tw = cd.textlength(mark, font=corner)
    cd.text(((40 - tw) / 2, 0), mark, font=corner, fill=ink)
    corner_im.alpha_composite(small, (9, 31))
    im.alpha_composite(corner_im, (8, 10))
    im.alpha_composite(corner_im.rotate(180), (w - 48, h - 66))
    # the middle
    box = (62, 44, w - 62, h - 44)
    if rank in PIPS:
        pip = emblem(suit, 38)
        bw, bh = box[2] - box[0], box[3] - box[1]
        for fx, fy in PIPS[rank]:
            x = box[0] + fx * bw - 19
            y = box[1] + fy * bh - 19
            p = pip if fy <= 0.5 else pip.rotate(180)
            im.alpha_composite(p, (round(x), round(y)))
    elif rank == 14:
        big = emblem(suit, 84)
        im.alpha_composite(big, ((w - 84) // 2, (h - 84) // 2))
    else:
        pw, ph = w - 96, h - 60
        portrait = fit_into(art(f"face_{suit}_{rank}"), (pw, ph), fill=True) if have(f"face_{suit}_{rank}") \
            else face_stand_in(suit, rank, (pw, ph))
        im.alpha_composite(portrait, (48, 30))
        d.rectangle((48, 30, 48 + pw - 1, 30 + ph - 1), outline=(60, 44, 30), width=2)
    return im


def card_back():
    if have("card_back"):
        return fit_into(art("card_back"), CARD, fill=True)
    w, h = CARD
    im = canvas(CARD)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(B(0, 0, w - 1, h - 1), radius=12 * S, fill=(44, 18, 20), outline=(20, 10, 8), width=4 * S)
    d.rounded_rectangle(B(10, 10, w - 11, h - 11), radius=7 * S, outline=(150, 110, 60), width=2 * S)
    for i in range(7):
        r = 10 + i * 9
        d.ellipse(B(w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), outline=(90 + i * 6, 40, 34), width=S)
    d.polygon(B(w / 2, h / 2 - 34, w / 2 + 12, h / 2 - 6, w / 2, h / 2 + 2, w / 2 - 12, h / 2 - 6), fill=(232, 160, 60))
    d.rectangle(B(w / 2 - 7, h / 2 + 2, w / 2 + 7, h / 2 + 34), fill=(220, 208, 180))
    return done(im, CARD)


# ---------------------------------------------------------------- the rooms' pictures

def table_stand_in():
    """A stone floor in the dark, a worn red cloth across the altar."""
    w, h = VIEW_W, VIEW_H
    stone = noise((w, h), 7, 18, 46)
    im = Image.merge("RGBA", [stone, stone.point(lambda v: int(v * 0.9)), stone.point(lambda v: int(v * 0.8)),
                              Image.new("L", (w, h), 255)])
    d = ImageDraw.Draw(im)
    for y in range(0, h, 64):
        d.line((0, y, w, y), fill=(10, 8, 7), width=2)
        off = 0 if (y // 64) % 2 else 48
        for x in range(off, w, 96):
            d.line((x, y, x, y + 64), fill=(10, 8, 7), width=2)
    cloth = noise((w, h), 8, 40, 70)
    red = Image.merge("RGBA", [cloth.point(lambda v: v + 40), cloth.point(lambda v: v // 3), cloth.point(lambda v: v // 3),
                               Image.new("L", (w, h), 255)])
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((250, 150, 1010, 560), radius=24, fill=255)
    im.paste(red, (0, 0), mask.filter(ImageFilter.GaussianBlur(3)))
    ImageDraw.Draw(im).rounded_rectangle((250, 150, 1010, 560), radius=24, outline=(120, 90, 40), width=2)
    return im


def title_stand_in():
    w, h = VIEW_W, VIEW_H
    im = Image.new("RGBA", (w, h), (10, 8, 8, 255))
    d = ImageDraw.Draw(im)
    for i in range(40):     # an arch of stone in the dark
        r = 520 - i * 6
        d.arc((w / 2 - r, 120 - r * 0.2, w / 2 + r, 120 + r * 1.6), 180, 360, fill=(30 + i, 24 + i // 2, 20 + i // 3), width=6)
    for x in (230, 794):    # two candles
        d.rectangle((x - 10, 330, x + 10, 470), fill=(200, 190, 160))
        d.ellipse((x - 8, 300, x + 8, 330), fill=(250, 190, 80))
    return im.filter(ImageFilter.GaussianBlur(1))


def path_stand_in():
    w, h = VIEW_W, VIEW_H
    stone = noise((w, h), 11, 14, 36)
    return Image.merge("RGBA", [stone, stone, stone.point(lambda v: int(v * 0.85)), Image.new("L", (w, h), 255)])


def door_stand_in(ch):
    w, h = 200, 260
    im = canvas((w, h))
    d = ImageDraw.Draw(im)
    frame = {"hall": (70, 60, 50), "crypt": (50, 56, 62), "warden": (90, 30, 26)}[ch]
    d.rounded_rectangle(B(0, 0, w, h), radius=4 * S, fill=frame)
    d.pieslice(B(18, 18, w - 18, 160), 180, 360, fill=(20, 14, 12))
    d.rectangle(B(18, 88, w - 18, h - 12), fill=(20, 14, 12))
    for x in range(30, w - 30, 24):
        d.rectangle(B(x, 60, x + 18, h - 16), fill=(52, 36, 24))
    d.ellipse(B(w - 56, 160, w - 44, 172), fill=(180, 140, 60))
    return done(im, (w, h))


def warden_stand_in(key):
    size = 256
    im = canvas((size, size))
    d = ImageDraw.Draw(im)
    rng = random.Random(key)
    hue = (rng.randint(60, 140), rng.randint(30, 60), rng.randint(40, 80))
    d.ellipse(B(20, 20, 236, 236), fill=(24, 16, 14), outline=(120, 40, 30), width=4 * S)
    d.ellipse(B(60, 150, 196, 300), fill=hue)
    d.polygon(B(128, 30, 196, 160, 60, 160), fill=tuple(min(255, v + 30) for v in hue))
    d.ellipse(B(96, 90, 160, 150), fill=(10, 6, 6))
    d.ellipse(B(108, 112, 118, 122), fill=(240, 220, 150))
    d.ellipse(B(138, 112, 148, 122), fill=(240, 220, 150))
    return done(im, (size, size))


def candlestick_stand_in():
    w, h = 64, 48
    im = canvas((w, h))
    d = ImageDraw.Draw(im)
    d.rectangle(B(16, 0, 48, 10), fill=(70, 56, 40), outline=(30, 22, 16), width=S)
    d.rectangle(B(28, 10, 36, 34), fill=(60, 48, 34))
    d.ellipse(B(6, 30, 58, 46), fill=(70, 56, 40), outline=(30, 22, 16), width=S)
    return done(im, (w, h))


def badge_stand_in(words, colour, shape="circle"):
    """A relic's or rite's stand-in: a dark disc (or a slab for a rite) ringed in its
    colour, with the first letters of its name."""
    size = 128
    im = canvas((size, size))
    d = ImageDraw.Draw(im)
    if shape == "circle":
        d.ellipse(B(8, 8, 120, 120), fill=(30, 22, 18), outline=colour, width=6 * S)
    else:
        d.rounded_rectangle(B(18, 8, 110, 120), radius=10 * S, fill=(40, 26, 20), outline=colour, width=6 * S)
    font = ImageFont.truetype(str(CINZEL), 40 * S)
    letters = "".join(w[0] for w in words.replace("'", "").split()[:2]).upper()
    tw = d.textlength(letters, font=font)
    d.text(((size * S - tw) / 2, 36 * S), letters, font=font, fill=colour)
    return done(im, (size, size))


def relic_colour(price):
    return (200, 200, 190) if price <= 5 else ((120, 170, 220) if price <= 7 else (230, 90, 70))


def tome_stand_in():
    size = 128
    im = canvas((size, size))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(B(22, 14, 108, 116), radius=6 * S, fill=(90, 30, 24), outline=(200, 160, 80), width=4 * S)
    d.rectangle(B(30, 14, 36, 116), fill=(200, 160, 80))
    d.ellipse(B(52, 46, 88, 82), outline=(220, 180, 90), width=4 * S)
    return done(im, (size, size))


def peddler_stand_in():
    return warden_stand_in("peddler")


def icon_picture():
    im = Image.new("RGBA", (64, 64), (14, 10, 10, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((26, 26, 38, 56), fill=(220, 208, 180))
    d.polygon((32, 6, 40, 20, 32, 26, 24, 20), fill=(240, 160, 60))
    return im


# ---------------------------------------------------------------- sounds

def make_sounds(P):
    tone, join, lowpass, mix = _tw.tone, _tw.join, _tw.lowpass, _tw.mix
    P.sound("click", tone(0.03, 500, 380, "square", 0.1))
    P.sound("tick", lowpass(tone(0.04, 0, 0, "noise", 0.3, seed=4), 0.3, 0.1))
    P.sound("nope", join(tone(0.08, 160, 130, "square", 0.12), tone(0.12, 110, 90, "square", 0.12)))
    P.sound("deal", lowpass(tone(0.12, 0, 0, "noise", 0.3, seed=5), 0.4, 0.05))
    P.sound("throw", lowpass(tone(0.2, 0, 0, "noise", 0.35, seed=6), 0.2, 0.02))
    for k in range(5):
        f = 440 * 2 ** ([0, 3, 7, 10, 12][k] / 12)
        P.sound(f"chime{k}", mix(tone(0.35, f, f, "sine", 0.3), tone(0.35, f * 2, f * 2, "sine", 0.08)))
    P.sound("flame", lowpass(tone(0.4, 0, 0, "noise", 0.4, seed=7), 0.05, 0.4))
    P.sound("tally", join(tone(0.06, 196, 196, "tri", 0.4), tone(0.3, 147, 147, "tri", 0.4)))
    P.sound("silence", join(tone(0.2, 220, 200, "sine", 0.25), tone(0.5, 200, 120, "sine", 0.2)))
    P.sound("won", join(*[tone(0.18, f, f, "tri", 0.3) for f in (220, 262, 330)], tone(0.7, 440, 440, "tri", 0.3)))
    P.sound("coin", join(tone(0.05, 1400, 1400, "square", 0.12), tone(0.18, 2100, 2100, "sine", 0.2)))
    P.sound("relic", mix(tone(0.3, 330, 330, "tri", 0.3), tone(0.3, 495, 495, "sine", 0.15)))
    P.sound("rite", join(lowpass(tone(0.25, 0, 0, "noise", 0.3, seed=9), 0.05, 0.5), tone(0.4, 262, 196, "sine", 0.3)))
    P.sound("award", join(*[tone(0.1, f, f, "tri", 0.25) for f in (392, 523, 659)], tone(0.5, 784, 784, "tri", 0.25)))
    P.sound("lost", join(tone(0.5, 110, 104, "tri", 0.4), tone(0.5, 98, 92, "tri", 0.4), tone(1.2, 82, 70, "tri", 0.4)))


# ---------------------------------------------------------------- the project

def build(out):
    P = Gloomwick("Gloomwick")
    # The board: the deepest floor each player has reached.
    P.p["settings"]["scoreboard"] = {"unit": "floor"}
    P.p["settings"]["pixelScaling"] = False
    P.font("Cinzel", CINZEL)
    P.font("Alegreya", ALEGREYA)

    P.sprite("card", [make_card(s, r) for s in SUITS for r in RANKS], (0, 0))
    P.sprite("card_back", [card_back()], (0, 0))
    P.sprite("table", [picture("table", (VIEW_W, VIEW_H), table_stand_in, fill=True)], (0, 0))
    P.sprite("title_art", [picture("title_art", (VIEW_W, VIEW_H), title_stand_in, fill=True)], (0, 0))
    P.sprite("path_art", [picture("path_art", (VIEW_W, VIEW_H), path_stand_in, fill=True)], (0, 0))
    for ch in CHAMBERS:
        P.sprite(f"door_{ch}", [picture(f"door_{ch}", (200, 260), lambda ch=ch: door_stand_in(ch))], (0, 0))
    for key, _, _ in WARDENS + [GAME["LIGHTLESS"]] + GAME["GREATER"]:
        P.sprite(f"warden_{key}", [picture(f"warden_{key}", (256, 256), lambda key=key: warden_stand_in(key))], (0, 0))
    P.sprite("candlestick", [picture("candlestick", (64, 48), candlestick_stand_in)], (0, 0))
    for s in SUITS:
        P.sprite(f"suit_{s}", [emblem(s, 64)], (32, 32))
    for key, name, _, price, _, _ in RELICS:
        P.sprite(f"relic_{key}", [picture(f"relic_{key}", (128, 128), lambda n=name, p=price: badge_stand_in(n, relic_colour(p)))], (0, 0))
    for key, name, *_ in RITES:
        P.sprite(f"rite_{key}", [picture(f"rite_{key}", (128, 128), lambda n=name: badge_stand_in(n, (200, 120, 200), "slab"))], (0, 0))
    P.sprite("tome", [picture("tome", (128, 128), tome_stand_in)], (0, 0))
    for key, words, _ in GAME["CAMP"]:
        P.sprite(f"camp_{key}", [picture(f"camp_{key}", (128, 128), lambda w=words: badge_stand_in(w.split()[0], (230, 150, 70)))], (0, 0))
    P.sprite("peddler", [picture("peddler", (256, 256), peddler_stand_in, fill=True)], (0, 0))
    P.sprite("shop_art", [picture("shop_art", (VIEW_W, VIEW_H), path_stand_in, fill=True)], (0, 0))
    P.sprite("camp_art", [picture("camp_art", (VIEW_W, VIEW_H), title_stand_in, fill=True)], (0, 0))
    for key, name, _ in GAME["OMENS"]:
        P.sprite(f"omen_{key}", [picture(f"omen_{key}", (128, 128), lambda n=name: badge_stand_in(n, (170, 130, 210)))], (0, 0))
    for key, name, _ in GAME["SCARS"]:
        P.sprite(f"trait_{key}", [picture(f"trait_{key}", (128, 128), lambda n=name: badge_stand_in(n, (210, 70, 60)))], (0, 0))
    for key, name, _ in GAME["RESOLVES"]:
        P.sprite(f"trait_{key}", [picture(f"trait_{key}", (128, 128), lambda n=name: badge_stand_in(n, (140, 200, 150)))], (0, 0))
    for key, name, _, _ in GAME["PILGRIMS"]:
        P.sprite(f"pilgrim_{key}", [picture(f"pilgrim_{key}", (256, 256), lambda k=key: warden_stand_in(k), fill=True)], (0, 0))
    P.sprite("award", [picture("award", (128, 128), lambda: badge_stand_in("Award", (232, 184, 90)))], (0, 0))
    P.sprite("victory_art", [picture("victory_art", (VIEW_W, VIEW_H), title_stand_in, fill=True)], (0, 0))
    P.sprite("icon", [icon_picture()], (0, 0))
    make_sounds(P)

    for f in sorted((HERE / "game").glob("_*.py")):
        head, _ = _tw.read_code(f)
        P.script(head.get("script", f.stem.strip("_")), f.read_text())
    files = sorted(f for f in (HERE / "game").glob("*.py") if not f.name.startswith("_"))
    parsed = {f.stem: _tw.read_code(f) for f in files}
    for name, (head, _) in parsed.items():
        P.obj(name, depth=int(head.get("depth", 0)), visible=head.get("visible", "yes") == "yes")
    for name, (head, events) in parsed.items():
        o = next(x for x in P.p["objects"] if x["name"] == name)
        if head.get("sprite"):
            o["sprite"] = P.sprite_id(head["sprite"])
        for ev, code in events:
            o["events"].append({"id": _tw.new_id(), "key": _tw.event_key(ev, P), "mode": "python", "code": code})

    def room(name, placed, colour="#0b0807"):
        lid = _tw.new_id()
        P.p["rooms"].append({
            "id": _tw.new_id(), "name": name, "width": VIEW_W, "height": VIEW_H, "background": colour,
            "gridWidth": 16, "gridHeight": 16, "snap": False,
            "layers": [{"id": lid, "name": "Instances", "kind": "instances", "depth": 0, "visible": True, "locked": False}],
            "camera": {"enabled": True, "width": VIEW_W, "height": VIEW_H, "follow": None, "smoothing": 0},
            "instances": [{"id": _tw.new_id(), "object": P.obj_id(o), "layer": lid, "x": x, "y": y,
                           "scaleX": 1, "scaleY": 1, "angle": 0, "code": ""} for o, x, y in placed],
        })

    # The title first: the game starts in the first room.
    room("Title", [("Title", 0, 0)])
    room("Path", [("Path", 0, 0)])
    room("Table", [("Table", 0, 0)])
    room("End", [("End", 0, 0)])
    room("Peddler", [("Peddler", 0, 0)])
    room("Camp", [("Camp", 0, 0)])
    room("Pilgrims", [("Pilgrims", 0, 0)])
    room("Awards", [("Awards", 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    pictures = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {pictures} of the teacher's pictures")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Gloomwick.zip")
