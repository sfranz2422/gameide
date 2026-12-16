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

# ======================================================================== phase 2
# Gold, the Peddler after every match (a recruit, relics, a rite) and a camp after each
# Warden's. Relics' and rites' pictures and names are Gloomwick's; what each does is chess's.

START_GOLD = 5
GOLD_WON = {"hall": 5, "crypt": 6, "warden": 10}   # a match won pays this…
GOLD_FLOOR = 1                                      # …and this more for every floor below the first
GOLD_DRAWN = 2

# Recruits: pieces that join you for the whole descent, each standing on your third rank at the
# start of every match (in RECRUIT_SQUARES' order: off the centre, so they don't block your own
# pawns and Knights). (kind, price, how often the Peddler has one, of 10)
RECRUITS = [(1, 3, 2), (2, 9, 3), (3, 9, 3), (4, 14, 2), (5, 24, 1)]
RECRUIT_PRICE = {k: p for k, p, _ in RECRUITS}
ARMY_MOST = 4
RECRUIT_SQUARES = ["b3", "g3", "a3", "h3"]

# The dark's host grows too: from these floors it brings these pieces, on its sixth rank.
DARK_HOST = [(3, 2), (4, 3), (6, 4), (8, 5)]           # (from floor, kind)
HOST_SQUARES = ["b6", "g6", "a6", "h6"]

# ---- relics: carried for the descent. (key, name, what it does, price in gold)
RELICS = [
    ("crows_eye",     "Crow's Eye",          "The fog never falls on you.",                               12),
    ("raven_quill",   "Raven Quill",         "Once a match, the quill shows you a good move.",            10),
    ("bone_lantern",  "Bone Lantern",        "Haunted, your Queen and Rooks still obey.",                  8),
    ("lucky_coin",    "Lucky Coin",          "+3 gold for every match won.",                               8),
    ("tallow_idol",   "Tallow Idol",         "A draw counts as a win.",                                   10),
    ("twin_candles",  "Twin Candles",        "Once a match, take back a move.",                           12),
    ("severed_hand",  "Severed Hand",        "The first piece of yours taken in a match adds no Dread.",   7),
    ("beggars_cup",   "Beggar's Cup",        "A Warden beaten pays 8 more gold.",                          6),
    ("saints_ash",    "Saint's Ash",         "Sitting down to a match adds no Dread.",                     7),
    ("tooth_rosary",  "Rosary of Teeth",     "Every piece of theirs you take eases 2 more Dread.",         8),
    ("black_mirror",  "Black Mirror",        "The dark's checks add no Dread.",                            6),
    ("death_mask",    "Death Mask",          "A checkmate pays half again.",                               7),
    ("blood_chalice", "Blood Chalice",       "Taking the dark's Queen eases 10 more Dread.",               6),
    ("grave_spade",   "Gravedigger's Spade", "The dark begins every match without its h-pawn.",           12),
    ("ledger",        "Gambler's Ledger",    "The Peddler's prices are a quarter less.",                   8),
    ("last_rites",    "Last Rites",          "A lost match adds 15 less Dread.",                           9),
    ("headsman_hood", "Headsman's Hood",     "The dark yields sooner: 5 pawns behind, after 12 moves.",    7),
    ("burial_shroud", "Burial Shroud",       "A draw adds no Dread.",                                      6),
    ("fear_eater",    "Fear-Eater",          "A match won eases 6 more Dread.",                            8),
    ("myrrh_censer",  "Censer of Myrrh",     "Wardens' curses and omens don't touch you.",                16),
]
RELIC_INFO = {k: (n, w, p) for k, n, w, p in RELICS}
RELIC_SLOTS = 5
LUCKY_GOLD = 3
CUP_GOLD = 8
MASK_SHARE = 0.5
ROSARY_CALM = 2
CHALICE_CALM = 10
LAST_RITES_CALM = 15
FEAR_EATER = 6
LEDGER_SHARE = 0.75
HOOD_BEHIND = 500
HOOD_AFTER = 12
HINT_DEPTH = 2              # how far the Raven Quill looks

# ---- rites: one use each. (key, name, what it does, price, when: "match" on your move in a
# match, "any" whenever you like)
RITES = [
    ("burning",    "Burning",    "One of the dark's Knights or Bishops burns away.",       6, "match"),
    ("raising",    "Raising",    "Your most advanced pawn rises as a Knight.",             6, "match"),
    ("waxing",     "Waxing",     "The fog lifts for the rest of this match.",              4, "match"),
    ("mirroring",  "Mirroring",  "Take back your last move.",                              5, "match"),
    ("gilding",    "Gilding",    "This match pays double gold if you win it.",             4, "match"),
    ("blooding",   "Blooding",   "The dark thinks more carelessly for the rest of this match.", 5, "match"),
    ("candlemass", "Candlemass", "Dread eases by 15.",                                     5, "any"),
    ("alms",       "Alms",       "+6 gold.",                                               3, "any"),
]
RITE_INFO = {k: (n, w, p, when) for k, n, w, p, when in RITES}
RITE_SLOTS = 3
CANDLEMASS = 15
ALMS = 6
BLOODING_NOISE = 150        # Blooding: this much more noise, and a move less deep (never under 1)

# ---- the Peddler's stall, after every match
SHOP_RELICS = 2
SELL_SHARE = 0.5
REROLL_PRICE = 3            # a fresh stock; each one more this match costs half again

# ---- the camp, after each Warden's match: one of these
CAMP = [
    ("rest",     "Rest by the fire",  "Dread eases by 25"),
    ("study",    "Read by the fire",  "A rite, free"),
    ("scavenge", "Search the ruins",  "+12 gold"),
]
CAMP_REST = 25
CAMP_GOLD = 12

# ======================================================================== phase 3
# Dread in full: omens on matches ahead, breaking (Scars and Resolve), and the bottom of the
# dark. Every name and picture is Gloomwick's; what each does is chess's own.

# ---- omens: while you're Uneasy or worse, a Hall or Crypt may have one, decided as the path
# reaches it (shown at its door), from the seed. The chance by Dread level:
OMEN_CHANCE = [0, 0.35, 0.6, 0.85]
OMENS = [
    # (key, name, what it does in words)
    ("draught", "Cold Draught",     "The dark looks a move deeper here."),
    ("shadows", "Creeping Shadows", "The fog falls here, however steady you are."),
    ("rats",    "Rats",             "Rats have gnawed away your a- and h-pawns."),
    ("rot",     "Rot",              "Every piece of yours taken here adds 2 more Dread."),
    ("silence", "Deathly Silence",  "Your first relic is silent here."),
    ("gutter",  "Guttering Light",  "Win within 40 of your moves, or the match is a draw."),
]
OMEN_NAMES = {k: n for k, n, _ in OMENS}
OMEN_WORDS = {k: w for k, _, w in OMENS}
ROT_DREAD = 2
GUTTER_MOVES = 40

# ---- breaking: Dread reaching DREAD_MOST breaks your nerve instead of ending the descent.
# Usually it leaves a Scar, sometimes Resolve (RESOLVE_CHANCE), and Dread falls back. Reaching
# DREAD_MOST again with a Scar puts the candle out.
RESOLVE_CHANCE = 0.25
AFTER_SCAR = 60
AFTER_RESOLVE = 40
SCARS = [
    # (key, name, what it does): each lasts the rest of the descent
    ("paranoid", "Paranoid",     "You can't bring yourself to castle."),
    ("hopeless", "Hopeless",     "Every match you sit down to adds 4 more Dread."),
    ("shaking",  "Shaking",      "Every piece of yours taken adds 2 more Dread."),
    ("haunted",  "Haunted Eyes", "The fog falls on you from Uneasy, not Fearful."),
]
RESOLVES = [
    ("steadfast", "Steadfast",  "Every piece of yours obeys you, however afraid you are."),
    ("clear",     "Clear-eyed", "The fog never falls on you."),
    ("fervent",   "Fervent",    "A match won eases 8 more Dread."),
]
TRAIT_INFO = {k: (n, w) for k, n, w in SCARS + RESOLVES}
HOPELESS = 4
SHAKING = 2
FERVENT = 8

# ---- the bottom of the dark: floor LAST_FLOOR's Warden is the Lightless One. Beat it and
# the descent is won; you may go on into the Deep, where the Greater Wardens wait.
LAST_FLOOR = 8
LIGHTLESS = ("lightless", "The Lightless One", "The fog always falls, and every 6 moves of yours adds 3 Dread.")
GREATER = [
    ("bride",  "The Hollow Bride",    "Your Queen doesn't come to this match."),
    ("tithe",  "The Tithe Collector", "Every piece of yours taken costs 2 gold."),
    ("twins",  "The Pale Twins",      "The Warden's b- and g-pawns are Knights."),
    ("worm",   "The Grave Worm",      "Your pawns can't take."),
    ("saint",  "The Mirror Saint",    "Your relics are silent."),
]
for _k, _n, _c in [LIGHTLESS] + GREATER:
    WARDEN_NAMES[_k] = _n
    WARDEN_CURSES[_k] = _c
LIGHTLESS_EVERY = 6
LIGHTLESS_DREAD = 3
TITHE_GOLD = 2

# ======================================================================== phase 4
# Awards and pilgrims. Pictures and names are Gloomwick's; what each pilgrim brings is chess's.

# ---- awards: earned once, kept across every descent (save "awards"). Some open pilgrims.
AWARDS = [
    # (key, name, how)
    ("chamber",   "First Light",            "Win a match"),
    ("warden",    "Warden-Slayer",          "Beat a Warden"),
    ("floor3",    "Deeper Still",           "Reach floor 3"),
    ("floor5",    "Far From the Sun",       "Reach floor 5"),
    ("bottom",    "The Bottom of the Dark", "Beat the Lightless One"),
    ("deep",      "Into the Deep",          "Reach floor 10"),
    ("quick",     "Swift End",              "Checkmate within 20 moves"),
    ("promote",   "Rising",                 "Make a pawn a Queen"),
    ("passant",   "In Passing",             "Take a pawn en passant"),
    ("queenless", "Without a Queen",        "Win a match after losing your Queen"),
    ("spotless",  "Spotless",               "Beat a Warden without losing a piece"),
    ("yielded",   "It Yields",              "Make the dark give up"),
    ("army",      "Muster",                 "Have 4 recruits at once"),
    ("relics",    "Collector",              "Carry 4 relics at once"),
    ("broken",    "Broken",                 "Have your nerve break"),
    ("resolve",   "Resolute",               "Find Resolve when your nerve breaks"),
    ("rites",     "Ritualist",              "Use 5 rites in one descent"),
    ("miser",     "Miser",                  "Hold 60 gold at once"),
]
AWARD_INFO = {k: (n, w) for k, n, w in AWARDS}
QUICK_MOVES = 20
COLLECTOR = 4
MISER = 60
RITES_FOR_AWARD = 5
FAR_FLOORS = {3: "floor3", 5: "floor5", 10: "deep"}

# ---- pilgrims: who goes down. (key, name, what they bring, the award that opens them)
PILGRIMS = [
    ("lamplighter", "The Lamplighter", "Five gold, an ordinary army and a steady hand.", None),
    ("gravedigger", "The Gravedigger", "Starts with the Gravedigger's Spade and a recruit pawn, but no gold.", "floor3"),
    ("thief",       "The Thief",       "Starts with the Crow's Eye: the fog never falls. But no gold.", "miser"),
    ("penitent",    "The Penitent",    "Starts with the Rosary of Teeth and a Candlemass rite. Sitting down adds 2 less Dread.", "broken"),
    ("alchemist",   "The Alchemist",   "Starts with Gilding and Blooding rites. The Peddler's rites cost a third less.", "rites"),
    ("heretic",     "The Heretic",     "Starts with a recruit Knight and Bishop and the Fear-Eater, and bears the Shaking scar.", "bottom"),
]
PILGRIM_INFO = {k: (n, w, a) for k, n, w, a in PILGRIMS}
PENITENT_CALM = 2
ALCHEMIST_RITES = 2 / 3     # what a rite costs the Alchemist, of its price

# ======================================================================== duels
# Two students in a room play each other (the teacher's ask, 2026-12-16). Each has a Dread
# candle of their own, worked out from the moves alone so both games agree: Fearful, a fog
# hides the other's pieces your own can't see; Haunted, one piece of yours won't obey; full,
# you lose. A chess clock each, running only on your move while your opponent is here.
DUEL_CLOCK = 10 * 60        # seconds each
DUEL_START_DREAD = 10
DUEL_TAKEN = {1: 3, 2: 8, 3: 8, 4: 12, 5: 20}     # a piece of yours taken (pawn … queen)
DUEL_TAKE = {1: 0, 2: -2, 3: -2, 4: -3, 5: -5}    # a piece of theirs taken: courage
DUEL_CHECKED = 4
DUEL_GONE = 5 * 60          # seconds your opponent has been missing before you may claim the match
