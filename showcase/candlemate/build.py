#!/usr/bin/env python3
"""
Builds the showcase game "Candlemate" as a GameIDE project zip: chess in Gloomwick's dark.
Three matches a floor against the dark, the third a Warden's with a curse, while Dread burns
your candle down. The board is the deepest floor reached.

    python3 showcase/candlemate/build.py      # → showcase/candlemate/out/Candlemate.zip (and project.json)

Its Wardens, doors, candlestick, sounds and fonts are Gloomwick's (the teacher's ask: "the
same theme feel"), made by Gloomwick's build from showcase/gloom/art. Pictures of its own
(PROMPTS.md: the pieces, the board, the title) are cut into art/ by cut_sheets.py; until
then the pieces and board are stand-ins drawn here, and the title and room are Gloomwick's.

THE GAME IS OBJECTS: Title, Path, Board and End are the screens; a Piece is a piece on the
board; a Button is a button. Every number is game/_1rules.py; chess itself is
game/_2chess.py, the dark's thinking game/_2mind.py, the descent game/_2descent.py.
"""
import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = Path(__file__).resolve().parent
GW = _load("gloom_build", HERE.parent / "gloom" / "build.py")
_tw = GW._tw
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
VIEW_W, VIEW_H = GAME["VIEW_W"], GAME["VIEW_H"]
ART = HERE / "art"
S = GW.S
WICKJACK_ART = HERE.parent / "wickjack" / "art"
PIECE = 128                 # a piece's picture; drawn at half that on the board's 64-pixel squares
KINDS = ["pawn", "knight", "bishop", "rook", "queen", "king"]     # frames, in the chess script's order 1-6


class Candlemate(GW.Gloomwick):
    SMALL_PICTURES = True


def own(name, size, fallback, fill=True):
    """One of Candlemate's own pictures if it's been cut, else `fallback()`."""
    p = ART / f"{name}.png"
    if p.exists():
        return GW.fit_into(Image.open(p).convert("RGBA"), size, fill)
    return fallback()


# ---- stand-ins: plain silhouettes, until Gemini's pieces are cut in

def _shape(kind):
    """A piece's outline as polygons and ellipses on a 128 box (x right, y down)."""
    base = [("poly", [(26, 118), (102, 118), (98, 104), (30, 104)]),
            ("poly", [(34, 104), (94, 104), (88, 94), (40, 94)])]
    if kind == "pawn":
        return base + [("poly", [(44, 94), (84, 94), (74, 62), (54, 62)]), ("ellipse", (46, 30, 82, 66))]
    if kind == "rook":
        return base + [("poly", [(40, 94), (88, 94), (84, 48), (44, 48)]),
                       ("poly", [(36, 48), (92, 48), (92, 22), (80, 22), (80, 32), (70, 32), (70, 22),
                                 (58, 22), (58, 32), (48, 32), (48, 22), (36, 22)])]
    if kind == "knight":
        return base + [("poly", [(40, 94), (90, 94), (86, 60), (92, 44), (84, 26), (66, 14), (60, 20),
                                 (50, 22), (34, 44), (30, 58), (40, 62), (56, 50), (60, 58), (44, 76)])]
    if kind == "bishop":
        return base + [("poly", [(44, 94), (84, 94), (76, 66), (52, 66)]),
                       ("ellipse", (44, 24, 84, 74)), ("ellipse", (58, 10, 70, 22))]
    if kind == "queen":
        return base + [("poly", [(42, 94), (86, 94), (80, 56), (48, 56)]),
                       ("poly", [(34, 60), (94, 60), (100, 22), (84, 44), (76, 16), (64, 40), (52, 16), (44, 44), (28, 22)])]
    return base + [("poly", [(42, 94), (86, 94), (80, 52), (48, 52)]),
                   ("ellipse", (38, 30, 90, 62)),
                   ("poly", [(59, 4), (69, 4), (69, 12), (78, 12), (78, 21), (69, 21), (69, 32), (59, 32),
                             (59, 21), (50, 21), (50, 12), (59, 12)])]


def piece_stand_in(kind, white):
    """Bone-white for you, iron-black edged in crimson for the dark."""
    fill = (226, 214, 186) if white else (38, 30, 30)
    edge = (60, 42, 26) if white else (170, 40, 34)
    im = GW.canvas((PIECE, PIECE))
    d = ImageDraw.Draw(im)
    for grow, colour in ((5, edge), (0, fill)):
        for what, pts in _shape(kind):
            if what == "poly":
                p = [(x * S, y * S) for x, y in pts]
                d.polygon(p, fill=colour)
                if grow:
                    d.line(p + [p[0]], fill=colour, width=grow * S, joint="curve")
            else:
                x1, y1, x2, y2 = pts
                d.ellipse(GW.B(x1 - grow / 2, y1 - grow / 2, x2 + grow / 2, y2 + grow / 2), fill=colour)
    shade = (255, 255, 255, 40) if not white else (255, 255, 255, 60)
    d.ellipse(GW.B(50, 34, 62, 52), fill=shade)                 # a glint, lit from the candle
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(4 * S)).point(lambda v: v * 0.6)
    shadow.putalpha(a)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (4 * S, 6 * S))
    out.alpha_composite(im)
    return GW.done(out, (PIECE, PIECE))


def board_stand_in():
    """Old stone squares in a dark wooden frame: 8 × 64 squares inside 24 of frame."""
    size = 560
    im = Image.new("RGBA", (size, size), (40, 26, 18, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, size - 5, size - 5), outline=(90, 64, 40), width=3)
    import random
    rng = random.Random(7)
    for r in range(8):
        for f in range(8):
            x, y = 24 + f * 64, 24 + r * 64
            light = (r + f) % 2 == 0
            base = (176, 160, 132) if light else (78, 64, 56)
            d.rectangle((x, y, x + 63, y + 63), fill=base)
            for _ in range(26):                         # the grain of worn stone
                px, py = x + rng.randrange(64), y + rng.randrange(64)
                k = rng.randrange(-14, 14)
                d.point((px, py), fill=tuple(max(0, min(255, c + k)) for c in base))
    d.rectangle((23, 23, 24 + 512, 24 + 512), outline=(20, 12, 8), width=2)
    return im


def icon_picture():
    im = Image.new("RGBA", (64, 64), (14, 10, 10, 255))
    im.alpha_composite(piece_stand_in("knight", True).resize((56, 56), Image.LANCZOS), (4, 4))
    return im


def build(out):
    P = Candlemate("Candlemate")
    P.p["settings"]["scoreboard"] = {"unit": "floor"}       # the deepest floor reached
    P.p["settings"]["pixelScaling"] = False
    P.p["settings"]["netPlayers"] = 2                       # duels: two students a room, and "Find me a match"
    P.font("Cinzel", GW.CINZEL)
    P.font("Alegreya", GW.ALEGREYA)

    frames = []
    for white in (True, False):
        for kind in KINDS:
            name = f"piece_{'white' if white else 'black'}_{kind}"
            frames.append(own(name, (PIECE, PIECE), lambda k=kind, w=white: piece_stand_in(k, w), fill=False))
    P.sprite("piece", frames, (0, 0))
    P.sprite("board", [own("board", (560, 560), board_stand_in, fill=True)], (0, 0))
    P.sprite("title_art", [own("title_art", (VIEW_W, VIEW_H), lambda: GW.picture("title_art", (VIEW_W, VIEW_H), GW.title_stand_in, fill=True))], (0, 0))
    P.sprite("path_art", [own("path_art", (VIEW_W, VIEW_H), lambda: GW.picture("path_art", (VIEW_W, VIEW_H), GW.path_stand_in, fill=True))], (0, 0))
    P.sprite("room_art", [own("room_art", (VIEW_W, VIEW_H), lambda: GW.picture("table", (VIEW_W, VIEW_H), GW.table_stand_in, fill=True))], (0, 0))
    for ch in GAME["CHAMBERS"]:
        P.sprite(f"door_{ch}", [GW.picture(f"door_{ch}", (200, 260), lambda ch=ch: GW.door_stand_in(ch))], (0, 0))
    for key, _, _ in GAME["WARDENS"]:
        P.sprite(f"warden_{key}", [GW.picture(f"warden_{key}", (256, 256), lambda key=key: GW.warden_stand_in(key))], (0, 0))
    # phase 3: the Lightless One and the Greater Wardens, omens, scars and resolve (Gloomwick's pictures)
    for key, _, _ in [GAME["LIGHTLESS"]] + GAME["GREATER"]:
        P.sprite(f"warden_{key}", [GW.picture(f"warden_{key}", (256, 256), lambda key=key: GW.warden_stand_in(key))], (0, 0))
    for key, name, _ in GAME["OMENS"]:
        P.sprite(f"omen_{key}", [GW.picture(f"omen_{key}", (128, 128), lambda n=name: GW.badge_stand_in(n, (170, 130, 210)))], (0, 0))
    for key, name, _ in GAME["SCARS"] + GAME["RESOLVES"]:
        P.sprite(f"trait_{key}", [GW.picture(f"trait_{key}", (128, 128), lambda n=name: GW.badge_stand_in(n, (210, 70, 60)))], (0, 0))
    # phase 4: the pilgrims and the award (Gloomwick's pictures)
    for key, *_ in GAME["PILGRIMS"]:
        P.sprite(f"pilgrim_{key}", [GW.picture(f"pilgrim_{key}", (256, 256), lambda k=key: GW.warden_stand_in(k), fill=True)], (0, 0))
    P.sprite("award", [GW.picture("award", (128, 128), lambda: GW.badge_stand_in("Award", (232, 184, 90)))], (0, 0))
    P.sprite("candlestick", [GW.picture("candlestick", (64, 48), GW.candlestick_stand_in)], (0, 0))
    for key, name, _, price in GAME["RELICS"]:
        P.sprite(f"relic_{key}", [GW.picture(f"relic_{key}", (128, 128), lambda n=name, p=price: GW.badge_stand_in(n, GW.relic_colour(p)))], (0, 0))
    for key, name, *_ in GAME["RITES"]:
        P.sprite(f"rite_{key}", [GW.picture(f"rite_{key}", (128, 128), lambda n=name: GW.badge_stand_in(n, (200, 120, 200), "slab"))], (0, 0))
    for key, words, _ in GAME["CAMP"]:
        P.sprite(f"camp_{key}", [GW.picture(f"camp_{key}", (128, 128), lambda w=words: GW.badge_stand_in(w.split()[0], (230, 150, 70)))], (0, 0))
    P.sprite("peddler", [GW.picture("peddler", (256, 256), GW.peddler_stand_in, fill=True)], (0, 0))
    P.sprite("shop_art", [GW.picture("shop_art", (VIEW_W, VIEW_H), GW.path_stand_in, fill=True)], (0, 0))
    P.sprite("camp_art", [GW.picture("camp_art", (VIEW_W, VIEW_H), GW.title_stand_in, fill=True)], (0, 0))
    # the coin and purse are Wickjack's pictures
    for name in ("coin", "purse"):
        P.sprite(name, [own(name, (64, 64), lambda n=name: GW.fit_into(Image.open(WICKJACK_ART / f"{n}.png").convert("RGBA"), (64, 64), False), fill=False)], (0, 0))
    P.sprite("icon", [icon_picture()], (0, 0))
    GW.make_sounds(P)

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

    room("Title", [("Title", 0, 0)])        # the game starts in the first room
    room("Path", [("Path", 0, 0)])
    room("Board", [("Board", 0, 0)])
    room("End", [("End", 0, 0)])
    room("Peddler", [("Peddler", 0, 0)])
    room("Camp", [("Camp", 0, 0)])
    room("Broken", [("Broken", 0, 0)])
    room("Pilgrims", [("Pilgrims", 0, 0)])
    room("Awards", [("Awards", 0, 0)])
    room("Duel", [("Duel", 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    mine = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {mine} pictures of its own")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Candlemate.zip")
