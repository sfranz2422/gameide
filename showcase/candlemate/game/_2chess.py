# script: chess
# The whole of chess, and nothing else: the board, every legal move (castling, en passant,
# promotion), check, mate, stalemate and the draws. No drawing and no descent here, so the
# tests can count every move from a position (perft) against the known answers.
#
# The board is a "mailbox" of 120 squares: the 8 × 8 board in the middle of a 10 × 12 frame
# of OFF squares, so a knight's jump off the edge lands on OFF and is refused without any
# arithmetic about files. Square (file f, rank r) is 21 + f + 10 r; rank 0 is White's back
# rank, file 0 the a-file. A piece is a number: 1 pawn, 2 knight, 3 bishop, 4 rook, 5 queen,
# 6 king, positive for White (you) and negative for Black (the dark).
#
# A position is a dict (`pos`): the board "b", whose "turn" (1 or -1), castling rights
# "castle" (any of "KQkq"), the en passant square "ep" (0 for none), the half-move clock
# "half" and the move number "full", and both kings' squares "wk" and "bk". make() returns a
# NEW position, never changing the old one: the search tries a move and simply drops it.

OFF = 99
PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING = 1, 2, 3, 4, 5, 6
PIECE_LETTERS = {1: "P", 2: "N", 3: "B", 4: "R", 5: "Q", 6: "K"}
LETTER_PIECES = {v: k for k, v in PIECE_LETTERS.items()}
KNIGHT_JUMPS = (-21, -19, -12, -8, 8, 12, 19, 21)
DIAGONALS = (-11, -9, 9, 11)
STRAIGHTS = (-10, -1, 1, 10)
ALL_WAYS = DIAGONALS + STRAIGHTS
START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


def sq(f, r):
    return 21 + f + 10 * r


def file_of(s):
    return (s - 21) % 10


def rank_of(s):
    return (s - 21) // 10


def name_of(s):
    return "abcdefgh"[file_of(s)] + str(rank_of(s) + 1)


def square_named(n):
    return sq("abcdefgh".index(n[0]), int(n[1]) - 1)


SQUARES = [sq(f, r) for r in range(8) for f in range(8)]


# ---- positions in and out (FEN, the usual way to write one down)

def from_fen(fen):
    parts = fen.split()
    b = [OFF] * 120
    for s in SQUARES:
        b[s] = 0
    for i, row in enumerate(parts[0].split("/")):
        r, f = 7 - i, 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                p = LETTER_PIECES[ch.upper()]
                b[sq(f, r)] = p if ch.isupper() else -p
                f += 1
    pos = {"b": b, "turn": 1 if parts[1] == "w" else -1,
           "castle": "" if parts[2] == "-" else parts[2],
           "ep": 0 if parts[3] == "-" else square_named(parts[3]),
           "half": int(parts[4]) if len(parts) > 4 else 0,
           "full": int(parts[5]) if len(parts) > 5 else 1}
    pos["wk"] = b.index(KING)
    pos["bk"] = b.index(-KING)
    return pos


def to_fen(pos):
    rows = []
    b = pos["b"]
    for r in range(7, -1, -1):
        row, gap = "", 0
        for f in range(8):
            p = b[sq(f, r)]
            if p == 0:
                gap += 1
                continue
            if gap:
                row += str(gap)
                gap = 0
            ch = PIECE_LETTERS[abs(p)]
            row += ch if p > 0 else ch.lower()
        rows.append(row + (str(gap) if gap else ""))
    return " ".join(["/".join(rows), "w" if pos["turn"] == 1 else "b", pos["castle"] or "-",
                     name_of(pos["ep"]) if pos["ep"] else "-", str(pos["half"]), str(pos["full"])])


def key_of(pos):
    """What makes two positions the same one, for repetition: the board, who's to move,
    castling and en passant (FEN without its clocks)."""
    return " ".join(to_fen(pos).split()[:4])


# ---- attacks

def attacked(b, s, by):
    """Is square s attacked by a piece of side `by` (1 or -1)?"""
    # pawns: a White pawn attacks up and to the side, so it stands 9 or 11 below
    if by == 1:
        if b[s - 9] == PAWN or b[s - 11] == PAWN:
            return True
    elif b[s + 9] == -PAWN or b[s + 11] == -PAWN:
        return True
    n, k, bq, rq = KNIGHT * by, KING * by, (BISHOP * by, QUEEN * by), (ROOK * by, QUEEN * by)
    for d in KNIGHT_JUMPS:
        if b[s + d] == n:
            return True
    for d in ALL_WAYS:
        if b[s + d] == k:
            return True
    for d in DIAGONALS:
        t = s + d
        while b[t] == 0:
            t += d
        if b[t] in bq:
            return True
    for d in STRAIGHTS:
        t = s + d
        while b[t] == 0:
            t += d
        if b[t] in rq:
            return True
    return False


def in_check(pos, side=None):
    side = pos["turn"] if side is None else side
    return attacked(pos["b"], pos["wk"] if side == 1 else pos["bk"], -side)


# ---- moves: (from, to, promotion), promotion 0 or the piece a pawn becomes

def pseudo_moves(pos, captures_only=False):
    """Every move the pieces can make, before asking whether it leaves your king in check."""
    b, me = pos["b"], pos["turn"]
    out = []
    up = 10 * me
    last = 7 if me == 1 else 0              # the rank a pawn promotes on
    start = 1 if me == 1 else 6             # the rank a pawn may move two from
    for s in SQUARES:
        p = b[s] * me
        if p <= 0:
            continue
        if p == PAWN:
            t = s + up
            if not captures_only or rank_of(t) == last:
                if b[t] == 0:
                    if rank_of(t) == last:
                        for q in (QUEEN, KNIGHT, ROOK, BISHOP):
                            out.append((s, t, q))
                    else:
                        out.append((s, t, 0))
                        if rank_of(s) == start and b[t + up] == 0:
                            out.append((s, t + up, 0))
            for t in (s + up - 1, s + up + 1):
                v = b[t]
                if v != OFF and (v * me < 0 or t == pos["ep"]):
                    if rank_of(t) == last:
                        for q in (QUEEN, KNIGHT, ROOK, BISHOP):
                            out.append((s, t, q))
                    else:
                        out.append((s, t, 0))
        elif p == KNIGHT or p == KING:
            for d in (KNIGHT_JUMPS if p == KNIGHT else ALL_WAYS):
                t = s + d
                v = b[t]
                if v != OFF and v * me <= 0 and (v != 0 or not captures_only):
                    out.append((s, t, 0))
        else:
            ways = DIAGONALS if p == BISHOP else (STRAIGHTS if p == ROOK else ALL_WAYS)
            for d in ways:
                t = s + d
                while True:
                    v = b[t]
                    if v == OFF or v * me > 0:
                        break
                    if v != 0:
                        out.append((s, t, 0))
                        break
                    if not captures_only:
                        out.append((s, t, 0))
                    t += d
    if not captures_only:
        out += castling_moves(pos)
    return out


def castling_moves(pos):
    b, me, rights = pos["b"], pos["turn"], pos["castle"]
    out = []
    r = 0 if me == 1 else 7
    short, long_ = ("K", "Q") if me == 1 else ("k", "q")
    e = sq(4, r)
    if b[e] != KING * me or attacked(b, e, -me):
        return out
    if short in rights and b[sq(5, r)] == 0 and b[sq(6, r)] == 0 and b[sq(7, r)] == ROOK * me \
            and not attacked(b, sq(5, r), -me) and not attacked(b, sq(6, r), -me):
        out.append((e, sq(6, r), 0))
    if long_ in rights and b[sq(3, r)] == 0 and b[sq(2, r)] == 0 and b[sq(1, r)] == 0 and b[sq(0, r)] == ROOK * me \
            and not attacked(b, sq(3, r), -me) and not attacked(b, sq(2, r), -me):
        out.append((e, sq(2, r), 0))
    return out


_ROOK_HOMES = {sq(0, 0): "Q", sq(7, 0): "K", sq(0, 7): "q", sq(7, 7): "k"}


def make(pos, m):
    """The position after move m (a new dict: `pos` is left as it was)."""
    s, t, q = m
    b = pos["b"][:]
    me = pos["turn"]
    p = b[s]
    took = b[t]
    castle = pos["castle"]
    ep = 0
    half = pos["half"] + 1
    wk, bk = pos["wk"], pos["bk"]
    b[t] = p
    b[s] = 0
    if abs(p) == PAWN:
        half = 0
        if t == pos["ep"] and took == 0:          # en passant: the pawn taken is beside, not on t
            b[t - 10 * me] = 0
            took = -PAWN * me
        elif abs(t - s) == 20:
            ep = (s + t) // 2
        if q:
            b[t] = q * me
    elif abs(p) == KING:
        if me == 1:
            wk = t
            castle = castle.replace("K", "").replace("Q", "")
        else:
            bk = t
            castle = castle.replace("k", "").replace("q", "")
        if t - s == 2:                              # castling short: the rook comes round
            b[t - 1], b[t + 1] = b[t + 1], 0
        elif s - t == 2:
            b[t + 1], b[t - 2] = b[t - 2], 0
    if took:
        half = 0
    if castle:
        for home in (s, t):
            if home in _ROOK_HOMES:
                castle = castle.replace(_ROOK_HOMES[home], "")
    return {"b": b, "turn": -me, "castle": castle, "ep": ep, "half": half,
            "full": pos["full"] + (1 if me == -1 else 0), "wk": wk, "bk": bk}


def legal_moves(pos):
    me = pos["turn"]
    out = []
    for m in pseudo_moves(pos):
        after = make(pos, m)
        if not attacked(after["b"], after["wk"] if me == 1 else after["bk"], -me):
            out.append(m)
    return out


def legal_captures(pos):
    """Captures (and promotions) only, still legal: the quiet end of the search."""
    me = pos["turn"]
    out = []
    for m in pseudo_moves(pos, True):
        after = make(pos, m)
        if not attacked(after["b"], after["wk"] if me == 1 else after["bk"], -me):
            out.append(m)
    return out


def perft(pos, depth):
    """How many positions `depth` moves on: the standard test of a move generator."""
    if depth == 0:
        return 1
    if depth == 1:
        return len(legal_moves(pos))
    return sum(perft(make(pos, m), depth - 1) for m in legal_moves(pos))


# ---- moves written down

def move_name(m):
    """e2e4, e7e8q: a move as the save keeps it."""
    s, t, q = m
    return name_of(s) + name_of(t) + (PIECE_LETTERS[q].lower() if q else "")


def move_named(pos, name):
    """The legal move with this name in pos, or None."""
    for m in legal_moves(pos):
        if move_name(m) == name:
            return m
    return None


def san(pos, m, legal=None):
    """The move as a player writes it: Nf3, exd5, O-O, e8=Q+, Qxf7#."""
    s, t, q = m
    b = pos["b"]
    p = abs(b[s])
    if p == KING and abs(t - s) == 2:
        words = "O-O" if t > s else "O-O-O"
    else:
        took = b[t] != 0 or (p == PAWN and t == pos["ep"])
        if p == PAWN:
            words = ("abcdefgh"[file_of(s)] + "x" if took else "") + name_of(t)
            if q:
                words += "=" + PIECE_LETTERS[q]
        else:
            legal = legal_moves(pos) if legal is None else legal
            twins = [o for o in legal if o[1] == t and o[0] != s and abs(b[o[0]]) == p]
            tell = ""
            if twins:
                if all(file_of(o[0]) != file_of(s) for o in twins):
                    tell = "abcdefgh"[file_of(s)]
                elif all(rank_of(o[0]) != rank_of(s) for o in twins):
                    tell = str(rank_of(s) + 1)
                else:
                    tell = name_of(s)
            words = PIECE_LETTERS[p] + tell + ("x" if took else "") + name_of(t)
    after = make(pos, m)
    if in_check(after):
        words += "#" if not legal_moves(after) else "+"
    return words


# ---- how a game ends

def material_left(pos):
    return [(s, pos["b"][s]) for s in SQUARES if pos["b"][s] not in (0, KING, -KING)]


def insufficient(pos):
    """Neither side can ever mate: kings alone, or a single knight or bishop with them."""
    left = material_left(pos)
    return not left or (len(left) == 1 and abs(left[0][1]) in (KNIGHT, BISHOP))


def outcome(pos, keys):
    """How the game stands: None while it goes on, else (result, why): result 1 White
    won, -1 Black won, 0 drawn. `keys` are the positions so far, for repetition."""
    if not legal_moves(pos):
        if in_check(pos):
            return (-pos["turn"], "checkmate")
        return (0, "stalemate")
    if pos["half"] >= 100:
        return (0, "fifty moves")
    if keys.count(key_of(pos)) >= 3:
        return (0, "repetition")
    if insufficient(pos):
        return (0, "too little left to mate")
    return None
