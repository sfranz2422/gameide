#!/usr/bin/env python3
"""
Builds the showcase game "Counterpoint" as a GameIDE project zip: a courtroom mystery.
Juno Reyes, a new defense lawyer in the harbour town of Port Merrow, investigates
(examine places, talk to people, gather evidence into the Court Record), then
cross-examines witnesses in court: press a statement to hear more, or present the
evidence that proves it wrong. The board is cases solved.

    python3 showcase/counterpoint/build.py      # → showcase/counterpoint/out/Counterpoint.zip (and project.json)

THE BUILD REFUSES A CASE THAT CAN'T BE SOLVED (check_case.py: evidence the trial wants
that the investigation never finds, a testimony with no lie in it, a label nothing
plays...). A refused build leaves the old out/, so the build writes out/source.txt, a
fingerprint of game/, cases/ and the checker, and counterpoint.test.ts fails when it
isn't today's.

The pictures are the teacher's Gemini art (PROMPTS.md), cut into art/ by cut_sheets.py.
Any picture not in art/ is a stand-in drawn here, so the game builds and plays with only
this file, game/ and cases/.

THE GAME IS OBJECTS: Title and Stage are the screens; Person, Textbox, Spot, Record,
Shout, Gavel and Verdict are what's on them; a Button is a button. Every number and
person is game/_1rules.py, every rule game/_2case.py.
"""
import hashlib
import importlib.util
import json
import math
import random
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
_tw = _load("thornwood_build", HERE.parent / "build.py")
_cases = _load("counterpoint_cases", HERE / "check_case.py")
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
VIEW_W, VIEW_H = GAME["VIEW_W"], GAME["VIEW_H"]
PEOPLE, ICONS, SEATS = GAME["PEOPLE"], GAME["ICONS"], GAME["SEATS"]
ART = HERE / "art"
FONTS = HERE / "fonts"
BANGERS = FONTS / "bangers-latin-400-normal.woff2"
NUNITO = FONTS / "nunito-latin-700-normal.woff2"
NUNITO_BOLD = FONTS / "nunito-latin-800-normal.woff2"
PERSON = (480, 520)     # a person's picture: origin at the bottom middle (cut_sheets.py's FRAME)
BUST = (400, 470)             # a stand-in is drawn this size at the top of it, its body carried on below
ICON = 96
S = 3                   # stand-ins are drawn 3 times bigger and shrunk, for smooth edges


class Counterpoint(_tw.Project):
    SMALL_PICTURES = True       # WebP where it looks the same (build.small_picture): Render's bandwidth
    SEEN_QUALITIES = (75, 80, 85, 90, 94, 97)   # judged by what shows: the people were 3.7 MB lossless, about 1.3 lossy
    # 33 dB, not 38 (2026-12-17, phase 2: 13 people and 11 places made it 6 MB at 38). Painted faces and
    # backdrops at quality 75-85 can't be told from the originals at twice their size; 38 held most at 94-97.
    SEEN_DB = 33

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
                       "Counterpoint's town, people and cases are original to this game.\n"
                       + ("Pictures made with Google Gemini.\n" if ART.exists() and any(ART.glob("*.png"))
                          else "Pictures: stand-ins drawn by its build.\n")
                       + "Type: Bangers and Nunito (SIL Open Font License 1.1, below).\n\n"
                       + (FONTS / "Bangers-OFL.txt").read_text() + "\n\n" + (FONTS / "Nunito-OFL.txt").read_text())


def have(name):
    return (ART / f"{name}.png").exists()


def art(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


def fit_into(im, size, fill=False, bottom=False):
    """A picture fitted inside `size` (its shape kept), in the middle of a clear box that
    size (or standing on its bottom edge); with `fill`, it covers the box."""
    k = (max if fill else min)(size[0] / im.width, size[1] / im.height)
    small = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    y = size[1] - small.height if bottom else (size[1] - small.height) // 2
    out.alpha_composite(small, ((size[0] - small.width) // 2, max(0, y))) if not fill else \
        out.paste(small, ((size[0] - small.width) // 2, (size[1] - small.height) // 2))
    return out


def canvas(size, colour=(0, 0, 0, 0)):
    return Image.new("RGBA", (size[0] * S, size[1] * S), colour)


def done(im, size):
    return im.resize(size, Image.LANCZOS)


def B(*v):
    return tuple(x * S for x in v)


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


def gradient(size, top, bottom):
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    for y in range(size[1]):
        k = y / size[1]
        d.line((0, y, size[0], y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)) + (255,))
    return im


# ---------------------------------------------------------------- places

def wood_wall(im, y0, y1, colour, seed):
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    d.rectangle((0, y0, VIEW_W, y1), fill=colour)
    for x in range(0, VIEW_W, 64):
        d.line((x, y0, x, y1), fill=shade(colour, 0.75), width=2)
        for _ in range(3):
            yy = rng.randrange(y0, y1)
            d.line((x + 6, yy, x + 58, yy + rng.randrange(-3, 3)), fill=shade(colour, 0.9), width=1)


def window(im, x, y, w, h, sea=True):
    d = ImageDraw.Draw(im)
    sky = gradient((w, h), (150, 190, 210), (220, 230, 225))
    if sea:
        sd = ImageDraw.Draw(sky)
        sd.rectangle((0, h * 0.62, w, h), fill=(48, 110, 130))
        sd.rectangle((w * 0.7, h * 0.25, w * 0.76, h * 0.62), fill=(230, 226, 214))     # the lighthouse
        sd.polygon((w * 0.69, h * 0.25, w * 0.73, h * 0.16, w * 0.77, h * 0.25), fill=(196, 74, 60))
    im.paste(sky, (x, y))
    d.rectangle((x - 8, y - 8, x + w + 8, y + h + 8), outline=(60, 44, 34), width=10)
    d.line((x + w / 2, y, x + w / 2, y + h), fill=(60, 44, 34), width=6)
    d.line((x, y + h / 2, x + w, y + h / 2), fill=(60, 44, 34), width=6)


def floor(im, y0, colour):
    d = ImageDraw.Draw(im)
    d.rectangle((0, y0, VIEW_W, VIEW_H), fill=colour)
    for k in range(10):
        y = y0 + (VIEW_H - y0) * (k / 10) ** 1.6
        d.line((0, y, VIEW_W, y), fill=shade(colour, 0.85), width=2)


def place_stand_in(pic):
    """A plain painted-ish room for each place, its spots drawn where the case says."""
    im = gradient((VIEW_W, VIEW_H), (40, 58, 80), (24, 36, 52))
    d = ImageDraw.Draw(im)
    if pic == "office":
        wood_wall(im, 0, 380, (150, 108, 74), 1)
        window(im, 610, 150, 220, 170)
        floor(im, 380, (98, 70, 52))
        d = ImageDraw.Draw(im)
        d.rectangle((100, 300, 360, 400), fill=(96, 60, 40))            # Mr. Okafor's desk
        d.rectangle((110, 280, 350, 300), fill=(120, 80, 54))
        d.ellipse((290, 250, 330, 284), fill=(70, 130, 70))              # the fern
        d.rectangle((150, 266, 170, 284), fill=(230, 210, 120))          # the lamp's note
    elif pic == "detention":
        im = gradient((VIEW_W, VIEW_H), (150, 156, 160), (110, 116, 122))
        window(im, 140, 110, 170, 200, sea=True)
        d = ImageDraw.Draw(im)
        for x in range(150, 310, 30):
            d.line((x, 110, x, 310), fill=(50, 52, 56), width=6)
        floor(im, 400, (92, 96, 100))
        d = ImageDraw.Draw(im)
        d.rectangle((330, 340, 1000, 410), fill=(130, 120, 106))         # the table
        d.rectangle((400, 290, 580, 350), fill=(210, 200, 170))          # the property bag
        d.polygon((400, 290, 490, 270, 580, 290), fill=(190, 180, 150))
        d.rectangle((600, 60, 1010, 340), outline=(220, 230, 235), width=6)   # the glass
    elif pic == "lobby":
        im = gradient((VIEW_W, VIEW_H), (200, 190, 170), (160, 150, 132))
        d = ImageDraw.Draw(im)
        for x in (60, 420, 900):
            d.rectangle((x, 40, x + 50, 420), fill=(222, 214, 196))           # columns
        floor(im, 410, (120, 92, 70))
        d = ImageDraw.Draw(im)
        d.rectangle((70, 120, 280, 330), fill=(140, 96, 60))              # the noticeboard
        rng = random.Random(4)
        for _ in range(7):
            x, y = rng.randrange(80, 230), rng.randrange(130, 280)
            d.rectangle((x, y, x + 48, y + 40), fill=rng.choice([(245, 240, 220), (250, 220, 120), (200, 230, 240)]))
        d.rectangle((300, 300, 600, 410), fill=(80, 56, 40))              # the front desk
        d.rectangle((290, 288, 610, 304), fill=(110, 78, 56))
        d.ellipse((380, 380, 440, 404), fill=(70, 52, 34))                # the boots under it
        d.ellipse((450, 380, 510, 404), fill=(70, 52, 34))
    elif pic == "gallery":
        im = gradient((VIEW_W, VIEW_H), (34, 40, 60), (20, 24, 36))
        floor(im, 360, (64, 56, 52))
        d = ImageDraw.Draw(im)
        d.rectangle((30, 90, 220, 400), fill=(70, 74, 86), outline=(120, 120, 130), width=6)   # the back door
        d.rectangle((180, 240, 200, 260), fill=(200, 190, 120))
        d.rectangle((330, 250, 470, 350), fill=(60, 50, 44))              # the case's plinth
        d.rectangle((310, 110, 490, 250), outline=(200, 230, 240), width=4)
        d.rectangle((314, 114, 486, 246), fill=(70, 90, 110))
        rng = random.Random(9)
        x = 220
        while x < 480:                                                      # muddy prints
            d.ellipse((x, 380 + (x // 30 % 2) * 14, x + 26, 392 + (x // 30 % 2) * 14), fill=(52, 40, 30))
            x += 34
    elif pic == "curator":
        wood_wall(im, 0, 390, (110, 70, 60), 3)
        floor(im, 390, (80, 54, 46))
        d = ImageDraw.Draw(im)
        for k in range(3):                                                  # the photographs
            x = 120 + k * 90
            d.rectangle((x, 110, x + 70, 200 + (k % 2) * 60), fill=(230, 220, 200), outline=(40, 30, 24), width=4)
            d.rectangle((x + 10, 120, x + 60, 180), fill=(150, 140, 120))
        d.rectangle((420, 300, 1000, 400), fill=(90, 56, 40))
    elif pic == "trophy":
        wood_wall(im, 0, 390, (120, 82, 56), 5)
        floor(im, 390, (90, 62, 44))
        d = ImageDraw.Draw(im)
        d.rectangle((40, 60, 250, 470), fill=(70, 50, 36), outline=(40, 28, 20), width=8)       # the terrace door
        d.rectangle((280, 280, 580, 310), fill=(160, 140, 120))                               # the mantel
        d.ellipse((400, 266, 460, 286), outline=(200, 190, 170), width=3)                      # the dust ring
        for k in range(3):
            d.rectangle((610 + k * 50, 60, 650 + k * 50, 110 + (k % 2) * 40), fill=(220, 210, 190), outline=(50, 36, 26), width=3)
    elif pic == "dining":
        im = gradient((VIEW_W, VIEW_H), (50, 40, 50), (30, 24, 30))
        floor(im, 400, (70, 50, 40))
        d = ImageDraw.Draw(im)
        d.rectangle((400, 70, 740, 290), fill=(220, 220, 210))                                # the screen
        d.rectangle((100, 230, 260, 470), fill=(110, 72, 44))                                 # the podium
        d.rectangle((90, 220, 270, 240), fill=(140, 96, 60))
        d.rectangle((830, 330, 950, 400), fill=(60, 60, 66))                                  # the projector
        d.ellipse((440, 360, 620, 440), fill=(230, 226, 214))                                 # a table
    elif pic == "marina":
        im = gradient((VIEW_W, VIEW_H), (150, 190, 215), (210, 225, 230))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 300, VIEW_W, VIEW_H), fill=(48, 110, 130))
        wood_wall(im, 0, 220, (130, 100, 70), 6)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 420, VIEW_W, VIEW_H), fill=(120, 92, 66))                             # the dock
        d.rectangle((80, 260, 280, 420), fill=(150, 116, 80))                                 # the logbook's shelf
        d.rectangle((120, 300, 240, 340), fill=(240, 236, 220))
        d.polygon((360, 390, 620, 390, 590, 440, 390, 440), fill=(220, 200, 90))             # Little Wren
    elif pic == "kitchen":
        im = gradient((VIEW_W, VIEW_H), (226, 222, 210), (190, 186, 176))
        floor(im, 420, (170, 170, 176))
        d = ImageDraw.Draw(im)
        d.rectangle((60, 140, 330, 420), fill=(120, 96, 70), outline=(60, 46, 34), width=6)   # the corridor door
        d.rectangle((380, 330, 660, 420), fill=(200, 200, 206))                               # the counter
        for k in range(4):
            d.ellipse((410 + k * 55, 300, 450 + k * 55, 330), fill=(240, 220, 120))          # tarts
    elif pic == "artgallery":
        im = gradient((VIEW_W, VIEW_H), (236, 232, 224), (206, 200, 190))
        floor(im, 420, (150, 120, 96))
        d = ImageDraw.Draw(im)
        d.rectangle((310, 80, 590, 320), outline=(190, 150, 70), width=14)                    # the empty frame
        d.rectangle((40, 80, 220, 470), fill=(110, 90, 70), outline=(60, 46, 34), width=6)   # the back door
        d.rectangle((660, 360, 800, 470), fill=(80, 80, 86))                                  # the bin
    elif pic == "studio":
        wood_wall(im, 0, 420, (180, 150, 116), 7)
        window(im, 620, 80, 260, 200)
        floor(im, 420, (140, 110, 84))
        d = ImageDraw.Draw(im)
        d.rectangle((60, 100, 300, 330), fill=(170, 130, 80))                                 # the pinboard
        d.rectangle((150, 170, 230, 230), fill=(250, 246, 230))
        d.line((440, 180, 380, 470), fill=(90, 60, 40), width=8)                              # the easel
        d.line((440, 180, 500, 470), fill=(90, 60, 40), width=8)
        d.rectangle((360, 200, 520, 330), fill=(70, 100, 140))
    elif pic == "courtlobby":
        im = gradient((VIEW_W, VIEW_H), (214, 204, 186), (176, 164, 146))
        floor(im, 440, (120, 100, 84))
        d = ImageDraw.Draw(im)
        d.rectangle((40, 120, 260, 470), fill=(90, 70, 56), outline=(50, 40, 30), width=6)    # the cloakroom
        for k in range(6):
            d.line((60 + k * 34, 150, 60 + k * 34, 250), fill=(60, 50, 40), width=4)
        d.rectangle((300, 330, 660, 440), fill=(120, 40, 40))                                 # the little stage
        d.rectangle((470, 230, 486, 330), fill=(40, 40, 44))                                  # its microphone
        d.rectangle((700, 100, 960, 470), fill=(70, 66, 60), outline=(40, 36, 30), width=6)  # the corridor
    elif pic == "evidenceroom":
        im = gradient((VIEW_W, VIEW_H), (150, 156, 160), (110, 116, 120))
        floor(im, 450, (90, 94, 98))
        d = ImageDraw.Draw(im)
        d.rectangle((60, 140, 260, 470), fill=(80, 84, 90), outline=(40, 44, 48), width=6)   # the door
        d.rectangle((270, 280, 300, 320), fill=(30, 30, 34))                                  # its card reader
        for y in (160, 260, 360):
            d.rectangle((360, y, 660, y + 14), fill=(120, 110, 90))                           # the shelves
        d.rectangle((460, 226, 560, 258), outline=(200, 200, 190), width=2)                   # the empty square
    elif pic == "vanceoffice":
        wood_wall(im, 0, 440, (90, 50, 50), 6)
        window(im, 700, 60, 240, 180)
        floor(im, 440, (70, 46, 40))
        d = ImageDraw.Draw(im)
        d.line((150, 100, 150, 470), fill=(60, 40, 30), width=10)                             # the coat stand
        d.polygon((110, 130, 190, 130, 210, 360, 90, 360), fill=(40, 70, 60))                 # his coat
        d.rectangle((300, 330, 620, 440), fill=(110, 70, 50))                                 # the desk
        d.rectangle((720, 380, 820, 470), fill=(60, 60, 66))                                  # the bin
    elif pic == "pikeoffice":
        im = gradient((VIEW_W, VIEW_H), (226, 228, 232), (190, 194, 200))
        floor(im, 450, (60, 64, 70))
        d = ImageDraw.Draw(im)
        d.rectangle((300, 60, 700, 300), fill=(60, 100, 160))                                 # the plans on the wall
        for x in range(320, 700, 40):
            d.line((x, 80, x, 280), fill=(200, 220, 240), width=1)
        d.rectangle((840, 210, 880, 470), fill=(20, 20, 24))                                  # the map tube
    else:
        d.rectangle((0, 380, VIEW_W, VIEW_H), fill=(30, 30, 40))
    return im.filter(ImageFilter.GaussianBlur(0.8))


def photo_stand_in(name):
    """The big picture of one of Teo's photos (what a > point shows), drawn so its proof is
    where the case's rectangle says."""
    if name == "photo_dinner":
        im = gradient((VIEW_W, VIEW_H), (40, 34, 44), (20, 16, 22))
        d = ImageDraw.Draw(im)
        d.rectangle((400, 70, 740, 290), fill=(200, 196, 170))                                # the slide
        d.text((470, 160), "1955", fill=(60, 60, 60))
        d.rectangle((205, 250, 315, 420), fill=(90, 60, 38))                                  # the EMPTY podium
        d.rectangle((195, 235, 325, 255), fill=(120, 84, 52))
        for k in range(7):                                                                     # guests' backs
            x = 320 + k * 95
            d.ellipse((x, 380, x + 70, 450), fill=(30, 30, 40))
            d.rectangle((x - 6, 430, x + 76, 576), fill=(26, 26, 36))
        return im.filter(ImageFilter.GaussianBlur(0.8))
    if name == "photo_party":
        im = gradient((VIEW_W, VIEW_H), (214, 204, 186), (176, 164, 146))
        d = ImageDraw.Draw(im)
        d.rectangle((300, 380, 720, 470), fill=(120, 40, 40))                                 # the stage
        d.ellipse((470, 140, 550, 220), fill=(230, 196, 164))                                 # Vance, at the microphone
        d.rectangle((440, 220, 580, 390), fill=(90, 35, 56))
        d.rectangle((590, 230, 604, 390), fill=(40, 40, 44))
        for k in range(9):                                                                     # the crowd's backs
            x = 20 + k * 112
            d.ellipse((x, 440, x + 80, 520), fill=(60, 56, 60))
            d.rectangle((x - 10, 500, x + 90, 576), fill=(50, 46, 52))
        return im.filter(ImageFilter.GaussianBlur(0.8))
    if name == "photo_painting":
        im = gradient((VIEW_W, VIEW_H), (236, 232, 224), (206, 200, 190))
        d = ImageDraw.Draw(im)
        d.rectangle((310, 80, 710, 340), fill=(240, 180, 170), outline=(190, 150, 70), width=14)
        d.rectangle((324, 250, 696, 326), fill=(70, 120, 150))                               # the sea
        d.polygon((435, 230, 470, 215, 515, 205, 480, 228), fill=(255, 255, 255))           # the gull, flying RIGHT
        d.polygon((515, 205, 528, 200, 518, 214), fill=(240, 180, 60))
        return im.filter(ImageFilter.GaussianBlur(0.6))
    return place_stand_in(None)


def place_picture(pic):
    if have(f"place_{pic}"):
        return fit_into(art(f"place_{pic}"), (VIEW_W, VIEW_H), fill=True)
    return place_stand_in(pic)


# ---------------------------------------------------------------- the courtroom

def court_stand_in(seat):
    wall = {"defense": (70, 96, 120), "prosecution": (96, 64, 72), "witness": (80, 88, 100), "judge": (60, 70, 92)}[seat]
    im = gradient((VIEW_W, VIEW_H), shade(wall, 1.2), shade(wall, 0.7))
    d = ImageDraw.Draw(im)
    for x in range(0, VIEW_W, 128):
        d.rectangle((x + 10, 40, x + 118, 330), outline=shade(wall, 0.8), width=4)
    if seat == "judge":
        d.ellipse((VIEW_W / 2 - 110, 20, VIEW_W / 2 + 110, 240), fill=(196, 160, 80), outline=(120, 90, 40), width=8)
        d.ellipse((VIEW_W / 2 - 60, 70, VIEW_W / 2 + 60, 190), outline=(120, 90, 40), width=6)
    if seat in ("defense", "prosecution"):
        x = 120 if seat == "defense" else VIEW_W - 320
        window(im, x, 70, 200, 220, sea=seat == "defense")
    return im.filter(ImageFilter.GaussianBlur(0.6))


def bench_stand_in(seat):
    """The desk in front of whoever speaks, over them: drawn on a clear screen-sized picture."""
    im = Image.new("RGBA", (VIEW_W, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = (120, 78, 50, 255)
    if seat in ("defense", "prosecution"):
        d.rectangle((0, 380, VIEW_W, VIEW_H), fill=wood)
        d.rectangle((0, 366, VIEW_W, 386), fill=shade(wood, 1.2))
        x = 160 if seat == "defense" else VIEW_W - 360
        d.rectangle((x, 350, x + 180, 372), fill=(240, 236, 220, 255))       # papers
    elif seat == "witness":
        d.rectangle((240, 400, VIEW_W - 240, VIEW_H), fill=wood)
        d.rectangle((226, 386, VIEW_W - 226, 404), fill=shade(wood, 1.2))
        for x in range(270, VIEW_W - 240, 60):
            d.rectangle((x, 420, x + 30, VIEW_H), fill=shade(wood, 0.85))
    else:
        d.rectangle((0, 400, VIEW_W, VIEW_H), fill=shade(wood, 0.85))
        d.rectangle((0, 386, VIEW_W, 404), fill=wood)
        d.ellipse((VIEW_W / 2 + 120, 364, VIEW_W / 2 + 180, 392), fill=(150, 100, 60, 255))   # the gavel's block
    return im


def court_picture(seat):
    if have(f"court_{seat}"):
        return fit_into(art(f"court_{seat}"), (VIEW_W, VIEW_H), fill=True)
    return court_stand_in(seat)


# Where each desk stands on the screen when it's the teacher's picture: its width, and how far down
# its top edge is. The rest runs off the screen's bottom, behind the words, so only the top shows,
# in front of the person standing at it. Scaled to the screen's width, the witness stand was enormous.
BENCH = {"defense": (1040, 366), "prosecution": (1040, 366), "witness": (600, 384), "judge": (1000, 352)}


def bench_picture(seat):
    if have(f"bench_{seat}"):
        b = art(f"bench_{seat}")
        w, top = BENCH[seat]
        b = b.resize((w, round(b.height * w / b.width)), Image.LANCZOS)
        im = Image.new("RGBA", (VIEW_W, VIEW_H), (0, 0, 0, 0))
        im.alpha_composite(b.crop((0, 0, w, min(b.height, VIEW_H - top))), ((VIEW_W - w) // 2, top)) if w <= VIEW_W else \
            im.alpha_composite(b.crop(((w - VIEW_W) // 2, 0, (w + VIEW_W) // 2, min(b.height, VIEW_H - top))), (0, top))
        return im
    return bench_stand_in(seat)


# ---------------------------------------------------------------- people

def person_stand_in(who, mood):
    """A bust: shoulders, a head, hair, and a face that shows the mood."""
    w, h = BUST
    hair, clothes, skin = (hexrgb(c) for c in PEOPLE[who]["colours"])
    im = canvas(BUST)
    d = ImageDraw.Draw(im)
    cx = w / 2
    # shoulders and body
    d.rounded_rectangle(B(cx - 150, 300, cx + 150, h + 40), radius=60 * S, fill=clothes)
    d.rectangle(B(cx - 26, 260, cx + 26, 312), fill=shade(skin, 0.9))
    if who == "judge":
        d.polygon(B(cx - 40, 300, cx, 360, cx + 40, 300), fill=(240, 240, 240))
    elif who == "vance":
        d.polygon(B(cx - 30, 300, cx, 380, cx + 30, 300), fill=(230, 220, 210))
        d.polygon(B(cx - 16, 306, cx, 350, cx + 16, 306), fill=(200, 70, 80))
    elif who in ("juno", "pell", "odette"):
        d.polygon(B(cx - 50, 300, cx, 400, cx + 50, 300), fill=(236, 232, 222))
    if who == "teo":
        d.line(B(cx - 110, 300, cx + 70, 420), fill=(30, 30, 30), width=8 * S)
        d.rounded_rectangle(B(cx + 40, 380, cx + 120, 440), radius=8 * S, fill=(40, 40, 46))
        d.ellipse(B(cx + 62, 392, cx + 98, 428), fill=(90, 120, 150))
    if who == "dunn":
        d.rectangle(B(cx + 60, 340, cx + 96, 370), fill=(210, 180, 90))      # a badge
    if who == "juno":
        d.ellipse(B(cx + 60, 340, cx + 84, 364), fill=(220, 180, 80))        # the lawyer's pin
    # head
    d.ellipse(B(cx - 78, 100, cx + 78, 290), fill=skin)
    # hair (and hats)
    if who == "judge":
        d.pieslice(B(cx - 86, 80, cx + 86, 250), 180, 360, fill=hair)
    elif who == "vance":
        d.pieslice(B(cx - 84, 88, cx + 84, 230), 180, 360, fill=hair)
        d.polygon(B(cx - 84, 160, cx - 20, 110, cx + 84, 150, cx + 84, 120, cx - 60, 96), fill=hair)
    elif who == "juno":
        d.pieslice(B(cx - 90, 86, cx + 90, 250), 180, 360, fill=hair)
        d.rectangle(B(cx - 92, 166, cx - 62, 290), fill=hair)
        d.rectangle(B(cx + 62, 166, cx + 92, 290), fill=hair)
    elif who == "teo":
        for k in range(7):
            x = cx - 80 + k * 26
            d.polygon(B(x, 150, x + 14, 70 + (k % 2) * 20, x + 30, 150), fill=hair)
        d.pieslice(B(cx - 82, 90, cx + 82, 220), 180, 360, fill=hair)
    elif who == "odette":
        d.ellipse(B(cx - 70, 40, cx + 30, 130), fill=hair)
        d.pieslice(B(cx - 84, 90, cx + 84, 240), 180, 360, fill=hair)
    elif who == "milo":
        d.chord(B(cx - 86, 70, cx + 86, 210), 180, 360, fill=(70, 120, 90))
        d.rectangle(B(cx - 86, 130, cx + 86, 150), fill=(60, 100, 76))
    elif who == "pell":
        d.rectangle(B(cx - 70, 60, cx + 70, 130), fill=(90, 80, 70))
        d.rectangle(B(cx - 120, 120, cx + 120, 140), fill=(80, 70, 60))
    elif who == "hale":
        d.pieslice(B(cx - 84, 90, cx + 84, 230), 180, 360, fill=hair)
        d.rectangle(B(cx - 90, 70, cx + 90, 130), fill=(240, 240, 244))                    # a white captain's cap
        d.rectangle(B(cx - 110, 122, cx + 70, 138), fill=(20, 24, 40))
        d.ellipse(B(cx - 70, 220, cx + 70, 300), fill=hair)                                  # a white beard
    elif who not in ("dunn",):
        d.pieslice(B(cx - 86, 84, cx + 86, 246), 180, 360, fill=hair)
        if who in ("rosa", "isla", "marisol"):
            d.rectangle(B(cx - 88, 166, cx - 64, 270), fill=hair)
            d.rectangle(B(cx + 64, 166, cx + 88, 270), fill=hair)
    if who == "dunn":
        d.chord(B(cx - 84, 80, cx + 84, 200), 180, 360, fill=(40, 52, 80))
        d.rectangle(B(cx - 100, 130, cx + 60, 146), fill=(30, 40, 64))
        d.ellipse(B(cx - 12, 92, cx + 12, 116), fill=(210, 180, 90))
    # the face
    ink = (30, 24, 28)
    ey = 190
    lx, rx = cx - 32, cx + 32
    brow = {"normal": (0, 0), "think": (-6, 4), "shock": (-12, -12), "confident": (-8, 4), "sweat": (6, -6),
            "happy": (-6, -6), "worried": (8, -8), "smug": (4, 8), "angry": (10, -10), "sad": (10, -10),
            "stern": (6, -6), "surprised": (-12, -12), "broken": (14, -14)}.get(mood, (0, 0))
    # brows: (inner end's lift, outer end's lift): angry pulls the inner ends down
    d.line(B(lx - 22, ey - 26 - brow[1], lx + 14, ey - 26 + brow[0]), fill=shade(hair, 0.8), width=6 * S)
    d.line(B(rx - 14, ey - 26 + brow[0], rx + 22, ey - 26 - brow[1]), fill=shade(hair, 0.8), width=6 * S)
    if mood in ("shock", "surprised"):
        for x in (lx, rx):
            d.ellipse(B(x - 14, ey - 14, x + 14, ey + 14), fill=(250, 250, 250), outline=ink, width=3 * S)
            d.ellipse(B(x - 5, ey - 5, x + 5, ey + 5), fill=ink)
    elif mood in ("happy", "smug", "confident") and mood != "confident":
        for x in (lx, rx):
            d.arc(B(x - 12, ey - 8, x + 12, ey + 10), 200, 340, fill=ink, width=4 * S)
    elif mood == "broken":
        for x in (lx, rx):
            d.line(B(x - 10, ey - 10, x + 10, ey + 10), fill=ink, width=4 * S)
            d.line(B(x - 10, ey + 10, x + 10, ey - 10), fill=ink, width=4 * S)
    else:
        off = 6 if mood == "think" else 0
        for x in (lx, rx):
            d.ellipse(B(x - 8 + off, ey - 8, x + 8 + off, ey + 8), fill=ink)
    my = 246
    if mood in ("happy", "confident", "smug"):
        d.arc(B(cx - 30, my - 26, cx + 30, my + 12), 20, 160, fill=ink, width=5 * S)
    elif mood in ("shock", "surprised"):
        d.ellipse(B(cx - 14, my - 14, cx + 14, my + 18), fill=ink)
    elif mood in ("sad", "worried", "angry", "stern", "sweat", "broken"):
        d.arc(B(cx - 26, my - 4, cx + 26, my + 30), 200, 340, fill=ink, width=5 * S)
    else:
        d.line(B(cx - 20, my, cx + 20, my), fill=ink, width=5 * S)
    if mood in ("sweat", "worried"):
        d.ellipse(B(cx + 70, 150, cx + 90, 180), fill=(150, 200, 240))
        d.polygon(B(cx + 70, 162, cx + 80, 136, cx + 90, 162), fill=(150, 200, 240))
    if who == "odette":
        for x in (lx, rx):
            d.ellipse(B(x - 18, ey - 16, x + 18, ey + 16), outline=(60, 40, 30), width=3 * S)
    bust = done(im, BUST)
    out = Image.new("RGBA", PERSON, (0, 0, 0, 0))
    mid, left = PERSON[0] / 2, (PERSON[0] - BUST[0]) // 2
    ImageDraw.Draw(out).rectangle((mid - 150, BUST[1] - 60, mid + 150, PERSON[1]), fill=clothes)
    out.alpha_composite(bust, (left, 0))
    if mood == "broken":
        grey = Image.new("RGBA", PERSON, (40, 40, 60, 90))
        out = Image.alpha_composite(out, Image.composite(grey, Image.new("RGBA", PERSON, (0, 0, 0, 0)), out.split()[3]))
    return out


# A face added to someone already drawn (Vance's for case 4), until Gemini draws it: their nearest own face,
# not a stand-in beside their painted ones.
NEAREST_FACE = {"worried": "shock", "grateful": "normal"}


def person_frames(who):
    out = []
    for mood in PEOPLE[who]["moods"]:
        name = f"person_{who}_{mood}"
        near = f"person_{who}_{NEAREST_FACE.get(mood, '')}"
        if not have(name) and have(near):
            name = near
        out.append(fit_into(art(name), PERSON, bottom=True) if have(name) else person_stand_in(who, mood))
    return out


# ---------------------------------------------------------------- evidence icons

def icon_stand_in(name):
    im = canvas((ICON, ICON))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(B(2, 2, 94, 94), radius=14 * S, fill=(236, 226, 204), outline=(60, 50, 40), width=3 * S)
    ink = (50, 40, 36)
    if name in ("paper", "statement", "notice"):
        d.rectangle(B(26, 14, 70, 82), fill=(255, 252, 240), outline=ink, width=2 * S)
        for y in range(26, 74, 9):
            d.line(B(32, y, 64, y), fill=(120, 120, 140), width=2 * S)
        if name == "notice":
            d.ellipse(B(42, 8, 54, 20), fill=(200, 60, 60))
        if name == "statement":
            d.polygon(B(56, 70, 76, 88, 70, 66), fill=(255, 252, 240), outline=ink)
    elif name == "map":
        d.polygon(B(12, 22, 36, 14, 60, 22, 84, 14, 84, 76, 60, 84, 36, 76, 12, 84), fill=(200, 220, 190), outline=ink)
        d.line(B(36, 14, 36, 76), fill=ink, width=2 * S)
        d.line(B(60, 22, 60, 84), fill=ink, width=2 * S)
        d.line(B(20, 50, 76, 40), fill=(200, 60, 60), width=3 * S)
    elif name == "photo":
        d.rectangle(B(16, 14, 80, 84), fill=(250, 250, 246), outline=ink, width=2 * S)
        d.rectangle(B(22, 20, 74, 66), fill=(90, 120, 150))
        d.ellipse(B(34, 40, 62, 62), fill=(70, 52, 34))
    elif name == "case":
        d.rectangle(B(22, 62, 74, 84), fill=(90, 60, 40), outline=ink, width=2 * S)
        d.rectangle(B(26, 18, 70, 62), fill=(190, 220, 236), outline=ink, width=2 * S)
    elif name == "boots":
        d.polygon(B(26, 14, 52, 14, 54, 60, 82, 66, 82, 82, 24, 82), fill=(60, 70, 60), outline=ink)
    elif name == "mop":
        d.line(B(70, 10, 40, 64), fill=(150, 110, 70), width=5 * S)
        for k in range(7):
            d.line(B(40, 64, 22 + k * 7, 86), fill=(220, 220, 200), width=4 * S)
    elif name == "prints":
        for k, (x, y) in enumerate(((22, 60), (44, 40), (60, 66), (70, 22))):
            d.ellipse(B(x, y, x + 16, y + 24), fill=(90, 66, 44))
    elif name == "lens":
        for r in (36, 26, 16, 6):
            d.ellipse(B(48 - r, 48 - r, 48 + r, 48 + r), outline=(200, 160, 60), width=3 * S)
    elif name == "key":
        d.ellipse(B(14, 30, 44, 60), outline=(190, 150, 60), width=6 * S)
        d.line(B(44, 45, 84, 45), fill=(190, 150, 60), width=6 * S)
        d.line(B(74, 45, 74, 60), fill=(190, 150, 60), width=5 * S)
    elif name == "badge":
        d.polygon(B(48, 12, 78, 24, 74, 62, 48, 84, 22, 62, 18, 24), fill=(200, 170, 80), outline=ink)
    elif name in ("logbook", "receipt", "letter", "ticket"):
        colour = {"logbook": (40, 70, 110), "receipt": (250, 250, 240), "letter": (236, 226, 196), "ticket": (230, 120, 90)}[name]
        box = {"logbook": (18, 16, 78, 82), "receipt": (30, 10, 66, 86), "letter": (12, 26, 84, 70), "ticket": (10, 32, 86, 64)}[name]
        d.rectangle(B(*box), fill=colour, outline=ink, width=2 * S)
        if name == "letter":
            d.line(B(12, 26, 48, 50, 84, 26), fill=ink, width=2 * S)
        elif name == "receipt":
            for y in range(20, 80, 10):
                d.line(B(36, y, 60, y), fill=(120, 120, 140), width=2 * S)
    elif name == "projector":
        d.rectangle(B(14, 34, 66, 70), fill=(70, 70, 76), outline=ink, width=2 * S)
        d.ellipse(B(60, 40, 84, 64), fill=(200, 220, 240), outline=ink, width=2 * S)
        d.ellipse(B(20, 16, 38, 34), outline=ink, width=3 * S)
        d.ellipse(B(40, 16, 58, 34), outline=ink, width=3 * S)
    elif name == "cloth":
        d.polygon(B(16, 30, 60, 14, 82, 50, 40, 82), fill=(240, 210, 90), outline=ink)
    elif name == "tin":
        d.ellipse(B(14, 24, 82, 74), fill=(170, 40, 50), outline=ink, width=2 * S)
        d.ellipse(B(36, 40, 60, 58), fill=(210, 180, 90))
    elif name == "postcard":
        d.rectangle(B(10, 22, 86, 74), fill=(240, 190, 170), outline=ink, width=2 * S)
        d.rectangle(B(12, 56, 84, 72), fill=(70, 120, 150))
        d.polygon(B(60, 36, 40, 30, 30, 42, 44, 38), fill=(255, 255, 255))         # the gull, flying LEFT
    elif name == "paint":
        d.polygon(B(20, 40, 70, 30, 76, 58, 24, 66), fill=(240, 170, 170), outline=ink)
        d.rectangle(B(70, 36, 84, 54), fill=(200, 200, 200), outline=ink, width=2 * S)
    elif name == "tag":
        d.rounded_rectangle(B(10, 34, 86, 62), radius=6 * S, fill=(200, 160, 70), outline=ink, width=2 * S)
        for x in (16, 80):
            d.ellipse(B(x - 4, 44, x + 4, 52), fill=ink)
    elif name == "watch":
        d.ellipse(B(20, 20, 76, 76), fill=(220, 190, 100), outline=ink, width=3 * S)
        d.line(B(48, 48, 48, 30), fill=ink, width=3 * S)
        d.line(B(48, 48, 62, 52), fill=ink, width=3 * S)
    elif name == "camera":
        d.rectangle(B(12, 30, 84, 74), fill=(50, 50, 56), outline=ink, width=2 * S)
        d.ellipse(B(34, 36, 62, 64), fill=(120, 150, 180), outline=ink, width=2 * S)
    elif name == "keycard":
        d.rounded_rectangle(B(12, 26, 84, 70), radius=6 * S, fill=(230, 236, 242), outline=ink, width=2 * S)
        d.rectangle(B(18, 34, 40, 50), fill=(200, 170, 80))
    elif name == "tube":
        d.polygon(B(14, 76, 70, 14, 82, 26, 26, 88), fill=(30, 30, 34), outline=ink)
    elif name == "charter":
        d.rectangle(B(18, 20, 78, 76), fill=(236, 220, 180), outline=ink, width=2 * S)
        d.ellipse(B(56, 60, 76, 80), fill=(170, 40, 40))
    elif name == "blueprint":
        d.rectangle(B(10, 18, 86, 78), fill=(50, 90, 160), outline=ink, width=2 * S)
        for x in range(20, 80, 12):
            d.line(B(x, 24, x, 72), fill=(200, 220, 240), width=S)
    elif name.startswith("award_"):
        hue = {"lens": (240, 200, 80), "cup": (90, 160, 220), "gull": (240, 170, 170), "charter": (200, 180, 120),
               "all": (250, 210, 60)}.get(name[6:], (220, 190, 110))
        d.polygon(B(34, 8, 48, 40, 62, 8), fill=(200, 70, 60))                               # a ribbon
        d.ellipse(B(22, 32, 74, 84), fill=hue, outline=ink, width=3 * S)                      # the medal
        d.ellipse(B(34, 44, 62, 72), outline=ink, width=2 * S)
    elif name.startswith("photo_"):
        d.rectangle(B(12, 8, 84, 88), fill=(250, 250, 246), outline=ink, width=2 * S)
        small = photo_stand_in(name).resize((60 * S, 50 * S), Image.LANCZOS)
        im.paste(small, (18 * S, 14 * S))
    return done(im, (ICON, ICON))


def big_picture(name):
    """A photo's big picture: the teacher's (cut_sheets.py makes big_<icon>) or a stand-in."""
    if have(f"big_{name}"):
        return fit_into(art(f"big_{name}"), (VIEW_W, VIEW_H), fill=True)
    return photo_stand_in(name)


def icon_picture(name):
    if have(f"icon_{name}"):
        return fit_into(art(f"icon_{name}"), (ICON, ICON))
    return icon_stand_in(name)


# ---------------------------------------------------------------- the rest

def gavel(size):
    w, h = size
    im = canvas(size)
    d = ImageDraw.Draw(im)
    wood, dark = (150, 96, 54), (80, 50, 30)
    d.line(B(w * 0.2, h * 0.85, w * 0.62, h * 0.38), fill=wood, width=int(max(3, w * 0.07) * S))
    d.rounded_rectangle(B(w * 0.42, h * 0.08, w * 0.94, h * 0.5), radius=int(w * 0.06 * S), fill=wood, outline=dark,
                        width=max(1, int(w * 0.02)) * S)
    d.rectangle(B(w * 0.5, h * 0.08, w * 0.56, h * 0.5), fill=dark)
    d.rectangle(B(w * 0.8, h * 0.08, w * 0.86, h * 0.5), fill=dark)
    return done(im, size)


def title_stand_in():
    im = gradient((VIEW_W, VIEW_H), (30, 50, 80), (230, 140, 100))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 380, VIEW_W, VIEW_H), fill=(30, 70, 96))
    d.rectangle((760, 170, 810, 380), fill=(236, 230, 214))          # the lighthouse
    d.polygon((752, 170, 785, 120, 818, 170), fill=(196, 74, 60))
    for k in range(5):                                               # the town along the harbour
        x = 60 + k * 120
        d.rectangle((x, 300 - k % 2 * 30, x + 90, 380), fill=(26, 40, 60))
        d.polygon((x - 6, 300 - k % 2 * 30, x + 45, 260 - k % 2 * 30, x + 96, 300 - k % 2 * 30), fill=(30, 46, 70))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((735, 110, 835, 180), fill=(255, 230, 150, 160))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    return im


def make_sounds(P):
    tone, join, lowpass, mix = _tw.tone, _tw.join, _tw.lowpass, _tw.mix
    P.sound("click", tone(0.03, 620, 480, "square", 0.1))
    P.sound("nope", join(tone(0.08, 180, 150, "square", 0.12), tone(0.12, 120, 100, "square", 0.12)))
    P.sound("step", lowpass(tone(0.12, 0, 0, "noise", 0.25, seed=5), 0.2, 0.05))
    P.sound("blip", tone(0.035, 760, 760, "square", 0.12))
    P.sound("blip_low", tone(0.04, 420, 420, "square", 0.12))
    # the shout: a punch of noise and a bright chord that falls a little
    P.sound("objection", mix(lowpass(tone(0.12, 0, 0, "noise", 0.6, seed=7), 0.6, 0.1),
                             tone(0.45, 523, 494, "square", 0.12), tone(0.45, 659, 622, "square", 0.1),
                             tone(0.45, 784, 740, "tri", 0.18)))
    P.sound("gavel", join(mix(lowpass(tone(0.05, 0, 0, "noise", 0.8, seed=9), 0.5, 0.1), tone(0.12, 160, 80, "sine", 0.5)),
                          tone(0.05, 0, 0, "sine", 0.0)))
    P.sound("cheer", join(*[tone(0.09, f, f, "tri", 0.22) for f in (523, 659, 784)], tone(0.45, 1047, 1047, "tri", 0.22)))
    P.sound("got", join(tone(0.08, 659, 659, "tri", 0.2), tone(0.2, 988, 988, "tri", 0.2)))


def source_print():
    """A fingerprint of everything the game is built from (its code, cases and checker)."""
    h = hashlib.sha256()
    for f in sorted((HERE / "game").glob("*.py")) + sorted((HERE / "cases").glob("*.txt")) + [HERE / "check_case.py"]:
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def build(out):
    bad = _cases.main()
    if bad:
        sys.exit("The build stops: a case can't be solved.\n  " + "\n  ".join(bad))
    cases = _cases.read()

    P = Counterpoint("Counterpoint")
    P.p["settings"]["scoreboard"] = {"unit": "cases"}
    P.p["settings"]["pixelScaling"] = False
    P.font("Bangers", BANGERS)
    P.font("Nunito", NUNITO)
    P.font("NunitoBold", NUNITO_BOLD)

    P.sprite("title_art", [fit_into(art("title_art"), (VIEW_W, VIEW_H), fill=True) if have("title_art") else title_stand_in()],
             (0, 0))
    pics = set()
    for c in cases.values():
        pics |= {p["pic"] for p in c["places"].values()}
        pics |= {b[1] for beats in c["labels"].values() for b in beats if b[0] == "bg"}
    for pic in sorted(pics):
        P.sprite(f"place_{pic}", [place_picture(pic)], (0, 0))
    for seat in SEATS:
        P.sprite(f"court_{seat}", [court_picture(seat)], (0, 0))
        P.sprite(f"bench_{seat}", [bench_picture(seat)], (0, 0))
    for who in PEOPLE:
        P.sprite(f"person_{who}", person_frames(who), (PERSON[0] // 2, PERSON[1]))
    for name in ICONS:
        P.sprite(f"icon_{name}", [icon_picture(name)], (0, 0))
        if name.startswith("photo_"):
            P.sprite(f"big_{name}", [big_picture(name)], (0, 0))
    P.sprite("patience", [gavel((30, 26))], (0, 0))
    P.sprite("gavel_big", [gavel((240, 200))], (120, 100))
    P.sprite("icon", [done(icon_stand_in("lens"), (64, 64))], (0, 0))
    make_sounds(P)

    for f in sorted((HERE / "game").glob("_*.py")):
        head, _ = _tw.read_code(f)
        P.script(head.get("script", f.stem.strip("_")), f.read_text())
    # the cases, made from cases/*.txt: after the rules (they name its people), before the case script
    P.p["scripts"].insert(1, {"id": _tw.new_id(), "name": "cases", "code": _cases.compiled(cases)})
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

    def room(name, placed, colour="#0b1626"):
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
    room("Case", [("Stage", 0, 0)])
    room("Awards", [("Awards", 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    (out.parent / "source.txt").write_text(source_print() + "\n")
    pictures = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {len(cases)} cases, "
          f"{pictures} of the teacher's pictures")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Counterpoint.zip")
