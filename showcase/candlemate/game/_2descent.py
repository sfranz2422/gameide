# script: descent
# A descent through the dark, one match at a time: setting up a match (and a Warden's curse),
# playing a move for either side, Dread, the fog, the piece that won't obey, and how a match
# ends. The whole descent is one dict, `run`, saved after every move (acts.keep): the match
# is kept as the position now (FEN) and every position so far (for repetition), so a reload
# carries on from the very move. Everything chosen by chance comes from the descent's seed and
# where you are, never the clock, so a reload can't change it.
import random


def new_run(seed):
    order = [k for k, _, _ in WARDENS]
    random.Random(f"candlemate:{seed}:wardens").shuffle(order)
    greater = [k for k, _, _ in GREATER]
    random.Random(f"candlemate:{seed}:greater").shuffle(greater)
    run = {
        "seed": seed, "floor": 1, "room": 0, "wardens": order, "stage": "path", "dread": 0,
        "fen": START_FEN, "keys": [], "moves": [], "last": None, "said": [],
        "result": None, "why": "", "cleared": None,
        "won_matches": 0, "lost_matches": 0, "drawn_matches": 0, "taken": 0,
        "gold": START_GOLD, "army": [], "relics": [], "rites": [], "shop": None, "paid": 0,
        # phase 3: the omen ahead, Scars and Resolve, the Greater Wardens' order, the bottom reached
        "omen": None, "traits": [], "broke": None, "breaks": 0, "greater": greater, "won_game": False,
        # phase 4: who went down, awards earned on this descent, rites used
        "pilgrim": "lamplighter", "earned": [], "rites_used": 0,
    }
    reached(run)
    return run


def reached(run):
    """The board is the deepest floor reached: told as each floor is entered."""
    high_score(run["floor"])


# ---- where you are

def chamber(run):
    return CHAMBERS[run["room"]]


def warden(run):
    """The Warden of this match, or None."""
    if chamber(run) != "warden":
        return None
    if run["floor"] == LAST_FLOOR:
        return "lightless"
    if run["floor"] > LAST_FLOOR:
        return run["greater"][(run["floor"] - LAST_FLOOR - 1) % len(run["greater"])]
    return run["wardens"][(run["floor"] - 1) % len(run["wardens"])]


def curse(run):
    """The Warden's curse on this match (the Censer of Myrrh wards it off)."""
    w = warden(run)
    return None if w is None or has(run, "myrrh_censer") else w


def mind_of(run):
    """How the dark plays this match: (depth, noise)."""
    row = MINDS[min(run["floor"], len(MINDS)) - 1]
    depth, noise = row[run["room"]]
    if curse(run) == "king":
        depth += 1
    if omen_now(run) == "draught":
        depth += 1
    if run.get("blooded"):                  # the Rite of Blooding: careless for the rest of the match
        depth, noise = max(1, depth - 1), noise + BLOODING_NOISE
    return depth, noise


# ---- Dread

def add_dread(run, n):
    run["dread"] = max(0, min(DREAD_MOST, run["dread"] + n))


# ---- the position (parsed once per FEN: the screens ask many times a step)

_parsed = {}


def position(run):
    fen = run["fen"]
    p = _parsed.get(fen)
    if p is None:
        if len(_parsed) > 64:
            _parsed.clear()
        p = _parsed[fen] = from_fen(fen)
    return p


def yours(run):
    """Is it your move (White's)?"""
    return run["stage"] == "play" and position(run)["turn"] == 1


# ---- a match

def sit(run):
    """Sit down to the match ahead: Dread rises, the pieces are set (as a curse says)."""
    pos = from_fen(START_FEN)
    place_armies(run, pos)
    c = curse(run)
    if c == "abbess":                       # no Bishops of yours, recruits too
        for s in SQUARES:
            if pos["b"][s] == BISHOP:
                pos["b"][s] = 0
    elif c == "hound":                      # the Warden's a- and h-pawns are Knights
        pos["b"][sq(0, 6)] = pos["b"][sq(7, 6)] = -KNIGHT
    elif c == "king":                       # you can't castle
        pos["castle"] = "kq"
    elif c == "bride":                      # your Queen stays away (a recruit Queen still comes)
        if pos["b"][sq(3, 0)] == QUEEN:
            pos["b"][sq(3, 0)] = 0
    elif c == "twins":                      # the Warden's b- and g-pawns are Knights
        pos["b"][sq(1, 6)] = pos["b"][sq(6, 6)] = -KNIGHT
    if trait(run, "paranoid"):
        pos["castle"] = pos["castle"].replace("K", "").replace("Q", "")
    if omen_now(run) == "rats":             # your a- and h-pawns gnawed away
        for f in (0, 7):
            if pos["b"][sq(f, 1)] == PAWN:
                pos["b"][sq(f, 1)] = 0
    run["fen"] = to_fen(pos)
    run["keys"] = [key_of(pos)]
    run["moves"], run["last"], run["said"] = [], None, []
    run["result"], run["why"] = None, ""
    run["stage"] = "play"
    run["paid"], run["lost_here"], run["undo"], run["queen_lost"] = 0, 0, None, False
    for once in ("hinted", "candles_used", "gilded", "blooded", "waxed"):
        run[once] = False
    # how the dark judges the board as it begins: it yields only when far behind THAT (your
    # recruits would otherwise have it yielding a level game)
    pos["turn"] = -1
    run["even"] = evaluate(pos)
    if not has(run, "saints_ash"):
        add_dread(run, DREAD_CHAMBER + (DREAD_WARDEN if warden(run) else 0)
                  - (PENITENT_CALM if pilgrim(run) == "penitent" else 0))
    if trait(run, "hopeless"):
        add_dread(run, HOPELESS)
    dread_ended(run)


_asked = {}


def _remember(kind, run, work):
    """The screens ask for your moves and the unruly piece every step: worked out once for
    each position (and Dread level, and curse), as the move generator is too slow for that."""
    key = (kind, run["fen"], len(run["moves"]), dread_level(run), run["stage"], curse(run), run["seed"],
           tuple(run.get("relics", ())), run.get("omen"), tuple(run.get("traits", ())))
    if key not in _asked:
        if len(_asked) > 128:
            _asked.clear()
        _asked[key] = work()
    return _asked[key]


def your_moves(run):
    """Your legal moves now, as a curse or Dread allows."""
    return _remember("moves", run, lambda: _your_moves(run))


def _your_moves(run):
    if not yours(run):
        return []
    pos = position(run)
    moves = legal_moves(pos)
    c = curse(run)
    if c == "choir":
        moves = [m for m in moves if m[2] in (0, KNIGHT)]
    elif c == "mire":
        moves = [m for m in moves if not (abs(pos["b"][m[0]]) == PAWN and abs(m[1] - m[0]) == 20)]
    elif c == "worm":                       # a pawn that changes file is taking
        moves = [m for m in moves if not (abs(pos["b"][m[0]]) == PAWN and file_of(m[0]) != file_of(m[1]))]
    u = unruly(run)
    if u is not None:
        moves = [m for m in moves if m[0] != u]
    return moves


def unruly(run):
    """Haunted: the piece of yours that won't obey this move (never your King, and only
    while another piece can still move). Chosen from the seed and the move number."""
    return _remember("unruly", run, lambda: _unruly(run))


def _unruly(run):
    if dread_level(run) < 3 or not yours(run) or trait(run, "steadfast"):
        return None
    pos = position(run)
    legal = legal_moves(pos)
    movers = sorted({m[0] for m in legal if abs(pos["b"][m[0]]) != KING})
    if has(run, "bone_lantern"):           # the Queen and Rooks always obey
        movers = [s for s in movers if abs(pos["b"][s]) not in (QUEEN, ROOK)]
    king_can = any(abs(pos["b"][m[0]]) == KING for m in legal)
    if not movers or (len(movers) == 1 and not king_can):     # it would leave you no move at all
        return None
    rng = random.Random(f"candlemate:{run['seed']}:unruly:{run['floor']}:{run['room']}:{len(run['moves'])}")
    return rng.choice(movers)


def can_play(run, m):
    return m in your_moves(run)


def play(run, m):
    """A move made, yours or the dark's: the board, Dread, and whether the game is over."""
    pos = position(run)
    me = pos["turn"]
    s, t, q = m
    took = pos["b"][t]
    if abs(pos["b"][s]) == PAWN and t == pos["ep"] and took == 0:
        took = -PAWN * me
    words = san(pos, m)
    if me == 1:
        got = move_award(pos, m)
        if got:
            earn(run, got)
    after = make(pos, m)
    run["fen"] = to_fen(after)
    run["keys"].append(key_of(after))
    run["moves"].append(words)
    run["last"] = [s, t]
    run["said"] = []
    if took:
        kind = abs(took)
        if me == 1:
            add_dread(run, DREAD_TAKE[kind])
            run["taken"] += 1
            if has(run, "tooth_rosary"):
                add_dread(run, -ROSARY_CALM)
            if kind == QUEEN and has(run, "blood_chalice"):
                add_dread(run, -CHALICE_CALM)
        else:
            run["lost_here"] = run.get("lost_here", 0) + 1
            if kind == QUEEN:
                run["queen_lost"] = True
            if not (run["lost_here"] == 1 and has(run, "severed_hand")):
                add_dread(run, DREAD_TAKEN[kind] + (LANTERN_DREAD if curse(run) == "lantern" else 0)
                          + (ROT_DREAD if omen_now(run) == "rot" else 0) + (SHAKING if trait(run, "shaking") else 0))
            if curse(run) == "tithe":
                run["gold"] = max(0, run["gold"] - TITHE_GOLD)
    if me == -1 and in_check(after) and not has(run, "black_mirror"):
        add_dread(run, DREAD_CHECKED)
    if me == 1 and curse(run) == "bell" and (len(run["moves"]) + 1) // 2 % BELL_EVERY == 0:
        add_dread(run, BELL_DREAD)
        run["said"].append("The bell tolls.")
    if me == 1 and curse(run) == "lightless" and (len(run["moves"]) + 1) // 2 % LIGHTLESS_EVERY == 0:
        add_dread(run, LIGHTLESS_DREAD)
        run["said"].append("The dark deepens.")
    if dread_ended(run):
        return
    end = outcome(after, run["keys"])
    if end:
        result, why = end
        finish_match(run, "won" if result == 1 else ("lost" if result == -1 else "drawn"), why)
    elif me == -1 and omen_now(run) == "gutter" and (len(run["moves"]) + 1) // 2 >= GUTTER_MOVES:
        finish_match(run, "drawn", "the light gutters out")


def your_move(run, m):
    """You move: refused (False) if it isn't one you may make now."""
    if not can_play(run, m):
        return False
    remember_move(run)
    play(run, m)
    return True


def the_dark_yields(run):
    """Before it thinks: a game it can't save, it gives up (you win)."""
    pos = position(run)
    behind, after = (HOOD_BEHIND, HOOD_AFTER) if has(run, "headsman_hood") else (YIELD_BEHIND, YIELD_AFTER)
    if len(run["moves"]) // 2 >= after and evaluate(pos) - run.get("even", 0) <= -behind:
        finish_match(run, "won", "the dark yields")
        return True
    return False


def dark_thought(run):
    """The dark's move, as a thought to run a little at a time (mind script)."""
    depth, noise = mind_of(run)
    seed = f"candlemate:{run['seed']}:think:{run['floor']}:{run['room']}:{len(run['moves'])}"
    return think(position(run), depth, noise, seed, run["keys"])


def you_yield(run):
    if run["stage"] != "play":
        return False
    finish_match(run, "lost", "you yielded")
    return True


def finish_match(run, result, why):
    if result == "drawn" and has(run, "tallow_idol"):
        result = "won"
    run["stage"] = "over"
    run["result"], run["why"] = result, why
    run[f"{result}_matches"] = run.get(f"{result}_matches", 0) + 1
    dread = DREAD_RESULT[result]
    if result == "drawn" and has(run, "burial_shroud"):
        dread = 0
    elif result == "lost" and has(run, "last_rites"):
        dread -= LAST_RITES_CALM
    elif result == "won" and has(run, "fear_eater"):
        dread -= FEAR_EATER
    if result == "won" and trait(run, "fervent"):
        dread -= FERVENT
    add_dread(run, dread)
    if result == "won" and warden(run):
        add_dread(run, DREAD_WARDEN_BEATEN)
    earn_match(run, result, why)
    run["paid"] = gold_for(run, result, why)
    run["gold"] += run["paid"]
    run["undo"] = None
    dread_ended(run)


def leave_match(run):
    """On from a finished match to the next door (or the floor below)."""
    if run["stage"] != "over":
        return False
    run["cleared"] = {"result": run["result"], "why": run["why"], "chamber": chamber(run)}
    beat_lightless = run["result"] == "won" and warden(run) == "lightless" and not run["won_game"]
    run["omen"] = None
    if run["room"] == len(CHAMBERS) - 1:
        run["room"] = 0
        run["floor"] += 1
        reached(run)
    else:
        run["room"] += 1
    if beat_lightless:      # the bottom of the dark: home a winner, or on into the Deep
        earn(run, "bottom")
        run["won_game"] = True
        run["stage"] = "won"
        return True
    open_shop(run)
    return True


def dread_ended(run):
    """Dread full: the nerve breaks (a Scar or Resolve, and play goes on), or, Scarred
    already, the candle goes out and the descent ends (True). The dark script decides."""
    return dread_full(run)


# ---- what you can see: the fog (Fearful and worse)

_seen = {}


def fogged(run):
    if has(run, "crows_eye") or run.get("waxed") or trait(run, "clear") or run["stage"] != "play":
        return False
    if omen_now(run) == "shadows" or curse(run) == "lightless":
        return True
    return dread_level(run) >= (1 if trait(run, "haunted") else 2)


def seen(run):
    """The squares you can see through the fog: where any piece of yours could move or take,
    next to any piece of yours, the dark's last move, and any piece checking your King."""
    key = (run["fen"], tuple(run["last"] or ()))
    got = _seen.get(key)
    if got is not None:
        return got
    if len(_seen) > 64:
        _seen.clear()
    pos = position(run)
    b = pos["b"]
    mine = dict(pos)
    mine["turn"] = 1
    out = set()
    for s in SQUARES:
        if b[s] > 0:
            out.add(s)
            for d in ALL_WAYS:
                out.add(s + d)
            if b[s] == PAWN:
                out.add(s + 9)
                out.add(s + 11)
    for m in pseudo_moves(mine):
        out.add(m[1])
    if run["last"]:
        out.add(run["last"][1])
    k = pos["wk"]
    for s in SQUARES:
        if b[s] < 0 and attacked_by_one(b, s, k):
            out.add(s)
    _seen[key] = out
    return out


def attacked_by_one(b, s, k):
    """Does the dark's piece on s attack square k on board b?"""
    p = -b[s]
    if p == PAWN:
        return k in (s - 9, s - 11)
    if p == KNIGHT:
        return (k - s) in KNIGHT_JUMPS
    if p == KING:
        return (k - s) in ALL_WAYS
    ways = DIAGONALS if p == BISHOP else (STRAIGHTS if p == ROOK else ALL_WAYS)
    for d in ways:
        t = s + d
        while b[t] == 0:
            t += d
        if t == k:
            return True
    return False


def can_see(run, s):
    return not fogged(run) or s in seen(run)
