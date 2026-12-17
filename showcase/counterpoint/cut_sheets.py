"""Cuts the teacher's Gemini pictures (raw/, made from PROMPTS.md) into art/, which the
build reads: eight people's faces, the courtroom's four walls and desks, the first case's
five places, the evidence icons and the title.

    python3 showcase/counterpoint/cut_sheets.py

Rerun it when a picture in raw/ changes, then the build.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent
RAW = HERE / "raw"
ART = HERE / "art"

# Gloomwick's cutter keys magenta the way these sheets need (its soft edge, the pink taken back out)
_spec = importlib.util.spec_from_file_location("gloom_cut", HERE.parent / "gloom" / "cut_sheets.py")
GC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GC)

GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
PEOPLE, ICONS, SEATS = GAME["PEOPLE"], GAME["ICONS"], GAME["SEATS"]

# raw/NN.jpeg for each sheet, in PROMPTS.md's order
PEOPLE_SHEETS = {"juno": 1, "teo": 2, "judge": 3, "vance": 4, "milo": 5, "pell": 6, "dunn": 7, "odette": 8,
                 "rosa": 21, "hale": 22, "marisol": 23, "isla": 24, "felix": 25,
                 "thorne": 35, "bram": 36, "pike": 37}
# Faces added to someone already drawn, on a sheet of their own: (sheet, moods, scale). Gemini drew Vance's
# two bigger, cut off at the sheet's bottom (heads 10% wider than his first four): shrunk by `scale` and hung
# from the top of his first face's head, so changing face never makes him jump; the rest runs off the frame.
MORE_FACES = {"vance": (38, ["worried", "grateful"], 0.9)}
COURT_SHEETS = {"defense": 9, "prosecution": 10, "witness": 11, "judge": 12}
DESKS = 13                                  # defense, prosecution / witness, judge: two rows of two
PLACE_SHEETS = {"office": 14, "detention": 15, "lobby": 16, "gallery": 17, "curator": 18,
                "trophy": 26, "dining": 27, "marina": 28, "kitchen": 29, "artgallery": 30, "studio": 31,
                "courtlobby": 39, "evidenceroom": 40, "vanceoffice": 41, "pikeoffice": 42}
# Places Gemini drew inside a cream border: cropped to the picture (kept 16:9) before resizing.
CROPS = {41: (74, 48, 2645, 1494)}
ICON_SHEETS = {19: ICONS[0:12], 34: ICONS[12:24], 44: ICONS[24:40]}       # 44 is four rows of four
TITLE = 20
# Phase 2's pictures (21-34) come later than phase 1's: one not here yet is skipped, and the build
# draws its stand-in meanwhile.

# How tall each person's tallest face is cut (the build stands them in a frame 480 × 520 at the
# screen's bottom). Gemini drew some bigger and some smaller on their sheets; each is cut to a height
# of its own so they stand at about the same size, the guard a little broader and the curator smaller.
TALL = {"juno": 470, "teo": 470, "judge": 470, "vance": 480, "milo": 455, "pell": 480, "dunn": 465, "odette": 455,
        "rosa": 455, "hale": 480, "marisol": 460, "isla": 455, "felix": 475,
        "thorne": 470, "bram": 465, "pike": 475}
FRAME = (480, 520)
SCREEN = (1024, 576)


def raw_file(n):
    return next((f for f in (RAW / f"{n:02d}.jpeg", RAW / f"{n:02d}.png") if f.exists()), None)


def raw(n):
    return Image.open(raw_file(n)).convert("RGB")


def save(im, name):
    im.save(ART / f"{name}.png", optimize=True)


def head_top(who):
    """Where the top of this person's head is in their first face's frame."""
    a = np.asarray(Image.open(ART / f"person_{who}_{PEOPLE[who]['moods'][0]}.png").getchannel("A")) > 100
    return int(np.flatnonzero(a.any(axis=1))[0])


def person(who, n=None, moods=None, scale=None):
    """One sheet, a row of faces: every face cut at ONE scale (the tallest at TALL) and standing on
    the frame's bottom, so changing face never makes them jump or grow."""
    if n is None:
        n, moods = PEOPLE_SHEETS[who], [m for m in PEOPLE[who]["moods"] if m not in MORE_FACES.get(who, (0, [], 1))[1]]
    im = GC.key_out(raw(n))
    boxes, labels = GC.drawings(im)
    boxes = sorted(boxes, key=lambda b: b[0])
    if len(boxes) != len(moods):
        sys.exit(f"sheet {n} ({who}): {len(boxes)} drawings, wanted {len(moods)}")
    parts = [GC.part_of(im, labels, b) for b in boxes]
    bottom = max(b[3] for b in boxes)
    k = TALL[who] / max(b[3] - b[1] for b in boxes) * (scale or 1)
    top = head_top(who) if scale else None
    for mood, part, b in zip(moods, parts, boxes):
        small = part.resize((round(part.width * k), round(part.height * k)), Image.LANCZOS)
        if small.width > FRAME[0]:
            sys.exit(f"{who} {mood} is {small.width} wide: wider than the frame")
        frame = Image.new("RGBA", FRAME, (0, 0, 0, 0))
        if top is not None:            # hung from the first face's head top, the rest cropped by the frame
            small = small.crop((0, 0, small.width, min(small.height, FRAME[1] - top)))
            frame.alpha_composite(small, ((FRAME[0] - small.width) // 2, top))
        else:
            # each stands where it stood on the sheet's floor line (Dunn's slumped face sits lower)
            frame.alpha_composite(small, ((FRAME[0] - small.width) // 2, FRAME[1] - small.height - round((bottom - b[3]) * k)))
        save(frame, f"person_{who}_{mood}")
    print(f"  {who}: {len(moods)} faces")


def desks():
    im = GC.key_out(raw(DESKS))
    boxes, labels = GC.drawings(im)
    boxes = GC.reading_order(boxes)
    if len(boxes) != 4:
        sys.exit(f"sheet {DESKS}: {len(boxes)} desks, wanted 4")
    for seat, b in zip(["defense", "prosecution", "witness", "judge"], boxes):
        part = GC.part_of(im, labels, b)
        save(part.crop(part.getchannel("A").getbbox()), f"bench_{seat}")
    print("  4 desks")


def icons(sheet, names):
    """Four across and three (or four) down: each cell's own drawing (the footprints are several patches, so
    a cell is cut whole, not by patches)."""
    im = GC.key_out(raw(sheet))
    a = np.asarray(im.getchannel("A")) > 128
    cols = np.flatnonzero(a.any(axis=0))
    rows = np.flatnonzero(a.any(axis=1))
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    rows = len(names) // 4
    cw, ch = (x1 - x0) / 4, (y1 - y0) / rows
    for k, name in enumerate(names):
        c, r = k % 4, k // 4
        cell = im.crop((round(x0 + c * cw), round(y0 + r * ch), round(x0 + (c + 1) * cw), round(y0 + (r + 1) * ch)))
        cell = main_drawing(cell)
        if name == "prints":
            cell = muddy(cell)
        save(cell.crop(cell.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()), f"icon_{name}")
    print(f"  {len(names)} icons from sheet {sheet}")


# Teo's photos: the place, and the part of its picture (x1 y1 x2 y2 of the 1024 × 576 screen) he took,
# or a picture of their own (its number): each makes the icon and big_<name>, what a > point shows.
PHOTOS = {"photo_boots": ("lobby", (330, 360, 560, 570)), "photo_dinner": 32, "photo_painting": 33, "photo_party": 43}
PHOTO_TILT = -4.7       # the sheet's polaroid leans this many degrees (its picture's top edge, measured)


def photo(name):
    """Gemini's polaroid (icon_photo) with its picture replaced: a piece of the place's own
    picture, turned to the polaroid's lean and laid in where its painted picture was."""
    if isinstance(PHOTOS[name], int):
        whole = raw(PHOTOS[name]).resize(SCREEN, Image.LANCZOS).convert("RGBA")
        save(whole.convert("RGB"), f"big_{name}")
        pic, (x1, y1, x2, y2) = None, (0, 0) + SCREEN
    else:
        pic, (x1, y1, x2, y2) = PHOTOS[name]
        whole = Image.open(ART / f"place_{pic}.png").convert("RGBA")
    frame = Image.open(ART / "icon_photo.png").convert("RGBA")
    f = np.asarray(frame).astype(int)
    white = (f[..., :3].min(axis=2) > 205) & (f[..., 3] > 128)
    inside = ndimage.binary_fill_holes(white) & ~white                 # what the white border goes round
    labels, n = ndimage.label(inside)
    window = labels == 1 + int(np.argmax(ndimage.sum(inside, labels, range(1, n + 1))))
    window = ndimage.binary_fill_holes(window)
    ys, xs = np.nonzero(window)
    place = whole
    k = place.width / 1024
    shot = place.crop((round(x1 * k), round(y1 * k), round(x2 * k), round(y2 * k)))
    w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    shot = shot.resize((round(w * 1.15), round(h * 1.15)), Image.LANCZOS).rotate(PHOTO_TILT, Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    layer.alpha_composite(shot, (int(xs.mean() - shot.width / 2), int(ys.mean() - shot.height / 2)))
    soft = Image.fromarray((ndimage.binary_dilation(window, iterations=1) * 255).astype(np.uint8))
    out = frame.copy()
    out.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", frame.size, 0), soft))
    save(out, f"icon_{name}")
    print(f"  {name}: {pic} {x1} {y1} {x2} {y2}")


def main_drawing(cell):
    """A cell's drawing without specks: patches under a twentieth of the biggest go (the photo had
    a fleck beside it). The footprints are several patches of a size, so they all stay."""
    a = np.asarray(cell.getchannel("A")) > 40
    labels, n = ndimage.label(ndimage.binary_closing(a, iterations=2))
    if n < 2:
        return cell
    sizes = ndimage.sum(a, labels, range(1, n + 1))
    keep = np.isin(labels, 1 + np.flatnonzero(sizes >= sizes.max() / 20))
    out = np.asarray(cell).copy()
    out[..., 3] = np.where(keep, out[..., 3], 0)
    return Image.fromarray(out, "RGBA")


def muddy(cell):
    """Gemini painted the muddy footprints in a mauve close to the magenta, so keyed they came out
    pink: every pinkish pixel is made mud brown, as light or dark as it was."""
    p = np.asarray(cell).astype(np.float64)
    rgb = p[..., :3]
    pink = (np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]) > 12
    light = rgb.mean(axis=2, keepdims=True) / 255
    mud = np.array([120, 84, 52]) * (0.35 + 1.1 * light)
    rgb[pink] = np.clip(mud, 0, 255)[pink]
    return Image.fromarray(np.dstack([rgb, p[..., 3]]).round().astype(np.uint8), "RGBA")


def main():
    ART.mkdir(exist_ok=True)
    waiting = []
    for who in PEOPLE:
        if raw_file(PEOPLE_SHEETS[who]):
            person(who)
        else:
            waiting.append(PEOPLE_SHEETS[who])
    for who, (n, moods, scale) in MORE_FACES.items():
        if raw_file(n):
            person(who, n, moods, scale)
        else:
            waiting.append(n)
    desks()
    # backdrops at the game's own size: Gemini's 2720-pixel pictures made art/ 75 MB
    for seat, n in COURT_SHEETS.items():
        save(raw(n).resize(SCREEN, Image.LANCZOS), f"court_{seat}")
    for pic, n in PLACE_SHEETS.items():
        if raw_file(n):
            im = raw(n)
            save((im.crop(CROPS[n]) if n in CROPS else im).resize(SCREEN, Image.LANCZOS), f"place_{pic}")
        else:
            waiting.append(n)
    for sheet, names in ICON_SHEETS.items():
        if raw_file(sheet):
            icons(sheet, names)
        else:
            waiting.append(sheet)
    for name, made in PHOTOS.items():
        if raw_file(made) if isinstance(made, int) else (ART / f"place_{made[0]}.png").exists():
            photo(name)
        else:
            waiting.append(made if isinstance(made, int) else PLACE_SHEETS[made[0]])
    save(raw(TITLE).resize(SCREEN, Image.LANCZOS), "title_art")
    if waiting:
        print(f"not here yet (stand-ins meanwhile): {', '.join(f'{n:02d}' for n in sorted(set(waiting)))}")
    print(f"art/: {len(list(ART.glob('*.png')))} pictures")


if __name__ == "__main__":
    main()
