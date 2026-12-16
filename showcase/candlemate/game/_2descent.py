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
    run = {
        "seed": seed, "floor": 1, "room": 0, "wardens": order, "stage": "path", "dread": 0,
        "fen": START_FEN, "keys": [], "moves": [], "last": None, "said": [],
        "result": None, "why": "", "cleared": None,
        "won_matches": 0, "lost_matches": 0, "drawn_matches": 0, "taken": 0,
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
    return run["wardens"][(run["floor"] - 1) % len(run["wardens"])]


def curse(run):
    return warden(run)


def mind_of(run):
    """How the dark plays this match: (depth, noise)."""
    row = MINDS[min(run["floor"], len(MINDS)) - 1]
    depth, noise = row[run["room"]]
    if curse(run) == "king":
        depth += 1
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
    c = curse(run)
    if c == "abbess":                       # no Bishops of yours
        pos["b"][sq(2, 0)] = pos["b"][sq(5, 0)] = 0
    elif c == "hound":                      # the Warden's a- and h-pawns are Knights
        pos["b"][sq(0, 6)] = pos["b"][sq(7, 6)] = -KNIGHT
    elif c == "king":                       # you can't castle
        pos["castle"] = "kq"
    run["fen"] = to_fen(pos)
    run["keys"] = [key_of(pos)]
    run["moves"], run["last"], run["said"] = [], None, []
    run["result"], run["why"] = None, ""
    run["stage"] = "play"
    add_dread(run, DREAD_CHAMBER + (DREAD_WARDEN if warden(run) else 0))
    dread_ended(run)


_asked = {}


def _remember(kind, run, work):
    """The screens ask for your moves and the unruly piece every step: worked out once for
    each position (and Dread level, and curse), as the move generator is too slow for that."""
    key = (kind, run["fen"], len(run["moves"]), dread_level(run), run["stage"], curse(run), run["seed"])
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
    u = unruly(run)
    if u is not None:
        moves = [m for m in moves if m[0] != u]
    return moves


def unruly(run):
    """Haunted: the piece of yours that won't obey this move (never your King, and only
    while another piece can still move). Chosen from the seed and the move number."""
    return _remember("unruly", run, lambda: _unruly(run))


def _unruly(run):
    if dread_level(run) < 3 or not yours(run):
        return None
    pos = position(run)
    legal = legal_moves(pos)
    movers = sorted({m[0] for m in legal if abs(pos["b"][m[0]]) != KING})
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
        else:
            add_dread(run, DREAD_TAKEN[kind] + (LANTERN_DREAD if curse(run) == "lantern" else 0))
    if me == -1 and in_check(after):
        add_dread(run, DREAD_CHECKED)
    if me == 1 and curse(run) == "bell" and (len(run["moves"]) + 1) // 2 % BELL_EVERY == 0:
        add_dread(run, BELL_DREAD)
        run["said"].append("The bell tolls.")
    if dread_ended(run):
        return
    end = outcome(after, run["keys"])
    if end:
        result, why = end
        finish_match(run, "won" if result == 1 else ("lost" if result == -1 else "drawn"), why)


def your_move(run, m):
    """You move: refused (False) if it isn't one you may make now."""
    if not can_play(run, m):
        return False
    play(run, m)
    return True


def the_dark_yields(run):
    """Before it thinks: a game it can't save, it gives up (you win)."""
    pos = position(run)
    if len(run["moves"]) // 2 >= YIELD_AFTER and evaluate(pos) <= -YIELD_BEHIND:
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
    run["stage"] = "over"
    run["result"], run["why"] = result, why
    run[f"{result}_matches"] = run.get(f"{result}_matches", 0) + 1
    add_dread(run, DREAD_RESULT[result])
    if result == "won" and warden(run):
        add_dread(run, DREAD_WARDEN_BEATEN)
    dread_ended(run)


def leave_match(run):
    """On from a finished match to the next door (or the floor below)."""
    if run["stage"] != "over":
        return False
    run["cleared"] = {"result": run["result"], "why": run["why"], "chamber": chamber(run)}
    if run["room"] == len(CHAMBERS) - 1:
        run["room"] = 0
        run["floor"] += 1
        reached(run)
    else:
        run["room"] += 1
    run["stage"] = "path"
    return True


def dread_ended(run):
    """Dread full: the candle goes out and the descent ends."""
    if run["dread"] >= DREAD_MOST:
        run["stage"] = "lost"
        run["why"] = "dread"
        return True
    return False


# ---- what you can see: the fog (Fearful and worse)

_seen = {}


def fogged(run):
    return dread_level(run) >= 2 and run["stage"] == "play"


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
