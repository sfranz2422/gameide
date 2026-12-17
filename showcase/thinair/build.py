#!/usr/bin/env python3
"""
Builds the showcase game "Thin Air" as a GameIDE project zip: a word game of rare
answers. Seven prompts a day, the same for everyone ("Name a country in Africa"); any
right answer counts, and the rarer it is, the higher Pip the goat climbs: up the
mountain, through the clouds and out to space. The board is the best day's points.

    python3 showcase/thinair/build.py      # → showcase/thinair/out/ThinAir.zip (and project.json)

The lists are game/_2*.py, written most familiar first; check_lists.py checks them
and the prompts, and the build refuses on any problem. The pictures are to be the
teacher's Gemini art (PROMPTS.md), cut into art/; anything not there is a stand-in
drawn here, so the game builds from the repo alone.

THE GAME IS OBJECTS: Title, Climb and End run the screens; World draws the zones,
Pip climbs them; Buttons (and the on-screen keyboard's keys) do their act.
"""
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
check_lists = _load("thinair_check", HERE / "check_lists.py")
RULES = {}
exec((HERE / "game" / "_1rules.py").read_text(), RULES)
VIEW_W, VIEW_H, WORLD_H = RULES["VIEW_W"], RULES["VIEW_H"], RULES["WORLD_H"]
ZONES, ZONE_POINTS = RULES["ZONES"], RULES["ZONE_POINTS"]
ART = HERE / "art"
FONTS = HERE / "fonts"
S = 2                    # stand-ins are drawn twice as big and shrunk, for smooth edges


class ThinAir(_tw.Project):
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
                       "Type: Fredoka (SIL Open Font License 1.1, below).\n\n" + (FONTS / "Fredoka-OFL.txt").read_text())


def have(name):
    return (ART / f"{name}.png").exists()


def art(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- the world (stand-ins)

def pip_spot(h):
    """The game's pip_spot (the screen script), for drawing the trail where Pip walks."""
    x = RULES["PIP_X"] + math.sin(h / 23) * RULES["PIP_WANDER"]
    return x, WORLD_H - RULES["PIP_FOOT"] - h * VIEW_H / ZONE_POINTS


SKY_STOPS = [  # (height from the bottom as a share of the world, colour)
    (0.0, "#bfe6ff"), (0.35, "#8fd0ff"), (0.55, "#5aa8f0"), (0.7, "#3a6fd0"),
    (0.8, "#1c2f78"), (0.88, "#0d1236"), (1.0, "#05060f")]


def sky_colour(share):
    for (a, ca), (b, cb) in zip(SKY_STOPS, SKY_STOPS[1:]):
        if a <= share <= b:
            return mix(rgb(ca), rgb(cb), (share - a) / (b - a))
    return rgb(SKY_STOPS[-1][1])


def world_stand_in():
    """The whole climb as one tall picture, cut into a screen per zone afterwards."""
    W, H = VIEW_W, WORLD_H
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=sky_colour(1 - y / H) + (255,))
    rng = random.Random(7)
    # stars, thickening toward the top
    for _ in range(900):
        y = rng.random() ** 1.6 * H * 0.32
        x = rng.random() * W
        r = rng.choice([1, 1, 1, 2, 2, 3])
        a = int(255 * (1 - y / (H * 0.32)) ** 0.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240, a))
    zone_top = {k: WORLD_H - (i + 1) * VIEW_H for i, (k, _) in enumerate(ZONES)}
    # far mountains behind, blue-grey
    peak_y = zone_top["summit"] + 60
    far = [(-100, H), (300, H - 1900), (700, H - 2500), (1100, H - 1700), (1500, H)]
    d.polygon(far, fill=(150, 175, 205, 255))
    # the mountain Pip climbs: up to the summit on the left
    mountain = [(-200, H), (-60, peak_y + 700), (110, peak_y + 120), (190, peak_y), (260, peak_y + 90),
                (520, peak_y + 900), (820, peak_y + 1700), (1180, H - 900), (1480, H)]
    d.polygon(mountain, fill=(118, 112, 106, 255))
    # snow on top, rock below, grass at the foot
    snow = [(-60, peak_y + 700), (110, peak_y + 120), (190, peak_y), (260, peak_y + 90), (470, peak_y + 720),
            (380, peak_y + 640), (300, peak_y + 760), (200, peak_y + 650), (90, peak_y + 780), (0, peak_y + 690)]
    d.polygon(snow, fill=(246, 250, 255, 255))
    grass_top = zone_top["foothills"] + 120
    d.polygon([(-200, H), (-200, grass_top + 300), (300, grass_top), (900, grass_top + 400), (1480, grass_top + 200),
               (1480, H)], fill=(98, 176, 86, 255))
    # rolling hills in the meadow
    for i, (cx, cy, rx, ry, col) in enumerate([(200, H - 260, 700, 300, (120, 200, 96)), (980, H - 200, 640, 260, (108, 190, 90)),
                                               (600, H - 80, 900, 220, (132, 210, 104))]):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col + (255,))
    for _ in range(260):          # flowers
        x, y = rng.random() * W, H - rng.random() * 300
        c = rng.choice([(255, 90, 122), (255, 207, 58), (255, 255, 255), (170, 120, 255)])
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=c + (255,))
    # the trail Pip walks, on foot from the meadow to the summit
    pts = [pip_spot(h) for h in range(0, 4 * ZONE_POINTS + 1, 2)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d.line([(x1, y1 + 4), (x2, y2 + 4)], fill=(190, 160, 110, 255), width=16)
    for (x1, y1), (x2, y2) in zip(pts[::6], pts[3::6]):
        d.line([(x1, y1 + 4), (x2, y2 + 4)], fill=(226, 200, 150, 255), width=6)
    # clouds round the summit and above
    for _ in range(70):
        cy = zone_top["clouds"] + rng.random() * VIEW_H * 1.2
        cx = rng.random() * W
        for k in range(5):
            r = rng.randint(40, 90)
            ox, oy = rng.randint(-90, 90), rng.randint(-25, 25)
            d.ellipse([cx + ox - r, cy + oy - r * 0.6, cx + ox + r, cy + oy + r * 0.6], fill=(255, 255, 255, 200))
    # birds and kites in the high sky
    for _ in range(14):
        x, y = rng.random() * W, zone_top["sky"] + rng.random() * VIEW_H
        d.line([(x - 14, y - 6), (x, y), (x + 14, y - 6)], fill=(40, 50, 80, 255), width=3)
    for _ in range(4):
        x, y = 600 + rng.random() * 600, zone_top["sky"] + rng.random() * VIEW_H
        c = rng.choice([(255, 90, 122), (255, 207, 58), (90, 200, 255)])
        d.polygon([(x, y - 40), (x + 26, y), (x, y + 40), (x - 26, y)], fill=c + (255,))
        d.line([(x, y + 40), (x - 30, y + 150)], fill=(255, 255, 255, 160), width=2)
    # space: a ringed planet and a satellite
    sy = zone_top["space"] + 470
    d.ellipse([880, sy - 90, 1060, sy + 90], fill=(230, 150, 90, 255))
    d.ellipse([820, sy - 18, 1120, sy + 18], outline=(250, 220, 170, 255), width=8)
    d.rectangle([600, sy + 180, 640, sy + 220], fill=(200, 205, 215, 255))
    d.rectangle([540, sy + 190, 595, sy + 210], fill=(70, 110, 200, 255))
    d.rectangle([645, sy + 190, 700, sy + 210], fill=(70, 110, 200, 255))
    # the moon's surface at the very top, the Earth hanging over it
    my = zone_top["moon"]
    d.ellipse([-300, my + 560, W + 300, my + 1100], fill=(205, 205, 210, 255))
    for _ in range(16):
        x, y, r = rng.random() * W, my + 600 + rng.random() * 100, rng.randint(14, 40)
        d.ellipse([x - r, y - r * 0.35, x + r, y + r * 0.35], fill=(170, 170, 180, 255))
    d.ellipse([980, my + 90, 1140, my + 250], fill=(60, 120, 220, 255))
    d.ellipse([1010, my + 120, 1080, my + 180], fill=(80, 180, 100, 255))
    return im


def zones():
    """A picture per zone, meadow first: the teacher's (art/zone_<key>.png) or a slice of
    the stand-in world."""
    whole = None
    out = []
    for i, (key, _) in enumerate(ZONES):
        if have(f"zone_{key}"):
            out.append(art(f"zone_{key}").resize((VIEW_W, VIEW_H), Image.LANCZOS))
            continue
        if whole is None:
            whole = world_stand_in()
        top = WORLD_H - (i + 1) * VIEW_H
        out.append(whole.crop((0, top, VIEW_W, top + VIEW_H)))
    return out


def pip_stand_in(frame):
    """Pip, a white mountain goat facing right: walking (0, 1), under balloons (2), in a
    little rocket (3). Feet at the bottom middle of 160 × 200."""
    w, h = 160 * S, 200 * S
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    ink = (40, 44, 60, 255)
    fur, shade = (250, 248, 240, 255), (214, 210, 200, 255)

    def blob(box, fill):
        d.ellipse([v * S for v in box], fill=fill, outline=ink, width=3 * S)

    if frame == 3:      # the rocket: Pip's head out of the top
        d.polygon([(80 * S, 40 * S), (112 * S, 90 * S), (112 * S, 170 * S), (48 * S, 170 * S), (48 * S, 90 * S)],
                  fill=(235, 90, 110, 255), outline=ink, width=3 * S)
        d.polygon([(48 * S, 140 * S), (26 * S, 186 * S), (48 * S, 172 * S)], fill=(255, 207, 58, 255), outline=ink, width=2 * S)
        d.polygon([(112 * S, 140 * S), (134 * S, 186 * S), (112 * S, 172 * S)], fill=(255, 207, 58, 255), outline=ink, width=2 * S)
        d.polygon([(60 * S, 172 * S), (80 * S, 200 * S), (100 * S, 172 * S)], fill=(255, 170, 40, 255))
        blob((60, 96, 100, 132), (140, 200, 255, 255))      # the window, Pip inside
        blob((66, 100, 94, 128), fur)
        d.ellipse([84 * S, 110 * S, 88 * S, 114 * S], fill=ink)
        return im.resize((160, 200), Image.LANCZOS)
    top = 60 if frame == 2 else 80
    if frame == 2:      # balloons
        for bx, by, c in ((50, 14, (255, 90, 122)), (82, 6, (255, 207, 58)), (112, 18, (90, 200, 255))):
            d.line([(bx * S, (by + 24) * S), (92 * S, (top + 34) * S)], fill=ink, width=2 * S)
            blob((bx - 18, by - 22, bx + 18, by + 24), c + (255,))
    # legs: a step apart when walking
    spread = 10 if frame == 1 else 0
    for lx in (58 - spread, 70 + spread, 98 - spread, 110 + spread):
        d.rounded_rectangle([lx * S, (top + 60) * S, (lx + 10) * S, 196 * S], 4 * S, fill=shade, outline=ink, width=3 * S)
    blob((44, top + 20, 128, top + 80), fur)                            # body
    blob((104, top - 6, 146, top + 34), fur)                            # head
    d.polygon([(112 * S, (top - 2) * S), (104 * S, (top - 34) * S), (122 * S, (top - 4) * S)], fill=(160, 120, 80, 255),
              outline=ink, width=2 * S)                                 # horns
    d.polygon([(128 * S, (top - 4) * S), (130 * S, (top - 36) * S), (140 * S, (top + 2) * S)], fill=(160, 120, 80, 255),
              outline=ink, width=2 * S)
    d.ellipse([128 * S, (top + 8) * S, 135 * S, (top + 15) * S], fill=ink)    # eye
    d.polygon([(128 * S, (top + 30) * S), (134 * S, (top + 50) * S), (140 * S, (top + 30) * S)], fill=shade,
              outline=ink, width=2 * S)                                 # beard
    d.ellipse([34 * S, (top + 22) * S, 50 * S, (top + 38) * S], fill=fur, outline=ink, width=2 * S)    # tail
    d.polygon([(70 * S, (top + 36) * S), (96 * S, (top + 36) * S), (90 * S, (top + 58) * S), (76 * S, (top + 58) * S)],
              fill=(255, 90, 122, 255), outline=ink, width=2 * S)       # a little scarf
    return im.resize((160, 200), Image.LANCZOS)


def pip_frames():
    """Pip's four poses: the teacher's (art/pip_0..3.png, cut by cut_sheets.py) or stand-ins."""
    return [art(f"pip_{i}") if have(f"pip_{i}") else pip_stand_in(i) for i in range(4)]


def icon_picture():
    im = Image.new("RGBA", (128, 128), rgb("#4aa8ff") + (255,))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 128), (64, 30), (128, 128)], fill=(118, 112, 106, 255))
    d.polygon([(46, 58), (64, 30), (82, 58), (72, 52), (64, 60), (56, 52)], fill=(246, 250, 255, 255))
    goat = pip_stand_in(0).resize((56, 70), Image.LANCZOS)
    im.alpha_composite(goat, (36, 56))
    return im


# ---------------------------------------------------------------- sounds

def make_sounds(P):
    tone, join, lowpass, mix_ = _tw.tone, _tw.join, _tw.lowpass, _tw.mix
    P.sound("type", lowpass(tone(0.025, 0, 0, "noise", 0.25, seed=3), 0.5, 0.2))
    P.sound("nope", join(tone(0.08, 220, 180, "square", 0.12), tone(0.14, 160, 130, "square", 0.12)))
    P.sound("tick", tone(0.05, 1200, 1200, "square", 0.08))
    P.sound("deal", join(tone(0.06, 520, 620, "tri", 0.25), tone(0.1, 780, 780, "tri", 0.2)))
    P.sound("timeup", join(tone(0.2, 330, 300, "tri", 0.3), tone(0.35, 262, 220, "tri", 0.3)))
    for k in range(5):     # each tier a longer, higher run up the scale
        notes = [262, 330, 392, 523, 659, 784][: k + 2]
        P.sound(f"tier{k}", join(*[tone(0.09, f, f, "tri", 0.3) for f in notes[:-1]], tone(0.3 + 0.08 * k, notes[-1], notes[-1], "sine", 0.35)))
    P.sound("pop", join(lowpass(tone(0.06, 0, 0, "noise", 0.5, seed=8), 0.9, 0.3), tone(0.12, 300, 120, "sine", 0.3)))
    P.sound("summit", join(*[tone(0.12, f, f, "tri", 0.3) for f in (392, 523, 659)],
                           mix_(tone(0.6, 784, 784, "sine", 0.3), tone(0.6, 1047, 1047, "sine", 0.12))))


# ---------------------------------------------------------------- the project

def source_print():
    """A fingerprint of everything the game is built from (game/). A build that refuses
    leaves the old out/, so the tests compare this with today's source."""
    import hashlib
    h = hashlib.sha256()
    for f in sorted((HERE / "game").glob("*.py")):
        h.update(f.name.encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def build(out):
    bad = check_lists.problems(check_lists.load())
    if bad:
        for b in bad:
            print("  " + b)
        sys.exit("Thin Air: the lists have problems; nothing was built.")
    P = ThinAir("Thin Air")
    # Two boards (the kids' ask, 2026-12-04): the day's points, and the best unlimited run's. Both
    # empty at the school's midnight (the teacher, 2026-12-17: "make sure all the daily scores are
    # cleared daily"; Unlimited used to keep everyone's best run for ever).
    P.p["settings"]["scoreboard"] = {"unit": "points", "name": "Today's climb", "daily": True,
                                     "boards": [{"name": RULES["UNLIMITED_BOARD"], "daily": True}]}
    P.p["settings"]["pixelScaling"] = False
    P.font("Fredoka", FONTS / "fredoka-latin-600-normal.woff2")
    P.font("FredokaBody", FONTS / "fredoka-latin-400-normal.woff2")
    for (key, _), im in zip(ZONES, zones()):
        P.sprite(f"zone_{key}", [im], (0, 0))
    P.sprite("pip", pip_frames(), (80, 196))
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
        if head.get("parent"):
            o["parent"] = P.obj_id(head["parent"])
        for ev, code in events:
            o["events"].append({"id": _tw.new_id(), "key": _tw.event_key(ev, P), "mode": "python", "code": code})

    def room(name, placed):
        lid = _tw.new_id()
        P.p["rooms"].append({
            "id": _tw.new_id(), "name": name, "width": VIEW_W, "height": WORLD_H, "background": "#8fd0ff",
            "gridWidth": 16, "gridHeight": 16, "snap": False,
            "layers": [{"id": lid, "name": "Instances", "kind": "instances", "depth": 0, "visible": True, "locked": False}],
            "camera": {"enabled": True, "width": VIEW_W, "height": VIEW_H, "follow": None, "smoothing": 0},
            "instances": [{"id": _tw.new_id(), "object": P.obj_id(o), "layer": lid, "x": x, "y": y,
                           "scaleX": 1, "scaleY": 1, "angle": 0, "code": ""} for o, x, y in placed],
        })

    # The title first: the game starts in the first room.
    room("Title", [("World", 0, 0), ("Pip", 0, 0), ("Title", 0, 0)])
    room("Climb", [("World", 0, 0), ("Pip", 0, 0), ("Climb", 0, 0)])
    room("End", [("World", 0, 0), ("Pip", 0, 0), ("End", 0, 0)])
    room("Unlimited", [("World", 0, 0), ("Pip", 0, 0), ("Unlimited", 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    (out.parent / "source.txt").write_text(source_print() + "\n")
    pictures = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {pictures} of the teacher's pictures")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "ThinAir.zip")
