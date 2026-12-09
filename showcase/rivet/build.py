#!/usr/bin/env python3
"""
Builds the showcase game "Clockwork Rivet" as a GameIDE project zip: a side-scrolling
platformer across a broken clockwork world. Rivet, a little tin robot, walks a world
map from level to level, runs and jumps (higher the longer Jump is held and the faster
he runs), slides on ice, bumps crates for bolts and powers, and stomps Baron
Rustbolt's machines, to win back the mainsprings that keep the world ticking.

    python3 showcase/rivet/make_levels.py   # (only after changing a level's layout)
    python3 showcase/rivet/build.py         # → showcase/rivet/out/ClockworkRivet.zip

The levels are levels/*.txt (written by make_levels.py); the build REFUSES a level whose
goal can't be reached (check_routes.py, with Rivet's own jump), leaving the old out/.

Pictures are to be the teacher's Gemini pixel art (PROMPTS.md), cut into art/ by
cut_sheets.py. Anything not in art/ is a stand-in drawn here at one pixel a pixel, so
the game builds and plays with only this file, game/ and levels/.

THE GAME IS OBJECTS: Player is Rivet; Rustbug, Shellbot, Hopper, Spikeball and the
Gremlin boss are Enemies; Crate, Brick and Hidden are Blocks; Hud runs each level; Map
is the world map; Title and Ending are screens. Every number is game/_1rules.py.
"""
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
_tw = _load("thornwood_build", HERE.parent / "build.py")
_routes = _load("rivet_routes", HERE / "check_routes.py")
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
VIEW_W, VIEW_H, TILE = GAME["VIEW_W"], GAME["VIEW_H"], GAME["TILE"]
ART = HERE / "art"
FONTS = HERE / "fonts"
PIXEL_FONT = FONTS / "press-start-2p-latin-400-normal.woff2"


class Rivet(_tw.Project):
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
                       "Type: Press Start 2P (SIL Open Font License 1.1, below).\n\n"
                       + (FONTS / "PressStart2P-OFL.txt").read_text())


# ---------------------------------------------------------------- pictures

def have(name):
    return (ART / f"{name}.png").exists()


def art(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


def big(im):
    """A stand-in, drawn at half size, at the game's."""
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


def picture(name, stand_in):
    """The teacher's picture if it's in art/ (cut to size), else the stand-in."""
    return art(name) if have(name) else big(stand_in())


def frames_of(name, n, size, stand_in):
    """A strip in art/ (n frames across, any size: they stand on their bottom middle), else
    stand-in frames, drawn at half of `size`."""
    if have(name):
        im = art(name)
        w = im.width // n
        assert im.width == w * n, f"art/{name}.png doesn't divide into {n} frames"
        return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]
    return [big(f) for f in stand_in()]


def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


OUT = C("221d2e")
METAL = (C("c7d3e0"), C("8ea2b8"), C("56657c"))
BRASS = (C("f4cf7a"), C("cf9a3e"), C("8a5a22"))
EMBER = (C("ffcf6a"), C("ff8a3a"), C("b8461e"))
VISOR, EYE = C("1d2636"), C("7ff3ff")
RED = C("e4483c")
RUST = (C("d88a4a"), C("a4552a"), C("6a3214"))
TEAL = (C("8fe0b0"), C("43a878"), C("1f6a4a"))
CRIMSON = (C("ff8a7a"), C("d8423a"), C("8a1e1e"))


class Pix:
    """One sprite frame drawn a pixel at a time."""

    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, fill, outline=OUT):
        """A filled box with a dark outline (inclusive corners), lit on its top and left."""
        if outline:
            self.d.rectangle((x0, y0, x1, y1), fill=outline)
            x0, y0, x1, y1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        if x1 >= x0 and y1 >= y0:
            light, mid, dark = fill if isinstance(fill, tuple) and len(fill) == 3 and isinstance(fill[0], tuple) else (fill, fill, fill)
            self.d.rectangle((x0, y0, x1, y1), fill=mid)
            self.d.line((x0, y0, x1, y0), fill=light)
            self.d.line((x0, y0, x0, y1), fill=light)
            if y1 > y0:
                self.d.line((x0, y1, x1, y1), fill=dark)

    def px(self, x, y, c):
        if 0 <= x < self.im.width and 0 <= y < self.im.height:
            self.im.putpixel((x, y), c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle((x0, y0, x1, y1), fill=c)

    def ellipse(self, x0, y0, x1, y1, fill, outline=OUT):
        self.d.ellipse((x0, y0, x1, y1), fill=fill, outline=outline)


# ---- Rivet

def rivet_frame(big, body, anim, step=0):
    """Rivet facing right. anim: idle, walk (step 0-2), jump, skid, crouch, throw, dead."""
    h = 32 if big else 16
    p = Pix(16, h)
    if anim == "dead":
        p.box(3, 4, 12, 11, METAL)
        p.rect(5, 6, 10, 7, VISOR)
        p.px(6, 6, RED), p.px(9, 6, RED)
        p.px(7, 2, OUT), p.px(7, 3, OUT), p.px(6, 1, RED), p.px(7, 1, RED)
        p.box(4, 12, 11, 15, body)
        p.rect(1, 10, 2, 13, OUT), p.rect(13, 10, 14, 13, OUT)
        return p.im
    if not big:
        crouch = False
        y_head, y_body, y_legs = 3, 9, 13
        if anim == "jump":
            y_head, y_body, y_legs = 2, 8, 12
        # antenna
        p.px(8, y_head - 2, OUT), p.px(8, y_head - 1, OUT)
        p.px(7, y_head - 3, RED), p.px(8, y_head - 3, RED)
        p.box(3, y_head, 12, y_head + 6, METAL)
        p.rect(7, y_head + 2, 11, y_head + 3, VISOR)
        p.px(10, y_head + 2, EYE), p.px(10, y_head + 3, EYE)
        p.box(4, y_body + 1, 11, y_body + 4, body)
        p.px(6, y_body + 2, body[2]), p.px(9, y_body + 2, body[2])
        # arms
        if anim == "jump":
            p.rect(12, y_body - 2, 13, y_body + 1, OUT)
            p.rect(2, y_body + 2, 3, y_body + 3, OUT)
        elif anim == "skid":
            p.rect(1, y_body + 1, 3, y_body + 2, OUT)
        elif anim == "throw":
            p.rect(12, y_body + 1, 15, y_body + 2, OUT)
        else:
            p.rect(2, y_body + 1 + (step == 1), 3, y_body + 3, OUT)
            p.rect(12, y_body + 1 + (step == 2), 13, y_body + 3, OUT)
        # legs
        if anim == "jump":
            p.rect(4, y_legs + 1, 6, y_legs + 2, OUT), p.rect(10, y_legs, 11, y_legs + 3, OUT)
        elif anim == "skid":
            p.rect(3, y_legs + 1, 5, 15, OUT), p.rect(9, y_legs + 1, 12, 15, OUT)
        elif anim == "walk":
            spread = [(5, 10), (4, 11), (6, 9)][step]
            p.rect(spread[0], y_legs + 1, spread[0] + 1, 15, OUT), p.rect(spread[1], y_legs + 1, spread[1] + 1, 15, OUT)
        else:
            p.rect(5, y_legs + 1, 6, 15, OUT), p.rect(9, y_legs + 1, 10, 15, OUT)
        return p.im
    # big
    if anim == "crouch":
        p.px(8, 14, OUT), p.px(7, 13, RED), p.px(8, 13, RED)
        p.box(2, 15, 13, 22, METAL)
        p.rect(7, 17, 12, 18, VISOR)
        p.px(11, 17, EYE), p.px(11, 18, EYE)
        p.box(2, 23, 13, 30, body)
        p.rect(3, 31, 6, 31, OUT), p.rect(9, 31, 12, 31, OUT)
        return p.im
    up = -1 if anim == "jump" else 0
    p.px(8, 1 + up, OUT), p.px(8, 2 + up, OUT), p.px(8, 3 + up, OUT)
    p.rect(7, 0 + max(0, up), 8, 0, RED)
    p.box(2, 4 + up, 13, 12 + up, METAL)
    p.rect(6, 6 + up, 12, 8 + up, VISOR)
    p.rect(10, 6 + up, 11, 7 + up, EYE)
    p.px(4, 10 + up, METAL[2]), p.px(11, 11 + up, METAL[2])
    p.box(3, 13 + up, 12, 23 + up, body)
    # the gear on his chest
    for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        p.px(7 + dx, 18 + up + dy, body[2])
    p.px(7, 18 + up, body[0])
    # arms
    if anim == "jump":
        p.rect(13, 10, 14, 15, OUT), p.rect(1, 16, 2, 19, OUT)
    elif anim == "skid":
        p.rect(0, 15, 2, 17, OUT), p.rect(13, 16, 14, 19, OUT)
    elif anim == "throw":
        p.rect(13, 15, 15, 16, OUT), p.rect(1, 15, 2, 20, OUT)
        p.px(15, 14, EMBER[0])
    else:
        sw = [0, 1, -1][step] if anim == "walk" else 0
        p.rect(1, 14 + sw, 2, 20 + sw, OUT), p.rect(13, 14 - sw, 14, 20 - sw, OUT)
    # legs
    if anim == "jump":
        p.rect(4, 24, 6, 27, OUT), p.rect(9, 23, 11, 30, OUT)
    elif anim == "skid":
        p.rect(2, 24, 5, 31, OUT), p.rect(9, 24, 13, 31, OUT)
    elif anim == "walk":
        a, b = [(4, 9), (3, 10), (5, 8)][step]
        p.rect(a, 24, a + 2, 31, OUT), p.rect(b, 24, b + 2, 31, OUT)
        p.rect(a + 1, 26, a + 1, 29, METAL[1]), p.rect(b + 1, 26, b + 1, 29, METAL[1])
    else:
        p.rect(4, 24, 6, 31, OUT), p.rect(9, 24, 11, 31, OUT)
        p.rect(5, 26, 5, 29, METAL[1]), p.rect(10, 26, 10, 29, METAL[1])
    return p.im


RIVET_ANIMS = {"idle": 1, "walk": 3, "jump": 1, "skid": 1, "crouch": 1, "throw": 1}


def rivet_sprites(P):
    """Every form's every animation. The masks are the bodies of _1rules.py (feet at the
    bottom middle), so changing form or crouching changes the collision box."""
    G = GAME

    def mask(frame, w, h):
        cx, foot = frame.width // 2, frame.height
        return (cx - w // 2, foot - h, cx + w // 2, foot)

    for form, tall, body in (("small", False, BRASS), ("big", True, BRASS), ("spark", True, EMBER),
                             ("prop", True, (C("8ab0ff"), C("4a78d8"), C("28488a")))):
        for anim, n in RIVET_ANIMS.items():
            if anim == "crouch" and not tall:
                continue
            frames = frames_of(f"rivet_{form}_{anim}", n, None,
                               lambda: [rivet_frame(tall, body, anim, i) for i in range(n)])
            f = frames[0]
            w, h = (G["BIG_W"], G["CROUCH_H"] if anim == "crouch" else G["BIG_H"]) if tall else (G["SMALL_W"], G["SMALL_H"])
            P.sprite(f"rivet_{form}_{anim}", frames, (f.width // 2, f.height), mask=mask(f, w, h), fps=8 if n > 1 else None)
    frames = frames_of("rivet_small_dead", 1, None, lambda: [rivet_frame(False, BRASS, "dead")])
    f = frames[0]
    P.sprite("rivet_small_dead", frames, (f.width // 2, f.height), mask=mask(f, G["SMALL_W"], G["SMALL_H"]))


# ---- enemies

def rustbug(step):
    p = Pix(16, 16)
    p.ellipse(1, 4, 14, 13, RUST[1])
    p.d.arc((2, 5, 13, 12), 200, 300, fill=RUST[0])
    p.rect(7, 4, 8, 13, RUST[2])
    p.px(4, 7, RUST[0]), p.px(11, 7, RUST[0])
    p.box(0, 8, 4, 12, METAL)
    p.px(1, 9, C("ffd24a")), p.px(1, 10, C("ffd24a"))
    p.px(0, 6, OUT), p.px(1, 5, OUT)
    legs = [(3, 11), (5, 9)][step]
    for x in legs:
        p.rect(x, 13, x + 1, 15, OUT)
    p.rect(7 + step, 13, 8 + step, 15, OUT)
    return p.im


def shellbot(step, shell, peek, colours):
    p = Pix(16, 24 if not shell else 16)
    if shell:
        p.ellipse(1, 3, 14, 15, colours[1])
        p.d.arc((2, 4, 13, 14), 190, 320, fill=colours[0])
        p.rect(2, 11, 13, 13, METAL[1]), p.rect(2, 14, 13, 14, OUT)
        p.d.line((7, 4, 7, 10), fill=colours[2]), p.d.line((3, 8, 12, 8), fill=colours[2])
        if peek:
            p.px(4, 12, EYE), p.px(10, 12, EYE)
        return p.im
    p.box(0, 2, 6, 9, METAL)
    p.rect(1, 4, 4, 5, VISOR)
    p.px(1, 4, C("ffd24a"))
    p.ellipse(4, 7, 15, 19, colours[1])
    p.d.arc((5, 8, 14, 18), 190, 320, fill=colours[0])
    p.d.line((9, 8, 9, 18), fill=colours[2])
    p.rect(3, 18, 14, 19, METAL[1])
    a, b = [(5, 11), (6, 10)][step]
    p.rect(a, 20, a + 1, 23, OUT), p.rect(b, 20, b + 1, 23, OUT)
    return p.im


def hopper(state):
    p = Pix(16, 20)
    squash = 2 if state == 1 else 0
    p.box(2, 2 + squash, 13, 10 + squash, TEAL)
    p.rect(4, 4 + squash, 11, 6 + squash, VISOR)
    p.px(5, 5 + squash, EYE), p.px(10, 5 + squash, EYE)
    p.px(7, 0 + squash, OUT), p.px(8, 1 + squash, OUT), p.px(7, 1 + squash, RED)
    top = 11 + squash
    coil = 19 - top
    for i in range(coil):
        y = top + i
        p.rect(5 if i % 2 else 6, y, 10 if i % 2 else 9, y, OUT if i % 2 == 0 else METAL[1])
    p.rect(3, 19, 12, 19, OUT)
    return p.im


def spikeball(step):
    p = Pix(16, 16)
    p.ellipse(2, 2, 13, 13, METAL[1])
    for x, y in ((7, 0), (8, 0), (0, 7), (0, 8), (15, 7), (15, 8), (2, 2), (13, 2), (7, 15), (2, 13), (13, 13)):
        p.px(x, y, METAL[2] if y > 10 else METAL[0])
    for x, y in ((7, 1), (8, 1), (1, 7), (1, 8), (14, 7), (14, 8), (3, 3), (12, 3)):
        p.px(x, y, OUT)
    p.rect(4, 6, 6, 7, C("ff5a3a")), p.rect(9, 6, 11, 7, C("ff5a3a"))
    p.rect(3 + step, 14, 4 + step, 15, OUT), p.rect(10 - step, 14, 11 - step, 15, OUT)
    return p.im


def gremlin(step, colours):
    p = Pix(32, 32)
    p.ellipse(4, 6, 27, 27, colours[1])
    p.d.arc((5, 7, 26, 26), 190, 320, fill=colours[0])
    for x, y in ((6, 2), (8, 4), (24, 2), (22, 4)):
        p.rect(x, y, x + 1, y + 3, OUT)
    p.rect(8, 12, 23, 16, VISOR)
    p.rect(10, 13, 12, 15, C("ffd24a")), p.rect(19, 13, 21, 15, C("ffd24a"))
    for x in range(10, 22, 3):
        p.rect(x, 20, x + 1, 22, C("f0f0f0"))
    p.rect(9, 19, 22, 19, OUT)
    a, b = [(8, 20), (10, 18)][step]
    p.rect(a, 27, a + 3, 31, OUT), p.rect(b, 27, b + 3, 31, OUT)
    p.rect(1, 14, 4, 18, OUT), p.rect(27, 14, 30, 18, OUT)
    return p.im


def nut(step):
    p = Pix(8, 8)
    pts = [(4 + 3.5 * math.cos(math.radians(a + step * 15)), 4 + 3.5 * math.sin(math.radians(a + step * 15))) for a in range(0, 360, 60)]
    p.d.polygon(pts, fill=METAL[1], outline=OUT)
    p.rect(3, 3, 4, 4, OUT)
    return p.im


def crab(step):
    p = Pix(20, 14)
    p.ellipse(3, 3, 16, 11, CRIMSON[1])
    p.d.arc((4, 4, 15, 10), 200, 320, fill=CRIMSON[0])
    p.box(0, 1 + step, 4, 5 + step, CRIMSON), p.box(15, 2 - step, 19, 6 - step, CRIMSON)
    p.px(7, 5, C("ffffff")), p.px(12, 5, C("ffffff"))
    for x in (4 + step, 9, 14 - step):
        p.rect(x, 11, x + 1, 13, OUT)
    return p.im


def fish(step):
    p = Pix(18, 12)
    p.ellipse(0, 1, 12, 10, TEAL[1])
    p.d.polygon([(11, 5), (17, 1 + step), (17, 10 - step)], fill=TEAL[2], outline=OUT)
    p.rect(2, 3, 4, 5, C("ffd24a"))
    p.rect(6, 4, 8, 5, TEAL[0])
    return p.im


def soldier(step):
    p = Pix(16, 22)
    p.box(4, 0, 11, 5, (C("5a6ae0"), C("3a48b8"), C("222c78")))
    p.rect(4, 6, 11, 9, C("f0c898")), p.px(5, 7, OUT), p.px(6, 8, OUT)
    p.box(3, 10, 12, 16, CRIMSON)
    p.rect(13, 11, 15, 12, BRASS[1]), p.rect(14, 10, 15, 13, BRASS[2])      # the key in its back
    p.rect(0, 11, 3, 12, METAL[1])
    a, b = [(5, 9), (4, 10)][step]
    p.rect(a, 17, a + 1, 21, OUT), p.rect(b, 17, b + 1, 21, OUT)
    return p.im


def drone(step):
    p = Pix(20, 16)
    p.ellipse(3, 5, 16, 14, C("ffc23a"))
    for x in (7, 11):
        p.rect(x, 6, x + 1, 13, OUT)
    p.rect(4, 8, 5, 9, RED)
    p.d.ellipse((8, 0 + step * 3, 18, 4 + step * 3), fill=(230, 244, 255, 200), outline=OUT)
    p.rect(17, 9, 19, 9, OUT)
    return p.im


def cart_picture():
    p = Pix(48, 16)
    p.box(0, 0, 47, 10, BRASS)
    for x in range(4, 46, 8):
        p.px(x, 5, BRASS[2])
    for x in (8, 34):
        p.ellipse(x, 8, x + 7, 15, METAL[1])
    return p.im


def prop_item():
    p = Pix(16, 16)
    p.rect(1, 4, 14, 5, METAL[1]), p.rect(1, 4, 14, 4, METAL[0])
    p.rect(7, 2, 8, 8, OUT)
    p.box(4, 8, 11, 14, (C("8ab0ff"), C("4a78d8"), C("28488a")))
    return p.im


def shop_marker(done):
    p = Pix(18, 18)
    p.box(2, 7, 15, 17, (C("7aa07a"), C("4a7a4a"), C("2a4a2a")) if done else (C("e0b070"), C("b88040"), C("805020")))
    p.d.polygon([(0, 8), (9, 1), (17, 8)], fill=METAL[1], outline=OUT)
    p.rect(7, 11, 10, 17, OUT)
    return p.im


def beat_frames():
    """Frames: colour 1 solid, 1 see-through, 2 solid, 2 see-through."""
    out = []
    for fill in ((C("ff9ac8"), C("e0508e"), C("98285a")), (C("9ad0ff"), C("4a90e0"), C("245a9a"))):
        p = Pix(16, 16)
        p.box(0, 0, 15, 15, fill)
        p.ellipse(4, 9, 7, 12, C("ffffff"), outline=None), p.rect(7, 4, 7, 11, C("ffffff")), p.rect(7, 4, 10, 5, C("ffffff"))
        out.append(p.im)
        p = Pix(16, 16)
        for k in range(0, 16, 4):
            p.rect(k, 0, k + 1, 0, fill[1]), p.rect(k, 15, k + 1, 15, fill[1]), p.rect(0, k, 0, k + 1, fill[1]), p.rect(15, k, 15, k + 1, fill[1])
        out.append(p.im)
    return out


def drum_picture():
    p = Pix(64, 64)
    p.ellipse(4, 4, 59, 59, BRASS[1])
    p.ellipse(10, 10, 53, 53, BRASS[2])
    for a in range(0, 360, 30):
        x, y = 32 + 25 * math.cos(math.radians(a)), 32 + 25 * math.sin(math.radians(a))
        p.rect(round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1, BRASS[0])
    p.ellipse(26, 26, 37, 37, METAL[1])
    return p.im


def slab(w, h, fill, knots=True):
    p = Pix(w, h)
    p.box(0, 0, w - 1, h - 1, fill)
    if knots:
        for x in range(4, w - 2, 8):
            p.px(x, h // 2, fill[2])
    return p.im


def dancer(step):
    p = Pix(16, 22)
    p.rect(6, 0, 9, 1, OUT), p.ellipse(5, 1, 10, 6, C("f4d8c0"))
    p.box(6, 7, 9, 11, (C("ffd0e8"), C("ff8ac0"), C("c04a88")))
    p.d.polygon([(0 + step, 16), (6, 10), (9, 10), (15 - step, 16)], fill=C("ff8ac0"), outline=OUT)
    p.rect(7, 17, 8, 21, OUT)
    p.rect(1 + step * 2, 6, 5, 7, C("f4d8c0")), p.rect(10, 6, 14 - step * 2, 7, C("f4d8c0"))
    return p.im


def metronome_picture():
    p = Pix(24, 26)
    p.d.polygon([(8, 0), (15, 0), (23, 25), (0, 25)], fill=RUST[1], outline=OUT)
    p.d.polygon([(10, 4), (13, 4), (16, 17), (7, 17)], fill=BRASS[0], outline=OUT)
    p.rect(8, 20, 9, 21, RED), p.rect(14, 20, 15, 21, RED)
    return p.im


def plane_picture(step):
    p = Pix(20, 12)
    p.d.polygon([(0, 7), (19, 1 + step), (13, 10)], fill=C("ffffff"), outline=OUT)
    p.d.line((0, 7, 15, 5), fill=C("a8b8c8"))
    p.rect(4, 6, 5, 6, RED)
    return p.im


def balloon_picture(step):
    p = Pix(20, 26)
    p.ellipse(2, 0, 17, 15, (C("e4585c")))
    p.rect(5, 3, 7, 5, C("ffb0a8"))
    p.d.line((6, 15, 7, 19), fill=OUT), p.d.line((13, 15, 12, 19), fill=OUT)
    p.box(5, 19, 14, 25, METAL)
    p.rect(7, 21 + step, 8, 22 + step, RED), p.rect(11, 21 + step, 12, 22 + step, RED)
    return p.im


def kite_picture():
    p = Pix(40, 14)
    p.d.polygon([(0, 4), (20, 0), (39, 4), (20, 13)], fill=C("ff9a4a"), outline=OUT)
    p.d.polygon([(20, 1), (38, 4), (20, 6)], fill=C("ffd24a"))
    p.d.polygon([(2, 4), (20, 6), (20, 12)], fill=C("4ab0c8"))
    p.rect(6, 2, 33, 2, OUT)
    return p.im


def lamp(on):
    p = Pix(16, 18)
    p.ellipse(1, 4, 14, 16, C("ff9a2a") if on else C("8a5a2a"))
    p.rect(7, 1, 8, 4, C("3a7a34"))
    c = C("fff0a0") if on else OUT
    p.d.polygon([(4, 10), (6, 7), (7, 10)], fill=c), p.d.polygon([(8, 10), (10, 7), (11, 10)], fill=c)
    p.rect(4, 12, 11, 13, c), p.px(6, 12, OUT), p.px(9, 12, OUT)
    return p.im


def crumble_picture():
    p = Pix(16, 16)
    p.box(0, 0, 15, 15, (C("a89ab8"), C("7c6e8e"), C("4e4260")))
    for x, y in ((4, 1), (5, 3), (4, 5), (6, 7), (10, 2), (9, 4), (11, 6), (10, 9)):
        p.px(x, y, OUT)
    return p.im


def coffin_picture():
    p = Pix(32, 12)
    p.d.polygon([(0, 3), (8, 0), (31, 2), (31, 9), (8, 11), (0, 8)], fill=RUST[1], outline=OUT)
    p.d.line((8, 2, 29, 3), fill=RUST[0]), p.rect(14, 5, 22, 6, BRASS[1]), p.rect(17, 3, 18, 8, BRASS[1])
    return p.im


def ghost_picture(step):
    p = Pix(16, 20)
    p.ellipse(1, 0, 14, 14, C("e8f0ff"), outline=C("8a9ac0"))
    p.rect(1, 8, 14, 16, C("e8f0ff"))
    for x in (1, 6, 11):
        p.ellipse(x, 13 + step, x + 3, 18 + step, C("e8f0ff"), outline=None)
    p.ellipse(4, 5, 6, 9, OUT), p.ellipse(9, 5, 11, 9, OUT), p.rect(14, 9, 15, 10, BRASS[1])
    return p.im


def bat_picture(step):
    p = Pix(24, 14)
    y = 2 if step else 8
    p.d.polygon([(8, 6), (0, y), (3, 9)], fill=C("6a4a8a"), outline=OUT), p.d.polygon([(15, 6), (23, y), (20, 9)], fill=C("6a4a8a"), outline=OUT)
    p.ellipse(7, 3, 16, 12, C("4a3466"))
    p.px(10, 7, C("ffd24a")), p.px(13, 7, C("ffd24a")), p.px(8, 2, OUT), p.px(15, 2, OUT)
    return p.im


def pumpkin_picture(step):
    p = Pix(18, 18)
    p.ellipse(0, 1, 17, 17, C("ff8a2a"))
    p.d.arc((4, 1, 13, 17), 0, 360, fill=C("c8601a"))
    im = p.im
    f = Pix(18, 18)
    f.d.polygon([(4, 9), (6, 5), (8, 9)], fill=OUT), f.d.polygon([(10, 9), (12, 5), (14, 9)], fill=OUT), f.rect(5, 12, 13, 13, OUT)
    im.alpha_composite(f.im)
    return im.rotate(-90 * step)


def broom_picture():
    p = Pix(20, 32)
    p.d.line((16, 0, 8, 20), fill=RUST[2], width=2)
    p.d.polygon([(6, 18), (12, 20), (12, 31), (0, 31)], fill=C("e8c060"), outline=OUT)
    for x in (3, 6, 9):
        p.d.line((x + 2, 23, x, 30), fill=C("a8802a"))
    return p.im


def magnet_picture(on):
    p = Pix(24, 18)
    p.rect(11, 0, 12, 4, OUT)
    p.box(2, 4, 21, 10, CRIMSON if on else METAL)
    p.box(2, 11, 7, 17, METAL), p.box(16, 11, 21, 17, METAL)
    return p.im


def press_picture():
    p = Pix(38, 24)
    p.box(2, 0, 35, 16, METAL)
    p.box(0, 16, 37, 23, (C("f4d24a"), C("d8a82a"), C("8a6814")))
    for x in range(2, 36, 8):
        p.d.polygon([(x, 22), (x + 4, 17), (x + 6, 17), (x + 2, 22)], fill=OUT)
    return p.im


def wire_picture(state):
    """0 off, 1 on, 2 flickering."""
    p = Pix(16, 48)
    p.rect(1, 0, 3, 47, METAL[2]), p.rect(12, 0, 14, 47, METAL[2])
    if state:
        r = random.Random(state)
        c = C("7ff3ff") if state == 1 else C("3a7a8a")
        for y in range(3, 46, 9):
            x, q = 3, y
            while x < 12:
                nx, ny = x + 3, q + r.randint(-3, 3)
                p.d.line((x, q, nx, ny), fill=c)
                x, q = nx, ny
    return p.im


def loader_picture(step):
    p = Pix(22, 24)
    p.box(4, 2, 17, 14, (C("f4d24a"), C("d8a82a"), C("8a6814")))
    p.rect(6, 5, 12, 8, VISOR), p.px(7, 6, RED), p.px(8, 6, RED)
    p.rect(0, 12, 4, 13, METAL[1]), p.rect(0, 13, 1, 18, METAL[1])
    p.ellipse(3 + step, 14, 10 + step, 23, METAL[2]), p.ellipse(11 - step, 14, 18 - step, 23, METAL[2])
    return p.im


def baron_picture(step):
    im = gremlin(step, (C("ffb08a"), C("c85a34"), C("7a2a14")))
    p = Pix(32, 40)
    p.im.alpha_composite(im, (0, 8))
    p.rect(8, 0, 23, 8, OUT), p.rect(9, 1, 22, 7, C("3a2a4a")), p.rect(5, 8, 26, 10, OUT), p.rect(9, 6, 22, 7, CRIMSON[1])
    p.ellipse(18, 19, 25, 26, (0, 0, 0, 0), outline=BRASS[0]), p.d.line((25, 24, 28, 32), fill=BRASS[0])
    p.d.polygon([(9, 27), (15, 25), (16, 29)], fill=OUT), p.d.polygon([(22, 27), (16, 25), (15, 29)], fill=OUT)
    return p.im


# ---- blocks and things

def gear_icon(p, cx, cy, r, colour, hole=OUT):
    for a in range(0, 360, 45):
        x = cx + (r + 1) * math.cos(math.radians(a))
        y = cy + (r + 1) * math.sin(math.radians(a))
        p.rect(round(x) - 1, round(y) - 1, round(x), round(y), colour)
    p.ellipse(cx - r, cy - r, cx + r, cy + r, colour, outline=None)
    p.rect(cx - 1, cy - 1, cx, cy, hole)


def block_frames():
    out = []
    for glint in range(4):
        p = Pix(16, 16)
        p.box(0, 0, 15, 15, BRASS)
        p.rect(2, 2, 13, 13, BRASS[1])
        for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
            p.px(x, y, BRASS[2])
        gear_icon(p, 8, 8, 3, C("fff3c4"), hole=BRASS[2])
        if glint:
            for i in range(3):
                p.px(3 + glint * 3 + i, 3 + i, C("ffffff"))
        out.append(p.im)
    p = Pix(16, 16)   # spent
    p.box(0, 0, 15, 15, (C("9b7a54"), C("7a5a3a"), C("5a3e24")))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        p.px(x, y, C("4a3020"))
    out.append(p.im)
    p = Pix(16, 16)   # brick
    p.rect(0, 0, 15, 15, OUT)
    for row in range(4):
        y = row * 4
        off = 0 if row % 2 == 0 else 4
        for x0 in range(-8 + off, 16, 8):
            x1 = x0 + 6
            if min(15, x1) < max(0, x0 + 1):
                continue
            p.rect(max(0, x0 + 1), y + 1, min(15, x1), y + 3, RUST[1])
            p.d.line((max(0, x0 + 1), y + 1, min(15, x1), y + 1), fill=RUST[0])
    out.append(p.im)
    return out


def item_frames():
    gear = Pix(16, 16)
    gear_icon(gear, 8, 8, 5, BRASS[1])
    gear.d.ellipse((4, 4, 12, 12), outline=OUT)
    gear.ellipse(6, 6, 10, 10, BRASS[0], outline=None)
    gear.rect(7, 7, 8, 8, OUT)
    plug = Pix(16, 16)
    plug.box(5, 7, 10, 15, METAL)
    plug.rect(4, 9, 11, 10, OUT)
    plug.rect(7, 2, 8, 6, OUT)
    plug.rect(5, 0, 10, 2, EMBER[1])
    plug.px(6, 0, EMBER[0]), plug.px(9, 1, C("ffffff"))
    batt = Pix(16, 16)
    batt.box(3, 4, 12, 15, TEAL)
    batt.rect(6, 2, 9, 3, OUT)
    batt.rect(7, 7, 8, 12, C("ffffff")), batt.rect(5, 9, 10, 10, C("ffffff"))
    return [gear.im, plug.im, batt.im]


def bolt_frames():
    out = []
    for i, w in enumerate((5, 3, 1, 3)):
        p = Pix(16, 16)
        cx = 8
        p.d.polygon([(cx - w, 6), (cx - w // 2, 3), (cx + w // 2, 3), (cx + w, 6), (cx + w, 10), (cx + w // 2, 13),
                     (cx - w // 2, 13), (cx - w, 10)], fill=BRASS[1], outline=OUT)
        if w > 2:
            p.rect(cx - 1, 7, cx, 9, BRASS[2])
            p.px(cx - w + 1, 6, BRASS[0])
        out.append(p.im)
    return out


def spark_frames():
    out = []
    for i in range(2):
        p = Pix(8, 8)
        p.ellipse(1, 1, 6, 6, EMBER[1], outline=EMBER[2])
        p.rect(3, 3, 4, 4, C("ffffff") if i else EMBER[0])
        p.px(0 if i else 7, 3, EMBER[0]), p.px(3, 0 if i else 7, EMBER[0])
        out.append(p.im)
    return out


def checkpoint_frames():
    out = []
    for on in (0, 1):
        p = Pix(16, 32)
        p.rect(3, 2, 4, 31, OUT)
        p.rect(1, 30, 6, 31, METAL[2])
        colour = TEAL if on else METAL
        p.d.polygon([(5, 3), (15, 7), (5, 11)], fill=colour[1], outline=OUT)
        p.ellipse(2, 0, 5, 3, BRASS[1])
        out.append(p.im)
    return out


def goal_posts():
    p = Pix(40, 96)
    for x in (6, 30):
        p.box(x - 3, 4, x + 3, 95, METAL)
        p.ellipse(x - 4, 0, x + 4, 8, BRASS[1])
    for y in range(12, 92, 8):
        p.px(6, y, METAL[2]), p.px(30, y, METAL[2])
    return p.im


def goal_key(step):
    p = Pix(24, 10)
    p.rect(2, 4, 21, 5, BRASS[2])
    p.box(0, 1, 6, 8, BRASS)
    w = [4, 2, 0, 2][step]
    p.box(16 - w, 1, 16 + w, 8, BRASS) if w else p.rect(16, 1, 17, 8, BRASS[2])
    return p.im


def mainspring_frames():
    out = []
    for i in range(4):
        p = Pix(16, 16)
        p.ellipse(1, 1, 14, 14, BRASS[1])
        a = i * 90
        for r in (6, 4, 2):
            p.d.arc((8 - r, 8 - r, 8 + r - 1, 8 + r - 1), a, a + 300, fill=OUT)
        p.px(4 + i % 2, 3, C("ffffff"))
        out.append(p.im)
    return out


def rivet_map_frames():
    out = []
    for i in range(2):
        p = Pix(16, 16)
        p.px(8, 0, RED), p.px(8, 1, OUT)
        p.box(3, 2, 12, 8, METAL)
        p.rect(5, 4, 10, 5, VISOR)
        p.px(6, 4, EYE), p.px(9, 4, EYE)
        p.box(4, 9, 11, 13, BRASS)
        p.rect(5, 14, 6, 15 - i, OUT), p.rect(9, 14, 10, 14 + i, OUT)
        out.append(p.im)
    return out


def map_node_frames():
    def badge(fill, ring):
        p = Pix(16, 16)
        p.box(1, 1, 14, 14, fill)
        p.d.rectangle((2, 2, 13, 13), outline=ring)
        return p
    out = []
    p = Pix(16, 16)                      # start
    p.ellipse(2, 4, 13, 13, (C("e8e0c8")))
    out.append(p.im)
    p = badge(BRASS, BRASS[0])           # a level
    out.append(p.im)
    p = badge((C("6aa06a"), C("3f7a46"), C("24502c")), C("8fd09a"))   # cleared: a gear
    gear_icon(p, 8, 8, 3, C("e8f4d8"), hole=C("24502c"))
    out.append(p.im)
    for done in (False, True):           # tower
        p = Pix(16, 16)
        p.box(3, 3, 12, 15, (C("9a9aa8"), C("6a6a7a"), C("44445a")) if not done else (C("7aa07a"), C("4a7a4a"), C("2a4a2a")))
        for x in (3, 6, 9, 12):
            p.rect(x, 1, x + 1, 3, OUT)
        p.rect(7, 10, 8, 15, OUT)
        out.append(p.im)
    for done in (False, True):           # clock tower
        p = Pix(16, 16)
        p.box(4, 4, 11, 15, (C("b07a4a"), C("8a5a32"), C("5a3a1e")) if not done else (C("7aa07a"), C("4a7a4a"), C("2a4a2a")))
        p.d.polygon([(3, 4), (8, 0), (12, 4)], fill=RED, outline=OUT)
        p.ellipse(5, 6, 10, 11, C("f4ecd0"))
        p.px(7, 7, OUT), p.px(7, 8, OUT), p.px(8, 8, OUT)
        out.append(p.im)
    return out


# ---- tiles: 8 across, 16 pixels each

TILE_COLS = 8
T = {}   # piece name → tile number


def _tile_index():
    names = [
        ["g_tl", "g_t", "g_tr", "i_tl", "i_t", "i_tr", "l_l", "l_m"],
        ["g_l", "g_m", "g_r", "i_l", "i_m", "i_r", "l_r", "metal"],
        ["g_bl", "g_b", "g_br", "i_bl", "i_b", "i_br", "pipe_tl", "pipe_tr"],
        ["pipe_l", "pipe_r", "bush_l", "bush_m", "bush_r", "flowers", "lava_top", "lava"],
        ["g_ct", "g_cm", "g_cb", "i_ct", "i_cm", "i_cb", "g_one", "i_one"],
        ["belt_l", "belt_r", "honey", "water_top", "water", "track", "string", "line"],
    ]
    for r, row in enumerate(names):
        for c, n in enumerate(row):
            T[n] = r * TILE_COLS + c


_tile_index()
assert T["belt_r"] == GAME["BELT_RIGHT"]

THEMES = {
    "meadow": {"sky": "#8fd3ff", "grass": ("#8be05a", "#4fae3a", "#2a7a2a"), "dirt": ("#d8a060", "#b07a40", "#7a4e26"),
               "ice": False, "bg": ["bg_meadow"]},
    "cave": {"sky": "#1a1420", "grass": ("#a08a78", "#7a6656", "#4e3e34"), "dirt": ("#6a5446", "#54402f", "#3a2a20"),
             "ice": False, "bg": ["bg_cave"]},
    "ice": {"sky": "#b8e4ff", "grass": ("#f4ffff", "#c8ecff", "#86b8dc"), "dirt": ("#9fc8e8", "#78a6cc", "#4e7aa4"),
            "ice": True, "bg": ["bg_ice"]},
    "coast": {"sky": "#9fdcf0", "grass": ("#fff0c0", "#e8cf8a", "#b89a5a"), "dirt": ("#c8a070", "#a88050", "#785834"),
              "ice": False, "bg": ["bg_coast"]},
    "train": {"sky": "#f0c8a0", "grass": ("#d8e8a0", "#9ab86a", "#64803e"), "dirt": ("#a08a80", "#80685e", "#54423c"),
              "ice": False, "bg": ["bg_train"]},
    "hive": {"sky": "#3a2410", "grass": ("#ffe08a", "#e0a030", "#a06a14"), "dirt": ("#b07828", "#8a5818", "#5a360c"),
             "ice": False, "bg": ["bg_hive"]},
    "city": {"sky": "#4a2440", "grass": ("#f4cf7a", "#cf9a3e", "#8a5a22"), "dirt": ("#8a3450", "#6e263e", "#4a162a"),
             "ice": False, "bg": ["bg_city"]},
    "sky": {"sky": "#a8d8ff", "grass": ("#fff4e0", "#f0c890", "#c08a50"), "dirt": ("#d8a878", "#b8845a", "#86583a"),
            "ice": False, "bg": ["bg_sky"]},
    "keep": {"sky": "#1a1028", "grass": ("#8a7a9a", "#5c4e70", "#382e4a"), "dirt": ("#4a3e58", "#382e46", "#241c30"),
             "ice": False, "bg": ["bg_keep"]},
    "scrap": {"sky": "#6a5a50", "grass": ("#d88a4a", "#a4552a", "#6a3214"), "dirt": ("#8a7468", "#6c584e", "#463832"),
              "ice": False, "bg": ["bg_scrap"]},
    "tower": {"sky": "#241c2a", "grass": ("#9a96a8", "#706c80", "#4a465a"), "dirt": ("#6a6478", "#555064", "#3a3648"),
              "ice": False, "bg": ["bg_tower"]},
}


def hexc(h):
    return C(h)


def noise_fill(im, box, colours, seed):
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = r.random()
            im.putpixel((x, y), colours[2] if v < 0.12 else colours[0] if v > 0.9 else colours[1])


def ground_piece(top, bottom, left, right, grass, dirt, seed, ice=False):
    im = Image.new("RGBA", (16, 16), hexc(dirt[1]))
    noise_fill(im, (0, 0, 16, 16), [hexc(c) for c in dirt], seed)
    d = ImageDraw.Draw(im)
    if top:
        d.rectangle((0, 0, 15, 4), fill=hexc(grass[1]))
        d.line((0, 0, 15, 0), fill=hexc(grass[0]))
        for x in range(0, 16, 3):
            d.point((x, 5), fill=hexc(grass[1]))
            d.point((x + 1, 1), fill=hexc(grass[0]))
        d.line((0, 5, 15, 5), fill=hexc(grass[2])) if ice else None
    if ice:
        for y in range(6 if top else 0, 16, 5):
            d.line((2, y + 2, 5, y), fill=hexc("#ffffff"))
    if left:
        d.line((0, 0, 0, 15), fill=OUT)
    if right:
        d.line((15, 0, 15, 15), fill=OUT)
    if top:
        d.line((0, 0, 15, 0), fill=OUT)
    if bottom:
        d.line((0, 15, 15, 15), fill=OUT)
    return im


def tileset_image(theme):
    th = THEMES[theme]
    im = Image.new("RGBA", (TILE_COLS * 16, 6 * 16), (0, 0, 0, 0))

    def put(name, piece):
        n = T[name]
        im.paste(piece, ((n % TILE_COLS) * 16, (n // TILE_COLS) * 16))

    ice_grass = ("#f4ffff", "#c8ecff", "#86b8dc")
    ice_dirt = ("#b8e0f8", "#8cc4ec", "#5a92c4")
    for pre, grass, dirt, ice in (("g", th["grass"], th["dirt"], th["ice"]), ("i", ice_grass, ice_dirt, True)):
        for r, (top, bottom) in enumerate(((True, False), (False, False), (False, True))):
            for c, (left, right) in enumerate(((True, False), (False, False), (False, True))):
                piece = ["tl", "t", "tr", "l", "m", "r", "bl", "b", "br"][r * 3 + c]
                put(f"{pre}_{piece}", ground_piece(top, bottom, left, right, grass, dirt, r * 3 + c + (50 if ice else 0), ice))
        put(f"{pre}_ct", ground_piece(True, False, True, True, grass, dirt, 11, ice))
        put(f"{pre}_cm", ground_piece(False, False, True, True, grass, dirt, 12, ice))
        put(f"{pre}_cb", ground_piece(False, True, True, True, grass, dirt, 13, ice))
        put(f"{pre}_one", ground_piece(True, True, True, True, grass, dirt, 14, ice))
    # ledges: a brass girder
    for name, (l, r) in (("l_l", (True, False)), ("l_m", (False, False)), ("l_r", (False, True))):
        p = Pix(16, 16)
        p.rect(0, 0, 15, 5, OUT)
        p.rect(0 if not l else 1, 1, 15 if not r else 14, 4, BRASS[1])
        p.d.line((0 if not l else 1, 1, 15 if not r else 14, 1), fill=BRASS[0])
        for x in (3, 11):
            p.px(x, 3, BRASS[2])
        if l:
            p.rect(1, 6, 2, 9, OUT)
        if r:
            p.rect(13, 6, 14, 9, OUT)
        put(name, p.im)
    p = Pix(16, 16)
    p.box(0, 0, 15, 15, METAL)
    p.d.rectangle((3, 3, 12, 12), outline=METAL[2])
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
        p.px(x, y, METAL[0])
    put("metal", p.im)
    pipe = (C("8ae0a0"), C("3aa060"), C("1e6a3e"))
    for name, part in (("pipe_tl", "tl"), ("pipe_tr", "tr"), ("pipe_l", "l"), ("pipe_r", "r")):
        p = Pix(16, 16)
        top = part in ("tl", "tr")
        left = part in ("tl", "l")
        x0 = 0 if (top or not left) else 2
        x1 = 15 if (top or left) else 13
        p.rect(x0, 0, x1, 15, pipe[1])
        if left:
            p.rect(x0 + 2, 0, x0 + 4, 15, pipe[0])
            p.d.line((x0, 0, x0, 15), fill=OUT)
        else:
            p.rect(x1 - 4, 0, x1 - 2, 15, pipe[2])
            p.d.line((x1, 0, x1, 15), fill=OUT)
        if top:
            p.d.line((0, 0, 15, 0), fill=OUT)
            p.d.line((0, 15, 15, 15), fill=OUT)
        put(name, p.im)
    leaf = (C("6ad04a"), C("3a9a34"), C("1e6020"))
    for name, (l, r) in (("bush_l", (True, False)), ("bush_m", (False, False)), ("bush_r", (False, True))):
        p = Pix(16, 16)
        x0, x1 = (4 if l else -6), (11 if r else 21)
        p.ellipse(x0, 5, x1, 22, leaf[1])
        p.px(8, 8, leaf[0]), p.px(5 if l else 11, 10, leaf[0])
        put(name, p.im)
    p = Pix(16, 16)
    for x, col in ((3, "#ff7a9a"), (8, "#ffe060"), (12, "#9ad0ff")):
        p.rect(x, 12, x, 15, leaf[2])
        p.rect(x - 1, 10, x + 1, 11, C(col))
    put("flowers", p.im)
    lava = (C("ffd86a"), C("ff8a2a"), C("c43a1a"))
    for name in ("lava_top", "lava"):
        p = Pix(16, 16)
        p.rect(0, 0, 15, 15, lava[1])
        noise_fill(p.im, (0, 4 if name == "lava_top" else 0, 16, 16), lava[::-1][::-1], 77)
        if name == "lava_top":
            p.rect(0, 0, 15, 3, (0, 0, 0, 0))
            for x in range(0, 16, 4):
                p.rect(x, 2, x + 2, 4, lava[0])
        put(name, p.im)
    for name, way in (("belt_l", -1), ("belt_r", 1)):
        p = Pix(16, 16)
        p.box(0, 0, 15, 15, METAL)
        p.rect(0, 0, 15, 5, C("2a2e3a"))
        for x in (2, 10):
            for k in range(3):
                p.px(x + (k if way > 0 else 2 - k), 1 + k, C("ffd24a")), p.px(x + (k if way > 0 else 2 - k), 5 - k, C("ffd24a"))
        p.ellipse(4, 8, 11, 15, METAL[2])
        put(name, p.im)
    p = Pix(16, 16)
    p.rect(0, 0, 15, 15, C("8a5818"))
    p.rect(0, 0, 15, 5, C("ffc23a"))
    for x, n in ((2, 4), (7, 8), (12, 5)):
        p.rect(x, 5, x + 2, 5 + n, C("ffc23a")), p.px(x, 4, C("fff0b0"))
    put("honey", p.im)
    for name in ("water_top", "water"):
        p = Pix(16, 16)
        p.rect(0, 0, 15, 15, (60, 130, 210, 120))
        if name == "water_top":
            p.rect(0, 0, 15, 1, (220, 244, 255, 200))
            p.rect(3, 2, 8, 2, (220, 244, 255, 140))
        put(name, p.im)
    p = Pix(16, 16)
    p.rect(0, 1, 15, 2, OUT), p.rect(0, 1, 15, 1, METAL[1])
    for x in (2, 10):
        p.rect(x, 3, x + 2, 5, C("6a4426"))
    put("track", p.im)
    p = Pix(16, 16)
    p.rect(0, 0, 15, 1, C("f4ecd8")), p.rect(0, 2, 15, 2, C("8a6a4a"))
    put("string", p.im)
    p = Pix(16, 16)
    for x in range(0, 16, 4):
        p.rect(x, 7, x + 1, 7, (255, 255, 255, 150))
    put("line", p.im)
    return im


def tileset_picture(theme):
    """The theme's tiles at 32 pixels: stand-ins, with every piece there's art for over them
    (t_<theme>_<piece>, or t_<piece> for what every theme shares; ice is the same everywhere)."""
    im = big(tileset_image(theme))
    for piece, n in T.items():
        name = f"t_ice_g_{piece[2:]}" if piece.startswith("i_") else f"t_{theme}_{piece}" if piece.startswith("g_") else f"t_{piece}"
        at = ((n % TILE_COLS) * 32, (n // TILE_COLS) * 32)
        if have(name):
            im.paste(art(name), at)
        elif piece in ("bush_l", "bush_r") and have("t_bush_m"):
            im.paste(Image.new("RGBA", (32, 32), (0, 0, 0, 0)), at)      # the drawn bush is one tile
    return im


def solid_tiles():
    names = [n for n in T if n[:2] in ("g_", "i_") or n in ("metal", "belt_l", "belt_r", "honey", "pipe_tl", "pipe_tr", "pipe_l", "pipe_r")]
    return sorted(T[n] for n in names)


# ---- backdrops

def hills(w, h, base, colours, seed, gears=False):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    x = -40
    while x < w + 40:
        rw = r.randint(60, 120)
        top = base - r.randint(20, 60)
        d.ellipse((x, top, x + rw * 2, h + 60), fill=colours[1], outline=colours[2])
        d.ellipse((x + 10, top + 8, x + 30, top + 18), fill=colours[0])
        x += rw + r.randint(10, 40)
    if gears:
        for i in range(3):
            gx, gy, gr = r.randint(30, w - 30), base - r.randint(10, 40), r.randint(10, 18)
            for a in range(0, 360, 30):
                d.rectangle((gx + (gr + 2) * math.cos(math.radians(a)) - 2, gy + (gr + 2) * math.sin(math.radians(a)) - 2,
                             gx + (gr + 2) * math.cos(math.radians(a)) + 2, gy + (gr + 2) * math.sin(math.radians(a)) + 2),
                            fill=colours[2])
            d.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=colours[2])
            d.ellipse((gx - 4, gy - 4, gx + 4, gy + 4), fill=colours[1])
    # wrap: what spills past the right edge comes back on the left
    return im


def backdrop(name):
    w, h = VIEW_W // 2, VIEW_H // 2
    if name == "bg_meadow":
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = random.Random(3)
        for _ in range(5):
            x, y = r.randint(0, w), r.randint(10, 70)
            for dx, dy, rr in ((0, 0, 10), (12, -4, 12), (26, 0, 9)):
                d.ellipse((x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr), fill=C("ffffff"))
        im.alpha_composite(hills(w, h, 150, (C("b8e8c8"), C("9ad4b0"), C("80c09a")), 4, gears=True))
        im.alpha_composite(hills(w, h, 185, (C("8ad48a"), C("5ab45a"), C("3a8a42")), 9))
        return im
    if name == "bg_ice":
        im = hills(w, h, 140, (C("f4fbff"), C("d4ecfa"), C("b4d4ec")), 5)
        im.alpha_composite(hills(w, h, 185, (C("e4f6ff"), C("b4dcf4"), C("8cbce0")), 11))
        return im
    if name == "bg_coast":
        im = Image.new("RGBA", (w, h), C("9fdcf0"))
        d = ImageDraw.Draw(im)
        # the sea is only a far strip: below it, mist, so a drop never looks like water to swim in
        d.rectangle((0, 84, w, 100), fill=C("5aa8d8"))
        d.rectangle((0, 101, w, h), fill=C("d8e6dc"))
        for y in range(86, 100, 5):
            for x in range((y * 7) % 23, w, 31):
                d.line((x, y, x + 9, y), fill=C("8ccbea"))
        d.rectangle((270, 40, 288, 101), fill=C("e8e8f0"))
        d.rectangle((270, 52, 288, 64), fill=C("d8786a")), d.rectangle((270, 78, 288, 90), fill=C("d8786a"))
        d.rectangle((266, 28, 292, 40), fill=C("f4d878"))
        return im
    if name == "bg_train":
        im = Image.new("RGBA", (w, h), C("f4d8b8"))
        d = ImageDraw.Draw(im)
        for x, top, c in ((-40, 60, "c8a898"), (110, 40, "bc9a8c"), (250, 70, "c8a898")):
            d.polygon([(x, 190), (x + 90, top), (x + 190, 190)], fill=C(c))
            d.polygon([(x + 72, top + 26), (x + 90, top), (x + 110, top + 26)], fill=C("fff4ea"))
        d.rectangle((0, 168, w, 172), fill=C("94746a"))
        for x in range(0, w, 16):
            d.line((x, 172, x + 8, h), fill=C("a88a80"))
        return im
    if name == "bg_hive":
        im = Image.new("RGBA", (w, h), C("4a3014"))
        d = ImageDraw.Draw(im)
        for r_ in range(9):
            for c_ in range(15):
                cx, cy = c_ * 28 + (14 if r_ % 2 else 0), r_ * 26
                pts = [(cx + 13 * math.sin(math.radians(a)), cy + 13 * math.cos(math.radians(a))) for a in range(0, 360, 60)]
                d.polygon(pts, fill=C("5a3c1a") if (r_ * 3 + c_) % 4 else C("6e4a1c"), outline=C("3a2410"))
        return im
    if name == "bg_city":
        im = Image.new("RGBA", (w, h), C("4a2440"))
        d = ImageDraw.Draw(im)
        r = random.Random(5)
        for x in range(0, w, 32):
            d.polygon([(x, 0), (x + 16, 0), (x + 10, h), (x + 4, h)], fill=C("542a48"))
        for x in range(0, w, 48):
            top = 60 + r.randint(0, 60)
            d.rectangle((x + 4, top, x + 38, h), fill=C("6a3a4a"), outline=C("3a1a30"))
            for y in range(top + 8, h - 8, 16):
                d.rectangle((x + 10, y, x + 16, y + 6), fill=C("c89a4a")), d.rectangle((x + 26, y, x + 32, y + 6), fill=C("8a5a3a"))
        return im
    if name == "bg_sky":
        im = Image.new("RGBA", (w, h), C("a8d8ff"))
        d = ImageDraw.Draw(im)
        r = random.Random(8)
        for _ in range(9):
            x, y = r.randint(0, w - 60), r.randint(16, 120)
            for dx, rr in ((0, 8), (14, 11), (28, 8)):
                d.ellipse((x + dx, y - rr, x + dx + rr * 2, y + rr), fill=C("d8eeff"))
        for x, y, c in ((60, 60, "f0b0a0"), (200, 40, "a0d0b0"), (310, 84, "e8d890")):
            d.polygon([(x, y), (x + 12, y + 10), (x, y + 24), (x - 12, y + 10)], fill=C(c))
            d.line((x, y + 24, x - 14, y + 60), fill=C("c8dcec"))
        for x in range(-20, w, 40):
            d.ellipse((x, 176, x + 70, 250), fill=C("eef8ff"))
        return im
    if name == "bg_keep":
        im = Image.new("RGBA", (w, h), C("1a1028"))
        d = ImageDraw.Draw(im)
        d.ellipse((270, 20, 330, 80), fill=C("d8c8a0")), d.ellipse((284, 30, 296, 42), fill=C("c0b088"))
        for x, top, wide in ((10, 90, 50), (80, 60, 34), (130, 110, 70), (220, 76, 40), (290, 104, 70)):
            d.rectangle((x, top, x + wide, h), fill=C("261a38"))
            d.polygon([(x - 4, top), (x + wide // 2, top - 34), (x + wide + 4, top)], fill=C("2e2044"))
            for y in range(top + 14, h - 30, 26):
                d.rectangle((x + wide // 2 - 3, y, x + wide // 2 + 3, y + 9), fill=C("a8622a"))
        d.rectangle((0, 198, w, h), fill=C("3a1a20"))
        return im
    if name == "bg_scrap":
        im = Image.new("RGBA", (w, h), C("6a5a50"))
        d = ImageDraw.Draw(im)
        r = random.Random(12)
        for x in range(-20, w, 26):
            top = 110 + r.randint(0, 60)
            d.polygon([(x, h), (x + 10, top), (x + 30, top + 8), (x + 52, h)], fill=C("5a4a42"))
            d.rectangle((x + 8, top + 14, x + 22, top + 20), fill=C("745a48"))
        d.line((250, 20, 250, 190), fill=C("4a3e3a"), width=5), d.line((170, 34, 330, 34), fill=C("4a3e3a"), width=4), d.line((186, 34, 186, 84), fill=C("4a3e3a"))
        d.rectangle((176, 84, 196, 92), fill=C("8a4a3a"))
        return im
    if name == "bg_cave":
        im = Image.new("RGBA", (w, h), C("2a2030"))
        d = ImageDraw.Draw(im)
        for x in range(0, w, 48):
            d.rectangle((x + 10, 0, x + 18, h), fill=C("3a2c3e"))
            d.rectangle((x + 10, 0, x + 12, h), fill=C("4a3a4e"))
            for y in range(20, h, 40):
                d.rectangle((x + 6, y, x + 22, y + 4), fill=C("54405a"))
        return im
    if name == "bg_tower":
        im = Image.new("RGBA", (w, h), C("2e2636"))
        d = ImageDraw.Draw(im)
        for y in range(0, h, 12):
            off = 0 if (y // 12) % 2 == 0 else 12
            for x in range(-24 + off, w, 24):
                d.rectangle((x + 1, y + 1, x + 22, y + 10), fill=C("3a3244"))
                d.line((x + 1, y + 1, x + 22, y + 1), fill=C("463c52"))
        for gx, gy, gr in ((80, 60, 30), (300, 120, 40)):
            for a in range(0, 360, 30):
                cx, cy = gx + (gr + 4) * math.cos(math.radians(a)), gy + (gr + 4) * math.sin(math.radians(a))
                d.rectangle((cx - 4, cy - 4, cx + 4, cy + 4), fill=C("4a3e2c"))
            d.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=C("4a3e2c"))
            d.ellipse((gx - 8, gy - 8, gx + 8, gy + 8), fill=C("2e2636"))
        return im
    raise KeyError(name)


def map_picture(w_index):
    """Drawn at half size and doubled; the teacher's trees and rocks go on at full size."""
    MW, MH = VIEW_W // 2, VIEW_H // 2
    things = []
    world = GAME["WORLDS"][w_index]
    land, speck, river = (("7cc860", "6ab450", "5ab0e8"), ("ecd8a0", "dcc488", "4a9ad8"), ("b8a088", "a08870", "e8f0f4"), ("d89a30", "c08420", "7a4a10"), ("a05a78", "8a4a66", "f0d090"), ("c8e8ff", "b0d8f4", "ffffff"), ("3a2c4a", "30243e", "d8622a"), ("8a7668", "786458", "a4552a"))[w_index]
    im = Image.new("RGBA", (MW, MH), C(land))
    d = ImageDraw.Draw(im)
    r = random.Random(20 + w_index)
    for _ in range(400):
        x, y = r.randint(0, MW - 1), r.randint(0, MH - 1)
        d.point((x, y), fill=C(speck))
    # a river across
    for x in range(0, MW):
        y = int(40 + 10 * math.sin(x / 30))
        d.rectangle((x, y, x, y + 10), fill=C(river))
        if x % 9 == 0:
            d.point((x, y + 3), fill=C("ffffff"))
    xy = {k: (c * 16 + 8, r_ * 16 + 8) for k, c, r_, _, _ in world["nodes"]}
    for a, b in world["links"]:
        (x0, y0), (x1, y1) = xy[a], xy[b]
        d.rectangle((min(x0, x1) - 3, min(y0, y1) - 3, max(x0, x1) + 3, max(y0, y1) + 3), fill=C("e8d29a"))
        d.rectangle((min(x0, x1) - 3, min(y0, y1) - 3, max(x0, x1) + 3, max(y0, y1) + 3), outline=C("b89a5a"))
    taken = set(xy.values())
    # gear trees and rocks away from the paths
    for _ in range(26):
        x, y = r.randint(8, MW - 16), r.randint(8, MH - 46)
        if any(abs(x - px) < 20 and abs(y - py) < 20 for px, py in taken):
            continue
        if any(min(xy[a][0], xy[b][0]) - 12 < x < max(xy[a][0], xy[b][0]) + 12 and
               min(xy[a][1], xy[b][1]) - 12 < y < max(xy[a][1], xy[b][1]) + 12 for a, b in world["links"]):
            continue
        kind = "map_tree" if r.random() < 0.7 else "map_rock"
        if have(kind):
            things.append((kind, x, y))
        elif kind == "map_tree":
            d.rectangle((x - 1, y + 2, x + 1, y + 8), fill=C("7a4e26"))
            d.ellipse((x - 6, y - 7, x + 6, y + 4), fill=C("3a9a34"), outline=C("1e6020"))
            d.point((x - 2, y - 3), fill=C("e8c060"))
        else:
            d.ellipse((x - 5, y - 3, x + 5, y + 4), fill=C("a8a0b0"), outline=C("5a5468"))
    im = big(im)
    for kind, x, y in sorted(things, key=lambda t: t[2]):
        p = art(kind)
        im.alpha_composite(p, (max(0, x * 2 - p.width // 2), max(0, y * 2 - p.height + 16)))
    return im


def title_picture():
    im = Image.new("RGBA", ((VIEW_W // 2), (VIEW_H // 2)), C("8fd3ff"))
    im.alpha_composite(backdrop("bg_meadow"))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 196, (VIEW_W // 2), (VIEW_H // 2)), fill=C("4fae3a"))
    d.line((0, 196, (VIEW_W // 2), 196), fill=OUT)
    # the clock tower on the hill
    d.rectangle((300, 90, 340, 196), fill=C("8a5a32"), outline=OUT)
    d.polygon([(294, 90), (320, 60), (346, 90)], fill=RED, outline=OUT)
    d.ellipse((306, 100, 334, 128), fill=C("f4ecd0"), outline=OUT)
    d.line((320, 114, 320, 104), fill=OUT, width=2)
    d.line((320, 114, 328, 114), fill=OUT, width=2)
    leaping = rivet_frame(True, BRASS, "jump").resize((48, 96), Image.NEAREST)
    im.alpha_composite(leaping, (60, 100))
    return im


def icon_picture():
    im = Image.new("RGBA", (64, 64), C("8fd3ff"))
    im.alpha_composite(rivet_frame(False, BRASS, "idle").resize((64, 64), Image.NEAREST))
    return im


# ---------------------------------------------------------------- sounds and music

def make_sounds(P):
    tone, lowpass, join, mix = _tw.tone, _tw.lowpass, _tw.join, _tw.mix
    P.sound("jump", tone(0.18, 300, 700, "square", 0.16))
    P.sound("stomp", join(tone(0.05, 500, 300, "square", 0.25), tone(0.08, 300, 150, "square", 0.2)))
    P.sound("bolt", join(tone(0.05, 988, 988, "square", 0.15), tone(0.18, 1319, 1319, "square", 0.15)))
    P.sound("bump", tone(0.08, 160, 90, "square", 0.25))
    P.sound("break", lowpass(tone(0.25, 0, 0, "noise", 0.5, seed=8), 0.6, 0.05))
    P.sound("sprout", join(*[tone(0.04, f, f * 1.2, "square", 0.15) for f in (300, 380, 460, 540, 620)]))
    P.sound("powerup", join(*[tone(0.05, f, f, "square", 0.17) for f in (523, 659, 784, 1047, 784, 1047, 1319)]))
    P.sound("shrink", join(*[tone(0.05, f, f, "square", 0.17) for f in (1047, 784, 659, 523, 392)]))
    P.sound("die", join(tone(0.12, 700, 600, "square", 0.2), tone(0.6, 600, 120, "square", 0.2)))
    P.sound("spark", join(tone(0.04, 1200, 600, "square", 0.15), lowpass(tone(0.08, 0, 0, "noise", 0.3, seed=9), 0.7, 0.2)))
    P.sound("kick", tone(0.07, 700, 300, "square", 0.25))
    P.sound("oneup", join(*[tone(0.07, f, f, "square", 0.17) for f in (659, 784, 1319, 1047, 1175, 1568)]))
    P.sound("goal", join(*[tone(0.06, f, f, "square", 0.17) for f in (523, 659, 784, 1047, 1319, 1568)]))
    P.sound("checkpoint", join(tone(0.08, 784, 784, "square", 0.17), tone(0.16, 1175, 1175, "square", 0.17)))
    P.sound("tick", tone(0.03, 1500, 1500, "square", 0.12))
    P.sound("hurry", join(*[tone(0.08, f, f, "square", 0.17) for f in (880, 0.1, 880, 0.1, 1175)]))
    P.sound("enter", join(*[tone(0.05, f, f, "square", 0.15) for f in (392, 523, 659)]))
    P.sound("swim", lowpass(tone(0.12, 500, 250, "sine", 0.3), 0.5, 0.2))
    P.sound("chime", mix(tone(0.4, 1047, 1047, "sine", 0.25), tone(0.4, 2093, 2093, "sine", 0.1)))
    P.sound("beat", tone(0.06, 660, 660, "tri", 0.3))
    P.sound("trick", join(tone(0.12, 400, 180, "square", 0.2), tone(0.2, 160, 320, "square", 0.2)))
    P.sound("rumble", lowpass(tone(0.9, 0, 0, "noise", 0.7, seed=21), 0.12, 0.04))
    P.sound("boing", tone(0.2, 200, 600, "tri", 0.3))
    P.sound("bossdown", join(lowpass(tone(0.5, 0, 0, "noise", 0.6, seed=12), 0.5, 0.02), tone(0.4, 300, 60, "square", 0.2)))

    loop = _tw.music_loop
    # Original tunes, one per kind of place (MIDI numbers, 0 a rest). Each is written out
    # ONCE (2026-12-09): they were `tune * 2` (or * 4), which a looping tune doesn't need, and
    # the copies were byte for byte the same sound sent again: 4.6 MB of every first play.
    # A tune's bass line must divide its melody's length, or one pass won't loop cleanly.
    meadow = [72, 76, 79, 76, 77, 74, 72, 0, 74, 77, 81, 79, 77, 76, 74, 0,
              72, 76, 79, 84, 83, 79, 76, 77, 79, 77, 76, 74, 72, 0, 67, 0]
    P.sound("music_meadow", loop(meadow, [48, 48, 55, 55, 53, 53, 50, 50, 48, 48, 55, 55, 53, 55, 48, 48], 132), volume=0.5)
    cave = [64, 0, 67, 0, 69, 70, 69, 0, 64, 0, 62, 0, 64, 0, 0, 0, 64, 0, 67, 0, 72, 71, 69, 0, 67, 0, 64, 0, 62, 0, 0, 0]
    P.sound("music_cave", loop(cave, [40, 40, 40, 40, 43, 43, 45, 45, 40, 40, 38, 38, 40, 40, 40, 40], 112), volume=0.5)
    ice = [79, 0, 76, 0, 72, 0, 76, 79, 84, 0, 79, 0, 76, 0, 0, 0, 77, 0, 74, 0, 71, 0, 74, 77, 79, 0, 76, 0, 72, 0, 0, 0]
    P.sound("music_ice", loop(ice, [48, 0, 55, 0, 52, 0, 55, 0, 50, 0, 55, 0, 53, 0, 55, 0], 120), volume=0.5)
    coast = [67, 0, 71, 74, 76, 0, 74, 0, 71, 0, 69, 67, 69, 0, 0, 0, 72, 0, 71, 69, 67, 0, 64, 0, 66, 0, 69, 0, 67, 0, 0, 0]
    P.sound("music_coast", loop(coast, [43, 50, 47, 50, 48, 55, 50, 54], 116), volume=0.5)
    trainy = [64, 64, 67, 64, 69, 64, 67, 64, 62, 62, 66, 62, 69, 62, 66, 62, 64, 64, 67, 71, 74, 71, 67, 64, 62, 66, 69, 66, 64, 0, 64, 0]
    P.sound("music_train", loop(trainy, [40, 47, 40, 47, 38, 45, 38, 45], 150), volume=0.5)
    hivey = [65, 66, 65, 0, 68, 69, 68, 0, 70, 68, 65, 63, 65, 0, 0, 0, 72, 70, 68, 0, 70, 68, 65, 0, 63, 65, 68, 63, 65, 0, 0, 0]
    P.sound("music_hive", loop(hivey, [41, 41, 48, 41, 44, 44, 39, 46], 136), volume=0.5)
    cityy = [84, 79, 76, 79, 84, 79, 76, 79, 83, 79, 74, 79, 83, 79, 74, 79, 81, 76, 72, 76, 81, 76, 72, 76, 79, 0, 83, 0, 84, 0, 0, 0]
    P.sound("music_city", loop(cityy, [60, 0, 67, 0, 59, 0, 67, 0, 57, 0, 64, 0, 55, 0, 60, 0], 126), volume=0.5)
    skyy = [74, 0, 78, 81, 0, 81, 79, 78, 76, 0, 79, 83, 0, 83, 81, 79, 78, 81, 86, 0, 85, 81, 78, 0, 76, 78, 79, 76, 74, 0, 0, 0]
    P.sound("music_sky", loop(skyy, [50, 57, 54, 57, 52, 59, 55, 59, 47, 54, 50, 54, 45, 52, 50, 57], 138), volume=0.5)
    keepy = [57, 0, 60, 0, 63, 62, 60, 0, 57, 0, 56, 0, 57, 0, 0, 0, 57, 0, 60, 63, 66, 0, 65, 0, 63, 62, 60, 59, 57, 0, 0, 0]
    P.sound("music_keep", loop(keepy, [33, 0, 40, 0, 33, 0, 39, 0, 33, 0, 40, 0, 32, 0, 39, 0], 118), volume=0.5)
    scrapy = [52, 52, 0, 55, 52, 0, 57, 58, 57, 55, 52, 0, 50, 52, 0, 0, 52, 52, 0, 55, 59, 0, 58, 57, 55, 0, 52, 0, 51, 52, 0, 0]
    P.sound("music_scrap", loop(scrapy, [28, 40, 28, 40, 31, 43, 33, 34], 144), volume=0.5)
    tower = [57, 60, 63, 60, 57, 60, 63, 66, 57, 60, 63, 60, 56, 59, 62, 65]
    P.sound("music_tower", loop(tower, [33, 33, 33, 33, 32, 32, 32, 32], 140), volume=0.5)
    boss = [69, 69, 72, 69, 74, 69, 72, 69, 68, 68, 71, 68, 74, 68, 71, 68]
    P.sound("music_boss", loop(boss, [33, 45, 33, 45, 32, 44, 32, 44], 170), volume=0.5)
    mapt = [67, 0, 72, 0, 76, 74, 72, 0, 69, 0, 72, 0, 74, 0, 0, 0, 67, 0, 71, 0, 74, 72, 71, 0, 72, 0, 0, 0, 0, 0, 0, 0]
    P.sound("music_map", loop(mapt, [48, 55, 52, 55, 45, 52, 48, 52, 43, 50, 47, 50, 48, 55, 48, 55], 108), volume=0.5)
    title = [72, 72, 79, 79, 81, 79, 77, 76, 74, 76, 77, 79, 72, 0, 0, 0]
    P.sound("music_title", loop(title, [48, 55, 52, 55, 53, 57, 55, 59], 110), volume=0.5)
    clear = [72, 76, 79, 84, 79, 84, 88, 0, 0, 0, 0, 0]
    P.sound("music_clear", loop(clear, [48, 52, 55, 60, 55, 60, 48, 0, 0, 0, 0, 0], 150), volume=0.6)


# ---------------------------------------------------------------- levels → rooms

SOLID_CH = "#IX[]{}"
OBJECTS = {
    "?": ("Crate", 'self.holds = "bolt"'), "M": ("Crate", 'self.holds = "power"'), "L": ("Crate", 'self.holds = "life"'),
    "H": ("Hidden", 'self.holds = "life"'), "B": ("Brick", ""), "C": ("Brick", 'self.holds = "bolts"'),
    "P": ("Brick", 'self.holds = "power"'), "o": ("Bolt", ""), "F": ("Checkpoint", ""), "G": ("Goal", ""),
    "S": ("Player", ""), "r": ("Rustbug", ""), "k": ("Shellbot", ""), "q": ("Shellbot", "self.careful = True"),
    "R": ("Crate", 'self.holds = "prop"'), "a": ("Crab", ""), "f": ("Fish", ""), "s": ("Soldier", ""), "d": ("Drone", ""),
    "1": ("BeatBlock", "self.colour = 1"), "2": ("BeatBlock", "self.colour = 2"), "D": ("Drum", ""), "u": ("Chime", ""),
    "n": ("Dancer", ""), "t": ("Metronome", ""), "p": ("Plane", ""), "l": ("Balloon", ""),
    "z": ("Crumble", ""), "v": ("Coffin", ""), "T": ("Crate", 'self.holds = "trick"'), "i": ("Lamp", ""), "g": ("Ghost", ""), "y": ("Bat", ""),
    "m": ("Pumpkin", ""), "e": ("Broom", ""), "@": ("Magnet", ""), "O": ("Press", ""), "!": ("Wire", ""), "A": ("Loader", ""),
    "j": ("Hopper", ""), "x": ("Spikeball", ""), "W": ("Gremlin", ""),
}


def level_room(P, path, tilesets):
    meta, rows = _routes.read_level(path)
    H, W = len(rows), len(rows[0])
    at = lambda c, r: rows[r][c] if 0 <= r < H and 0 <= c < W else ("#" if r >= H else " ")
    theme = THEMES[meta["theme"]]
    ground, ice, ledges, lava, back, water, belt, honey, strings = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for c0, c1, r0 in _routes.pools_of(meta):
        for r in range(r0, H):
            for c in range(c0, c1 + 1):
                if at(c, r) not in _routes.SOLID:
                    water[f"{c},{r}"] = T["water_top" if r == r0 else "water"]
    instances = []

    def place(name, x, y, code=""):
        instances.append({"id": _tw.new_id(), "object": P.obj_id(name), "layer": "", "x": x, "y": y,
                          "scaleX": 1, "scaleY": 1, "angle": 0, "code": code})

    for r in range(H):
        for c in range(W):
            ch = at(c, r)
            key = f"{c},{r}"
            if ch in "#I":
                same = lambda cc, rr: at(cc, rr) in "#IX<>h" if ch == "#" else at(cc, rr) in "#IX<>h"
                up, down = not same(c, r - 1), not same(c, r + 1) and r + 1 < H
                left, right = not same(c - 1, r), not same(c + 1, r)
                pre = "i" if ch == "I" else "g"
                if left and right:
                    piece = "one" if up and down else "ct" if up else "cb" if down else "cm"
                else:
                    piece = ("t" if up else "b" if down else "m")
                    piece = ("tl" if left else "tr" if right else "t") if up else \
                            ("bl" if left else "br" if right else "b") if down else \
                            ("l" if left else "r" if right else "m")
                (ice if ch == "I" else ground)[key] = T[f"{pre}_{piece}"]
            elif ch in "<>":
                belt[key] = T["belt_r" if ch == ">" else "belt_l"]
            elif ch == "h":
                honey[key] = T["honey"]
            elif ch in "_c":
                back[key] = T["track"]
            elif ch in "-K":
                back[key] = T["line"]
            elif ch == "^":
                strings[key] = T["string"]
            elif ch == "X":
                ground[key] = T["metal"]
            elif ch == "[":
                ground[key] = T["pipe_tl"]
            elif ch == "]":
                ground[key] = T["pipe_tr"]
            elif ch == "{":
                ground[key] = T["pipe_l"]
            elif ch == "}":
                ground[key] = T["pipe_r"]
            elif ch == "=":
                l, rr = at(c - 1, r) != "=", at(c + 1, r) != "="
                ledges[key] = T["l_l"] if l else T["l_r"] if rr else T["l_m"]
            elif ch == "~":
                lava[key] = T["lava_top"] if at(c, r - 1) != "~" else T["lava"]
            elif ch == "b":
                for dc, piece in ((-1, "bush_l"), (0, "bush_m"), (1, "bush_r")):
                    back[f"{c + dc},{r}"] = T[piece]
            elif ch == "*":
                back[key] = T["flowers"]
            x, y = c * TILE + TILE // 2, (r + 1) * TILE
            if ch in "cK":                 # a cart or a kite, on its track from end to end
                a = b = c
                run = "_c" if ch == "c" else "-K"
                while at(a - 1, r) in run:
                    a -= 1
                while at(b + 1, r) in run:
                    b += 1
                half = (GAME["CART_W"] if ch == "c" else GAME["KITE_W"]) // 2
                place("Cart" if ch == "c" else "Kite", x, y, f"self.left = {a * TILE + half}\nself.right = {(b + 1) * TILE - half}")
            if ch in OBJECTS:
                name, code = OBJECTS[ch]
                if ch == "W":
                    code = f'self.kind = "{meta.get("boss", "tower")}"'
                if ch == "G":
                    x = c * TILE
                place(name, x, y, code)
    ts = tilesets[meta["theme"]]["id"]

    def tiles(name, depth, data):
        return {"id": _tw.new_id(), "name": name, "kind": "tiles", "depth": depth, "visible": True, "locked": False,
                "tileset": ts, "tiles": data}

    layers = [
        {"id": _tw.new_id(), "name": "Instances", "kind": "instances", "depth": 0, "visible": True, "locked": False},
        tiles("Lava", -30, lava),
        tiles("Ground", 100, ground),
        tiles("Ice", 100, ice),
        tiles("Strings", 105, strings),
        tiles("Belt", 100, belt),
        tiles("Honey", 100, honey),
        tiles("Water", -20, water),
        tiles("Ledges", 110, ledges),
        tiles("Back", 300, back),
    ]
    for i, b in enumerate(theme["bg"]):
        layers.append({"id": _tw.new_id(), "name": b, "kind": "background", "depth": 1000 - i, "visible": True, "locked": False,
                       "color": None, "sprite": P.sprite_id(b), "mode": "tile_x", "hspeed": 0, "vspeed": 0,
                       "parallax": 0.3, "parallaxY": 1, "offsetY": 0})
    # Hud: the level's controller, with what this level is
    hud_code = f'self.title = {meta["title"]!r}\nself.time = {int(meta.get("time", 300))}\nself.music = {meta.get("music", "music_meadow")!r}'
    if meta.get("scroll"):
        hud_code += f'\nglobal_vars.scroll = {float(meta["scroll"])}'
    for c0, c1, fx, fy in _routes.winds_of(meta):
        place("Wind", c0 * TILE, 0, f"self.left, self.right = {c0 * TILE}, {(c1 + 1) * TILE}\nself.fx, self.fy = {fx}, {fy}")
    if meta.get("dark"):
        hud_code += "\nself.dark = True"
    for t in meta.get("tides", "").split():
        cols, high = t.split("@")
        c0, c1 = map(int, cols.split("-"))
        floor = 13                           # every Strip's floor (make_levels.py)
        place("Tide", 0, 0, f"self.left, self.right = {c0 * TILE}, {(c1 + 1) * TILE}\nself.low, self.high = {(floor + 1) * TILE}, {(floor - int(high)) * TILE}\nself.surface = self.low")
    place("Hud", 0, 0, hud_code)
    for i in instances:
        i["layer"] = layers[0]["id"]
    return {"id": _tw.new_id(), "name": meta["room"], "width": W * TILE, "height": H * TILE,
            "background": theme["sky"], "gridWidth": TILE, "gridHeight": TILE, "snap": True,
            "layers": layers, "instances": instances,
            "camera": {"enabled": True, "width": VIEW_W, "height": VIEW_H, "follow": P.obj_id("Player"), "smoothing": 0.18}}


# ---------------------------------------------------------------- the game

def source_print():
    """A fingerprint of everything the game is built from (its code and its levels). The
    build writes it beside the zip; rivet.test.ts checks it, so a build that refused (an
    unfinishable level) and left the old out/ fails the tests rather than testing the old game."""
    import hashlib
    h = hashlib.sha256()
    for f in sorted((HERE / "game").glob("*.py")) + sorted((HERE / "levels").glob("*.txt")):
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def check_changed(levels):
    """The route check, for the levels that (or whose physics) changed since the last build."""
    import hashlib
    kept = HERE / "out" / "routes.json"
    known = json.loads(kept.read_text()) if kept.exists() else {}
    base = (HERE / "check_routes.py").read_bytes() + (HERE / "game" / "_1rules.py").read_bytes()
    prints = {p.name: hashlib.sha256(base + p.read_bytes()).hexdigest() for p in levels}
    changed = [p for p in levels if known.get(p.name) != prints[p.name]]
    bad = _routes.main(changed) if changed else []
    if not bad:
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps(prints, indent=1))
    return bad


def build(out, check=True):
    levels = sorted((HERE / "levels").glob("*.txt"))
    if check:
        bad = check_changed(levels)
        if bad:
            sys.exit("The build stops: a level can't be finished.\n  " + "\n  ".join(bad))
    rooms_wanted = {n[4] for w in GAME["WORLDS"] for n in w["nodes"] if n[4] and n[3] != "shop"}
    have_rooms = {_routes.read_level(p)[0]["room"] for p in levels}
    assert rooms_wanted <= have_rooms, f"the map names rooms with no level: {sorted(rooms_wanted - have_rooms)}"

    P = Rivet("Clockwork Rivet")
    P.p["settings"]["scoreboard"] = {"unit": "points"}
    P.p["settings"]["pixelScaling"] = False
    P.font("Pixel", PIXEL_FONT)

    rivet_sprites(P)
    def anim(name, n, make, mask=None, fps=None, middle=False, box=None):
        """mask "full": the whole frame; box (w, h): that much of its bottom middle."""
        frames = frames_of(name, n, None, make)
        w, h = frames[0].size
        if box:
            mask = (w // 2 - box[0] // 2, h - box[1], w // 2 + box[0] // 2, h)
        P.sprite(name, frames, (w // 2, h // 2 if middle else h), mask=(0, 0, w, h) if mask == "full" else mask, fps=fps)

    H, W = GAME["ENEMY_H"], lambda k: GAME["ENEMY_W"].get(k, 24)
    foe = lambda k: (W(k), H[k])
    anim("rustbug_walk", 2, lambda: [rustbug(i) for i in range(2)], fps=6, box=foe("Rustbug"))
    for colour, pal in (("", TEAL), ("_red", (C("ffd98a"), C("d89a2a"), C("8a5a12")))):
        anim(f"shellbot{colour}_walk", 2, lambda pal=pal: [shellbot(i, False, False, pal) for i in range(2)], fps=6, box=foe("Shellbot"))
        anim(f"shellbot{colour}_shell", 2, lambda pal=pal: [shellbot(0, True, i == 1, pal) for i in range(2)], box=(24, GAME["SHELL_H"]))
    anim("hopper", 3, lambda: [hopper(i) for i in range(3)], box=foe("Hopper"))
    anim("spikeball_walk", 2, lambda: [spikeball(i) for i in range(2)], fps=6, box=foe("Spikeball"))
    anim("gremlin", 2, lambda: [gremlin(i, RUST) for i in range(2)], fps=6, box=foe("Gremlin"))
    anim("nut", 4, lambda: [nut(i) for i in range(4)], box=(16, 16))
    anim("block", 6, block_frames, mask="full")
    anim("items", 3, item_frames, box=(24, 28))
    anim("bolt", 4, bolt_frames, box=(20, 24))
    spark = frames_of("spark", 2, None, spark_frames)         # its middle is where it is
    P.sprite("spark", spark, (spark[0].width // 2, spark[0].height // 2 + 6), mask=(spark[0].width // 2 - 6, spark[0].height // 2, spark[0].width // 2 + 6, spark[0].height // 2 + 6))
    anim("checkpoint", 2, checkpoint_frames)
    posts = picture("goal_posts", goal_posts)
    P.sprite("goal_posts", [posts], (12, posts.height))
    anim("goal_key", 4, lambda: [goal_key(i) for i in range(4)], middle=True)
    anim("mainspring", 4, mainspring_frames, box=(28, 30))
    anim("rivet_map", 2, rivet_map_frames)
    anim("crab", 2, lambda: [crab(i) for i in range(2)], fps=6, box=foe("Crab"))
    anim("fish", 2, lambda: [fish(i) for i in range(2)], fps=5, box=foe("Fish"))
    anim("soldier", 2, lambda: [soldier(i) for i in range(2)], fps=6, box=foe("Soldier"))
    anim("drone", 2, lambda: [drone(i) for i in range(2)], fps=10, box=foe("Drone"))
    anim("beat_block", 4, beat_frames, mask="full")
    anim("drum", 1, lambda: [drum_picture()], middle=True)
    anim("pin", 1, lambda: [slab(32, 8, BRASS)], mask="full")
    anim("chime", 1, lambda: [slab(16, 16, (C("f0f4ff"), C("a8b8e0"), C("6878a8")))], mask="full")
    anim("dancer", 2, lambda: [dancer(i) for i in range(2)], fps=8, box=foe("Dancer"))
    anim("metronome", 1, lambda: [metronome_picture()], box=foe("Metronome"))
    anim("plane", 2, lambda: [plane_picture(i) for i in range(2)], fps=6, box=foe("Plane"))
    anim("balloon", 2, lambda: [balloon_picture(i) for i in range(2)], fps=3, box=foe("Balloon"))
    kite = frames_of("kite", 1, None, lambda: [kite_picture()])[0]        # its flat top is what he stands on
    half = GAME["KITE_W"] // 2
    P.sprite("kite", [kite], (kite.width // 2, 16), mask=(kite.width // 2 - half, 0, kite.width // 2 + half, 16))
    anim("dome", 3, lambda: [slab(28, 20, METAL, False) for _ in range(3)])
    anim("lamp", 2, lambda: [lamp(i) for i in range(2)])
    anim("crumble", 1, lambda: [crumble_picture()], mask="full")
    coffin = frames_of("coffin", 1, None, lambda: [coffin_picture()])[0]
    P.sprite("coffin", [coffin], (coffin.width // 2, coffin.height), mask=(0, coffin.height - 24, coffin.width, coffin.height))
    anim("ghost", 2, lambda: [ghost_picture(i) for i in range(2)], fps=4, box=foe("Ghost"))
    anim("bat", 2, lambda: [bat_picture(i) for i in range(2)], fps=8, box=foe("Bat"))
    anim("pumpkin", 4, lambda: [pumpkin_picture(i) for i in range(4)], box=foe("Pumpkin"))
    anim("broom", 2, lambda: [broom_picture()] * 2, fps=5)
    anim("magnet", 2, lambda: [magnet_picture(i) for i in range(2)])
    anim("press", 1, lambda: [press_picture()])
    anim("wire", 3, lambda: [wire_picture(i) for i in range(3)])
    anim("loader", 2, lambda: [loader_picture(i) for i in range(2)], fps=6, box=foe("Loader"))
    anim("baron", 2, lambda: [baron_picture(i) for i in range(2)], fps=6, box=foe("Gremlin"))
    anim("cart", 1, lambda: [cart_picture()], box=(GAME["CART_W"], 32))
    anim("item_prop", 1, lambda: [prop_item()], box=(24, 28))
    anim("map_shop", 2, lambda: [shop_marker(i) for i in range(2)], middle=True)
    anim("map_nodes", 7, map_node_frames, middle=True)
    for i in range(len(GAME["WORLDS"])):
        P.sprite(f"map_w{i + 1}", [art(f"map_w{i + 1}") if have(f"map_w{i + 1}") else map_picture(i)], (0, 0))
    P.sprite("title_art", [picture("title_art", title_picture)], (0, 0))
    for th in THEMES.values():
        for b in th["bg"]:
            if b not in [s["name"] for s in P.p["sprites"]]:
                P.sprite(b, [picture(b, lambda b=b: backdrop(b))], (0, 0))
    P.sprite("icon", [icon_picture()], (0, 0))

    tilesets = {}
    for theme in THEMES:
        name = f"tiles_{theme}"
        t = P.tileset(name, tileset_picture(theme), solid_tiles())
        t["tileWidth"] = t["tileHeight"] = TILE
        t["oneWay"] = [T["l_l"], T["l_m"], T["l_r"], T["string"]]
        tilesets[theme] = t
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
        if head.get("parent"):
            o["parent"] = P.obj_id(head["parent"])
        for ev, code in events:
            o["events"].append({"id": _tw.new_id(), "key": _tw.event_key(ev, P), "mode": "python", "code": code})

    def screen(name, obj, colour="#10131c"):
        lid = _tw.new_id()
        P.p["rooms"].append({
            "id": _tw.new_id(), "name": name, "width": VIEW_W, "height": VIEW_H, "background": colour,
            "gridWidth": TILE, "gridHeight": TILE, "snap": False,
            "layers": [{"id": lid, "name": "Instances", "kind": "instances", "depth": 0, "visible": True, "locked": False}],
            "camera": {"enabled": True, "width": VIEW_W, "height": VIEW_H, "follow": None, "smoothing": 0},
            "instances": [{"id": _tw.new_id(), "object": P.obj_id(obj), "layer": lid, "x": 0, "y": 0,
                           "scaleX": 1, "scaleY": 1, "angle": 0, "code": ""}],
        })

    screen("Title", "Title")      # the game starts in the first room
    screen("Map", "Map")
    screen("Ending", "Ending")
    screen("Workshop", "Workshop")
    screen("Awards", "Awards")
    order = [n[4] for w in GAME["WORLDS"] for n in w["nodes"] if n[4]]
    for p in sorted(levels, key=lambda p: order.index(_routes.read_level(p)[0]["room"])
                    if _routes.read_level(p)[0]["room"] in order else 999):
        P.p["rooms"].append(level_room(P, p, tilesets))

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    (out.parent / "source.txt").write_text(source_print() + "\n")
    pictures = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {len(P.p['rooms'])} rooms, "
          f"{pictures} of the teacher's pictures")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "ClockworkRivet.zip")
