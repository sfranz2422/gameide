#!/usr/bin/env python3
"""
Builds the showcase game "Rattletrap" as a GameIDE project zip: build a car out of junk,
part by part, and get Bandit the raccoon over the finish line before it falls apart.
The board is stars, three a level.

    python3 showcase/rattletrap/build.py      # → showcase/rattletrap/out/Rattletrap.zip (and project.json)

The cars are the engine's own physics: every part is an instance, joined to the ones
beside it by joints that break when something pulls too hard (physics_join's strength),
on sloping ground (physics_ground).

THE BUILD REFUSES A LEVEL THAT CAN'T BE RIGHT (level_problems in game/_2levels.py), and
one whose example car (cars.py) doesn't fit its grid, its shop or its money. Whether that
car really wins is rattletrap.test.ts's job: it drives every one of them in the real
physics. A refused build leaves the old out/, so the build writes out/source.txt, a
fingerprint of game/ and cars.py, and the test fails when it isn't today's.

The pictures are Gemini art cut into art/ (PROMPTS.md). Any picture not in art/ is a
stand-in drawn here, so the game builds and plays with only this file and game/.
"""
import hashlib
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
_tw = _load("thornwood_build", HERE.parent / "build.py")
GAME = {}
exec((HERE / "game" / "_1parts.py").read_text(), GAME)
exec((HERE / "game" / "_2levels.py").read_text(), GAME)
CARS = _load("rattletrap_cars", HERE / "cars.py").CARS
VIEW_W, VIEW_H = GAME["VIEW_W"], GAME["VIEW_H"]
PARTS, LEVELS, CELL = GAME["PARTS"], GAME["LEVELS"], GAME["CELL"]
ART, FONTS = HERE / "art", HERE / "fonts"
DIRT_FRAMES, CRUST_FRAMES, STEP = 32, 8, GAME["STEP"]
S = 4                    # stand-ins are drawn 4 times bigger and shrunk, for smooth edges
INK = (38, 26, 22, 255)


class Rattletrap(_tw.Project):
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
                       + ("Pictures made with Google Gemini.\n" if any(ART.glob("*.png")) else "Pictures: drawn by its build.\n")
                       + "Type: Lilita One and Fredoka (SIL Open Font License 1.1, below).\n\n"
                       + (FONTS / "LilitaOne-OFL.txt").read_text() + "\n\n" + (FONTS / "Fredoka-OFL.txt").read_text())


# ---------------------------------------------------------------- drawing

class Pen:
    """Draws in the picture's own pixels, on a canvas S times bigger."""

    def __init__(self, w, h):
        self.size = (w, h)
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def box(self, x1, y1, x2, y2, fill, line=INK, r=0, w=2):
        self.d.rounded_rectangle((x1 * S, y1 * S, x2 * S - 1, y2 * S - 1), r * S, fill, line, round(w * S))

    def oval(self, x, y, rx, ry=None, fill=None, line=INK, w=2):
        ry = rx if ry is None else ry
        self.d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), fill, line, round(w * S))

    def line(self, pts, fill=INK, w=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill, round(w * S), "curve")
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse(((x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S), fill)

    def shape(self, pts, fill, line=INK, w=2):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill)
        if line:
            self.line(list(pts) + [pts[0]], line, w)

    def done(self):
        return self.im.resize(self.size, Image.LANCZOS)


def crate():
    p = Pen(64, 64)
    p.box(2, 2, 62, 62, (190, 130, 70), r=3, w=3)
    for y in (18, 32, 46):
        p.line([(6, y), (58, y)], (140, 90, 46), 1.5)
    p.line([(10, 54), (54, 10)], (110, 70, 38), 11)
    p.line([(10, 54), (54, 10)], (214, 156, 90), 8)
    for a in ((2, 2, 62, 12), (2, 52, 62, 62), (2, 2, 12, 62), (52, 2, 62, 62)):
        p.box(*a, (208, 148, 84), (110, 70, 38), 2, 1.5)
    for x in (7, 57):
        for y in (7, 57):
            p.oval(x, y, 2, fill=(90, 70, 60), w=0.5)
    p.box(2, 2, 62, 62, None, r=3, w=2.5)
    return [p.done()]


def steel():
    p = Pen(64, 64)
    p.box(2, 2, 62, 62, (70, 84, 100), r=5, w=3)
    p.box(13, 13, 51, 51, (48, 58, 72), (36, 44, 54), 2, 2)
    p.line([(12, 12), (52, 52)], (36, 44, 54), 12)
    p.line([(12, 52), (52, 12)], (36, 44, 54), 12)
    p.line([(12, 12), (52, 52)], (150, 168, 186), 8)
    p.line([(12, 52), (52, 12)], (150, 168, 186), 8)
    for a in ((2, 2, 62, 13), (2, 51, 62, 62), (2, 2, 13, 62), (51, 2, 62, 62)):
        p.box(*a, (132, 150, 168), (60, 72, 88), 3, 1.5)
    for x, y in ((8, 8), (56, 8), (8, 56), (56, 56), (32, 32)):
        p.oval(x, y, 3.4, fill=(206, 218, 228), line=(60, 72, 88), w=1.2)
    p.line([(16, 5), (48, 5)], (190, 204, 216), 2)
    p.box(2, 2, 62, 62, None, r=5, w=2.5)
    return [p.done()]


def driver():
    out = []
    for wide in (False, True):
        p = Pen(64, 64)
        fur, dark, pale = (138, 134, 140), (58, 52, 60), (226, 220, 214)
        # the bucket he sits in
        p.shape([(6, 36), (58, 36), (53, 61), (11, 61)], (196, 66, 52), w=3)
        p.line([(12, 43), (52, 43)], (236, 120, 96), 3)
        # ears, head
        for x in (17, 47):
            p.shape([(x - 8, 18), (x + (-5 if x < 32 else 5), 3), (x + 8, 14)], fur, w=2.5)
            p.shape([(x - 4, 14), (x + (-3 if x < 32 else 3), 7), (x + 4, 12)], dark, None)
        p.oval(32, 25, 23, 18, fur, w=2.5)
        # the mask
        p.oval(22, 25, 10, 7.5, dark, None)
        p.oval(42, 25, 10, 7.5, dark, None)
        p.oval(32, 34, 10, 7, pale, None)
        p.line([(32, 9), (32, 20)], dark, 4)
        for x in (23, 41):
            p.oval(x, 24, 5.4 if wide else 4.4, fill=(255, 255, 255), line=INK, w=1)
            p.oval(x + 1, 24.5, 1.8 if wide else 2.5, fill=(20, 16, 18), line=None)
        p.oval(32, 31, 3.4, 2.5, (24, 18, 20), None)
        if wide:
            p.oval(32, 38, 4, 3.4, (120, 36, 36), w=1.2)
        else:
            p.line([(27, 36), (32, 39), (37, 36)], INK, 1.8)
        # goggles pushed up, paws on the rim
        p.line([(12, 16), (52, 16)], (120, 78, 40), 3.5)
        for x in (23, 41):
            p.oval(x, 13, 6.5, 5, (126, 206, 226), (90, 60, 34), 2.5)
        for x in (15, 49):
            p.oval(x, 38, 5.5, 4.5, dark, w=1.8)
        out.append(p.done())
    return out + out[:1] + out[1:]      # the cheering and dizzy ones are only Gemini's


def cart_wheel():
    p = Pen(64, 64)
    p.oval(32, 32, 24, fill=(82, 84, 92), w=3)
    p.oval(32, 32, 16, fill=(196, 202, 210), line=(60, 62, 70), w=2)
    for k in range(5):
        a = math.radians(72 * k)
        p.line([(32, 32), (32 + 14 * math.cos(a), 32 + 14 * math.sin(a))], (110, 116, 126), 4)
    p.oval(32, 32, 5, fill=(232, 178, 70), w=2)
    return [p.done()]


def tire():
    p = Pen(64, 64)
    for k in range(16):
        a = math.radians(22.5 * k)
        p.line([(32 + 25 * math.cos(a), 32 + 25 * math.sin(a)), (32 + 28.2 * math.cos(a), 32 + 28.2 * math.sin(a))], INK, 5)
    p.oval(32, 32, 28, fill=(50, 48, 54), w=3)
    p.oval(32, 32, 22, fill=None, line=(84, 82, 90), w=1.5)
    p.oval(32, 32, 15, fill=(206, 96, 54), w=2.5)
    for k in range(6):
        a = math.radians(60 * k)
        p.oval(32 + 9.5 * math.cos(a), 32 + 9.5 * math.sin(a), 2.1, fill=(90, 40, 28), line=None)
    p.oval(32, 32, 4.6, fill=(230, 220, 200), w=2)
    return [p.done()]


def motor():
    out = []
    for k in (0, 1):
        p = Pen(64, 64)
        p.box(2, 2, 62, 62, (84, 72, 66), r=4, w=3)
        p.box(8, 20 + k, 56, 56 + k, (214, 160, 58), r=5, w=2.5)
        for y in (27, 33, 39):
            p.line([(13, y + k), (33, y + k)], (138, 94, 34), 2.6)
        p.oval(44, 36 + k, 9, fill=(120, 128, 138), w=2.2)
        a = math.radians(30 + 60 * k)
        p.line([(44 - 6 * math.cos(a), 36 + k - 6 * math.sin(a)), (44 + 6 * math.cos(a), 36 + k + 6 * math.sin(a))], (230, 234, 238), 2.5)
        p.box(14, 5 + k, 24, 20 + k, (150, 156, 164), r=2, w=2)
        p.box(11, 3 + k, 27, 9 + k, (186, 192, 200), r=2, w=2)
        p.box(34, 10 + k, 52, 20 + k, (190, 62, 48), r=2, w=2)
        p.line([(10, 51 + k), (54, 51 + k)], (246, 204, 112), 2)
        out.append(p.done())
    return out


def fan():
    """Facing right: it blows out of its left side, so it pushes to the right."""
    out = []
    for k in range(3):
        p = Pen(64, 64)
        p.box(26, 4, 62, 60, (92, 140, 150), r=5, w=3)
        p.box(34, 24, 56, 40, (62, 100, 110), r=3, w=2)
        p.box(16, 28, 30, 36, (170, 176, 184), r=2, w=2)
        p.line([(22, 4), (22, 60)], (60, 70, 80), 2)
        h = (25, 14, 20)[k]
        p.oval(12, 32 - h / 2 - 1, 5, h / 2 + 2, (232, 238, 244), w=2)
        p.oval(12, 32 + h / 2 + 1, 5, h / 2 + 2, (206, 216, 226), w=2)
        p.oval(12, 32, 5, fill=(216, 92, 56), w=2)
        for y in (12, 52):
            p.line([(34, y), (56, y)], (140, 190, 200), 2.5)
        out.append(p.done())
    return out


def rocket():
    """A soda bottle on its side, cap to the left: it pushes to the right."""
    out = []
    for full in (True, False):
        p = Pen(64, 64)
        glass = (126, 58, 34) if full else (196, 214, 208)
        p.box(2, 22, 13, 42, (214, 60, 50), r=2, w=2.2)
        p.shape([(13, 25), (24, 14), (24, 50), (13, 39)], glass, w=2.5)
        p.box(22, 11, 62, 53, glass, r=9, w=2.8)
        p.box(31, 11, 51, 53, (246, 230, 190) if full else (222, 214, 196), w=2)
        p.shape([(41, 19), (45, 29), (55 - 7, 32), (45, 35), (41, 45), (37, 35), (34, 32), (37, 29)], (222, 80, 50) if full else (170, 150, 140), None)
        p.line([(27, 16), (56, 16)], (226, 160, 120) if full else (236, 246, 242), 2.5)
        if full:
            for x, y in ((56, 40), (27, 34), (56, 28)):
                p.oval(x, y, 1.8, fill=(244, 214, 176), line=None)
        for y in (6, 58):
            p.line([(30, y), (52, y)], (120, 110, 104), 4)
        for x in (32, 50):
            p.line([(x, 6), (x, 58)], (120, 110, 104), 2)
        out.append(p.done())
    return out


def balloon():
    p = Pen(64, 64)
    p.shape([(27, 62), (37, 62), (32, 53)], (204, 52, 76), w=2)
    p.oval(32, 29, 24, 27, (236, 72, 96), w=2.8)
    p.oval(23, 19, 6, 8, (255, 176, 188), None)
    return [p.done()]


def barrel():
    p = Pen(64, 64)
    p.oval(32, 32, 30, fill=(70, 120, 92), w=3)
    p.oval(32, 32, 23, fill=(92, 148, 114), line=(46, 84, 64), w=2)
    p.oval(24, 24, 4.5, fill=(40, 60, 50), w=1.5)
    p.line([(40, 44), (48, 36)], (166, 96, 54), 5)
    p.oval(40, 40, 3, fill=(166, 96, 54), line=None)
    return [p.done()]


def carton():
    p = Pen(64, 60)
    p.box(3, 3, 61, 57, (214, 176, 124), r=2, w=2.8)
    p.box(26, 3, 38, 57, (236, 208, 162), (176, 138, 92), w=1)
    p.line([(8, 14), (22, 14)], (176, 138, 92), 2)
    p.shape([(46, 46), (52, 38), (58, 46)], (150, 106, 66), None)
    p.box(3, 3, 61, 57, None, r=2, w=2.5)
    return [p.done()]


def fridge():
    p = Pen(72, 116)
    p.box(3, 3, 69, 113, (214, 226, 224), r=8, w=3)
    p.line([(5, 42), (67, 42)], INK, 2.5)
    for y1, y2 in ((16, 34), (52, 78)):
        p.line([(59, y1), (59, y2)], (120, 134, 140), 5)
    p.oval(22, 60, 6, fill=(240, 190, 60), w=1.5)
    p.box(16, 14, 34, 30, (250, 250, 240), (150, 150, 150), 1, 1)
    p.line([(10, 100), (30, 106)], (176, 120, 76), 4)
    p.line([(12, 10), (50, 10)], (245, 250, 248), 3)
    return [p.done()]


def plank():
    p = Pen(96, 20)
    p.box(1, 2, 95, 18, (176, 122, 70), r=2, w=2)
    p.line([(8, 8), (70, 9)], (132, 88, 48), 1.5)
    p.line([(30, 13), (88, 13)], (132, 88, 48), 1.5)
    for x in (8, 88):
        p.oval(x, 10, 2.6, fill=(80, 70, 66), w=1)
    return [p.done()]


def flag():
    p = Pen(72, 132)
    p.box(8, 4, 15, 132, (190, 196, 204), r=3, w=2)
    for c in range(4):
        for r in range(4):
            p.d.rectangle(((15 + c * 12) * S, (10 + r * 11) * S, (27 + c * 12) * S, (21 + r * 11) * S),
                          (250, 246, 236) if (c + r) % 2 else (34, 28, 30))
    p.box(14, 9, 64, 55, None, w=2.5)
    p.oval(11.5, 5, 5, fill=(255, 200, 60), w=2)
    return [p.done()]


def star():
    out = []
    for fill, edge in (((255, 200, 54), INK), ((74, 60, 54), (44, 34, 30))):
        p = Pen(64, 64)
        pts = [(32 + (29 if k % 2 == 0 else 13) * math.sin(math.pi * k / 5), 34 - (29 if k % 2 == 0 else 13) * math.cos(math.pi * k / 5)) for k in range(10)]
        p.shape(pts, fill, edge, 3)
        out.append(p.done())
    return out


def take_out():
    p = Pen(64, 64)
    p.line([(16, 16), (48, 48)], INK, 15)
    p.line([(48, 16), (16, 48)], INK, 15)
    p.line([(16, 16), (48, 48)], (236, 92, 66), 9)
    p.line([(48, 16), (16, 48)], (236, 92, 66), 9)
    return [p.done()]


def dirt_columns():
    """The ground under the road, as columns STEP wide: packed earth with junk buried in
    it. It repeats every DIRT_FRAMES columns, so anything over an edge is drawn twice."""
    w, h = STEP * DIRT_FRAMES, 620
    rng = random.Random(12)
    p = Pen(w, h)
    for y in range(h):
        k = min(1, y / 420)
        p.d.rectangle((0, y * S, w * S, (y + 1) * S), tuple(round(a + (b - a) * k) for a, b in zip((134, 92, 62), (58, 40, 38))))
    for _ in range(300):
        x, y, r = rng.uniform(0, w), rng.uniform(10, h), rng.uniform(1.5, 5)
        k = 0.75 + rng.random() * 0.5
        c = tuple(min(255, round(v * k * (1 - y / h * 0.5))) for v in (138, 98, 70))
        for xx in (x - w, x, x + w):
            p.oval(xx, y, r * 1.4, r, c, None)
    junk = [(40, 70, "can"), (150, 110, "gear"), (220, 60, "bolt"), (90, 170, "bottle"), (200, 210, "can"), (30, 250, "gear"),
            (130, 300, "bolt"), (230, 330, "bottle"), (70, 380, "can"), (170, 430, "gear"),
            (290, 120, "bottle"), (350, 60, "gear"), (410, 150, "can"), (470, 80, "bolt"), (310, 230, "gear"), (390, 280, "bolt"),
            (460, 220, "bottle"), (330, 360, "can"), (440, 400, "gear"), (500, 330, "can")]
    for x, y, what in junk:
        dim = 1 - y / h * 0.75
        shade = lambda *c: tuple(round(v * dim) for v in c) + (255,)
        line = shade(52, 36, 32)
        for xx in (x - w, x, x + w):
            if what == "can":
                p.box(xx - 7, y - 10, xx + 7, y + 10, shade(150, 158, 160), line, 2, 1.5)
                p.box(xx - 7, y - 5, xx + 7, y + 5, shade(176, 76, 58), line, 0, 1)
            elif what == "gear":
                for k in range(8):
                    a = math.radians(45 * k + 10)
                    p.line([(xx, y), (xx + 14 * math.cos(a), y + 14 * math.sin(a))], shade(150, 110, 74), 5)
                p.oval(xx, y, 10, fill=shade(166, 124, 84), line=line, w=1.5)
                p.oval(xx, y, 4, fill=shade(90, 62, 48), line=line, w=1)
            elif what == "bolt":
                p.line([(xx - 10, y + 6), (xx + 8, y - 5)], shade(140, 146, 150), 5)
                p.oval(xx + 9, y - 6, 5, fill=shade(166, 172, 176), line=line, w=1.2)
            else:
                p.box(xx - 5, y - 8, xx + 5, y + 14, shade(92, 138, 108), line, 3, 1.5)
                p.box(xx - 2, y - 16, xx + 2, y - 7, shade(92, 138, 108), line, 1, 1.2)
    im = p.done()
    return [im.crop((k * STEP, 0, (k + 1) * STEP, h)) for k in range(DIRT_FRAMES)]


def dirt(art):
    """The same columns for one of the places, out of art/dirt<art>.png (cut_sheets.py makes
    it meet itself at the ends); without it, the junkyard's, tinted."""
    f = ART / f"dirt{art}.png"
    if not f.exists():
        return dirt_columns() if not art else strip_columns(tinted(strip(dirt("")), *TINTS[art]["dirt"]))
    w, h = STEP * DIRT_FRAMES, 620
    return strip_columns(Image.open(f).convert("RGBA").resize((w, h), Image.LANCZOS))


def strip(columns):
    """The columns side by side again."""
    im = Image.new("RGBA", (STEP * len(columns), columns[0].height))
    for k, c in enumerate(columns):
        im.paste(c, (k * STEP, 0))
    return im


def strip_columns(im):
    h = im.height
    return [im.crop((k * STEP, 0, (k + 1) * STEP, h)) for k in range(DIRT_FRAMES)]


CRUSTS = {  # the top of the road elsewhere: (under, its top, its lip, specks)
    "crust_1": ((120, 146, 170), (214, 228, 240), (250, 253, 255), (170, 192, 212)),
    "crust_2": ((74, 66, 40), (112, 112, 62), (146, 160, 82), (86, 84, 48)),
    "crust_ice": ((86, 150, 186), (146, 212, 236), (232, 250, 255), (200, 238, 250)),
}


def crust_pieces(under=(128, 76, 46), top=(190, 132, 78), lip=(232, 186, 120), speck=(150, 98, 56)):
    """The top of the road: pale packed dirt with a lip, STEP long. Its origin is on the
    line wheels roll along, and it reaches a little past each end to cover the joins."""
    out = []
    for k in range(CRUST_FRAMES):
        rng = random.Random(100 + k)
        p = Pen(STEP + 4, 26)
        p.d.rectangle((0, 2 * S, (STEP + 4) * S, 26 * S), under)
        p.d.rectangle((0, 2 * S, (STEP + 4) * S, 13 * S), top)
        p.d.rectangle((0, 2 * S, (STEP + 4) * S, 5 * S), lip)
        for _ in range(4):
            p.oval(rng.uniform(2, STEP), rng.uniform(8, 13), rng.uniform(1, 2.4), rng.uniform(0.8, 1.6), speck, None)
        out.append(p.done())
    return out


def sky():
    im = Image.new("RGB", (VIEW_W, VIEW_H))
    d = ImageDraw.Draw(im)
    stops = [(0, (84, 138, 172)), (0.45, (176, 196, 186)), (0.75, (246, 208, 150)), (1, (240, 176, 120))]
    for y in range(VIEW_H):
        t = y / VIEW_H
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                d.line((0, y, VIEW_W, y), tuple(round(u + (v - u) * k) for u, v in zip(ca, cb)))
                break
    glow = Image.new("L", im.size, 0)
    g = ImageDraw.Draw(glow)
    g.ellipse((650, 200, 910, 460), 150)
    im.paste((255, 236, 190), (0, 0), glow.filter(ImageFilter.GaussianBlur(50)))
    ImageDraw.Draw(im).ellipse((738, 288, 822, 372), (255, 246, 214))
    clouds = Image.new("L", im.size, 0)
    c = ImageDraw.Draw(clouds)
    rng = random.Random(5)
    for cx, cy in ((160, 90), (430, 150), (760, 80), (900, 190), (30, 210)):
        for _ in range(9):
            x, r = cx + rng.uniform(-80, 80), rng.uniform(12, 26)
            c.ellipse((x - r * 1.8, cy - r * 0.6, x + r * 1.8, cy + r * 0.5), 110)
    im.paste((255, 246, 228), (0, 0), clouds.filter(ImageFilter.GaussianBlur(5)))
    return [im.convert("RGBA")]


def heap(seed, h, colour, dark, tall):
    """A line of junk heaps that meets itself at the ends: cars, tires, cranes, all one color."""
    rng = random.Random(seed)
    w = VIEW_W
    p = Pen(w, h)
    top = [tall + 0.28 * tall * math.sin(2 * math.pi * (x / w * 2 + 0.1)) + 0.2 * tall * math.sin(2 * math.pi * (x / w * 5 + 0.4)) for x in range(0, w + 1, 8)]
    for xx in (-w, 0, w):
        rng = random.Random(seed)
        for _ in range(90):
            x = rng.uniform(0, w)
            y = h - top[int(x // 8)] + rng.uniform(-8, 26)
            what = rng.choice(("car", "tire", "box", "pole", "box", "tire"))
            c = colour if rng.random() < 0.6 else dark
            a = x + xx
            s = tall / 110
            if what == "car":
                p.box(a - 30 * s, y - 8 * s, a + 30 * s, y + 8 * s, c, dark, 5 * s, 1)
                p.box(a - 16 * s, y - 20 * s, a + 14 * s, y - 5 * s, c, dark, 5 * s, 1)
            elif what == "tire":
                p.oval(a, y, 12 * s, fill=c, line=dark, w=3 * s)
            elif what == "box":
                p.box(a - 13 * s, y - 13 * s, a + 13 * s, y + 13 * s, c, dark, 1, 1)
            else:
                lean = rng.uniform(-14, 14) * s
                p.line([(a, y + 10), (a + lean, y - 34 * s)], dark, 3 * s)
    p.shape([(k * 8, h - t + 12) for k, t in enumerate(top)] + [(w, h), (0, h)], colour, None)
    return p.done()


def crane(p, x, y, s, colour):
    p.line([(x, y), (x, y - 150 * s)], colour, 8 * s)
    p.line([(x - 40 * s, y - 138 * s), (x + 120 * s, y - 150 * s)], colour, 6 * s)
    p.line([(x, y - 176 * s), (x + 110 * s, y - 149 * s)], colour, 2)
    p.line([(x, y - 176 * s), (x - 38 * s, y - 138 * s)], colour, 2)
    p.line([(x, y - 150 * s), (x, y - 176 * s)], colour, 5 * s)
    p.line([(x + 100 * s, y - 148 * s), (x + 100 * s, y - 96 * s)], colour, 2)
    p.shape([(x + 86 * s, y - 92 * s), (x + 114 * s, y - 92 * s), (x + 108 * s, y - 80 * s), (x + 92 * s, y - 80 * s)], colour, None)


def far_heaps():
    p = Pen(VIEW_W, 360)
    crane(p, 250, 260, 1.1, (150, 150, 146, 255))
    crane(p, 660, 270, 0.8, (158, 156, 150, 255))
    im = p.done()
    im.alpha_composite(heap(3, 360, (158, 154, 146, 255), (140, 136, 130, 255), 150))
    return [im]


def near_heaps():
    return [heap(8, 300, (122, 100, 88, 255), (96, 78, 72, 255), 130)]


def title_art():
    im = sky()[0]
    im.alpha_composite(far_heaps()[0], (0, 160))
    im.alpha_composite(near_heaps()[0], (0, 250))
    dim = Image.new("RGBA", im.size, (40, 26, 22, 70))
    im.alpha_composite(dim)
    return [im]


def icon():
    p = Image.new("RGBA", (128, 128), (236, 178, 104, 255))
    d = ImageDraw.Draw(p)
    d.rectangle((0, 100, 128, 128), (134, 92, 62, 255))
    d.rectangle((0, 100, 128, 105), (236, 196, 134, 255))
    k = 42
    part = lambda name, draw: frames_of(f"part_{name}", (64, 64), draw)[0]
    for im, x, y in ((part("crate", crate), 1, 37), (part("motor", motor), 43, 37), (part("crate", crate), 85, 37), (part("driver", driver), 43, -4)):
        p.alpha_composite(im.resize((k, k), Image.LANCZOS), (x, max(0, y)))
    for x in (4, 82):
        p.alpha_composite(part("tire", tire).resize((k, k), Image.LANCZOS), (x, 66))
    return [p]


# ---------------------------------------------------------------- phase 2's stand-ins

def spring():
    p = Pen(64, 64)
    pts = [(12 + 40 * (k % 2), 14 + k * 5.2) for k in range(8)]
    p.line(pts, INK, 10)
    p.line(pts, (190, 200, 210), 6)
    for y in (2, 52):
        p.box(4, y, 60, y + 10, (120, 134, 150), r=2, w=2.5)
    return [p.done()]


def umbrella():
    shut, wide = Pen(64, 64), Pen(64, 64)
    for p, top in ((shut, 30), (wide, 20)):
        p.line([(32, top), (32, 56), (38, 61), (43, 56)], INK, 6)
        p.line([(32, top), (32, 56), (38, 61), (43, 56)], (176, 122, 70), 3)
    shut.shape([(32, 2), (42, 40), (32, 46), (22, 40)], (244, 196, 56), w=2.5)
    shut.line([(32, 6), (32, 44)], (200, 146, 30), 2)
    wide.shape([(32 + 30 * math.cos(math.pi * k / 16), 32 - 26 * math.sin(math.pi * k / 16)) for k in range(17)], (244, 196, 56), w=2.5)
    for x in (18, 46):
        wide.line([(32, 7), (x, 31)], (200, 146, 30), 2)
    return [shut.done(), wide.done()]


def snow_tire():
    p = Pen(64, 64)
    for k in range(14):
        a = math.radians(360 / 14 * k)
        p.line([(32 + 24 * math.cos(a), 32 + 24 * math.sin(a)), (32 + 29.5 * math.cos(a), 32 + 29.5 * math.sin(a))], (206, 218, 228), 4)
    p.oval(32, 32, 26, fill=(44, 46, 56), w=3)
    p.oval(32, 32, 14, fill=(150, 206, 230), w=2.5)
    for k in range(5):
        a = math.radians(72 * k)
        p.oval(32 + 9 * math.cos(a), 32 + 9 * math.sin(a), 2, fill=(60, 90, 110), line=None)
    p.oval(32, 32, 4, fill=(236, 244, 248), w=2)
    return [p.done()]


def drum():
    p = Pen(64, 64)
    p.box(2, 8, 62, 56, (62, 148, 150), r=8, w=3)
    for x in (18, 46):
        p.line([(x, 9), (x, 55)], (38, 100, 104), 4)
        p.line([(x - 5, 4), (x - 5, 60)], (206, 176, 120), 3.5)
    p.line([(8, 16), (56, 16)], (130, 206, 204), 3)
    return [p.done()]


def paddle():
    p = Pen(64, 64)
    for k in range(8):
        a = math.radians(45 * k)
        p.line([(32, 32), (32 + 20 * math.cos(a), 32 + 20 * math.sin(a))], (150, 100, 58), 4)
        x, y = 32 + 24 * math.cos(a), 32 + 24 * math.sin(a)
        dx, dy = 7 * math.cos(a + math.pi / 2), 7 * math.sin(a + math.pi / 2)
        p.line([(x - dx, y - dy), (x + dx, y + dy)], INK, 10)
        p.line([(x - dx, y - dy), (x + dx, y + dy)], (190, 132, 78), 6)
    p.oval(32, 32, 17, fill=None, line=(110, 70, 38), w=3)
    p.oval(32, 32, 7, fill=(166, 96, 54), w=2.5)
    return [p.done()]


def snowball():
    p = Pen(64, 64)
    p.oval(32, 32, 30, fill=(236, 244, 250), line=(96, 120, 144), w=3)
    for x, y, r in ((22, 22, 6), (42, 36, 8), (26, 44, 5)):
        p.oval(x, y, r, r * 0.7, (206, 222, 236), None)
    return [p.done()]


def ice_block():
    p = Pen(64, 64)
    p.box(2, 2, 62, 62, (170, 218, 238, 235), (70, 120, 150), r=5, w=3)
    p.line([(10, 20), (22, 8)], (240, 252, 255), 4)
    p.line([(10, 32), (34, 8)], (240, 252, 255), 2.5)
    p.shape([(24, 24), (34, 24), (34, 44), (48, 46), (48, 54), (24, 54)], (130, 92, 70), (70, 80, 90), 2)
    return [p.done()]


def snowman():
    p = Pen(72, 108)                 # squeezed to 100 x 100 at the end
    p.oval(36, 76, 31, 30, (238, 245, 250), (96, 120, 144), 3)
    p.oval(36, 34, 22, 21, (238, 245, 250), (96, 120, 144), 3)
    for x in (28, 43):
        p.oval(x, 30, 2.6, fill=INK, line=None)
    p.shape([(36, 35), (54, 39), (36, 41)], (236, 140, 50), w=1.5)
    for y in (64, 78):
        p.oval(36, y, 3, fill=INK, line=None)
    p.box(16, 3, 56, 18, (120, 130, 142), r=2, w=2.5)
    p.line([(56, 8), (70, 6)], INK, 4)
    return [p.done().resize((100, 100), Image.LANCZOS)]


def buoy():
    p = Pen(64, 64)
    p.oval(32, 32, 30, fill=(240, 132, 50), w=3)
    p.d.pieslice((4 * S, 4 * S, 60 * S, 60 * S), -20, 20, (248, 244, 232))
    p.d.pieslice((4 * S, 4 * S, 60 * S, 60 * S), 160, 200, (248, 244, 232))
    p.oval(32, 32, 30, fill=None, w=3)
    p.oval(32, 32, 8, fill=(90, 80, 80), w=2)
    return [p.done()]


def log():
    p = Pen(64, 64)
    p.oval(32, 32, 30, fill=(120, 82, 52), w=3)
    for r, c in ((24, (214, 170, 116)), (17, (196, 148, 96)), (10, (214, 170, 116)), (4, (170, 120, 76))):
        p.oval(32, 32, r, fill=c, line=(150, 104, 66), w=1.5)
    p.line([(32, 32), (48, 20)], (120, 82, 52), 2)
    return [p.done()]


def fish_crate():
    p = Pen(64, 64)
    p.box(2, 2, 62, 62, (84, 66, 50), r=2, w=3)
    for y in (4, 24, 44):
        p.box(3, y, 61, y + 15, (178, 150, 106), (110, 86, 58), 1, 2)
    for x in range(6, 60, 9):
        p.line([(x, 2), (x + 5, 18)], (70, 132, 100), 1.8)
        p.line([(x + 5, 2), (x, 18)], (70, 132, 100), 1.8)
    p.box(2, 2, 62, 62, None, r=2, w=2.5)
    return [p.done()]


# Until the teacher's pictures of the two new places are cut in, each is the junkyard's own
# picture in other colors: (dark, light) for its shadows and its lights.
TINTS = {"_1": {"sky": ((60, 100, 140), (232, 238, 226)), "far": ((110, 136, 160), (206, 222, 234)), "near": ((78, 100, 126), (190, 208, 222)), "dirt": ((38, 52, 72), (150, 176, 196))},
         "_2": {"sky": ((126, 146, 124), (240, 236, 210)), "far": ((120, 136, 112), (196, 204, 176)), "near": ((70, 88, 64), (160, 168, 124)), "dirt": ((34, 34, 22), (124, 116, 74))}}


def tinted(im, dark, light):
    from PIL import ImageOps
    out = ImageOps.colorize(ImageOps.autocontrast(im.convert("L"), 1), dark, light).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def postcards():
    out = []
    for art in ("", "_1", "_2"):
        im = Image.new("RGBA", (VIEW_W, VIEW_H))
        for name, size, y in (("sky", (VIEW_W, VIEW_H), 0), ("far", (VIEW_W, 420), 130), ("near", (VIEW_W, 410), 205)):
            im.alpha_composite(place_art(name, art, size)[0], (0, y))
        out.append(im.crop((0, 0, VIEW_W, VIEW_H)).resize((236, 180), Image.LANCZOS))
    return out


def place_art(name, art, size):
    """A backdrop for one of the places: its own picture if it's cut in, else the junkyard's, tinted."""
    first = frames_of(name, size, {"sky": sky, "far": far_heaps, "near": near_heaps}[name])
    if not art:
        return first
    return frames_of(name + art, size, lambda: [tinted(first[0], *TINTS[art][name])])


# ---------------------------------------------------------------- the pictures

def frames_of(name, size, stand_in):
    """art/<name>.png (or <name>_0.png, _1…) if the teacher's picture is cut in; else the stand-in."""
    found = sorted(ART.glob(f"{name}_[0-9].png")) or ([ART / f"{name}.png"] if (ART / f"{name}.png").exists() else [])
    if not found:
        return stand_in()
    out = []
    for f in found:
        im = Image.open(f).convert("RGBA")
        k = min(size[0] / im.width, size[1] / im.height)
        small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        box = Image.new("RGBA", size, (0, 0, 0, 0))
        box.alpha_composite(small, ((size[0] - small.width) // 2, (size[1] - small.height) // 2))
        out.append(box)
    return out


def middle(P, name, frames, inset=0, radius=None):
    """A sprite drawn at twice its size in the game, turning about its middle. Its box is
    `inset` pixels in from its edge all round: parts side by side in the grid mustn't rub."""
    w, h = frames[0].size
    s = P.sprite(name, frames, (w // 2, h // 2), mask=(inset, inset, w - inset, h - inset))
    if radius:
        s["mask"] = {"kind": "circle", "cx": w // 2, "cy": h // 2, "r": radius * 2}
    return s


def make_sprites(P):
    parts = {"driver": driver, "crate": crate, "steel": steel, "wheel": cart_wheel, "tire": tire, "motor": motor,
             "fan": fan, "rocket": rocket, "balloon": balloon, "spring": spring, "umbrella": umbrella,
             "snow": snow_tire, "drum": drum, "paddle": paddle}
    for kind, draw in parts.items():
        name = f"part_{kind}"
        middle(P, name, frames_of(name, (64, 64), draw), 2, PARTS[kind].get("radius", 14 if kind == "balloon" else None))
    middle(P, "barrel", frames_of("barrel", (64, 64), barrel), 0, 15)
    middle(P, "box", frames_of("box", (64, 60), carton), 2)
    middle(P, "fridge", frames_of("fridge", (72, 116), fridge), 2)
    middle(P, "plank", frames_of("plank", (96, 20), plank), 1)
    P.sprite("flag", frames_of("flag", (72, 132), flag), (12, 130))
    P.sprite("star", frames_of("star", (64, 64), star), (32, 32))
    P.sprite("take_out", take_out(), (32, 32))
    for name, draw in (("snowball", snowball), ("buoy", buoy), ("log", log)):
        middle(P, name, frames_of(name, (64, 64), draw), 0, 15)
    for name, draw in (("ice_block", ice_block), ("fish_crate", fish_crate)):
        middle(P, name, frames_of(name, (64, 64), draw), 2)
    # His arms and hat handle stick out past what the car hits.
    P.sprite("snowman", frames_of("snowman", (100, 100), snowman), (50, 50), mask=(20, 2, 80, 98))
    for art in ("", "_1", "_2"):
        P.sprite("dirt" + art, dirt(art), (0, 0))
        for name, size in (("sky", (VIEW_W, VIEW_H)), ("far", (VIEW_W, 420)), ("near", (VIEW_W, 410))):
            P.sprite(name + art, place_art(name, art, size), (0, 0))
    P.sprite("crust", crust_pieces(), (2, 2))
    for name, colours in CRUSTS.items():
        P.sprite(name, crust_pieces(*colours), (2, 2))
    P.sprite("postcards", frames_of("postcard", (236, 180), postcards), (0, 0))
    P.sprite("title_art", frames_of("title", (VIEW_W, VIEW_H), title_art), (0, 0))
    P.sprite("icon", frames_of("icon", (128, 128), icon), (0, 0))


def make_sounds(P):
    tone, lowpass, mix, join = _tw.tone, _tw.lowpass, _tw.mix, _tw.join
    noise = lambda t, vol, seed: tone(t, 0, 0, "noise", vol, seed=seed)
    P.sound("click", tone(0.03, 900, 700, "square", 0.12))
    P.sound("put", mix(tone(0.06, 320, 180, "square", 0.2), lowpass(noise(0.06, 0.5, 3), 0.5, 0.1)))
    P.sound("out", mix(tone(0.08, 200, 380, "square", 0.16), lowpass(noise(0.05, 0.3, 4), 0.5, 0.1)))
    P.sound("nope", join(tone(0.08, 180, 160, "square", 0.22), tone(0.12, 140, 120, "square", 0.22)))
    P.sound("snap", mix(lowpass(noise(0.12, 0.8, 5), 0.8, 0.1), tone(0.07, 700, 160, "square", 0.25)))
    P.sound("thud", mix(tone(0.14, 120, 45, "sine", 0.8), lowpass(noise(0.09, 0.4, 6), 0.3, 0.05)))
    P.sound("clatter", join(*[mix(tone(0.05, f, f * 0.7, "square", 0.16), lowpass(noise(0.05, 0.4, int(f)), 0.6, 0.1)) for f in (520, 380, 600, 300)]))
    P.sound("splash", lowpass(noise(0.35, 0.7, 9), 0.6, 0.12))
    P.sound("whoosh", lowpass(noise(1.1, 0.7, 7), 0.7, 0.06))
    P.sound("pop", mix(tone(0.05, 900, 200, "square", 0.3), noise(0.04, 0.4, 8)))
    P.sound("go", join(tone(0.1, 330, 330, "square", 0.2), tone(0.1, 440, 440, "square", 0.2), tone(0.25, 660, 660, "square", 0.22)))
    P.sound("win", join(*[tone(0.11, f, f, "square", 0.2) for f in (523, 659, 784)], tone(0.5, 1047, 1047, "square", 0.22)))
    P.sound("lose", join(*[tone(0.18, f, f * 0.96, "tri", 0.4) for f in (330, 294, 262)], tone(0.5, 196, 170, "tri", 0.45)))


# A bouncy junk-band tune: (note, length in beats), 0 for a rest.
TUNE = [(60, .5), (64, .5), (67, .5), (64, .5), (69, 1), (67, 1), (65, .5), (69, .5), (72, .5), (69, .5), (67, 1), (0, 1),
        (60, .5), (64, .5), (67, .5), (64, .5), (69, 1), (72, 1), (71, .5), (67, .5), (62, .5), (65, .5), (64, 1), (0, 1)]
BASS = [48, 48, 53, 48, 48, 45, 43, 48]


def tune_samples():
    """The tune as samples: a plucked lead, an oom-pah bass and a tin-can tap."""
    rate = 22050
    beat = 60 / 132
    total = int(sum(l for _, l in TUNE) * beat * rate)
    out = [0.0] * total
    hz = lambda n: 440 * 2 ** ((n - 69) / 12)

    def add(at, length, f, vol, shape, fade):
        start, n = int(at * beat * rate), int(length * beat * rate)
        for k in range(min(n, total - start)):
            t = k / rate
            s = math.sin(2 * math.pi * f * t)
            if shape == "pluck":
                s = 0.6 * s + 0.3 * math.sin(4 * math.pi * f * t) + 0.15 * math.sin(6 * math.pi * f * t)
            out[start + k] += vol * s * math.exp(-t * fade) * min(1, k / 60, (n - k) / 200)

    at = 0
    for note, length in TUNE:
        if note:
            add(at, length, hz(note + 12), 0.26, "pluck", 5)
        at += length
    rng = random.Random(2)
    for bar in range(len(BASS)):
        for half in (0, 1):
            add(bar * 2 + half, 0.45, hz(BASS[bar]), 0.4, "sine", 7)
            for n in (12, 16):
                add(bar * 2 + half + 0.5, 0.3, hz(BASS[bar] + n), 0.09, "pluck", 10)
            start = int((bar * 2 + half + 0.5) * beat * rate)
            for k in range(700):
                if start + k < total:
                    out[start + k] += 0.1 * rng.uniform(-1, 1) * math.exp(-k / 130)
    return [max(-1, min(1, v)) for v in out]


# ---------------------------------------------------------------- the checks

def car_problems(i):
    """What's wrong with level i's example car, before anyone drives it."""
    level, car = LEVELS[i], CARS[i]
    across, up = level["grid"]
    bad, seen = [], set()
    for c, r, kind, turn in car["parts"]:
        if not (0 <= c < across and 0 <= r < up) or (c, r) in seen:
            bad.append(f"its car has a part outside the grid, or two in one cell, at {(c, r)}")
        seen.add((c, r))
        if kind not in level["parts"]:
            bad.append(f"its car has a {kind}, which its shop doesn't")
    cost = sum(PARTS[kind]["price"] for _, _, kind, _ in car["parts"])
    most = min(level["money"], level["goal"][1] if level["goal"][0] == "spend" else 1e9)
    if cost > most:
        bad.append(f"its car costs ${cost}, and ${most} is the most it may")
    return bad


def source_print():
    """A fingerprint of everything the game is built from."""
    h = hashlib.sha256()
    for f in sorted((HERE / "game").glob("*.py")) + [HERE / "cars.py"]:
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


# ---------------------------------------------------------------- the project

def build(out):
    if len(CARS) != len(LEVELS):
        sys.exit(f"The build stops: {len(LEVELS)} levels, but {len(CARS)} example cars in cars.py.")
    bad = [f"{i + 1}. {l['name']}: {w}" for i, l in enumerate(LEVELS) for w in GAME["level_problems"](l) + car_problems(i)]
    if bad:
        sys.exit("The build stops:\n  " + "\n  ".join(bad))

    P = Rattletrap("Rattletrap")
    P.p["settings"]["scoreboard"] = {"unit": "stars"}
    P.p["settings"]["pixelScaling"] = False
    P.font("Lilita", FONTS / "lilita-one-latin-400-normal.woff2")
    P.font("Fredoka", FONTS / "fredoka-latin-600-normal.woff2")
    make_sprites(P)
    make_sounds(P)
    P.sound("tune", tune_samples())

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

    def room(name, size, placed):
        lid = _tw.new_id()
        P.p["rooms"].append({
            "id": _tw.new_id(), "name": name, "width": size[0], "height": size[1], "background": "#b0c4ba",
            "gridWidth": 32, "gridHeight": 32, "snap": False,
            "layers": [{"id": lid, "name": "Instances", "kind": "instances", "depth": 0, "visible": True, "locked": False}],
            "camera": {"enabled": True, "width": VIEW_W, "height": VIEW_H, "follow": None, "smoothing": 0},
            "instances": [{"id": _tw.new_id(), "object": P.obj_id(o), "layer": lid, "x": 0, "y": 0,
                           "scaleX": 1, "scaleY": 1, "angle": 0, "code": ""} for o in placed],
        })

    # The title first: the game starts in the first room.
    room("Title", (VIEW_W, VIEW_H), ["Title"])
    room("Track", (GAME["ROOM_W"], GAME["ROOM_H"]), ["Track", "Marks"])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    (out.parent / "source.txt").write_text(source_print() + "\n")
    print(f"{out}  {out.stat().st_size / 1e6:.2f} MB  {len(LEVELS)} levels, {len(P.p['objects'])} objects")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Rattletrap.zip")
