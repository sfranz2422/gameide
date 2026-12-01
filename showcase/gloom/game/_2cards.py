# script: cards
# The whole of the rules: the deck, what hand some cards make and what it scores,
# playing and throwing, chambers won and lost, Dread, and the Wardens' curses.
# Nothing here draws. A descent is one dict (`run`), saved whole after every move,
# so a reload puts you back exactly where you were.
#
# Every shuffle and every face-down card comes from the descent's seed and where you
# are in it, never from the clock: reloading can't deal you a better hand.
import random


def new_run(seed, pilgrim="lamplighter"):
    deck = []
    for s in SUITS:
        for r in RANKS:
            deck.append({"id": len(deck), "rank": r, "suit": s})
    order = [k for k, _, _ in WARDENS]
    random.Random(f"{seed}:wardens").shuffle(order)
    run = {
        "seed": seed, "floor": 1, "room": 0, "deck": deck, "wardens": order,
        "pile": [], "hand": [], "spent": [], "hidden": [], "used": [],
        "plays": 0, "discards": 0, "score": 0, "dread": 0, "gold": 0,
        "draws": 0, "stage": "path", "sort": "rank", "cleared": None, "why": "",
        "hands_played": 0, "best_hand": 0,
        # phase 2: what you carry, hand levels, how often each kind of hand was played, the stall
        "relics": [], "rites": [], "levels": {}, "played_kinds": {}, "shop": None,
        # phase 3: the omen on the chamber ahead, scars and resolve, breaks so far, a notice
        # waiting to be read, Greater Wardens' order, hands played in this chamber, the game won
        "omen": None, "traits": [], "breaks": 0, "notice": None, "greater": [], "here": 0, "won_game": False,
    }
    greater = [k for k, _, _ in GREATER]
    random.Random(f"{seed}:greater").shuffle(greater)
    run["greater"] = greater
    run.update(pilgrim="lamplighter", earned=[], rites_used=0)
    if pilgrim != "lamplighter":
        set_out(run, pilgrim)
    reached(run)
    return run


def reached(run):
    """The board is the deepest floor reached: told as each floor is entered."""
    high_score(run["floor"])
    for at, key in ((3, "floor3"), (5, "floor5"), (10, "deep")):
        if run["floor"] >= at:
            earn(run, key)


# ---- where you are

def chamber(run):
    return CHAMBERS[run["room"]]


def warden_of(run, floor=None):
    """Floors 1-7 meet the seven Wardens; floor LAST_FLOOR, the Lightless One; the Deep
    below it, the Greater Wardens, in the descent's own order, round and round."""
    f = run["floor"] if floor is None else floor
    if f < LAST_FLOOR:
        return run["wardens"][(f - 1) % len(run["wardens"])]
    if f == LAST_FLOOR:
        return LIGHTLESS[0]
    return run["greater"][(f - LAST_FLOOR - 1) % len(run["greater"])]


def bring_up_to_date(run):
    """A descent saved before phase 3 gets its new fields, empty."""
    for k, v in (("omen", None), ("traits", []), ("breaks", 0), ("notice", None), ("here", 0), ("won_game", False),
                 ("pilgrim", "lamplighter"), ("earned", []), ("rites_used", 0)):
        run.setdefault(k, v)
    if not run.get("greater"):
        g = [k for k, _, _ in GREATER]
        random.Random(f"{run['seed']}:greater").shuffle(g)
        run["greater"] = g
    return run


def trait(run, key):
    return key in run["traits"]


def scarred(run):
    return any(trait(run, k) for k, _, _ in SCARS)


def curse(run):
    """The Warden's key while in a Warden's chamber, else None."""
    return warden_of(run) if chamber(run) == "warden" else None


def target(run):
    return target_of(run["floor"], chamber(run))


def card(run, i):
    return run["deck"][i]


def dread_level(run):
    """0 Steady, 1 Uneasy, 2 Fearful, 3 Haunted."""
    n = 0
    for i, (at, _, _) in enumerate(DREAD_LEVELS):
        if run["dread"] >= at:
            n = i
    return n


def hold_size(run):
    n = HAND_SIZE + relic_sum(run, "hold") - (1 if trait(run, "paranoid") else 0)
    if curse(run) == "hound":
        n -= 1
    if dread_level(run) >= 3:
        n -= 1
    return n


def face_down_a_draw(run):
    if trait(run, "clear"):
        return 0
    return ({2: 1, 3: 2}.get(dread_level(run), 0) + (1 if trait(run, "haunted") else 0)
            + (1 if omen_now(run) == "shadows" else 0))


# ---- Dread

def add_dread(run, n):
    """Dread rises or eases. At DREAD_MOST your nerve breaks (break_nerve); with a Scar
    already, the candle goes out."""
    run["dread"] = max(0, min(DREAD_MOST, run["dread"] + n))
    if run["dread"] >= DREAD_MOST and run["stage"] in ("table", "path", "won", "shop", "camp"):
        if scarred(run):
            lose(run, "dread")
        else:
            break_nerve(run)


def break_nerve(run):
    """Usually a Scar, sometimes Resolve, each lasting the descent; Dread falls back. From the
    seed and how many breaks so far, so a reload breaks the same way."""
    rng = random.Random(f"{run['seed']}:break:{run['breaks']}")
    run["breaks"] += 1
    resolve = rng.random() < RESOLVE_CHANCE
    scars = [k for k, _, _ in SCARS if not trait(run, k)]
    resolves = [k for k, _, _ in RESOLVES if not trait(run, k)]
    if (resolve and resolves) or not scars:
        key = rng.choice(resolves) if resolves else None
        run["dread"] = AFTER_RESOLVE
        kind = "resolve"
    else:
        key = rng.choice(scars)
        run["dread"] = AFTER_SCAR
        kind = "scar"
    if key:
        run["traits"].append(key)
    run["notice"] = {"kind": kind, "key": key}
    earn(run, "broken")
    if kind == "resolve":
        earn(run, "resolve")


def omen_ahead(run):
    """The omen on the chamber the path has reached (none for a Warden's), from the seed and
    the Dread you arrive with."""
    if chamber(run) == "warden":
        return None
    rng = random.Random(f"{run['seed']}:omen:{run['floor']}:{run['room']}")
    if rng.random() < OMEN_CHANCE[dread_level(run)]:
        return rng.choice([k for k, _, _ in OMENS])
    return None


def rot(run, cards, rng):
    """Some of these cards rot (never one already Rotten)."""
    fresh = [c for c in cards if c.get("mark") != "rotten"]
    for c in rng.sample(fresh, min(len(fresh), ROT_SPREADS)):
        c["mark"] = "rotten"


def lose(run, why):
    run["stage"] = "lost"
    run["why"] = why


# ---- a chamber

def start_chamber(run):
    """Into the chamber the path is at: a fresh shuffle of the whole deck (less cards burnt)."""
    pile = [c["id"] for c in run["deck"] if not c.get("gone")]
    rng = random.Random(f"{run['seed']}:{run['floor']}:{run['room']}")
    rng.shuffle(pile)
    omen = omen_now(run)
    if omen == "rats":
        pile = pile[:-RATS_EAT]
    if omen == "rot":
        rot(run, [c for c in run["deck"] if not c.get("gone")], rng)
    run.update(pile=pile, hand=[], spent=[], hidden=[], used=[], score=0, draws=0, cleared=None, here=0,
               stage="table")
    run.update(plays=PLAYS + relic_sum(run, "hands") - (1 if curse(run) == "bell" else 0)
               - (1 if trait(run, "hopeless") else 0) + (1 if trait(run, "steadfast") else 0),
               discards=DISCARDS + relic_sum(run, "throws") - (1 if omen == "draught" else 0)
               - (1 if trait(run, "shaking") else 0))
    calm = relic_sum(run, "calm") + (PENITENT_CALM if run.get("pilgrim") == "penitent" else 0)
    add_dread(run, max(0, DREAD_CHAMBER - calm) + (DREAD_WARDEN if chamber(run) == "warden" else 0))
    if run["stage"] == "table":
        draw(run)


def draw(run):
    """Fill the hand from the pile. Under Dread some of the new cards come face down;
    the Hollow King turns every face card down."""
    new = []
    while len(run["hand"]) < hold_size(run) and run["pile"]:
        i = run["pile"].pop(0)
        run["hand"].append(i)
        new.append(i)
    run["draws"] += 1
    if curse(run) == "king" and not trait(run, "clear"):
        for i in new:
            if card(run, i)["rank"] in FACES and i not in run["hidden"]:
                run["hidden"].append(i)
    if new:
        rng = random.Random(f"{run['seed']}:{run['floor']}:{run['room']}:draw{run['draws']}")
        for i in rng.sample(new, min(len(new), face_down_a_draw(run))):
            if i not in run["hidden"]:
                run["hidden"].append(i)
    sort_hand(run)


def sort_hand(run):
    if run["sort"] == "suit":
        key = lambda i: (SUITS.index(card(run, i)["suit"]), -card(run, i)["rank"])
    else:
        key = lambda i: (-card(run, i)["rank"], SUITS.index(card(run, i)["suit"]))
    run["hand"].sort(key=key)


def set_sort(run, how):
    run["sort"] = how
    sort_hand(run)


# ---- what a hand is

def classify(cards):
    """(hand key, the cards that score). Straights and flushes need all five cards;
    an Ace is high or low (A 2 3 4 5) in a straight."""
    by = {}
    for c in cards:
        by.setdefault(c["rank"], []).append(c)
    groups = sorted(by.values(), key=lambda g: (-len(g), -g[0]["rank"]))
    sizes = [len(g) for g in groups]
    ranks = set(by)
    flush = len(cards) == 5 and len({c["suit"] for c in cards}) == 1
    straight = len(cards) == 5 and len(ranks) == 5 and (max(ranks) - min(ranks) == 4 or ranks == {14, 2, 3, 4, 5})
    if sizes[0] == 5:
        return "five", list(cards)
    if straight and flush:
        return "straight_flush", list(cards)
    if sizes[0] == 4:
        return "four", groups[0]
    if sizes[0] == 3 and len(sizes) > 1 and sizes[1] >= 2:
        return "full_house", groups[0] + groups[1]
    if flush:
        return "flush", list(cards)
    if straight:
        return "straight", list(cards)
    if sizes[0] == 3:
        return "three", groups[0]
    if sizes[0] == 2 and len(sizes) > 1 and sizes[1] == 2:
        return "two_pair", groups[0] + groups[1]
    if sizes[0] == 2:
        return "pair", groups[0]
    return "high", [max(cards, key=lambda c: c["rank"])]


def hand_base(key):
    return next((l, f) for k, _, l, f in HANDS if k == key)


def light_of(run, c):
    """A scoring card's Light, after the Warden's curse."""
    cur = curse(run)
    if cur == "abbess" and c["suit"] == "candles":
        return 0
    if cur == "mire" and c["rank"] <= 5:
        return 0
    return card_light(c["rank"])


def score_hand(run, ids):
    """What these cards would score: the hand (at its level), then each scoring card in the
    order played, then each relic that looks at the whole hand. `steps` is that list, as
    ["card", id, Light, Flame, Flame times] and ["relic", key, Light, Flame, Flame times],
    applied in order: Light and Flame are added, then the Flame is multiplied. The total
    is Light × Flame, rounded down."""
    cards = [card(run, i) for i in ids]
    key, scoring = classify(cards)
    light, flame = hand_at(run, key)
    flame += FERVENT if trait(run, "fervent") else 0
    if omen_now(run) == "gutter":
        flame = max(1, flame - GUTTER)
    scoring_ids = {c["id"] for c in scoring}
    steps = []
    for c in cards:
        if c["id"] in scoring_ids:
            l, f, x = card_steps(run, c)
            steps.append(["card", c["id"], l, f, x])
    for key_r, l, f, x in relic_steps(run, key, len(cards)):
        steps.append(["relic", key_r, l, f, x])
    for _, _, l, f, x in steps:
        light += l
        flame = (flame + f) * x
    if curse(run) == "lightless":
        flame = flame / 2
    flame = round(flame, 2)
    why = silenced_by(run, key)
    total = 0 if why else int(light * flame)
    return {"hand": key, "ids": list(ids), "steps": steps, "light": light, "flame": flame,
            "total": total, "silenced": bool(why), "why": why}


def silenced_by(run, hand):
    """Why a hand would score nothing here, in words, or "" if it scores."""
    cur = curse(run)
    if cur == "choir" and hand in run["used"]:
        return "The Choir silences it"
    if cur == "bride" and run.get("here", 0) == 0:
        return "The Bride takes your first hand"
    if cur == "tithe" and run["gold"] < TITHE:
        return "No gold for the Tithe"
    if cur == "twins" and hand in ("pair", "two_pair"):
        return "The Twins silence it"
    return ""


def can_play(run, ids):
    return (run["stage"] == "table" and run["plays"] > 0 and 1 <= len(ids) <= PLAY_MOST
            and len(set(ids)) == len(ids) and all(i in run["hand"] for i in ids))


def can_throw(run, ids):
    return (run["stage"] == "table" and run["discards"] > 0 and 1 <= len(ids) <= PLAY_MOST
            and len(set(ids)) == len(ids) and all(i in run["hand"] for i in ids))


def take_out(run, ids):
    for i in ids:
        run["hand"].remove(i)
        run["spent"].append(i)
        if i in run["hidden"]:
            run["hidden"].remove(i)


def play(run, ids):
    """Play these cards as a hand. Returns what it scored (score_hand's dict), or None
    if it can't be played. Wins or loses the chamber when that's decided."""
    if not can_play(run, ids):
        return None
    result = score_hand(run, ids)
    take_out(run, ids)
    if curse(run) == "tithe":
        run["gold"] = max(0, run["gold"] - TITHE)
    run["here"] = run.get("here", 0) + 1
    run["plays"] -= 1
    run["score"] += result["total"]
    run["hands_played"] += 1
    run["best_hand"] = max(run["best_hand"], result["total"])
    if result["hand"] not in run["used"]:
        run["used"].append(result["hand"])
    run["played_kinds"][result["hand"]] = run["played_kinds"].get(result["hand"], 0) + 1
    after_hand(run)
    run["gold"] += relic_sum(run, "gold_hand")
    if result["hand"] in AWARD_INFO and result["total"] > 0:
        earn(run, result["hand"])
    if result["total"] >= BIG_HAND:
        earn(run, "big")
    if curse(run) == "lightless":
        add_dread(run, LIGHTLESS_DREAD)
    if run["stage"] != "table":
        pass
    elif run["score"] >= target(run):
        win_chamber(run)
    else:
        if result["total"] < target(run) * FEEBLE:
            add_dread(run, DREAD_FEEBLE)
        if run["stage"] != "table":
            pass
        elif run["plays"] == 0:
            lose(run, "target")
        else:
            draw(run)
    return result


def throw(run, ids):
    """Throw these cards away and draw as many. True if it happened."""
    if not can_throw(run, ids):
        return False
    take_out(run, ids)
    run["discards"] -= 1
    if curse(run) == "lantern":
        add_dread(run, LANTERN_DREAD)
    if run["stage"] == "table":
        draw(run)
        if curse(run) == "worm":
            rng = random.Random(f"{run['seed']}:worm:{run['floor']}:{run['discards']}")
            fresh = [i for i in run["hand"] if card(run, i).get("mark") != "rotten"]
            if fresh:
                card(run, rng.choice(fresh))["mark"] = "rotten"
    return True


def win_chamber(run):
    spare = run["plays"]
    purse = interest(run)
    gold = GOLD_FOR[chamber(run)] + spare * GOLD_A_SPARE_PLAY + relic_sum(run, "gold") + purse
    dread = (DREAD_SPARE - relic_sum(run, "spare")) * spare + (DREAD_LAST_GASP if spare == 0 else 0) + \
        (DREAD_WARDEN_BEATEN if chamber(run) == "warden" else 0)
    before = run["dread"]
    run["gold"] += gold
    run["stage"] = "won"
    add_dread(run, dread)
    run["cleared"] = {"gold": gold, "spare": spare, "interest": purse, "dread": run["dread"] - before}
    earn(run, "chamber")
    if chamber(run) == "warden":
        earn(run, "warden")
    if run["floor"] == LAST_FLOOR and chamber(run) == "warden" and not run.get("won_game"):
        run["won_game"] = True
        run["cleared"]["bottom"] = True
        earn(run, "bottom")


def next_chamber(run):
    """Straight on from a chamber won, past the stall and the camp (the tests' way on)."""
    if run["stage"] == "won":
        go_on(run)


def go_on(run):
    """The next chamber on this floor, or down to the next floor."""
    run["room"] += 1
    run["stage"] = "path"
    if run["room"] >= len(CHAMBERS):
        run["room"] = 0
        run["floor"] += 1
        reached(run)
    run["omen"] = omen_ahead(run)
