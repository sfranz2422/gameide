#!/usr/bin/env python3
"""
Builds the showcase game "Wickjack" as a GameIDE project zip: blackjack in Gloomwick's
dark. Three tables a floor, the third a Warden's with a curse; win each table's toll
before your hands run out, while Dread burns your candle down. The board is the
deepest floor reached.

    python3 showcase/wickjack/build.py      # → showcase/wickjack/out/Wickjack.zip (and project.json)

Its cards, Wardens, doors, candlestick and fonts are Gloomwick's (the teacher's ask:
"the same theme feel"), made by Gloomwick's build from showcase/gloom/art. Pictures of
its own (PROMPTS.md) are cut into art/ by cut_sheets.py; any not there yet is
Gloomwick's or a stand-in drawn here.

THE GAME IS OBJECTS: Title, Path, Table and End are the screens; a Card is a card on
the table; a Button is a button. Every number is game/_1rules.py; every rule is
game/_2table.py.
"""
import importlib.util
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw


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


class Wickjack(GW.Gloomwick):
    SMALL_PICTURES = True

    def write(self, path):
        super().write(path)


def own(name, size, fallback, fill=True):
    """One of Wickjack's own pictures if it's been cut, else `fallback()`."""
    p = ART / f"{name}.png"
    if p.exists():
        return GW.fit_into(Image.open(p).convert("RGBA"), size, fill)
    return fallback()


def coin_stand_in():
    size = 64
    im = GW.canvas((size, size))
    d = ImageDraw.Draw(im)
    for k, dy in enumerate((22, 14, 6)):
        d.ellipse(GW.B(6, dy + 18, 58, dy + 40), fill=(120, 84, 30), outline=(40, 26, 10), width=2 * S)
        d.ellipse(GW.B(6, dy + 12, 58, dy + 34), fill=(214, 168, 70), outline=(60, 40, 14), width=2 * S)
        d.ellipse(GW.B(18, dy + 17, 46, dy + 29), outline=(160, 120, 40), width=S)
    return GW.done(im, (size, size))


def icon_picture():
    im = Image.new("RGBA", (64, 64), (14, 10, 10, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 10, 50, 56), radius=4, fill=(220, 208, 180), outline=(60, 40, 20), width=2)
    d.polygon((32, 20, 40, 32, 32, 44, 24, 32), fill=(200, 60, 50))
    return im


def build(out):
    P = Wickjack("Wickjack")
    P.p["settings"]["scoreboard"] = {"unit": "floor"}       # the deepest floor reached
    P.p["settings"]["pixelScaling"] = False
    P.font("Cinzel", GW.CINZEL)
    P.font("Alegreya", GW.ALEGREYA)

    P.sprite("card", [GW.make_card(s, r) for s in GAME["SUITS"] for r in GAME["RANKS"]], (0, 0))
    P.sprite("card_back", [GW.card_back()], (0, 0))
    P.sprite("table", [own("table", (VIEW_W, VIEW_H), lambda: GW.picture("table", (VIEW_W, VIEW_H), GW.table_stand_in, fill=True))], (0, 0))
    P.sprite("title_art", [own("title_art", (VIEW_W, VIEW_H), lambda: GW.picture("title_art", (VIEW_W, VIEW_H), GW.title_stand_in, fill=True))], (0, 0))
    P.sprite("path_art", [own("path_art", (VIEW_W, VIEW_H), lambda: GW.picture("path_art", (VIEW_W, VIEW_H), GW.path_stand_in, fill=True))], (0, 0))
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
    P.sprite("candlestick", [GW.picture("candlestick", (64, 48), GW.candlestick_stand_in)], (0, 0))
    for key, name, _, price in GAME["RELICS"]:
        P.sprite(f"relic_{key}", [GW.picture(f"relic_{key}", (128, 128), lambda n=name, p=price: GW.badge_stand_in(n, GW.relic_colour(p * 3)))], (0, 0))
    for key, name, *_ in GAME["RITES"]:
        P.sprite(f"rite_{key}", [GW.picture(f"rite_{key}", (128, 128), lambda n=name: GW.badge_stand_in(n, (200, 120, 200), "slab"))], (0, 0))
    for key, words, _ in GAME["CAMP"]:
        P.sprite(f"camp_{key}", [GW.picture(f"camp_{key}", (128, 128), lambda w=words: GW.badge_stand_in(w.split()[0], (230, 150, 70)))], (0, 0))
    P.sprite("peddler", [GW.picture("peddler", (256, 256), GW.peddler_stand_in, fill=True)], (0, 0))
    P.sprite("shop_art", [GW.picture("shop_art", (VIEW_W, VIEW_H), GW.path_stand_in, fill=True)], (0, 0))
    P.sprite("camp_art", [GW.picture("camp_art", (VIEW_W, VIEW_H), GW.title_stand_in, fill=True)], (0, 0))
    for key, *_ in GAME["PILGRIMS"]:
        P.sprite(f"pilgrim_{key}", [GW.picture(f"pilgrim_{key}", (256, 256), lambda k=key: GW.warden_stand_in(k), fill=True)], (0, 0))
    P.sprite("award", [GW.picture("award", (128, 128), lambda: GW.badge_stand_in("Award", (232, 184, 90)))], (0, 0))
    P.sprite("coin", [own("coin", (64, 64), coin_stand_in, fill=False)], (0, 0))
    P.sprite("purse", [own("purse", (64, 64), coin_stand_in, fill=False)], (0, 0))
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
    room("Table", [("Table", 0, 0)])
    room("End", [("End", 0, 0)])
    room("Peddler", [("Peddler", 0, 0)])
    room("Camp", [("Camp", 0, 0)])
    room("Broken", [("Broken", 0, 0)])
    room("Pilgrims", [("Pilgrims", 0, 0)])
    room("Awards", [("Awards", 0, 0)])

    out.parent.mkdir(parents=True, exist_ok=True)
    P.write(out)
    (out.parent / "project.json").write_text(json.dumps(P.p, indent=1))
    mine = sum(1 for _ in ART.glob("*.png")) if ART.exists() else 0
    print(f"{out}  {out.stat().st_size / 1e6:.1f} MB  {len(P.p['objects'])} objects, {mine} pictures of its own")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "Wickjack.zip")
