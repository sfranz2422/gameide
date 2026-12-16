# script: duel
# Duels: two students in a room, one game of chess with Dread for both. Each game sends only
# its own moves (dueling script); this is the rule that turns both lists into the one game.
# Everything here is worked out from the moves and the duel's seed alone, so both players'
# games agree on every square, every Dread and every piece that won't obey, and a move a
# changed game sends that the rules don't allow is simply never played.
import random

_replays = {}


def interleave(white, black):
    """The game's moves in order: as much of both lists as can be one game (a list sent with
    a move too many loses its extras, never the other player's moves)."""
    white, black = white[:len(black) + 1], black[:len(white)]
    out = []
    for i, w in enumerate(white):
        out.append(w)
        if i < len(black):
            out.append(black[i])
    return out


def replay(white, black, seed):
    """The game so far: position, repetitions, moves as written, both Dreads, the last move,
    and how it ended (None while it goes on). Stops at the first move that isn't allowed
    (`bad`: its index)."""
    key = (tuple(white), tuple(black), seed)
    got = _replays.get(key)
    if got is not None:
        return got
    if len(_replays) > 32:
        _replays.clear()
    pos = from_fen(START_FEN)
    g = {"pos": pos, "keys": [key_of(pos)], "san": [], "dread": {1: DUEL_START_DREAD, -1: DUEL_START_DREAD},
         "last": None, "end": None, "bad": None, "ply": 0}
    moves = interleave(white, black)
    for i, name in enumerate(moves):
        m = allowed_move(g, name, seed)
        if m is None:
            g["bad"] = i
            break
        play_duel(g, m)
        if g["end"]:
            break
    _replays[key] = g
    return g


def allowed_move(g, name, seed):
    """The move with this name if the side to move may make it now (legal, and not the piece
    that won't obey)."""
    u = duel_unruly(g, seed)
    for m in legal_moves(g["pos"]):
        if move_name(m) == name and m[0] != u:
            return m
    return None


def duel_moves(g, seed):
    """Every move the side to move may make now."""
    u = duel_unruly(g, seed)
    return [m for m in legal_moves(g["pos"]) if m[0] != u]


def play_duel(g, m):
    pos = g["pos"]
    me = pos["turn"]
    s, t, q = m
    took = pos["b"][t]
    if abs(pos["b"][s]) == PAWN and t == pos["ep"] and took == 0:
        took = -PAWN * me
    g["san"].append(san(pos, m))
    after = make(pos, m)
    g["pos"] = after
    g["keys"].append(key_of(after))
    g["last"] = [s, t]
    g["ply"] += 1
    d = g["dread"]
    if took:
        d[me] = max(0, d[me] + DUEL_TAKE[abs(took)])
        d[-me] = min(DREAD_MOST, d[-me] + DUEL_TAKEN[abs(took)])
    if in_check(after):
        d[-me] = min(DREAD_MOST, d[-me] + DUEL_CHECKED)
    for side in (-me, me):
        if d[side] >= DREAD_MOST:
            g["end"] = (-side, "dread")
            return
    end = outcome(after, g["keys"])
    if end:
        g["end"] = end


def duel_level(g, side):
    """0 Steady … 3 Haunted, for one side's Dread."""
    lvl = 0
    for i, (at, _, _) in enumerate(DREAD_LEVELS):
        if g["dread"][side] >= at:
            lvl = i
    return lvl


def duel_unruly(g, seed):
    """Haunted: the piece of the side to move that won't obey (never the King, never its only
    move), chosen from the duel's seed and the move number."""
    pos = g["pos"]
    side = pos["turn"]
    if g["end"] or duel_level(g, side) < 3:
        return None
    legal = legal_moves(pos)
    movers = sorted({m[0] for m in legal if abs(pos["b"][m[0]]) != KING})
    king_can = any(abs(pos["b"][m[0]]) == KING for m in legal)
    if not movers or (len(movers) == 1 and not king_can):
        return None
    return random.Random(f"{seed}:unruly:{g['ply']}").choice(movers)


def attacks(b, s, k):
    """Does the piece on s attack square k on board b (either side's)?"""
    side = 1 if b[s] > 0 else -1
    p = abs(b[s])
    if p == PAWN:
        return k in (s + 9 * side, s + 11 * side)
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


def duel_sight(g, side):
    """The squares `side` can see through the fog: its own pieces and next to them, where any
    of them could move or take, the last move, and any piece giving its King check."""
    pos = g["pos"]
    b = pos["b"]
    mine = dict(pos)
    mine["turn"] = side
    out = set()
    for s in SQUARES:
        if b[s] * side > 0:
            out.add(s)
            for d in ALL_WAYS:
                out.add(s + d)
            if abs(b[s]) == PAWN:
                out.add(s + 9 * side)
                out.add(s + 11 * side)
    for m in pseudo_moves(mine):
        out.add(m[1])
    if g["last"]:
        out.add(g["last"][1])
    k = pos["wk"] if side == 1 else pos["bk"]
    for s in SQUARES:
        if b[s] * side < 0 and attacks(b, s, k):
            out.add(s)
    return out


def duel_fogged(g, side):
    return not g["end"] and duel_level(g, side) >= 2
