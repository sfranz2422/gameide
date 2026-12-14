# script: levels
# The levels, and how their roads are made. Distances are in meters (32 pixels).
#
# road is the pieces of road in order, after the flat bit the car is built on:
#   ("flat", w)        ("up", w, h)  ("down", w, h)   a smooth slope
#   ("hill", w, h)     ("dip", w, h)                  up and over, or down and out
#   ("bumps", n, w, h) n little hills, w wide each
#   ("ramp", w, h)     straight up, then nothing: a jump
#   ("drop", h)        straight down     ("step", h)  straight up
#   ("gap", w)         a pit             ("bridge", w, strength)  planks over a pit
#   ("put", "Barrel", n)  n of those in a row, from here on
#   ("stack", "Box", n)   n of those on top of each other, right here
#
# money is what the parts may cost, parts is what's in the shop, grid is (across, up).
# goal is the third star: ("time", seconds) or ("spend", dollars). Each one's tip is
# the thing the level is there to teach.
# cars.py has a car for every level that wins all three stars: the tests drive them.
import math

LEVELS = [
    {"name": "First Roll", "money": 20, "grid": (4, 3), "goal": ("time", 9),
     "parts": ["driver", "crate", "wheel"],
     "tip": "It's downhill: no motor needed. Put wheels under Bandit, and something to hold them.",
     # drawn faintly in the grid until the level's been won, and the words go through it part by part
     "show": [(1, 1, "driver"), (0, 1, "crate"), (2, 1, "crate"), (0, 2, "wheel"), (2, 2, "wheel")],
     "road": [("down", 16, 5), ("flat", 6), ("down", 14, 4), ("flat", 8)]},
    {"name": "Motor Pool", "money": 26, "grid": (4, 3), "goal": ("time", 10),
     "parts": ["driver", "crate", "wheel", "motor"],
     "tip": "Flat roads need a motor. After Go!, hold the Right arrow all the way to drive.",
     "road": [("flat", 14), ("hill", 12, 1.2), ("flat", 10), ("bumps", 3, 4, 0.25), ("flat", 8)]},
    {"name": "Speed Bumps", "money": 30, "grid": (5, 3), "goal": ("spend", 18),
     "parts": ["driver", "crate", "wheel", "motor"],
     "tip": "Bumps shake a car. If bits fall off yours, let go of Right now and then.",
     "road": [("flat", 8), ("bumps", 4, 5, 0.5), ("flat", 10), ("bumps", 4, 6, 1.1), ("flat", 8)]},
    {"name": "Tin Hill", "money": 40, "grid": (5, 3), "goal": ("time", 12),
     "parts": ["driver", "crate", "wheel", "motor", "tire"],
     "tip": "Cart wheels slip on a steep hill. Truck tires grip.",
     "road": [("flat", 8), ("up", 18, 8), ("flat", 5), ("down", 14, 5), ("up", 12, 5), ("flat", 6)]},
    {"name": "Barrel Alley", "money": 42, "grid": (5, 3), "goal": ("time", 11),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "steel"],
     "tip": "There's junk on the road. What hits it first had better be strong.",
     "road": [("flat", 12), ("put", "Barrel", 2), ("flat", 12), ("stack", "Box", 3), ("flat", 6), ("down", 12, 3),
              ("put", "Barrel", 2), ("flat", 12)]},
    {"name": "Wind Power", "money": 34, "grid": (5, 3), "goal": ("spend", 17),
     "parts": ["driver", "crate", "wheel", "fan", "steel"],
     "tip": "No motors today. Up switches the fans on, and off again before the bumps.",
     "road": [("flat", 14), ("hill", 14, 1.5), ("flat", 8), ("bumps", 4, 5, 0.5), ("flat", 6), ("down", 10, 3), ("flat", 8)]},
    {"name": "The Big Drop", "money": 46, "grid": (5, 4), "goal": ("time", 9),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "steel"],
     "tip": "It's a long way down. Steel and truck tires can take the landing.",
     "road": [("flat", 8), ("drop", 0.8), ("flat", 16), ("drop", 1.2), ("flat", 16), ("bumps", 2, 5, 0.4), ("flat", 6)]},
    {"name": "Mind the Gap", "money": 46, "grid": (5, 3), "goal": ("time", 7),
     "parts": ["driver", "crate", "wheel", "motor", "rocket", "steel", "tire"],
     "tip": "Aim a soda rocket the way you want to go. Press Space on the ramp.",
     "road": [("flat", 18), ("ramp", 8, 1.3), ("gap", 4.5), ("drop", 0.4), ("down", 12, 1.2), ("flat", 16)]},
    {"name": "Rickety Bridge", "money": 44, "grid": (5, 4), "goal": ("spend", 26),
     "parts": ["driver", "crate", "wheel", "motor", "balloon", "steel", "tire"],
     "tip": "The bridge only holds a light car. Balloons take the weight off.",
     "road": [("flat", 12), ("bridge", 12, 18), ("flat", 10), ("hill", 14, 1), ("flat", 8)]},
    {"name": "Fridge Magnet", "money": 52, "grid": (6, 4), "goal": ("time", 15),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "steel", "rocket"],
     "tip": "Somebody left a fridge in the road. Push it, or fly over it.",
     "road": [("flat", 12), ("put", "Fridge", 1), ("flat", 14), ("down", 12, 3), ("flat", 8), ("put", "Barrel", 2),
              ("flat", 10), ("up", 14, 0.8), ("flat", 8)]},
    {"name": "Leaps and Bounds", "money": 56, "grid": (6, 4), "goal": ("time", 10),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "steel", "rocket", "fan", "balloon"],
     "tip": "First a drop, then a wide gap. Balloons keep you up longer.",
     "road": [("flat", 18), ("up", 10, 1), ("flat", 6), ("drop", 1.3), ("flat", 8), ("flat", 18), ("ramp", 10, 1.6), ("gap", 6),
              ("drop", 1.4), ("down", 10, 1.5), ("flat", 12)]},
    {"name": "The Crusher Road", "money": 60, "grid": (6, 4), "goal": ("time", 19),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "steel", "rocket", "fan", "balloon"],
     "tip": "Everything the junkyard has, all on one road.",
     "road": [("flat", 8), ("bumps", 3, 5, 0.4), ("up", 16, 4), ("flat", 6), ("drop", 0.7), ("flat", 12),
              ("bridge", 12, 26), ("flat", 8), ("stack", "Box", 3), ("flat", 18), ("up", 10, 1), ("flat", 6), ("drop", 1.3), ("down", 12, 1), ("flat", 12), ("put", "Barrel", 3), ("flat", 12)]},
]

STEP = 16                # a point of road every 16 pixels: as wide as one column of dirt


def make_road(pieces):
    """
    A level's road from its pieces: {"lines", "bridges", "things", "finish", "low"}.
    Each line is one unbroken stretch of (x, y) points, from one pit to the next.
    """
    x, y = 0.0, float(GROUND_Y)
    line, lines, bridges, things = [(x, y)], [], [], []

    def slope(w, shape):
        """Goes on w meters, shape(0 to 1) meters above where it started."""
        nonlocal x, y
        n = max(1, round(w * METER / STEP))
        x0, y0 = x, y
        for k in range(1, n + 1):
            x, y = x0 + k * STEP, y0 - shape(k / n) * METER
            line.append((x, y))

    def ease(t):
        return (1 - math.cos(math.pi * t)) / 2

    def pit(w):
        """The road stops, and starts again w meters on at the same height."""
        nonlocal x, line
        line.append((x, y + 2000))
        lines.append(line)
        x += round(w * METER / STEP) * STEP
        line = [(x, y + 2000), (x, y)]

    slope(LEAD_IN, lambda t: 0)
    for kind, *a in pieces:
        if kind == "flat":
            slope(a[0], lambda t: 0)
        elif kind == "up":
            slope(a[0], lambda t: a[1] * ease(t))
        elif kind == "down":
            slope(a[0], lambda t: -a[1] * ease(t))
        elif kind == "hill":
            slope(a[0], lambda t: a[1] * ease(2 * t if t < 0.5 else 2 - 2 * t))
        elif kind == "dip":
            slope(a[0], lambda t: -a[1] * ease(2 * t if t < 0.5 else 2 - 2 * t))
        elif kind == "bumps":
            slope(a[0] * a[1], lambda t: a[2] * ease(2 * ((t * a[0]) % 1) if (t * a[0]) % 1 < 0.5 else 2 - 2 * ((t * a[0]) % 1)))
        elif kind == "ramp":
            top = y
            slope(a[0], lambda t: a[1] * t)
            y = top
            line.append((x, y))
        elif kind == "drop":
            y += a[0] * METER
            line.append((x, y))
        elif kind == "step":
            y -= a[0] * METER
            line.append((x, y))
        elif kind == "gap":
            pit(a[0])
        elif kind == "bridge":
            n = round(a[0] * METER / PLANK)
            bridges.append({"x": x, "y": y, "planks": n, "strength": a[1]})
            pit(n * PLANK / METER)
        elif kind == "put":
            for k in range(a[1]):
                things.append((a[0], x + (k + 1) * 40, y, 0))
        elif kind == "stack":
            for k in range(a[1]):
                things.append((a[0], x + 40, y, k))
        else:
            raise ValueError(f"No piece of road is called {kind!r}.")
    finish = x
    slope(RUN_OUT, lambda t: 0)
    lines.append(line)
    low = max(p[1] for l in lines for p in l if p[1] < GROUND_Y + 1900)
    return {"lines": lines, "bridges": bridges, "things": things, "finish": finish, "low": low, "end": x}


def level_problems(level):
    """What's wrong with a level, in words: the build refuses one with any."""
    bad = []
    road = make_road(level["road"])
    across, up = level["grid"]
    if START_X + across * CELL > (LEAD_IN - 2) * METER:
        bad.append("its grid is wider than the road the car is built on")
    if "driver" not in level["parts"]:
        bad.append("nobody to drive")
    for k in level["parts"]:
        if k not in PARTS:
            bad.append(f"no part is called {k!r}")
    if level["goal"][0] not in ("time", "spend"):
        bad.append(f"no goal is called {level['goal'][0]!r}")
    if level["goal"][0] == "spend" and level["goal"][1] >= level["money"]:
        bad.append("its spend goal is no less than its money")
    for kind, x, y, k in road["things"]:
        if kind not in JUNK:
            bad.append(f"no junk is called {kind!r}")
    if road["end"] > ROOM_W:
        bad.append(f"its road is {road['end']} pixels, longer than the room")
    if not any(across >= 2 and p in level["parts"] for p in WHEELS):
        bad.append("no wheels in its shop")
    return bad


ROOM_W, ROOM_H = 8000, 2400
