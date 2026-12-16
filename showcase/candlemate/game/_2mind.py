# script: mind
# The dark's side of the board: how it chooses a move. An alpha-beta search (negamax) with a
# quiet search of captures at the end, so it doesn't stop counting halfway through an exchange.
#
# The search is a GENERATOR: it yields every THINK_CHUNK positions, and the Board object runs
# it for a few chunks a step (`think_step`). A search done in one go froze the game for
# seconds in the browser, and past two the page's watchdog stops a game it thinks has looped.
#
# Its strength is `mind_of(run)`: how deep it looks, and how much NOISE it adds to each move's
# score (a weak mind can't tell a good move from a fair one). The noise comes from the
# descent's seed and the move number, never the clock, so a reload thinks the same thought.
import random

THINK_CHUNK = 150                   # positions between yields
VALUE = {PAWN: 100, KNIGHT: 320, BISHOP: 330, ROOK: 500, QUEEN: 900, KING: 0}
MATE = 100000

# Where each piece likes to stand, from White's side (rank 8 first, as a board is drawn); Black
# reads them upside down. A common simple set (Michniewski's), so the mind develops its pieces,
# keeps its king tucked away, and pushes pawns as they near the end.
_PST = {
    PAWN: [0, 0, 0, 0, 0, 0, 0, 0,
           50, 50, 50, 50, 50, 50, 50, 50,
           10, 10, 20, 30, 30, 20, 10, 10,
           5, 5, 10, 25, 25, 10, 5, 5,
           0, 0, 0, 20, 20, 0, 0, 0,
           5, -5, -10, 0, 0, -10, -5, 5,
           5, 10, 10, -20, -20, 10, 10, 5,
           0, 0, 0, 0, 0, 0, 0, 0],
    KNIGHT: [-50, -40, -30, -30, -30, -30, -40, -50,
             -40, -20, 0, 0, 0, 0, -20, -40,
             -30, 0, 10, 15, 15, 10, 0, -30,
             -30, 5, 15, 20, 20, 15, 5, -30,
             -30, 0, 15, 20, 20, 15, 0, -30,
             -30, 5, 10, 15, 15, 10, 5, -30,
             -40, -20, 0, 5, 5, 0, -20, -40,
             -50, -40, -30, -30, -30, -30, -40, -50],
    BISHOP: [-20, -10, -10, -10, -10, -10, -10, -20,
             -10, 0, 0, 0, 0, 0, 0, -10,
             -10, 0, 5, 10, 10, 5, 0, -10,
             -10, 5, 5, 10, 10, 5, 5, -10,
             -10, 0, 10, 10, 10, 10, 0, -10,
             -10, 10, 10, 10, 10, 10, 10, -10,
             -10, 5, 0, 0, 0, 0, 5, -10,
             -20, -10, -10, -10, -10, -10, -10, -20],
    ROOK: [0, 0, 0, 0, 0, 0, 0, 0,
           5, 10, 10, 10, 10, 10, 10, 5,
           -5, 0, 0, 0, 0, 0, 0, -5,
           -5, 0, 0, 0, 0, 0, 0, -5,
           -5, 0, 0, 0, 0, 0, 0, -5,
           -5, 0, 0, 0, 0, 0, 0, -5,
           -5, 0, 0, 0, 0, 0, 0, -5,
           0, 0, 0, 5, 5, 0, 0, 0],
    QUEEN: [-20, -10, -10, -5, -5, -10, -10, -20,
            -10, 0, 0, 0, 0, 0, 0, -10,
            -10, 0, 5, 5, 5, 5, 0, -10,
            -5, 0, 5, 5, 5, 5, 0, -5,
            0, 0, 5, 5, 5, 5, 0, -5,
            -10, 5, 5, 5, 5, 5, 0, -10,
            -10, 0, 5, 0, 0, 0, 0, -10,
            -20, -10, -10, -5, -5, -10, -10, -20],
    KING: [-30, -40, -40, -50, -50, -40, -40, -30,
           -30, -40, -40, -50, -50, -40, -40, -30,
           -30, -40, -40, -50, -50, -40, -40, -30,
           -30, -40, -40, -50, -50, -40, -40, -30,
           -20, -30, -30, -40, -40, -30, -30, -20,
           -10, -20, -20, -20, -20, -20, -20, -10,
           20, 20, 0, 0, 0, 0, 20, 20,
           20, 30, 10, 0, 0, 10, 30, 20],
}
# the same, looked up by mailbox square: WHITE_AT[p][s], BLACK_AT[p][s]
WHITE_AT, BLACK_AT = {}, {}
for _p, _t in _PST.items():
    WHITE_AT[_p], BLACK_AT[_p] = [0] * 120, [0] * 120
    for _r in range(8):
        for _f in range(8):
            WHITE_AT[_p][sq(_f, _r)] = _t[(7 - _r) * 8 + _f] + VALUE[_p]
            BLACK_AT[_p][sq(_f, _r)] = _t[_r * 8 + _f] + VALUE[_p]


def evaluate(pos):
    """How good the position is for the side to move, in hundredths of a pawn."""
    b = pos["b"]
    score = 0
    for s in SQUARES:
        p = b[s]
        if p > 0:
            score += WHITE_AT[p][s]
        elif p < 0:
            score -= BLACK_AT[-p][s]
    return score * pos["turn"]


def order(pos, moves):
    """Captures first, the biggest prize for the smallest piece first; then promotions."""
    b = pos["b"]

    def worth(m):
        took = b[m[1]]
        return (VALUE.get(abs(took), 0) * 10 - VALUE[abs(b[m[0]])] // 10 if took else 0) + (800 if m[2] else 0)
    return sorted(moves, key=worth, reverse=True)


class _Count:
    n = 0


def quiet(pos, alpha, beta, count, depth=0):
    """Captures only, until the board is quiet: the score of a position nobody can win
    material in at once."""
    count.n += 1
    if count.n % THINK_CHUNK == 0:
        yield
    stand = evaluate(pos)
    if stand >= beta:
        return stand
    alpha = max(alpha, stand)
    if depth >= 6:
        return alpha
    for m in order(pos, legal_captures(pos)):
        score = -(yield from quiet(make(pos, m), -beta, -alpha, count, depth + 1))
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def search(pos, depth, alpha, beta, count, ply=1):
    count.n += 1
    if count.n % THINK_CHUNK == 0:
        yield
    if depth == 0:
        return (yield from quiet(pos, alpha, beta, count))
    moves = legal_moves(pos)
    if not moves:
        return -(MATE - ply) if in_check(pos) else 0
    best = -MATE * 2
    for m in order(pos, moves):
        score = -(yield from search(make(pos, m), depth - 1, -beta, -alpha, count, ply + 1))
        if score > best:
            best = score
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best


def think(pos, depth, noise, seed, keys=(), only=None):
    """A generator that, run to its end, returns the move chosen. Each root move is searched to
    `depth`, its score given NOISE from the seed; the best noisy score is played. A move that
    would repeat a position for the third time scores as a draw, as it would be."""
    count = _Count()
    rng = random.Random(seed)
    moves = order(pos, legal_moves(pos))
    if only is not None:                              # the moves allowed (the Raven Quill's hint)
        moves = [m for m in moves if m in only] or moves
    if len(moves) == 1:
        return moves[0]
    best, best_score = moves[0], -MATE * 3
    for m in moves:
        after = make(pos, m)
        if list(keys).count(key_of(after)) >= 2:
            score = 0
        elif not legal_moves(after):
            # mate or stalemate at once: seen at every depth (at depth 1 the search below
            # would only count material, and a weak dark walked past a mate in one)
            score = MATE if in_check(after) else 0
        else:
            score = -(yield from search(after, depth - 1, -MATE * 2, MATE * 2, count))
        if abs(score) < MATE // 2:                    # never noise a mate: even a weak mind takes one
            score += rng.gauss(0, noise) if noise else 0
        if score > best_score:
            best, best_score = m, score
    return best


def think_all(gen):
    """Run a thought to its end at once (the tests and the tuning bot)."""
    try:
        while True:
            next(gen)
    except StopIteration as done:
        return done.value
