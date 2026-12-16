# script: dark
# Phase 3: Dread in full. Omens on the matches ahead, the nerve breaking at full Dread (a Scar
# or Resolve that lasts the descent), and the bottom of the dark: the Lightless One on floor
# LAST_FLOOR, then the Greater Wardens of the Deep. Like the rest of the rules, all of it is
# decided from the seed and where you are, never the clock, so a reload changes nothing.
# Each rule an omen, Scar or Resolve bends asks for it where that rule is (descent script).
import random

SCAR_KEYS = [k for k, _, _ in SCARS]
RESOLVE_KEYS = [k for k, _, _ in RESOLVES]


def awake(run):
    """The relics that work here. Deathly Silence quiets the first; the Mirror Saint all of
    them (unless the Censer of Myrrh, still awake, wards her off). `has` reads from here, so
    a new relic is silenced with no code of its own."""
    rs = list(run.get("relics", ()))
    if run.get("omen") == "silence" and rs:
        rs = rs[1:]
    if warden(run) == "saint" and "myrrh_censer" not in rs:
        rs = []
    return rs


def trait(run, key):
    """Whether the descent has left this Scar or Resolve on you."""
    return key in run.get("traits", ())


# ---- omens

def omen_ahead(run):
    """Decides the omen on the match ahead as the path reaches it: never a Warden's, and only
    while Uneasy or worse, more likely the more afraid you are."""
    run["omen"] = None
    if chamber(run) == "warden":
        return
    rng = random.Random(f"candlemate:{run['seed']}:omen:{run['floor']}:{run['room']}")
    if rng.random() < OMEN_CHANCE[dread_level(run)]:
        run["omen"] = rng.choice([k for k, _, _ in OMENS])


def omen_now(run):
    """The omen on this match, unless the Censer of Myrrh wards it off."""
    o = run.get("omen")
    if o is None or has(run, "myrrh_censer"):
        return None
    return o


# ---- breaking

def dread_full(run):
    """Dread at its most. With a Scar already, the candle goes out (True). Otherwise the
    nerve breaks: a Scar, or now and then Resolve, and Dread falls back. `broke` holds what
    it left until the player has read it (the Broken screen)."""
    if run["dread"] < DREAD_MOST:
        return False
    if any(k in SCAR_KEYS for k in run["traits"]):
        run["stage"] = "lost"
        run["why"] = "dread"
        return True
    rng = random.Random(f"candlemate:{run['seed']}:break:{run['breaks']}")
    run["breaks"] += 1
    resolves = [k for k in RESOLVE_KEYS if k not in run["traits"]]
    if resolves and rng.random() < RESOLVE_CHANCE:
        k = rng.choice(resolves)
        run["dread"] = AFTER_RESOLVE
    else:
        k = rng.choice(SCAR_KEYS)
        run["dread"] = AFTER_SCAR
    run["traits"].append(k)
    run["broke"] = k
    earn(run, "broken")
    if k in RESOLVE_KEYS:
        earn(run, "resolve")
    run["undo"] = None              # no taking a move back past your nerve breaking
    return False


def read_break(run):
    if not run.get("broke"):
        return False
    run["broke"] = None
    return True


# ---- the bottom of the dark

def go_home(run):
    """Home a winner: the descent ends, won."""
    if run["stage"] != "won":
        return False
    run["stage"] = "done"
    return True


def go_deeper(run):
    """On into the Deep, where the Greater Wardens wait: the Peddler first, as after any match."""
    if run["stage"] != "won":
        return False
    open_shop(run)
    return True


def bring_up_to_date(run):
    """A save from an older Candlemate gets the fields it lacks."""
    for k, v in (("gold", START_GOLD), ("army", []), ("relics", []), ("rites", []), ("shop", None), ("paid", 0),
                 ("omen", None), ("traits", []), ("broke", None), ("breaks", 0), ("won_game", False),
                 ("pilgrim", "lamplighter"), ("earned", []), ("rites_used", 0)):
        run.setdefault(k, v)
    if "greater" not in run:
        greater = [k for k, _, _ in GREATER]
        random.Random(f"candlemate:{run['seed']}:greater").shuffle(greater)
        run["greater"] = greater
    return run
