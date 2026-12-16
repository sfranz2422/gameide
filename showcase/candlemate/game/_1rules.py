# script: rules
# Every number in Candlemate is here. The rules of chess are the chess script; the dark's
# side of the board is the mind script; the descent is the descent script. The screens only
# show what those decide.
#
# Candlemate is Gloomwick's dark played at chess. A descent: each FLOOR has three matches,
# the Hall, the Crypt and the Warden's, each a whole game of chess against the dark (you are
# White, and move first). Win, and you go on down a little braver; lose or draw, and Dread
# rises, but you go on. The descent ends when Dread reaches DREAD_MOST. The board is the
# deepest floor reached.

VIEW_W, VIEW_H = 1024, 576
FPS = 60

# ---- a floor
CHAMBERS = ["hall", "crypt", "warden"]
CHAMBER_NAMES = {"hall": "The Hall", "crypt": "The Crypt", "warden": "The Warden"}

# ---- how the dark plays: (how many moves ahead it looks, how much noise in its judgement,
# in hundredths of a pawn). One row a floor, one pair a chamber; past the list's end, the
# last row. Depth 1 still sees a piece left hanging (its quiet search counts every capture);
# noise is what makes the early ones miss a better move for a merely good one.
MINDS = [
    # hall       crypt      warden
    [(1, 300), (1, 200), (2, 160)],     # floor 1: a novice wins most of these
    [(1, 140), (2, 130), (2, 90)],      # floor 2
    [(2, 110), (2, 80), (2, 50)],       # floor 3
    [(2, 70), (2, 45), (3, 60)],        # floor 4
    [(2, 45), (3, 50), (3, 30)],        # floor 5
    [(3, 40), (3, 25), (3, 10)],        # floor 6 and deeper
]

# ---- Dread: 0 to DREAD_MOST. It rises as the dark presses in and falls when you hold
# your own. At each step of DREAD_LEVELS something gets worse.
DREAD_MOST = 100
DREAD_LEVELS = [
    # (from, name, what it does)
    (0,  "Steady",  "Nothing troubles you yet."),
    (25, "Uneasy",  "The dark closes in. Nothing more, yet."),
    (50, "Fearful", "A fog hides the dark's pieces your own can't see."),
    (75, "Haunted", "One of your pieces won't obey you each move."),
]
DREAD_CHAMBER = 3           # every match sat down to: the dark presses in
DREAD_WARDEN = 6            # sitting down to a Warden's, on top of that
DREAD_TAKEN = {1: 1, 2: 3, 3: 3, 4: 4, 5: 8}       # a piece of yours taken (pawn, knight, bishop, rook, queen)
DREAD_TAKE = {1: 0, 2: -1, 3: -1, 4: -2, 5: -4}    # a piece of theirs taken: courage
DREAD_CHECKED = 2           # the dark puts your King in check
DREAD_RESULT = {"won": -5, "drawn": 15, "lost": 35}
DREAD_WARDEN_BEATEN = -15   # a Warden beaten: a breath of air on the stairs down

# Fearful: you see a square of the dark's only if one of your pieces could move to it or
# take on it, or it is next to one of yours; the dark's last move and a piece checking you
# always show.

# The dark gives up a game it can't save (you still win it): when it's this far behind in its
# own judgement, after this many moves. A student shouldn't have to hunt a bare king for
# twenty minutes to finish a won game.
YIELD_BEHIND = 900
YIELD_AFTER = 20
THINK_STEPS = 6             # chunks of thought a step (each THINK_CHUNK positions)
THINK_LEAST = 24            # steps the dark seems to think, at least: an instant reply felt like a machine

# ---- Wardens: the third match of each floor is a Warden's, with a curse for that match
# only. Their pictures and names are Gloomwick's; their curses are chess's. Each descent
# meets them in an order of its own (from its seed), every one before any comes again.
WARDENS = [
    # (key, name, the curse in words)
    ("abbess",  "The Ashen Abbess",  "You begin without your Bishops."),
    ("hound",   "The Gaunt Hound",   "The Warden's outermost pawns are Knights."),
    ("king",    "The Hollow King",   "You can't castle, and the Warden looks a move deeper."),
    ("bell",    "The Bellwarden",    "Every 8 moves of yours, the bell tolls: Dread +4."),
    ("choir",   "The Weeping Choir", "Your pawns can only become Knights."),
    ("lantern", "The Pale Lantern",  "Every piece of yours taken adds 3 more Dread."),
    ("mire",    "The Mire King",     "Your pawns can't move two squares from the start."),
]
WARDEN_NAMES = {k: n for k, n, _ in WARDENS}
WARDEN_CURSES = {k: c for k, _, c in WARDENS}
BELL_EVERY = 8
BELL_DREAD = 4
LANTERN_DREAD = 3


def dread_level(run):
    """0 Steady, 1 Uneasy, 2 Fearful, 3 Haunted."""
    lvl = 0
    for i, (at, _, _) in enumerate(DREAD_LEVELS):
        if run["dread"] >= at:
            lvl = i
    return lvl
