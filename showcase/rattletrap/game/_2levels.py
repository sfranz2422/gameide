# script: levels
# The levels, and how their roads are made. Distances are in meters (32 pixels).
#
# road is the pieces of road in order, after the flat bit the car is built on:
#   ("flat", w)        ("up", w, h)  ("down", w, h)   a smooth slope
#   ("hill", w, h)     ("dip", w, h)                  up and over, or down and out
#   ("bumps", n, w, h) n little hills, w wide each
#   ("ramp", w, h)     straight up, then nothing: a jump
#   ("drop", h)        straight down (after a gap, the far side is that much lower)
#                        ("step", h)  straight up
#   ("gap", w)         a pit             ("bridge", w, strength)  planks over a pit
#   ("ice",) ("road",)  what the road is made of from here on
#   ("water", w, depth) a pond: the road goes down under it and comes up again
#   ("water", w, depth, "Buoy", n)   with n of those floating in it
#   ("put", "Barrel", n)  n of those in a row, from here on
#   ("stack", "Box", n)   n of those on top of each other, right here
#
# money is what the parts may cost, parts is what's in the shop, grid is (across, up).
# goal is the third star: ("time", seconds) or ("spend", dollars). Each one's tip is
# the thing the level is there to teach.
# cars.py has a car for every level that wins all three stars: the tests drive them.
import math

# The places. Each has LEVELS_EACH levels, and opens with this many stars, or when the last
# level of the place before is finished: a class stuck on one hard level still sees the rest.
WORLDS = [
    {"name": "The Junkyard", "stars": 0, "art": "", "map": "#e0b070"},
    {"name": "Frostbite Dump", "stars": 15, "art": "_1", "map": "#e8f2fa"},
    {"name": "Soggy Bottom", "stars": 36, "art": "_2", "map": "#b4b070"},
]
LEVELS_EACH = 12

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
     "road": [("flat", 8), ("drop", 1.4), ("flat", 16), ("drop", 2), ("flat", 16), ("bumps", 2, 5, 0.4), ("flat", 6)]},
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
    # ---- Frostbite Dump
    {"name": "Cold Start", "money": 34, "grid": (4, 3), "goal": ("time", 15),
     "parts": ["driver", "crate", "wheel", "motor", "snow"],
     "tip": "Ordinary wheels slide on ice. Snow tires have spikes, and grip it.",
     "road": [("flat", 8), ("ice",), ("flat", 14), ("up", 14, 2.5), ("flat", 8), ("down", 12, 2), ("road",), ("flat", 8)]},
    {"name": "Slippery Slope", "money": 40, "grid": (5, 3), "goal": ("spend", 24),
     "parts": ["driver", "crate", "wheel", "motor", "snow", "steel"],
     "tip": "A motor shares its pull between all the wheels. Which of yours need spikes?",
     "road": [("flat", 8), ("ice",), ("up", 18, 4), ("flat", 6), ("down", 14, 4), ("up", 16, 4), ("road",), ("flat", 8)]},
    {"name": "Snowman Alley", "money": 42, "grid": (5, 3), "goal": ("time", 14),
     "parts": ["driver", "crate", "wheel", "motor", "snow", "steel"],
     "tip": "Sorry, snowmen. Hit them with something strong.",
     "road": [("flat", 10), ("put", "Snowman", 1), ("flat", 12), ("ice",), ("flat", 8), ("put", "Snowman", 2), ("flat", 14), ("down", 12, 2),
              ("put", "Snowball", 3), ("flat", 14), ("road",), ("flat", 6)]},
    {"name": "Spring Thaw", "money": 42, "grid": (4, 4), "goal": ("time", 14),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "spring"],
     "tip": "Drops and bumps. Put a spring between the car and each wheel.",
     "road": [("flat", 12), ("drop", 1.4), ("flat", 16), ("bumps", 3, 6, 0.6), ("flat", 8), ("drop", 1.8), ("flat", 16), ("bumps", 4, 6, 0.7), ("flat", 8)]},
    {"name": "Icicle Drop", "money": 46, "grid": (5, 4), "goal": ("time", 10),
     "parts": ["driver", "crate", "wheel", "motor", "tire", "spring", "steel"],
     "tip": "Hard landings break hard cars. Springs are soft.",
     "road": [("flat", 14), ("drop", 2.6), ("flat", 18), ("drop", 3.4), ("flat", 18), ("drop", 4.2), ("flat", 16)]},
    {"name": "Umbrella Weather", "money": 46, "grid": (5, 4), "goal": ("spend", 34),
     "parts": ["driver", "crate", "wheel", "motor", "spring", "umbrella"],
     "tip": "It's a long way down. Umbrellas open by themselves when you fall.",
     "road": [("flat", 16), ("drop", 5), ("flat", 22), ("drop", 7), ("flat", 20)]},
    {"name": "A Fan of Ice", "money": 40, "grid": (5, 3), "goal": ("time", 13),
     "parts": ["driver", "crate", "wheel", "fan", "umbrella"],
     "tip": "No snow tires today. A fan pushes the air, so it doesn't care about ice. Up switches it on.",
     "road": [("flat", 8), ("ice",), ("flat", 12), ("hill", 14, 1.2), ("flat", 12), ("down", 10, 2), ("flat", 16), ("road",), ("flat", 6)]},
    {"name": "Ice Cubes", "money": 46, "grid": (5, 3), "goal": ("time", 16),
     "parts": ["driver", "crate", "wheel", "motor", "snow", "steel", "rocket"],
     "tip": "Ice blocks slide, if you push hard enough.",
     "road": [("flat", 8), ("ice",), ("flat", 10), ("put", "IceBlock", 1), ("flat", 16), ("put", "IceBlock", 2), ("flat", 18), ("down", 12, 2),
              ("flat", 10), ("road",), ("flat", 6)]},
    {"name": "The Long Float", "money": 50, "grid": (5, 4), "goal": ("time", 13),
     "parts": ["driver", "crate", "wheel", "motor", "umbrella", "rocket", "fan", "spring"],
     "tip": "Go fast, jump, and let the umbrellas carry you over.",
     "road": [("flat", 20), ("up", 8, 1), ("flat", 5), ("gap", 4), ("drop", 3), ("flat", 24), ("gap", 6), ("drop", 5), ("flat", 20)]},
    {"name": "Snowball Run", "money": 48, "grid": (5, 4), "goal": ("time", 16),
     "parts": ["driver", "crate", "wheel", "motor", "snow", "steel", "spring"],
     "tip": "Snowballs, bumps and ice, in that order.",
     "road": [("flat", 10), ("put", "Snowball", 3), ("flat", 16), ("bumps", 4, 6, 0.6), ("ice",), ("flat", 10), ("up", 12, 2), ("put", "Snowball", 2), ("flat", 12),
              ("down", 10, 2), ("road",), ("flat", 8)]},
    {"name": "Cold Feet", "money": 46, "grid": (5, 4), "goal": ("spend", 34),
     "parts": ["driver", "crate", "wheel", "motor", "snow", "tire", "umbrella", "balloon"],
     "tip": "The bridge only holds a light car, and it's icy on the other side.",
     "road": [("flat", 10), ("bridge", 12, 20), ("flat", 10), ("ice",), ("up", 14, 3), ("flat", 8), ("road",), ("flat", 8), ("drop", 3), ("flat", 14)]},
    {"name": "Avalanche", "money": 60, "grid": (6, 4), "goal": ("time", 20),
     "parts": ["driver", "crate", "motor", "snow", "tire", "steel", "spring", "umbrella", "rocket"],
     "tip": "Everything winter has, all on one road.",
     "road": [("flat", 8), ("bumps", 3, 6, 0.8), ("flat", 10), ("ice",), ("up", 16, 4), ("flat", 22),
              ("road",), ("flat", 6), ("drop", 2), ("flat", 18), ("drop", 3), ("flat", 24), ("put", "Snowman", 1), ("put", "Snowball", 3), ("flat", 18)]},
    # ---- Soggy Bottom
    {"name": "Puddle Jump", "money": 36, "grid": (4, 3), "goal": ("time", 14),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle"],
     "tip": "Float drums hold the car up. Paddle wheels push it along in water.",
     "road": [("flat", 12), ("water", 18, 1.6), ("flat", 12)]},
    {"name": "Paddle Out", "money": 40, "grid": (5, 3), "goal": ("time", 19),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle"],
     "tip": "Keep Bandit's head up, and the car level: drums at both ends.",
     "road": [("flat", 10), ("water", 36, 3), ("flat", 8), ("hill", 12, 1), ("flat", 8)]},
    {"name": "Fan Boat", "money": 40, "grid": (5, 3), "goal": ("spend", 24),
     "parts": ["driver", "crate", "wheel", "drum", "fan", "steel"],
     "tip": "No paddle wheels, but a fan pushes anywhere. Up switches it on.",
     "road": [("flat", 10), ("water", 24, 2.2), ("flat", 10), ("water", 24, 2.2), ("flat", 10)]},
    {"name": "Buoys Will Be Buoys", "money": 42, "grid": (5, 3), "goal": ("time", 20),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "steel"],
     "tip": "Push through the buoys. They bob out of the way.",
     "road": [("flat", 10), ("water", 34, 3, "Buoy", 3), ("flat", 10), ("bumps", 3, 5, 0.6), ("flat", 8)]},
    {"name": "Log Jam", "money": 46, "grid": (5, 3), "goal": ("time", 20),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "steel", "tire"],
     "tip": "Logs roll on the road and float in the water.",
     "road": [("flat", 10), ("put", "Log", 2), ("flat", 14), ("down", 12, 2), ("water", 30, 3, "Log", 2), ("flat", 12)]},
    {"name": "Pier Pressure", "money": 46, "grid": (5, 4), "goal": ("spend", 34),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "balloon"],
     "tip": "Drums are light. An old pier has to hold the car before it gets to the water.",
     "road": [("flat", 10), ("bridge", 12, 22), ("flat", 10), ("water", 28, 3), ("flat", 12)]},
    {"name": "Off the Dock", "money": 50, "grid": (5, 4), "goal": ("time", 18),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "spring", "umbrella"],
     "tip": "Straight off the end and into the water. An umbrella makes a smaller splash.",
     "road": [("flat", 14), ("drop", 2), ("water", 34, 3), ("flat", 14)]},
    {"name": "Marsh Bumps", "money": 50, "grid": (5, 4), "goal": ("time", 20),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "spring", "tire"],
     "tip": "Springs for the bumps, drums for the water.",
     "road": [("flat", 10), ("bumps", 4, 6, 0.8), ("flat", 6), ("water", 24, 2.6), ("bumps", 4, 6, 0.8), ("flat", 8)]},
    {"name": "Crate Expectations", "money": 48, "grid": (5, 3), "goal": ("time", 20),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "steel", "tire"],
     "tip": "Fishing crates on the road, and more of them in the water.",
     "road": [("flat", 12), ("stack", "FishCrate", 3), ("flat", 16), ("water", 28, 2.8, "FishCrate", 3), ("flat", 12)]},
    {"name": "Uphill Paddle", "money": 50, "grid": (5, 3), "goal": ("time", 20),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "tire", "steel"],
     "tip": "Paddle wheels slip on a hill. You can use two kinds of wheel.",
     "road": [("flat", 10), ("water", 22, 2.6), ("flat", 6), ("up", 16, 5), ("flat", 8), ("down", 12, 3), ("flat", 8)]},
    {"name": "Two Lakes", "money": 54, "grid": (6, 4), "goal": ("time", 28),
     "parts": ["driver", "crate", "wheel", "motor", "drum", "paddle", "fan", "umbrella", "steel"],
     "tip": "A long way to paddle. Two motors are faster, if the drums can hold them.",
     "road": [("flat", 10), ("water", 34, 3, "Buoy", 2), ("flat", 14), ("drop", 1), ("flat", 12), ("water", 34, 3, "Log", 1), ("flat", 12)]},
    {"name": "Soggy Finish", "money": 64, "grid": (6, 4), "goal": ("time", 30),
     "parts": ["driver", "crate", "motor", "drum", "paddle", "tire", "steel", "spring", "umbrella"],
     "tip": "Everything the marsh has. Home's on the other side.",
     "road": [("flat", 10), ("bumps", 3, 6, 0.8), ("flat", 8), ("bridge", 12, 34), ("flat", 10), ("water", 30, 3), ("flat", 8),
              ("bumps", 3, 5, 0.5), ("flat", 8), ("drop", 1), ("water", 28, 2.4, "Buoy", 1), ("flat", 8), ("put", "Log", 1), ("flat", 14)]},
]

STEP = 16                # a point of road every 16 pixels: as wide as one column of dirt


def make_road(pieces):
    """
    A level's road from its pieces: {"lines", "bridges", "things", "finish", "low"}.
    Each line is one unbroken stretch of (x, y) points, from one pit to the next.
    """
    x, y = 0.0, float(GROUND_Y)
    line, lines, bridges, things = [(x, y)], [], [], []
    grips, ponds, surface = [], [], "road"       # what each line is made of; (from, to, its top) of each water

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
        grips.append(surface)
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
            if len(line) == 2 and line[0][0] == x and lines:
                line = [(x, y + 2000), (x, y)]       # right after a gap: the far side is lower, not a wall
            else:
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
        elif kind in ("ice", "road"):
            if len(line) > 1:
                lines.append(line)
                grips.append(surface)
                line = [(x, y)]
            surface = kind
        elif kind == "water":
            w, deep = a[0], a[1]
            x0, shore = x, 5 / a[0]          # 5 meters of slope at each end
            slope(w, lambda t: -deep * ease(min(1, t / shore, (1 - t) / shore)))
            ponds.append((x0, x, y + WATER_LEVEL))
            for k in range(a[3] if len(a) > 2 else 0):
                things.append((a[2], x0 + (k + 1) * (x - x0) / (a[3] + 1), y + WATER_LEVEL + 12, 0))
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
    grips.append(surface)
    low = max(p[1] for l in lines for p in l if p[1] < GROUND_Y + 1900)
    return {"lines": lines, "bridges": bridges, "things": things, "finish": finish, "low": low, "end": x,
            "grips": grips, "water": ponds}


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
    if len(level["parts"]) > SHOP_MOST:
        bad.append(f"its shop has {len(level['parts'])} parts, and there's room for {SHOP_MOST}")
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
