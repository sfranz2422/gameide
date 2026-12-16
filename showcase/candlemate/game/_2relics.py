# script: relics
# Phase 2: gold, the Peddler's stall, recruits, relics, rites and the camp. What each relic
# does is a has(run, key) in the descent script, where the rule it bends is; here is buying,
# selling, the rites, taking a move back and the camp. Every stock comes from the seed, where
# you are and how many fresh stocks were bought, so a reload shows the same wares.
import random


def has(run, key):
    """Whether a relic you carry works here (silenced ones don't: dark script's `awake`)."""
    return key in awake(run)


# ---- gold

def gold_for(run, result, why):
    """What a match pays: a win by its chamber and floor (and relics), a draw a little."""
    if result == "drawn" and has(run, "tallow_idol"):
        result = "won"
    if result == "drawn":
        return GOLD_DRAWN
    if result != "won":
        return 0
    g = GOLD_WON[chamber(run)] + GOLD_FLOOR * (run["floor"] - 1)
    if has(run, "lucky_coin"):
        g += LUCKY_GOLD
    if warden(run) and has(run, "beggars_cup"):
        g += CUP_GOLD
    if why == "checkmate" and has(run, "death_mask"):
        g += int(g * MASK_SHARE)
    if run.get("gilded"):
        g *= 2
    return g


def price(run, base):
    return max(1, int(round(base * (LEDGER_SHARE if has(run, "ledger") else 1))))


def relic_price(run, key):
    return price(run, RELIC_INFO[key][2])


def sell_price(run, key):
    return int(RELIC_INFO[key][2] * SELL_SHARE)


def rite_price(run, key):
    base = RITE_INFO[key][2]
    if pilgrim(run) == "alchemist":
        base *= ALCHEMIST_RITES
    return price(run, base)


def recruit_price(run, kind):
    return price(run, RECRUIT_PRICE[kind])


# ---- the pieces at the start of a match

def place_armies(run, pos):
    """Your recruits on your third rank, the dark's host on its sixth (the floor decides it)."""
    for kind, name in zip(run.get("army", []), RECRUIT_SQUARES):
        pos["b"][square_named(name)] = kind
    for kind, name in zip(host(run), HOST_SQUARES):
        pos["b"][square_named(name)] = -kind
    if has(run, "grave_spade"):
        pos["b"][square_named("h7")] = 0


def host(run):
    """The pieces the dark brings on this floor."""
    return [kind for at, kind in DARK_HOST if run["floor"] >= at]


# ---- the Peddler's stall

def open_shop(run):
    run["stage"] = "shop"
    run["shop"] = {"rerolls": 0, "recruit": None, "relics": [], "rites": []}
    stock(run)


def stock(run):
    sh = run["shop"]
    rng = random.Random(f"candlemate:{run['seed']}:shop:{run['floor']}:{run['room']}:{sh['rerolls']}")
    bag = [k for k, _, often in RECRUITS for _ in range(often)]
    sh["recruit"] = rng.choice(bag)
    free = [k for k, *_ in RELICS if not has(run, k)]
    sh["relics"] = rng.sample(free, min(SHOP_RELICS, len(free)))
    sh["rites"] = [rng.choice([k for k, *_ in RITES])]


def reroll_price(run):
    return price(run, REROLL_PRICE * (1 + 0.5 * run["shop"]["rerolls"]))


def reroll(run):
    if run["stage"] != "shop" or run["gold"] < reroll_price(run):
        return False
    run["gold"] -= reroll_price(run)
    run["shop"]["rerolls"] += 1
    stock(run)
    return True


SLOTS = ["p0", "r0", "r1", "g0"]       # the stall: a recruit, two relics, a rite


def ware(run, slot):
    """What's in a slot, as (kind, key, price), or None once it's sold."""
    sh = run["shop"]
    if slot[0] == "p":
        k = sh["recruit"]
        return None if k is None else ("recruit", k, recruit_price(run, k))
    i = int(slot[1:])
    row = sh["relics"] if slot[0] == "r" else sh["rites"]
    k = row[i] if i < len(row) else None
    if k is None:
        return None
    return ("relic", k, relic_price(run, k)) if slot[0] == "r" else ("rite", k, rite_price(run, k))


def why_not(run, slot):
    """Why a ware can't be bought, in words, or "" if it can."""
    w = ware(run, slot)
    if w is None:
        return "Sold"
    kind, key, cost = w
    if run["gold"] < cost:
        return "Not enough gold"
    if kind == "recruit" and len(run["army"]) >= ARMY_MOST:
        return "Your third rank is full"
    if kind == "relic" and len(run["relics"]) >= RELIC_SLOTS:
        return "No room: sell a relic"
    if kind == "rite" and len(run["rites"]) >= RITE_SLOTS:
        return "No room for a rite"
    return ""


def buy(run, slot):
    if run["stage"] != "shop" or why_not(run, slot):
        return False
    kind, key, cost = ware(run, slot)
    run["gold"] -= cost
    sh = run["shop"]
    if kind == "recruit":
        run["army"].append(key)
        sh["recruit"] = None
    elif kind == "relic":
        run["relics"].append(key)
        sh["relics"][int(slot[1:])] = None
    else:
        run["rites"].append(key)
        sh["rites"][int(slot[1:])] = None
    return True


def sell(run, i):
    if run["stage"] not in ("shop", "camp", "path") or not 0 <= i < len(run["relics"]):
        return False
    run["gold"] += sell_price(run, run["relics"][i])
    run["relics"].pop(i)
    return True


def leave_shop(run):
    """Out of the stall: to the camp after a Warden's match, else to the next door."""
    if run["stage"] != "shop":
        return False
    run["shop"] = None
    run["stage"] = "camp" if run["room"] == 0 else "path"
    if run["stage"] == "path":
        omen_ahead(run)
    return True


# ---- the camp

def camp_rite(run):
    """The rite Reading by the fire gives: from the seed and the floor."""
    return random.Random(f"candlemate:{run['seed']}:camp:{run['floor']}").choice([k for k, *_ in RITES])


def make_camp(run, choice):
    if run["stage"] != "camp":
        return False
    if choice == "rest":
        add_dread(run, -CAMP_REST)
    elif choice == "study":
        if len(run["rites"]) >= RITE_SLOTS:
            return False
        run["rites"].append(camp_rite(run))
    elif choice == "scavenge":
        run["gold"] += CAMP_GOLD
    else:
        return False
    run["stage"] = "path"
    omen_ahead(run)
    return True


# ---- taking a move back (the Twin Candles, the Rite of Mirroring)

def remember_move(run):
    """Before each move of yours: how to put it back (and the dark's reply with it)."""
    run["undo"] = {"fen": run["fen"], "keys": len(run["keys"]), "moves": len(run["moves"]),
                   "last": run["last"], "dread": run["dread"], "taken": run["taken"], "lost": run.get("lost_here", 0),
                   "queen": run.get("queen_lost", False)}


def can_take_back(run):
    u = run.get("undo")
    return bool(u) and yours(run) and len(run["moves"]) > u["moves"]


def take_back(run):
    """Your last move and the dark's reply, undone: the board, Dread and all."""
    if not can_take_back(run):
        return False
    u = run["undo"]
    run["fen"], run["last"], run["dread"], run["taken"] = u["fen"], u["last"], u["dread"], u["taken"]
    run["lost_here"], run["queen_lost"] = u["lost"], u.get("queen", False)
    del run["keys"][u["keys"]:]
    del run["moves"][u["moves"]:]
    run["undo"] = None
    run["said"] = ["The candles gutter. Time runs back."]
    return True


def candles_ready(run):
    """The Twin Candles' take-back, unused this match and something to take back."""
    return has(run, "twin_candles") and not run.get("candles_used") and can_take_back(run)


def use_candles(run):
    if not candles_ready(run):
        return False
    run["candles_used"] = True
    return take_back(run)


def hint_ready(run):
    return has(run, "raven_quill") and not run.get("hinted") and yours(run) and bool(your_moves(run))


def hint_thought(run):
    """The Raven Quill: a good move of yours, thought a little each step as the dark's are."""
    run["hinted"] = True
    seed = f"candlemate:{run['seed']}:hint:{run['floor']}:{run['room']}:{len(run['moves'])}"
    return think(position(run), HINT_DEPTH, 0, seed, run["keys"], your_moves(run))


# ---- rites

def rite_ok(run, key):
    """Can this rite be used now?"""
    when = RITE_INFO[key][3]
    if run["stage"] == "lost":
        return False
    if when == "any":
        return run["dread"] > 0 if key == "candlemass" else True
    if not yours(run):
        return False
    b = position(run)["b"]
    if key == "burning":
        return any(b[s] in (-KNIGHT, -BISHOP) for s in SQUARES)
    if key == "raising":
        return any(b[s] == PAWN for s in SQUARES)
    if key == "waxing":
        return not run.get("waxed") and not has(run, "crows_eye")
    if key == "mirroring":
        return can_take_back(run)
    if key == "gilding":
        return not run.get("gilded")
    if key == "blooding":
        return not run.get("blooded")
    return False


def use_rite(run, i):
    if not 0 <= i < len(run["rites"]):
        return False
    key = run["rites"][i]
    if not rite_ok(run, key):
        return False
    run["rites"].pop(i)
    run["rites_used"] = run.get("rites_used", 0) + 1
    if key == "candlemass":
        add_dread(run, -CANDLEMASS)
    elif key == "alms":
        run["gold"] += ALMS
    elif key in ("burning", "raising"):
        pos = dict(position(run))
        pos["b"] = list(pos["b"])
        rng = random.Random(f"candlemate:{run['seed']}:rite:{run['floor']}:{run['room']}:{len(run['moves'])}")
        if key == "burning":
            s = rng.choice([s for s in SQUARES if pos["b"][s] in (-KNIGHT, -BISHOP)])
            pos["b"][s] = 0
        else:
            pawns = [s for s in SQUARES if pos["b"][s] == PAWN]
            far = max(rank_of(s) for s in pawns)
            s = rng.choice([s for s in pawns if rank_of(s) == far])
            pos["b"][s] = KNIGHT
        run["fen"] = to_fen(pos)
        run["keys"].append(key_of(pos))
        run["undo"] = None                  # the board changed under the move to take back
    elif key == "waxing":
        run["waxed"] = True
    elif key == "mirroring":
        take_back(run)
    elif key == "gilding":
        run["gilded"] = True
    elif key == "blooding":
        run["blooded"] = True
    return True
