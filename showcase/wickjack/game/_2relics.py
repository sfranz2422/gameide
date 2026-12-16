# script: relics
# Phase 2: the Peddler's stall, relics, rites and the camp. What each relic does is a
# has(run, key) in the table script, where the rule it bends is; here is buying and
# selling them, using rites, and the camp. Every stock comes from the seed, where you
# are and how many fresh stocks were bought, so a reload shows the same wares.
import random


def has(run, key):
    """Whether a relic is working here: carried, and not silenced (dark script's `awake`)."""
    return key in awake(run)


def price_of(run, units):
    return max(1, int(round(max_bet(run["floor"]) * units)))


def relic_price(run, key):
    return price_of(run, RELIC_INFO[key][2])


def sell_price(run, key):
    return int(relic_price(run, key) * SELL_SHARE)


def rite_price(run, key):
    units = RITE_INFO[key][2] * (ALCHEMIST_RITES if pilgrim(run) == "alchemist" else 1)
    return price_of(run, units)


# ---- the Peddler's stall

def open_shop(run):
    run["stage"] = "shop"
    run["shop"] = {"rerolls": 0, "relics": [], "rites": []}
    stock(run)


def stock(run):
    sh = run["shop"]
    rng = random.Random(f"wickjack:{run['seed']}:shop:{run['floor']}:{run['room']}:{sh['rerolls']}")
    free = [k for k, *_ in RELICS if not has(run, k)]
    sh["relics"] = rng.sample(free, min(SHOP_RELICS, len(free)))
    sh["rites"] = rng.sample([k for k, *_ in RITES], SHOP_RITES)


def reroll_price(run):
    return price_of(run, REROLL_PRICE * (1 + 0.5 * run["shop"]["rerolls"]))


def reroll(run):
    if run["stage"] != "shop" or run["purse"] < reroll_price(run):
        return False
    run["purse"] -= reroll_price(run)
    run["shop"]["rerolls"] += 1
    stock(run)
    return True


def ware(run, slot):
    """What's in a slot ("r0", "g1"…), as (kind, key, price), or None once it's sold."""
    sh = run["shop"]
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
    kind, key, price = w
    if run["purse"] < price:
        return "Not enough gold"
    if kind == "relic" and len(run["relics"]) >= RELIC_SLOTS:
        return "No room: sell a relic"
    if kind == "rite" and len(run["rites"]) >= RITE_SLOTS:
        return "No room for a rite"
    return ""


def buy(run, slot):
    if run["stage"] != "shop" or why_not(run, slot):
        return False
    kind, key, price = ware(run, slot)
    run["purse"] -= price
    (run["relics"] if kind == "relic" else run["rites"]).append(key)
    i = int(slot[1:])
    (run["shop"]["relics"] if slot[0] == "r" else run["shop"]["rites"])[i] = None
    return True


def sell(run, i):
    if run["stage"] not in ("shop", "camp", "path") or not 0 <= i < len(run["relics"]):
        return False
    run["purse"] += sell_price(run, run["relics"][i])
    run["relics"].pop(i)
    return True


def leave_shop(run):
    """Out of the stall: to the camp after a Warden's table, else to the next door. Only now
    is a purse too light for the next table the end: a relic sold can still save you."""
    if run["stage"] != "shop":
        return False
    run["shop"] = None
    run["stage"] = "camp" if run["after_warden"] else "path"
    if run["stage"] == "path":
        omen_ahead(run)
        if run["purse"] < min_bet(run["floor"]):
            lose(run, "broke")
    return True


# ---- the camp

def camp_rite(run):
    """The rite Reading by the fire gives: from the seed and the floor."""
    return random.Random(f"wickjack:{run['seed']}:camp:{run['floor']}").choice([k for k, *_ in RITES])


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
        run["purse"] += price_of(run, CAMP_GOLD)
    else:
        return False
    run["stage"] = "path"
    omen_ahead(run)
    if run["purse"] < min_bet(run["floor"]):
        lose(run, "broke")
    return True


# ---- rites

def rite_ok(run, key):
    """Can this rite be used now?"""
    when = RITE_INFO[key][3]
    if when == "any":
        if key == "candlemass":
            return run["dread"] > 0 and run["stage"] != "lost"
        return run["stage"] != "lost"
    h = hand_now(run)
    if h is None or h["done"]:
        return False
    mine = h["cards"]
    if key in ("burning", "raising", "blooding"):
        return len(mine) >= 1
    if key == "waxing":
        return any(i in run["hidden"] for i in mine)
    if key == "mirroring":
        return not run.get("mirror")
    if key == "gilding":
        return not h.get("gilded")
    return False


def use_rite(run, i):
    if not 0 <= i < len(run["rites"]):
        return False
    key = run["rites"][i]
    if not rite_ok(run, key):
        return False
    run["rites"].pop(i)
    run["rites_used"] = run.get("rites_used", 0) + 1
    h = hand_now(run)
    if key == "candlemass":
        add_dread(run, -CANDLEMASS)
    elif key == "alms":
        run["purse"] += price_of(run, ALMS)
    elif key == "burning":
        gone = h["cards"].pop()
        if gone in run["hidden"]:
            run["hidden"].remove(gone)
        if not h["cards"]:
            your_draw(run, h)
    elif key == "raising":
        c = h["cards"][-1]
        old = card(run, c)
        if old["rank"] < 14:
            # a card's rank changes for good: the deck keeps the raised card
            old["rank"] += 1
    elif key == "waxing":
        run["hidden"] = [c for c in run["hidden"] if c not in h["cards"]]
    elif key == "mirroring":
        run["mirror"] = True
    elif key == "gilding":
        h["gilded"] = True
    elif key == "blooding":
        old = h["cards"].pop()
        if old in run["hidden"]:
            run["hidden"].remove(old)
        your_draw(run, h)
    # A rite can take a hand to 21 or past it: then it's done, as a hit would be.
    if h is not None and not h["done"] and total(run, h["cards"])[0] >= 21:
        h["done"] = True
        move_on(run)
    return True
