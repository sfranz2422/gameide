# script: pilgrims
# Phase 4: awards and pilgrims. An award is earned in the rule where it happens (`earn`,
# into the descent's `earned`) and kept across every descent by acts.keep (save "awards"),
# so one earned just before a descent ends is never lost. A pilgrim is who goes down:
# `set_out` applies what each brings to a new descent.


def earn(run, key):
    """An award earned on this descent (kept across descents as the descent is kept)."""
    run.setdefault("earned", [])
    if key not in run["earned"]:
        run["earned"].append(key)


def check_held(run):
    """Awards for what you hold, checked whenever the descent is kept."""
    if run["purse"] >= MISER:
        earn(run, "miser")
    if len(run["relics"]) >= RELIC_SLOTS:
        earn(run, "relics")
    if run.get("rites_used", 0) >= RITES_FOR_AWARD:
        earn(run, "rites")
    for floor, key in FAR_FLOORS.items():
        if run["floor"] >= floor:
            earn(run, key)


def earn_hand(run):
    """Awards from a hand just settled (settle calls this)."""
    if len(run["hands"]) >= 3:
        earn(run, "split3")
    for h in run["hands"]:
        if h["end"] == "blackjack":
            earn(run, "blackjack")
            run["table_blackjacks"] = run.get("table_blackjacks", 0) + 1
            if run["table_blackjacks"] >= THRICE:
                earn(run, "thrice")
        if h["end"] in ("won", "blackjack"):
            if h["doubled"]:
                earn(run, "double")
            if len(h["cards"]) >= CHARLIE:
                earn(run, "charlie")
        if h["end"] in ("lost", "bust", "gave up"):
            run["table_losses"] = run.get("table_losses", 0) + 1


def earn_toll(run, ch):
    """Awards from a toll won (leave_table calls this before the table is forgotten)."""
    earn(run, "chamber")
    if ch == "warden":
        earn(run, "warden")
        if run.get("table_losses", 0) == 0:
            earn(run, "spotless")
    if run["hands_left"] == 0:
        earn(run, "last")


def pilgrim_open(key, awards):
    """Is this pilgrim open, given the awards earned so far?"""
    need = PILGRIM_INFO[key][2]
    return need is None or need in awards


def pilgrim(run):
    return run.get("pilgrim", "lamplighter")


def set_out(run, key):
    """What a pilgrim brings, applied to a new descent (before its first shuffle)."""
    run["pilgrim"] = key
    if key == "gravedigger":
        for c in run["deck"]:
            if c["rank"] in GRAVEDIGGER_BURIES:
                c["gone"] = True
        run["relics"].append("grave_spade")
        run["purse"] = GRAVEDIGGER_PURSE
    elif key == "thief":
        run["relics"].append("crows_eye")
        run["purse"] = THIEF_PURSE
    elif key == "penitent":
        run["relics"].append("tooth_rosary")
        run["rites"].append("candlemass")
    elif key == "alchemist":
        run["rites"] += ["gilding", "waxing"]
    elif key == "heretic":
        run["relics"] += ["blood_chalice", "fear_eater"]
        run["traits"].append("shaking")
    run["best_purse"] = run["purse"]
    return run
