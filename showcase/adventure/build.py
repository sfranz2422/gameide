#!/usr/bin/env python3
"""
Builds the showcase game "Duskbell" as a GameIDE project zip: a dark adventure with
dice. Make a hero (Fighter, Rogue, Wizard or Cleric), read the story a scene at a
time, roll a d20 for what you try, and fight the dead on a grid. The rules are the
System Reference Document 5.1's (CC-BY-4.0); the world and story are Duskbell's own.
The board is renown: every deed pays once, ever, whichever hero did it.

    python3 showcase/adventure/build.py      # → showcase/adventure/out/Duskbell.zip (and project.json)

THE BUILD REFUSES A STORY THAT CAN'T GO ON (check_scenes.py: a scene nothing leads to,
one with no way out for everyone, a misspelt flag...). A refused build leaves the old
out/, so the build writes out/source.txt, a fingerprint of game/ and scenes/, and
adventure.test.ts fails when it isn't today's.

The pictures are the teacher's Gemini art (PROMPTS.md), cut into art/ by cut_sheets.py.
Any picture not in art/ is a stand-in drawn here, so the game builds and plays with only
this file, game/ and scenes/.

THE GAME IS OBJECTS: Title, Create, Story, Battle and Sheet are the screens; a Button
is a button. Every number is game/_1rules.py, every fight game/_1fights.py, every rule
the hero, story and battle scripts.
"""
import hashlib
import zlib
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
_tw = _load("thornwood_build", HERE.parent / "build.py")
_scenes = _load("adventure_scenes", HERE / "check_scenes.py")
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
exec((HERE / "game" / "_1fights.py").read_text(), GAME)
VIEW_W, VIEW_H = GAME["VIEW_W"], GAME["VIEW_H"]
SQUARE = GAME["SQUARE"]
ART = HERE / "art"
FONTS = HERE / "fonts"
PIRATA = FONTS / "pirata-one-latin-400-normal.woff2"
CRIMSON = FONTS / "crimson-pro-latin-600-normal.woff2"
PIC = (448, 576)        # a scene's picture, beside the page
S = 3                   # stand-ins are drawn 3 times bigger and shrunk, for smooth edges

SRD_CREDIT = ("This work includes material taken from the System Reference Document 5.1 (\"SRD 5.1\") by Wizards of "
              "the Coast LLC and available at https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1 "
              "is licensed under the Creative Commons Attribution 4.0 International License available at "
              "https://creativecommons.org/licenses/by/4.0/legalcode.")


class Duskbell(_tw.Project):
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
            z.writestr("README.txt", f"{self.p['name']}\n\nA GameIDE project. To open it, go to GameIDE's front page and use Import.\n\n"
                       + SRD_CREDIT + "\nThe world of Duskbell, its people and its story are original to this game.\n\n"
                       + ("Pictures made with Google Gemini.\n" if ART.exists() and any(ART.glob("*.png"))
                          else "Pictures: stand-ins drawn by its build.\n")
                       + "Type: Pirata One and Crimson Pro (SIL Open Font License 1.1, below).\n\n"
                       + (FONTS / "PirataOne-OFL.txt").read_text() + "\n\n" + (FONTS / "CrimsonPro-OFL.txt").read_text())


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


def noise(size, seed, lo, hi, blur=1.2):
    rng = random.Random(seed)
    im = Image.new("L", size)
    im.putdata([rng.randint(lo, hi) for _ in range(size[0] * size[1])])
    return im.filter(ImageFilter.GaussianBlur(blur))


def rgba(l, tint):
    """A grey texture tinted: each channel scaled by tint (0-1 each)."""
    return Image.merge("RGBA", [l.point(lambda v, k=k: int(v * k)) for k in tint] + [Image.new("L", l.size, 255)])


# ---------------------------------------------------------------- scenes

def night(size, top, bottom, seed=1):
    w, h = size
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line((0, y, w, y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)) + (255,))
    rng = random.Random(seed)
    for _ in range(40):
        x, y = rng.randrange(w), rng.randrange(int(h * 0.4))
        d.point((x, y), fill=(200, 200, 220, rng.randint(60, 160)))
    return im


def hills(im, seed, y0, colour, rough=30):
    w, h = im.size
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    pts = [(0, h)]
    y = y0
    for x in range(0, w + 20, 20):
        y += rng.uniform(-rough, rough) * 0.3
        y = min(max(y, y0 - rough), y0 + rough)
        pts.append((x, y))
    pts.append((w, h))
    d.polygon(pts, fill=colour)


def chapel(d, x, y, k, colour):
    """A chapel with a bell tower, its base at (x, y)."""
    d.rectangle((x, y - 60 * k, x + 90 * k, y), fill=colour)
    d.polygon((x - 6 * k, y - 60 * k, x + 45 * k, y - 100 * k, x + 96 * k, y - 60 * k), fill=colour)
    d.rectangle((x + 66 * k, y - 150 * k, x + 96 * k, y - 50 * k), fill=colour)
    d.polygon((x + 62 * k, y - 150 * k, x + 81 * k, y - 190 * k, x + 100 * k, y - 150 * k), fill=colour)
    d.ellipse((x + 74 * k, y - 140 * k, x + 88 * k, y - 120 * k), fill=(30, 26, 34))


def window_glow(im, x, y, w, h):
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((x - w * 2, y - h, x + w * 3, y + h * 2), fill=(240, 170, 80, 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(24)))
    ImageDraw.Draw(im).rectangle((x, y, x + w, y + h), fill=(250, 200, 110, 255))


def scene_stand_in(pic):
    """A painted-ish stand-in for a scene: a night sky, the fen's hills, and something
    of the place (a chapel, a lit window, arches of a crypt)."""
    w, h = PIC
    indoor = pic in ("inn", "dawnhouse", "cottage", "cellar", "chapel", "crypt_door", "crypt_stair", "crypt_niche",
                     "ossuary", "sexton", "forge", "foundry_hall", "bell_pit")
    rng = random.Random(zlib.crc32(pic.encode()))   # never hash(): it changes every run
    if not indoor:
        im = night(PIC, (18, 20, 34), (70, 64, 80), seed=len(pic))
        hills(im, rng.random(), h * 0.62, (34, 32, 44))
        d = ImageDraw.Draw(im)
        if pic in ("foundry", "vale_road"):
            for i in range(3):              # the foundry's chimneys, smoking
                x = w * (0.5 + i * 0.1)
                d.rectangle((x, h * 0.3, x + 18, h * 0.7), fill=(22, 18, 22))
                d.ellipse((x - 20, h * 0.18 - i * 10, x + 40, h * 0.3), fill=(60, 56, 62))
        if pic == "dawn":
            for i in range(40):             # the sun coming up behind the hills
                d.ellipse((w / 2 - 200 + i * 5, h * 0.55 - 200 + i * 5, w / 2 + 200 - i * 5, h * 0.55 + 200 - i * 5),
                          fill=(min(255, 120 + i * 3), min(255, 70 + i * 4), 60 + i))
            hills(im, 0.3, h * 0.62, (40, 34, 44))
            d = ImageDraw.Draw(im)
        if pic in ("road", "square", "yard", "tower"):
            chapel(d, w * 0.55, h * 0.62, 1.2 if pic != "tower" else 2.2, (16, 14, 22))
        if pic in ("road", "square"):
            for i in range(4):
                x = 30 + i * 100
                d.rectangle((x, h * 0.7, x + 70, h * 0.86), fill=(24, 20, 26))
                d.polygon((x - 6, h * 0.7, x + 35, h * 0.62, x + 76, h * 0.7), fill=(28, 22, 28))
                if i % 2 == 0:
                    window_glow(im, x + 26, int(h * 0.75), 14, 14)
            d = ImageDraw.Draw(im)
        if pic in ("wood", "kilns", "den", "folds"):
            for i in range(14):         # trees
                x = rng.randrange(-20, w)
                top = rng.randrange(int(h * 0.3), int(h * 0.6))
                d.polygon((x, h, x + 30, top, x + 60, h), fill=(14 + i, 22 + i, 18 + i))
        if pic in ("marsh", "island", "mill"):
            for i in range(30):         # reeds
                x = rng.randrange(0, w)
                d.line((x, h, x + rng.randrange(-8, 8), h * 0.72 - rng.randrange(0, 60)), fill=(50, 56, 40), width=2)
            for i in range(5):          # lights over the water
                window_glow(im, rng.randrange(40, w - 40), rng.randrange(int(h * 0.5), int(h * 0.7)), 8, 8)
            d = ImageDraw.Draw(im)
        if pic == "island":
            for i in range(7):
                x = 40 + i * 58
                d.rectangle((x, h * 0.66 - (i % 3) * 10, x + 22, h * 0.8), fill=(70, 70, 76))
        if pic == "mill":
            d.rectangle((w * 0.2, h * 0.5, w * 0.6, h * 0.8), fill=(34, 26, 22))
            d.ellipse((w * 0.5, h * 0.55, w * 0.8, h * 0.85), outline=(60, 46, 36), width=6)
        if pic == "yard":
            for i in range(9):
                x, y = rng.randrange(20, w - 40), rng.randrange(int(h * 0.68), h - 40)
                d.rounded_rectangle((x, y - 40, x + 26, y), radius=10, fill=(60, 58, 66))
        hills(im, rng.random() + 1, h * 0.88, (14, 14, 20), 12)
    else:
        warm = pic in ("inn", "dawnhouse", "cottage", "forge")
        base = (60, 40, 30) if warm else (30, 30, 38)
        stone = noise(PIC, len(pic) * 7, 30, 90, 2)
        im = rgba(stone, tuple(c / 90 for c in base))
        d = ImageDraw.Draw(im)
        for i in range(3):      # arches or beams
            x = 40 + i * 140
            if warm:
                d.rectangle((0, 70 + i * 6, w, 86 + i * 6), fill=(40, 26, 18))
            else:
                d.pieslice((x, 120, x + 110, 300), 180, 360, fill=(14, 12, 18))
                d.rectangle((x, 210, x + 110, h), fill=(14, 12, 18))
        if warm:
            window_glow(im, w // 2 - 30, int(h * 0.42), 60, 50)
        if pic == "ossuary":
            d = ImageDraw.Draw(im)
            for y in range(240, h, 26):
                for x in range(10, w, 28):
                    d.ellipse((x, y, x + 20, y + 20), fill=(170, 160, 140))
                    d.ellipse((x + 5, y + 7, x + 9, y + 11), fill=(20, 16, 16))
                    d.ellipse((x + 11, y + 7, x + 15, y + 11), fill=(20, 16, 16))
        if pic == "sexton":
            d = ImageDraw.Draw(im)
            d.ellipse((w / 2 - 50, 230, w / 2 + 50, 330), fill=(120, 120, 120))
            d.polygon((w / 2 - 90, 300, w / 2 + 90, 300, w / 2 + 110, h, w / 2 - 110, h), fill=(50, 46, 54))
            d.ellipse((w / 2 - 28, 262, w / 2 - 8, 282), fill=(10, 10, 10))
            d.ellipse((w / 2 + 8, 262, w / 2 + 28, 282), fill=(10, 10, 10))
            d.line((w / 2, 0, w / 2, 230), fill=(150, 130, 90), width=6)
        if pic in ("crypt_stair", "crypt_niche", "crypt_door", "chapel"):
            glow = Image.new("RGBA", PIC, (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse((w / 2 - 60, 330, w / 2 + 60, 420),
                                         fill=(120, 230, 160, 70) if pic != "chapel" else (240, 190, 110, 60))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    # the page's edge darkens into it
    shade = Image.new("RGBA", PIC, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(60):
        sd.line((w - 60 + i, 0, w - 60 + i, h), fill=(10, 8, 14, int(i * 4)))
    im.alpha_composite(shade)
    return im


def title_stand_in():
    im = night((VIEW_W, VIEW_H), (12, 12, 24), (54, 48, 66), seed=3)
    hills(im, 0.3, VIEW_H * 0.66, (28, 26, 38))
    d = ImageDraw.Draw(im)
    chapel(d, VIEW_W * 0.62, VIEW_H * 0.66, 1.6, (12, 10, 16))
    hills(im, 0.7, VIEW_H * 0.86, (12, 12, 18), 14)
    moon = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(moon).ellipse((150, 80, 250, 180), fill=(230, 226, 200, 200))
    im.alpha_composite(moon.filter(ImageFilter.GaussianBlur(3)))
    return im


# ---------------------------------------------------------------- tokens and portraits

TOKEN_LOOK = {
    # what a stand-in token is: (colour of the ring, of the figure, a letter)
    "fighter": ((150, 150, 170), (110, 110, 130), "F"),
    "rogue": ((60, 110, 70), (50, 60, 50), "R"),
    "wizard": ((90, 70, 170), (70, 50, 130), "W"),
    "cleric": ((220, 190, 110), (200, 190, 160), "C"),
    "giant_rat": ((120, 80, 60), (90, 70, 60), "r"),
    "zombie": ((90, 130, 80), (110, 140, 100), "Z"),
    "skeleton": ((210, 200, 180), (220, 214, 196), "S"),
    "skeleton_archer": ((210, 200, 180), (190, 180, 160), "A"),
    "shadow": ((40, 30, 60), (20, 16, 30), "?"),
    "hollow_sexton": ((160, 60, 50), (130, 130, 130), "!"),
    "giant_frog": ((70, 120, 60), (90, 140, 70), "f"),
    "will_o_wisp": ((150, 200, 255), (210, 230, 255), "*"),
    "wolf": ((120, 120, 120), (100, 96, 92), "w"),
    "dire_wolf": ((90, 80, 80), (70, 64, 60), "D"),
    "giant_spider": ((60, 50, 50), (40, 34, 34), "x"),
    "specter": ((170, 180, 200), (120, 130, 150), "s"),
    "animated_armor": ((150, 150, 160), (100, 100, 110), "a"),
    "wight": ((120, 140, 150), (80, 90, 100), "W"),
    "bellfounder": ((200, 140, 60), (140, 90, 50), "B"),
}


def token_stand_in(kind):
    size = 96
    ring, body, letter = TOKEN_LOOK[kind]
    im = canvas((size, size))
    d = ImageDraw.Draw(im)
    d.ellipse(B(2, 2, 94, 94), fill=(26, 22, 30), outline=ring, width=6 * S)
    d.ellipse(B(30, 18, 66, 54), fill=body)                     # a head
    d.pieslice(B(16, 50, 80, 120), 180, 360, fill=body)          # shoulders
    font = ImageFont.truetype(str(PIRATA), 34 * S)
    tw = d.textlength(letter, font=font)
    d.text(((size * S - tw) / 2, 52 * S), letter, font=font, fill=ring)
    return done(im, (size, size))


def round_token(im, rim=(20, 16, 22)):
    """A picture cut to a circle, with a rim: gold for a hero, blood red for a monster,
    since Gemini's dark portraits of both looked alike on the grid."""
    size = 96
    pic = fit_into(im, (size, size), fill=True)
    mask = Image.new("L", (size * S, size * S), 0)
    ImageDraw.Draw(mask).ellipse(B(3, 3, 93, 93), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(pic, (0, 0), mask.resize((size, size), Image.LANCZOS))
    ring = canvas((size, size))
    ImageDraw.Draw(ring).ellipse(B(2, 2, 94, 94), outline=(20, 16, 22), width=7 * S)
    ImageDraw.Draw(ring).ellipse(B(4, 4, 92, 92), outline=rim, width=3 * S)
    out.alpha_composite(done(ring, (size, size)))
    return out


def token(kind):
    if have(f"token_{kind}"):
        return round_token(art(f"token_{kind}"), (196, 150, 70) if kind in GAME["CLASS_ORDER"] else (150, 34, 34))
    return token_stand_in(kind)


def portrait_stand_in(cls):
    w, h = 224, 288
    ring, body, letter = TOKEN_LOOK[cls]
    im = canvas((w, h), (20, 18, 26, 255))
    d = ImageDraw.Draw(im)
    d.ellipse(B(72, 40, 152, 130), fill=body)
    d.pieslice(B(30, 120, 194, 360), 180, 360, fill=body)
    d.rectangle(B(0, 0, w - 1, h - 1), outline=ring, width=4 * S)
    return done(im, (w, h))


# ---------------------------------------------------------------- the grid's ground

FLOORS = {"cellar": (0.8, 0.62, 0.45), "grass": (0.42, 0.55, 0.4), "flagstone": (0.6, 0.6, 0.66),
          "mud": (0.5, 0.45, 0.32), "forest": (0.4, 0.38, 0.26), "ash": (0.5, 0.48, 0.48), "foundry": (0.55, 0.42, 0.34)}
WALL_DIM = 0.55
WALLS = {"brick": (0.6, 0.38, 0.3), "grave": (0.55, 0.55, 0.6), "crypt": (0.45, 0.45, 0.52), "bones": (0.8, 0.75, 0.62),
         "water": (0.2, 0.3, 0.38), "stones": (0.5, 0.5, 0.52), "trees": (0.2, 0.32, 0.2),
         "ruins": (0.45, 0.42, 0.42), "moulds": (0.6, 0.45, 0.3)}


def floor_frames(name):
    if have(f"floor_{name}"):
        sheet = art(f"floor_{name}")
        return [fit_into(sheet.crop((i * sheet.width // 4, 0, (i + 1) * sheet.width // 4, sheet.height)), (SQUARE, SQUARE), True)
                for i in range(4)]
    out = []
    for i in range(4):
        tex = noise((SQUARE, SQUARE), zlib.crc32(f'{name}{i}'.encode()) % 1000, 40, 110, 1.4)
        im = rgba(tex, FLOORS[name])
        d = ImageDraw.Draw(im)
        if name == "flagstone":
            d.rectangle((0, 0, SQUARE - 1, SQUARE - 1), outline=(26, 24, 30))
            d.line((0, SQUARE // 2 + i * 3, SQUARE, SQUARE // 2 + i * 3), fill=(30, 28, 34))
        elif name == "cellar":
            d.line((0, 15 + i, SQUARE, 15 + i), fill=(50, 36, 26))
            d.line((0, 33 - i, SQUARE, 33 - i), fill=(50, 36, 26))
        out.append(im)
    return out


def wall_frames(name):
    if have(f"wall_{name}"):
        sheet = art(f"wall_{name}")
        # darkened: Gemini's brick and earth were the same brightness, and a wall
        # didn't read as a wall on the grid
        return [ImageEnhance.Brightness(fit_into(sheet.crop((i * sheet.width // 4, 0, (i + 1) * sheet.width // 4, sheet.height)),
                                                 (SQUARE, SQUARE), True)).enhance(WALL_DIM)
                for i in range(4)]
    out = []
    for i in range(4):
        tex = noise((SQUARE, SQUARE), 500 + zlib.crc32(f'{name}{i}'.encode()) % 1000, 30, 90, 1.0)
        im = rgba(tex, WALLS[name])
        d = ImageDraw.Draw(im)
        if name == "grave":
            im = rgba(noise((SQUARE, SQUARE), 7 + i, 20, 50), (0.5, 0.6, 0.45))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((10, 6, 38, 44), radius=12, fill=(110, 110, 120), outline=(40, 40, 46), width=2)
            d.line((18, 18, 30, 18), fill=(60, 60, 66), width=2)
        elif name == "bones":
            for y in range(4, SQUARE, 14):
                for x in range(2 + (y // 14 % 2) * 6, SQUARE, 14):
                    d.ellipse((x, y, x + 11, y + 11), fill=(190, 180, 160))
                    d.ellipse((x + 2, y + 4, x + 4, y + 6), fill=(30, 24, 24))
                    d.ellipse((x + 6, y + 4, x + 8, y + 6), fill=(30, 24, 24))
        else:
            for y in range(0, SQUARE, 12):
                off = 0 if (y // 12) % 2 else 12
                d.line((0, y, SQUARE, y), fill=(20, 16, 18))
                for x in range(off, SQUARE, 24):
                    d.line((x, y, x, y + 12), fill=(20, 16, 18))
        d.line((0, SQUARE - 1, SQUARE, SQUARE - 1), fill=(8, 6, 10), width=3)
        out.append(im)
    return out


def rough_frames():
    out = []
    for i in range(2):
        im = canvas((SQUARE, SQUARE))
        d = ImageDraw.Draw(im)
        rng = random.Random(i + 40)
        for _ in range(9):
            x, y = rng.randrange(4, 44), rng.randrange(4, 44)
            r = rng.randrange(3, 7)
            d.ellipse(B(x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(40, 36, 30, 200))
        out.append(done(im, (SQUARE, SQUARE)))
    return out


def way_out():
    im = canvas((SQUARE, SQUARE))
    d = ImageDraw.Draw(im)
    d.rectangle(B(4, 4, 44, 44), outline=(230, 190, 100, 200), width=2 * S)
    d.polygon(B(14, 24, 28, 12, 28, 19, 36, 19, 36, 29, 28, 29, 28, 36), fill=(230, 190, 100, 220))
    return done(im, (SQUARE, SQUARE))


def d20_picture():
    """An empty twenty-sided die seen face on: a hexagon of triangles."""
    size = 128
    im = canvas((size, size))
    d = ImageDraw.Draw(im)
    c = size / 2
    hexa = [(c + 58 * math.cos(math.radians(a)), c + 58 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    d.polygon([B(*p) for p in hexa], fill=(120, 30, 34), outline=(30, 10, 12))
    inner = [(c, c - 40), (c + 35, c + 22), (c - 35, c + 22)]
    d.polygon([B(*p) for p in inner], fill=(170, 46, 50), outline=(240, 200, 160))
    for p in inner:
        for q in hexa:
            if math.dist(p, q) < 60:
                d.line(B(*p, *q), fill=(240, 200, 160), width=S)
    d.polygon([B(*p) for p in hexa], outline=(240, 200, 160), width=2 * S)
    return done(im, (size, size))


def icon_picture():
    im = Image.new("RGBA", (64, 64), (14, 12, 20, 255))
    d = ImageDraw.Draw(im)
    d.polygon((32, 8, 46, 40, 18, 40), fill=(200, 170, 90))
    d.rectangle((14, 40, 50, 46), fill=(200, 170, 90))
    d.ellipse((28, 46, 36, 54), fill=(200, 170, 90))
    return im


# ---------------------------------------------------------------- sounds

def make_sounds(P):
    tone, join, lowpass, mix = _tw.tone, _tw.join, _tw.lowpass, _tw.mix
    P.sound("click", tone(0.03, 500, 380, "square", 0.1))
    P.sound("nope", join(tone(0.08, 160, 130, "square", 0.12), tone(0.12, 110, 90, "square", 0.12)))
    P.sound("page", lowpass(tone(0.18, 0, 0, "noise", 0.25, seed=5), 0.15, 0.05))
    P.sound("dice", join(*[lowpass(tone(0.04, 0, 0, "noise", 0.4, seed=s), 0.5, 0.2) for s in range(6)]))
    P.sound("pass", join(tone(0.12, 392, 392, "tri", 0.3), tone(0.3, 587, 587, "tri", 0.3)))
    P.sound("fail", join(tone(0.15, 220, 210, "tri", 0.3), tone(0.4, 147, 140, "tri", 0.3)))
    P.sound("levelup", join(*[tone(0.1, f, f, "tri", 0.25) for f in (392, 523, 659)], tone(0.5, 784, 784, "tri", 0.25)))
    P.sound("step", lowpass(tone(0.05, 0, 0, "noise", 0.2, seed=8), 0.1, 0.05))
    P.sound("swing", lowpass(tone(0.14, 0, 0, "noise", 0.35, seed=9), 0.6, 0.1))
    P.sound("hit", join(lowpass(tone(0.05, 0, 0, "noise", 0.5, seed=10), 0.3, 0.1), tone(0.1, 120, 80, "square", 0.2)))
    P.sound("heal", mix(tone(0.4, 523, 659, "sine", 0.2), tone(0.4, 784, 988, "sine", 0.1)))
    P.sound("down", join(tone(0.2, 180, 90, "tri", 0.35), lowpass(tone(0.3, 0, 0, "noise", 0.3, seed=11), 0.1, 0.02)))
    P.sound("spell", mix(tone(0.35, 300, 900, "sine", 0.2), lowpass(tone(0.35, 0, 0, "noise", 0.2, seed=12), 0.3, 0.6)))
    # the founder's bell: a low struck note with its overtones, dying away
    P.sound("toll", mix(tone(1.4, 196, 194, "sine", 0.35), tone(1.0, 392, 390, "sine", 0.15), tone(0.6, 523, 520, "sine", 0.08),
                        lowpass(tone(0.06, 0, 0, "noise", 0.4, seed=14), 0.4, 0.1)))
    P.sound("rise", join(lowpass(tone(0.4, 0, 0, "noise", 0.3, seed=13), 0.05, 0.3), tone(0.4, 110, 82, "tri", 0.3)))


# ---------------------------------------------------------------- the project

def source_print():
    """A fingerprint of everything the game is built from (its code, fights and scenes)."""
    h = hashlib.sha256()
    for f in sorted((HERE / "game").glob("*.py")) + sorted((HERE / "scenes").glob("*.txt")) + [HERE / "check_scenes.py"]:
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def build(out):
    bad = _scenes.main()
    if bad:
        sys.exit("The build stops: the story can't go on.\n  " + "\n  ".join(bad))
    scenes = _scenes.read()

    P = Duskbell("Duskbell")
    # The board: renown, every deed paying once, ever.
    P.p["settings"]["scoreboard"] = {"unit": "renown"}
    P.p["settings"]["pixelScaling"] = False
    P.font("Pirata", PIRATA)
    P.font("Crimson", CRIMSON)

    P.sprite("title_art", [picture("title_art", (VIEW_W, VIEW_H), title_stand_in, fill=True)], (0, 0))
    for pic in sorted({s["pic"] for s in scenes.values() if s["pic"]}):
        P.sprite(f"scene_{pic}", [picture(f"scene_{pic}", PIC, lambda p=pic: scene_stand_in(p), fill=True)], (0, 0))
    for cls in GAME["CLASS_ORDER"]:
        P.sprite(f"portrait_{cls}", [picture(f"portrait_{cls}", (224, 288), lambda c=cls: portrait_stand_in(c), fill=True)], (0, 0))
    for kind in GAME["CLASS_ORDER"] + list(GAME["MONSTERS"]):
        P.sprite(f"token_{kind}", [token(kind)], (0, 0))
    for name in sorted({f["floor"] for f in GAME["FIGHTS"].values()}):
        P.sprite(f"floor_{name}", floor_frames(name), (0, 0))
    for name in sorted({f["wall"] for f in GAME["FIGHTS"].values()}):
        P.sprite(f"wall_{name}", wall_frames(name), (0, 0))
    P.sprite("rough", rough_frames(), (0, 0))
    P.sprite("way_out", [way_out()], (0, 0))
    P.sprite("d20", [d20_picture()], (0, 0))
    P.sprite("icon", [icon_picture()], (0, 0))
    make_sounds(P)

    for f in sorted((HERE / "game").glob("_*.py")):
        head, _ = _tw.read_code(f)
        P.script(head.get("script", f.stem.strip("_")), f.read_text())
    # the story, made from scenes/*.txt: after the fights (it names them), before the hero
    P.p["scripts"].insert(2, {"id": _tw.new_id(), "name": "scenes", "code": _scenes.compiled(scenes)})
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

    def room(name, placed, colour="#0c0a10"):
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
    for name in ("Title", "Create", "Story", "Battle", "Sheet"):
        room(name, [(name, 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    (out.parent / "source.txt").write_text(source_print() + "\n")
    pictures = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {len(scenes)} scenes, "
          f"{pictures} of the teacher's pictures")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Duskbell.zip")
