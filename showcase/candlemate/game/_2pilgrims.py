# script: pilgrims
# Phase 4: awards and pilgrims. An award is earned in the rule where it happens (`earn`, into
# the descent's `earned`) and kept across every descent by acts.keep (save "awards") BEFORE a
# finished descent is forgotten, so one earned by the move that ends it is never lost. A
# pilgrim is who goes down: `set_out` applies what each brings to a new descent.


def earn(run, key):
    """An award earned on this descent (kept across descents as the descent is kept)."""
    run.setdefault("earned", [])
    if key not in run["earned"]:
        run["earned"].append(key)


def check_held(run):
    """Awards for what you hold, checked whenever the descent is kept."""
    if run["gold"] >= MISER:
        earn(run, "miser")
    if len(run["relics"]) >= COLLECTOR:
        earn(run, "relics")
    if len(run["army"]) >= ARMY_MOST:
        earn(run, "army")
    if run.get("rites_used", 0) >= RITES_FOR_AWARD:
        earn(run, "rites")
    for floor, key in FAR_FLOORS.items():
        if run["floor"] >= floor:
            earn(run, key)


def move_award(pos, m):
    """Awards from a move of yours (play calls this with the position before it)."""
    s, t, q = m
    if q == QUEEN:
        return "promote"
    if abs(pos["b"][s]) == PAWN and t == pos["ep"] and pos["b"][t] == 0:
        return "passant"
    return None


def earn_match(run, result, why):
    """Awards from a match just ended (finish_match calls this)."""
    if result != "won":
        return
    earn(run, "chamber")
    if warden(run):
        earn(run, "warden")
        if run.get("lost_here", 0) == 0:
            earn(run, "spotless")
    if why == "checkmate" and (len(run["moves"]) + 1) // 2 <= QUICK_MOVES:
        earn(run, "quick")
    if why == "the dark yields":
        earn(run, "yielded")
    if run.get("queen_lost"):
        earn(run, "queenless")


def pilgrim_open(key, awards):
    """Is this pilgrim open, given the awards earned so far?"""
    need = PILGRIM_INFO[key][2]
    return need is None or need in awards


def pilgrim(run):
    return run.get("pilgrim", "lamplighter")


def set_out(run, key):
    """What a pilgrim brings, applied to a new descent."""
    run["pilgrim"] = key
    if key == "gravedigger":
        run["relics"].append("grave_spade")
        run["army"].append(PAWN)
        run["gold"] = 0
    elif key == "thief":
        run["relics"].append("crows_eye")
        run["gold"] = 0
    elif key == "penitent":
        run["relics"].append("tooth_rosary")
        run["rites"].append("candlemass")
    elif key == "alchemist":
        run["rites"] += ["gilding", "blooding"]
    elif key == "heretic":
        run["army"] += [KNIGHT, BISHOP]
        run["relics"].append("fear_eater")
        run["traits"].append("shaking")
    return run
