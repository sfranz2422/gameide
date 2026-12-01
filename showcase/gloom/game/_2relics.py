# script: relics
# Phase 2's rules: what each relic does to a hand (relic_steps, card_steps), hand
# levels and tomes, marked cards, rites, the Peddler's stall, gold, and the camp.
# Nothing here draws. The stall's stock comes from the descent's seed, where you are
# and how often you've paid for a fresh one, so a reload shows the same wares.
import random


# ---- what you carry

def relic_keys(run):
    return [r["key"] for r in run["relics"]]


def has(run, key):
    return key in relic_keys(run)


def awake(run):
    """The relics working now: all you carry, less the silenced (Deathly Silence quiets the
    first; the Mirror Saint, all of them). Only inside a chamber: a silence never reaches
    the Peddler."""
    rs = run["relics"]
    if run["stage"] in ("table", "won"):
        if curse(run) == "saint":
            return []
        if omen_now(run) == "silence":
            return rs[1:]
    return rs


def relic_sum(run, kind):
    """The total number of every working relic of one kind (+1 hand, +3 gold…)."""
    return sum(RELIC_INFO[r["key"]][4] for r in awake(run) if RELIC_INFO[r["key"]][3] == kind)


# ---- hand levels

def level_of(run, hand):
    return run["levels"].get(hand, 1)


def hand_at(run, hand):
    """A hand's Light and Flame at its level."""
    l, f = hand_base(hand)
    dl, df = LEVEL_UP[hand]
    n = level_of(run, hand) - 1
    return l + dl * n, f + df * n


def level_up(run, hand):
    run["levels"][hand] = level_of(run, hand) + 1


# ---- relics in a hand

def card_steps(run, c):
    """What one scoring card adds, as (Light, Flame, Flame times): its own Light, its mark,
    and every relic that counts cards."""
    l, f, x = (0 if c.get("mark") == "rotten" else light_of(run, c)), 0, 1
    if c.get("mark") in MARKS:
        ml, mf, mx = MARKS[c["mark"]]
        l, f, x = l + ml, f + mf, x * mx
    for key in [r["key"] for r in awake(run)]:
        kind, n = RELIC_INFO[key][3], RELIC_INFO[key][4]
        if kind.startswith("suit:") and c["suit"] == kind[5:]:
            f += n
        elif kind == "faces" and c["rank"] in FACES:
            l += n
        elif kind == "odd" and (c["rank"] == 14 or (c["rank"] <= 10 and c["rank"] % 2 == 1)):
            f += n
        elif kind == "even" and c["rank"] <= 10 and c["rank"] % 2 == 0:
            l += n
        elif kind == "aces" and c["rank"] == 14:
            x *= n
    return l, f, x


def relic_steps(run, hand, played):
    """What the relics that look at the whole hand add, in the order you carry them:
    a list of [key, Light, Flame, Flame times]."""
    out = []
    for r in awake(run):
        key = r["key"]
        kind, n = RELIC_INFO[key][3], RELIC_INFO[key][4]
        step = None
        if kind == "flame":
            step = (0, n, 1)
        elif kind == "light":
            step = (n, 0, 1)
        elif kind.startswith("holds:") and hand in HOLDS[kind[6:]]:
            step = (0, n, 1)
        elif kind == "times":
            step = (0, 0, n)
        elif kind == "few" and played <= 3:
            step = (0, 0, n)
        elif kind == "last" and run["plays"] == 1:
            step = (0, 0, n)
        elif kind == "grows" and r.get("n", 0) > 0:
            step = (0, r["n"], 1)
        elif kind == "many" and played == 5:
            step = (0, n, 1)
        elif kind == "per_relic":
            step = (0, n * len(run["relics"]), 1)
        elif kind == "high" and hand == "high":
            step = (0, 0, n)
        elif kind == "gold_flame" and run["gold"] >= 5:
            step = (0, n * (run["gold"] // 5), 1)
        elif kind == "pile_light" and run["pile"]:
            step = (n * len(run["pile"]), 0, 1)
        elif kind == "warden" and chamber(run) == "warden":
            step = (0, 0, n)
        elif kind == "dread_flame" and run["dread"] >= 10:
            step = (0, n * (run["dread"] // 10), 1)
        if step is not None:
            out.append([key, step[0], step[1], step[2]])
    return out


def after_hand(run):
    """Relics that change as hands are played (the Hungry Jar)."""
    for r in run["relics"]:
        if RELIC_INFO[r["key"]][3] == "grows":
            r["n"] = r.get("n", 0) + RELIC_INFO[r["key"]][4]


# ---- money

def interest(run):
    return min(INTEREST_MOST, run["gold"] // INTEREST_EVERY)


def sell_price(key):
    return int(RELIC_INFO[key][2] * SELL_SHARE)


# ---- the Peddler's stall

def open_shop(run):
    """Into the stall after a chamber is won."""
    if run["stage"] != "won":
        return
    run["stage"] = "shop"
    run["shop"] = {"rerolls": 0, "relics": [], "goods": []}
    stock(run)


def stock(run):
    sh = run["shop"]
    rng = random.Random(f"{run['seed']}:shop:{run['floor']}:{run['room']}:{sh['rerolls']}")
    free = [k for k, *_ in RELICS if not has(run, k)]
    sh["relics"] = rng.sample(free, min(SHOP_RELICS, len(free)))
    goods = [["tome", h] for h, *_ in HANDS if h != "five"] + [["rite", k] for k, *_ in RITES]
    sh["goods"] = rng.sample(goods, SHOP_GOODS)


def reroll_price(run):
    return REROLL_PRICE + run["shop"]["rerolls"]


def reroll(run):
    if run["stage"] != "shop" or run["gold"] < reroll_price(run):
        return False
    run["gold"] -= reroll_price(run)
    run["shop"]["rerolls"] += 1
    stock(run)
    return True


def ware(run, slot):
    """What's in a slot ("r0", "g1"…), as (kind, key, price), or None once it's sold."""
    sh = run["shop"]
    i = int(slot[1:])
    if slot[0] == "r":
        k = sh["relics"][i] if i < len(sh["relics"]) else None
        return None if k is None else ("relic", k, RELIC_INFO[k][2])
    g = sh["goods"][i] if i < len(sh["goods"]) else None
    if g is None:
        return None
    return (g[0], g[1], TOME_PRICE if g[0] == "tome" else RITE_INFO[g[1]][2])


def why_not(run, slot):
    """Why a ware can't be bought, in words, or "" if it can."""
    w = ware(run, slot)
    if w is None:
        return "Sold"
    kind, key, price = w
    if run["gold"] < price:
        return "Not enough gold"
    if kind == "relic" and len(run["relics"]) >= RELIC_SLOTS:
        return "No room: sell a relic"
    if kind == "rite" and len(run["rites"]) >= RITE_SLOTS:
        return "No room for another rite"
    return ""


def buy(run, slot):
    if run["stage"] != "shop" or why_not(run, slot):
        return False
    kind, key, price = ware(run, slot)
    run["gold"] -= price
    if kind == "relic":
        run["relics"].append({"key": key, "n": 0})
        if len(run["relics"]) >= RELIC_SLOTS:
            earn(run, "relics5")
    elif kind == "rite":
        run["rites"].append(key)
    else:
        level_up(run, key)
        if level_of(run, key) >= 5:
            earn(run, "level5")
    i = int(slot[1:])
    (run["shop"]["relics"] if slot[0] == "r" else run["shop"]["goods"])[i] = None
    return True


def sell(run, i):
    if run["stage"] not in ("shop", "camp", "path") or not 0 <= i < len(run["relics"]):
        return False
    run["gold"] += sell_price(run["relics"][i]["key"])
    run["relics"].pop(i)
    return True


def leave_shop(run):
    """Out of the stall: to the camp after a Warden, else along the path."""
    if run["stage"] != "shop":
        return
    run["shop"] = None
    if chamber(run) == "warden":
        run["stage"] = "camp"
    else:
        go_on(run)


# ---- the camp

def most_played(run):
    counts = run["played_kinds"]
    if not counts:
        return "high"
    return max(counts, key=lambda h: (counts[h], -[k for k, *_ in HANDS].index(h)))


def make_camp(run, choice):
    if run["stage"] != "camp":
        return False
    if choice == "rest":
        add_dread(run, -CAMP_REST)
    elif choice == "study":
        level_up(run, most_played(run))
        if level_of(run, most_played(run)) >= 5:
            earn(run, "level5")
    elif choice == "scavenge":
        run["gold"] += CAMP_GOLD
    else:
        return False
    go_on(run)
    return True


# ---- rites

def rite_ok(run, key, ids):
    """Can this rite be used on these picked cards now?"""
    _, _, _, lo, hi = RITE_INFO[key]
    if lo == 0:
        return run["stage"] in ("table", "path", "shop", "camp", "won")
    return run["stage"] == "table" and lo <= len(ids) <= hi and all(i in run["hand"] for i in ids)


def use_rite(run, i, ids):
    """Use the i-th rite you carry on these picked cards (in the hand's order). True if it worked."""
    if not 0 <= i < len(run["rites"]):
        return False
    key = run["rites"][i]
    if not rite_ok(run, key, ids):
        return False
    ids = sorted(ids, key=lambda c: run["hand"].index(c)) if ids else []
    cs = [card(run, c) for c in ids]
    if key in ("gilding", "waxing", "blooding"):
        for c in cs:
            c["mark"] = {"gilding": "gilded", "waxing": "waxed", "blooding": "blooded"}[key]
    elif key == "burning":
        for c in cs:
            c["gone"] = True
        take_out(run, ids)
        run["spent"] = [s for s in run["spent"] if s not in ids]
        draw(run)
    elif key == "mirroring":
        a, b = cs
        a["rank"], a["suit"], a["mark"] = b["rank"], b["suit"], b.get("mark")
    elif key == "raising":
        for c in cs:
            c["rank"] = min(14, c["rank"] + 1)
    elif key == "candlemass":
        add_dread(run, -CANDLEMASS)
    elif key == "alms":
        run["gold"] += min(run["gold"], ALMS_MOST)
    run["rites"].pop(i)
    run["rites_used"] = run.get("rites_used", 0) + 1
    if run["rites_used"] >= RITES_FOR_AWARD:
        earn(run, "rites")
    sort_hand(run)
    return True


# ---- phase 4: awards and pilgrims

def earn(run, key):
    """An award earned on this descent (acts.keep adds it to those kept across descents)."""
    run.setdefault("earned", [])
    if key not in run["earned"]:
        run["earned"].append(key)


def check_held(run):
    """Awards for what you hold, checked whenever the descent is kept."""
    if run["gold"] >= MISER:
        earn(run, "miser")
    if len(run["relics"]) >= RELIC_SLOTS:
        earn(run, "relics5")
    if any(v >= 5 for v in run["levels"].values()):
        earn(run, "level5")


def omen_now(run):
    """The omen working now: none in a Warden's chamber, none with the Censer of Myrrh."""
    if chamber(run) == "warden":
        return None
    if any(RELIC_INFO[r["key"]][3] == "ward" for r in run["relics"]):
        return None
    return run.get("omen")


def pilgrim_open(key, awards):
    """Is this pilgrim open, given the awards earned so far?"""
    need = PILGRIM_INFO[key][2]
    return need is None or need in awards


def set_out(run, key):
    """What a pilgrim brings, applied to a new descent."""
    run["pilgrim"] = key
    deck = run["deck"]
    if key == "gravedigger":
        for c in deck:
            if c["rank"] in FACES:
                c["gone"] = True
        run["relics"].append({"key": "grave_spade", "n": 0})
    elif key == "thief":
        run["gold"] = 12
        run["relics"].append({"key": "crows_eye", "n": 0})
        for r in (2, 3, 4, 5):
            deck.append({"id": len(deck), "rank": r, "suit": "crows"})
    elif key == "penitent":
        run["relics"].append({"key": "tooth_rosary", "n": 0})
        run["rites"].append("candlemass")
    elif key == "alchemist":
        run["rites"] += ["gilding", "waxing"]
        for c in random.Random(f"{run['seed']}:alchemist").sample(deck, 4):
            c["mark"] = "gilded"
    elif key == "heretic":
        run["relics"] += [{"key": "blood_chalice", "n": 0}, {"key": "fear_eater", "n": 0}]
        run["traits"].append("paranoid")
