# script: rules
# Every number in Wickjack is here. The rules that use them are the table script;
# the screens only show what those rules decide.
#
# Wickjack is Gloomwick's dark played at blackjack. A descent: each FLOOR has three
# tables, the Hall, the Crypt and the Warden's. At each you have HANDS hands to win
# its TOLL (what you've won there, less what you've lost). Bets come out of your
# purse, which is the whole of your money. Miss a toll and Dread rises; miss the
# Warden's and they take a toll from your purse too. The descent ends when Dread
# reaches DREAD_MOST or your purse can't pay the table's smallest bet. The board is
# the deepest floor reached.

VIEW_W, VIEW_H = 1024, 576
FPS = 60

# ---- the cards: Gloomwick's four suits of thirteen, 2 to Ace
SUITS = ["candles", "bones", "keys", "crows"]
SUIT_NAMES = {"candles": "Candles", "bones": "Bones", "keys": "Keys", "crows": "Crows"}
SUIT_COLOURS = {"candles": "#e8a33a", "bones": "#d9d2bf", "keys": "#5f8fb0", "crows": "#b57fd0"}
RANKS = list(range(2, 15))                  # 11 Knave, 12 Queen, 13 King, 14 Ace
RANK_MARKS = {11: "Kn", 12: "Q", 13: "K", 14: "A"}
RANK_NAMES = {11: "Knave", 12: "Queen", 13: "King", 14: "Ace"}
FACES = (11, 12, 13)


def card_value(rank):
    """What a card counts toward 21: its number, 10 for a face, 11 for an Ace (or 1)."""
    return 11 if rank == 14 else (10 if rank >= 11 else rank)


# ---- the game of 21
DEALER_STANDS = 17      # the dealer draws to 17 and stands on any 17, soft or hard
BLACKJACK_PAYS = 1.5    # an Ace and a ten-card in your first two pays 3 to 2
SPLIT_MOST = 2          # one split: two hands at most
RESHUFFLE = 15          # fewer cards than this left in the shoe: all 52 shuffled back

# ---- a table
CHAMBERS = ["hall", "crypt", "warden"]
CHAMBER_NAMES = {"hall": "The Hall", "crypt": "The Crypt", "warden": "The Warden"}
HANDS = 8               # hands a table gives you
TOLL_SIZE = {"hall": 0.6, "crypt": 1.0, "warden": 1.4}      # the toll, in biggest bets

# The biggest bet each floor's tables take; the smallest is a fifth of it. Past the
# list's end each floor's is FLOOR_GROWTH times the last.
#
# Tuned with a bot that plays the usual chart and bets what the toll still needs
# (wickjack.test.ts): half its descents reach floor 3, one in ten floor 6. A toll is
# made about 2 times in 3, a Warden's about half the time. Blackjack loses a little
# money in the long run, so the bonuses are what carry a purse down the floors.
MAX_BETS = [10, 12, 15, 20, 25, 30, 40, 50]
FLOOR_GROWTH = 1.5
SMALLEST = 0.2          # the smallest bet, as a share of the biggest
BET_STEPS = [0.2, 0.5, 1.0]     # the bets offered, as shares of the biggest
START_PURSE = 100

# A table's toll won pays a bonus on top, as a share of its biggest bet.
BONUS = {"hall": 1.0, "crypt": 1.5, "warden": 3.0}


def max_bet(floor):
    if floor <= len(MAX_BETS):
        return MAX_BETS[floor - 1]
    b = MAX_BETS[-1]
    for _ in range(floor - len(MAX_BETS)):
        b *= FLOOR_GROWTH
    return int(round(b / 5) * 5)


def min_bet(floor):
    return max(1, int(round(max_bet(floor) * SMALLEST)))


# Each floor's tolls are this much bigger, in biggest bets, than the floor before's: with
# relics a hand can win more than it loses in the long run, and without this a strong set
# of them went on for ever (a bot reached floor 86). Deep down, a toll asks more than eight
# hands can usually win.
TOLL_GROWTH = 0.12


def toll_of(floor, chamber):
    return int(round(max_bet(floor) * TOLL_SIZE[chamber] * (1 + TOLL_GROWTH * (floor - 1))))


def bets_of(floor):
    """The bets offered on this floor, smallest first, no two alike."""
    out = []
    for k in BET_STEPS:
        b = max(min_bet(floor), int(round(max_bet(floor) * k)))
        if b not in out:
            out.append(b)
    return out


# ---- Dread: 0 to DREAD_MOST. It rises as the dark presses in and falls with luck
# and tolls won early. At each step of DREAD_LEVELS something gets worse.
DREAD_MOST = 100
DREAD_LEVELS = [
    # (from, name, what it does)
    (0,  "Steady",  "Nothing troubles you yet."),
    (25, "Uneasy",  "The dark closes in. Nothing more, yet."),
    (50, "Fearful", "One of your first two cards comes face down."),
    (75, "Haunted", "The dealer's showing card comes face down too."),
]
DREAD_CHAMBER = 3       # every table sat at: the dark presses in
DREAD_WARDEN = 6        # sitting at a Warden's, on top of that
DREAD_BUST = 4          # a hand gone over 21
DREAD_LOST = 1          # a hand lost any other way
DREAD_BLACKJACK = -4    # a blackjack of your own: a moment's courage
DREAD_SPARE = -2        # each hand left unplayed when a toll is won
DREAD_MISSED = {"hall": 12, "crypt": 16, "warden": 22}      # a toll not won in time
DREAD_WARDEN_BEATEN = -15   # a Warden's toll won: a breath of air on the stairs down

# ---- Wardens: the third table of each floor is a Warden's, with a curse for that
# table only. Their pictures and names are Gloomwick's; their curses are 21's. Each
# descent meets them in an order of its own (from its seed), every one before any
# comes again.
WARDENS = [
    # (key, name, the curse in words)
    ("abbess",  "The Ashen Abbess",  "Your Candles count nothing."),
    ("hound",   "The Gaunt Hound",   "The dealer wins every tie."),
    ("king",    "The Hollow King",   "Knaves, Queens and Kings come to you face down."),
    ("bell",    "The Bellwarden",    "Two hands fewer."),
    ("choir",   "The Weeping Choir", "A blackjack pays only what you bet."),
    ("lantern", "The Pale Lantern",  "Every card you draw adds 2 Dread."),
    ("mire",    "The Mire King",     "You can't double or split."),
]
WARDEN_NAMES = {k: n for k, n, _ in WARDENS}
WARDEN_CURSES = {k: c for k, _, c in WARDENS}
BELL_FEWER = 2
LANTERN_DREAD = 2

# ======================================================================== phase 2
# The Peddler (after every table), relics, rites, and the camp (after each Warden). Your
# purse buys them: the same gold you bet with, so every relic is bets you won't make.
# Prices are in biggest bets (a floor's max_bet), so the stall keeps pace with the tables.

RELIC_SLOTS = 4         # relics you can carry
RITE_SLOTS = 2          # rites you can carry
SHOP_RELICS = 2         # relics on offer
SHOP_RITES = 2          # rites on offer
REROLL_PRICE = 0.5      # a fresh stock, in biggest bets; half again more each time after
SELL_SHARE = 0.5        # a relic sells for this share of its price

# ---- relics: (key, name, what it does in words, price in biggest bets)
# Their pictures are Gloomwick's relics; what each does is its own branch in the table
# script, found by has(run, key).
RELICS = [
    ("crows_eye",     "Crow's Eye",       "You see the dealer's face-down card.",                      3.0),
    ("raven_quill",   "Raven Quill",      "You see the next card in the shoe.",                        3.0),
    ("bone_lantern",  "Bone Lantern",     "Dread hides none of your own cards.",                       2.0),
    ("lucky_coin",    "Lucky Coin",       "A blackjack pays 2 to 1.",                                  2.0),
    ("tallow_idol",   "Tallow Idol",      "A tie pays as a win.",                                      2.5),
    ("twin_candles",  "Twin Candles",     "Split up to three hands.",                                  1.5),
    ("severed_hand",  "Severed Hand",     "+2 hands at every table.",                                  2.5),
    ("beggars_cup",   "Beggar's Cup",     "A toll won pays half a biggest bet more.",                  1.5),
    ("saints_ash",    "Saint's Ash",      "Tables add 3 less Dread.",                                  1.5),
    ("tooth_rosary",  "Rosary of Teeth",  "Each hand to spare eases 2 more Dread.",                    1.5),
    ("black_mirror",  "Black Mirror",     "A hand of 22 counts as 21.",                                3.0),
    ("death_mask",    "Death Mask",       "When the dealer busts, a win pays half again.",             2.5),
    ("blood_chalice", "Blood Chalice",    "A doubled hand that wins pays 2 to 1.",                     2.0),
    ("grave_spade",   "Gravedigger's Spade", "Give up a hand of two cards for half your bet back (G).", 1.5),
    ("ledger",        "Gambler's Ledger", "A bet of one and a half times the biggest.",                1.5),
    ("last_rites",    "Last Rites",       "A table's last hand pays double if it wins.",               1.5),
    ("headsman_hood", "Headsman's Hood",  "Five cards without going over win.",                        2.0),
    ("burial_shroud", "Burial Shroud",    "A hand lost adds no Dread (a bust still does).",            1.5),
    ("fear_eater",    "Fear-Eater",       "A blackjack eases 6 more Dread.",                           1.5),
    ("myrrh_censer",  "Censer of Myrrh",  "Wardens' curses and omens don't touch you.",               4.0),
]
RELIC_INFO = {k: (n, w, p) for k, n, w, p in RELICS}
TWIN_SPLITS = 3
SEVERED_HANDS = 2
CUP_BONUS = 0.5
ASH_CALM = 3
ROSARY_SPARE = 2
LEDGER_BET = 1.5
CHARLIE = 5             # the Headsman's Hood: this many cards, not over 21
FEAR_EATER = 6

# ---- rites: one use each, carried to the table. (key, name, what it does, price in biggest
# bets, when: "hand" while you play a hand, "any" whenever you like)
RITES = [
    ("burning",   "Burning",    "Your last card burns: gone, as if never drawn.",             1.0, "hand"),
    ("raising",   "Raising",    "Your last card goes up one rank (a King becomes an Ace).",    1.0, "hand"),
    ("waxing",    "Waxing",     "Your face-down cards turn face up.",                         0.5, "hand"),
    ("mirroring", "Mirroring",  "See the dealer's face-down card and the next card.",         0.5, "hand"),
    ("gilding",   "Gilding",    "This hand pays double if it wins.",                          1.0, "hand"),
    ("blooding",  "Blooding",   "Your last card is swapped for the next one in the shoe.",    1.0, "hand"),
    ("candlemass", "Candlemass", "Dread eases by 15.",                                        1.0, "any"),
    ("alms",      "Alms",       "+1 biggest bet of gold.",                                    0.5, "any"),
]
RITE_INFO = {k: (n, w, p, when) for k, n, w, p, when in RITES}
CANDLEMASS = 15
ALMS = 1.0

# ---- the camp, after each Warden: one of these
CAMP = [
    ("rest",     "Rest by the fire",   "Dread eases by 25"),
    ("study",    "Read by the fire",   "A rite, free"),
    ("scavenge", "Search the dead",    "+2 biggest bets of gold"),
]
CAMP_REST = 25
CAMP_GOLD = 2.0

# ======================================================================== phase 3
# Dread in full: omens on tables, breaking (scars and resolve), and the bottom of the dark.
# Every name and picture is Gloomwick's; what each does is blackjack's own.

# ---- omens: while you're Uneasy or worse, a Hall or Crypt may have one, decided as the
# path reaches it (shown on its door), from the seed. The chance by Dread level:
OMEN_CHANCE = [0, 0.35, 0.6, 0.85]
OMENS = [
    # (key, name, what it does in words)
    ("draught", "Cold Draught",     "Two hands fewer here."),
    ("shadows", "Creeping Shadows", "Every card you draw after your first two comes face down."),
    ("rats",    "Rats",             "A hand lost here costs half its bet again."),
    ("rot",     "Rot",              "Eight cards in the shoe are Rotten here: in your hand they count nothing."),
    ("silence", "Deathly Silence",  "Your first relic is silent here."),
    ("gutter",  "Guttering Light",  "The toll here is half again as big."),
]
OMEN_NAMES = {k: n for k, n, _ in OMENS}
OMEN_WORDS = {k: w for k, _, w in OMENS}
DRAUGHT_FEWER = 2
ROTTEN = 8
GUTTER_TOLL = 1.5

# ---- breaking: Dread reaching DREAD_MOST breaks your nerve instead of ending the descent.
# Usually it leaves a Scar, sometimes Resolve (RESOLVE_CHANCE), and Dread falls back. Reaching
# DREAD_MOST again with a Scar puts the candle out.
RESOLVE_CHANCE = 0.25
AFTER_SCAR = 60
AFTER_RESOLVE = 40
SCARS = [
    # (key, name, what it does): each lasts the rest of the descent
    ("paranoid", "Paranoid",     "You can't bring yourself to double down."),
    ("hopeless", "Hopeless",     "One hand fewer at every table."),
    ("shaking",  "Shaking",      "Each hand you lose adds 2 more Dread."),
    ("haunted",  "Haunted Eyes", "One of your first two cards always comes face down."),
]
RESOLVES = [
    ("steadfast", "Steadfast",  "One more hand at every table."),
    ("clear",     "Clear-eyed", "Dread never turns your cards face down."),
    ("fervent",   "Fervent",    "A won hand pays a quarter more."),
]
TRAIT_INFO = {k: (n, w) for k, n, w in SCARS + RESOLVES}
SHAKING = 2
FERVENT = 1.25

# ---- the bottom of the dark: floor LAST_FLOOR's Warden is the Lightless One. Beat it and
# the descent is won; you may go on into the Deep, where the Greater Wardens wait.
LAST_FLOOR = 8
LIGHTLESS = ("lightless", "The Lightless One", "The dealer wins ties, and every hand adds 3 Dread.")
GREATER = [
    ("bride",  "The Hollow Bride",    "Your first two hands here can't win: a win is only a push."),
    ("tithe",  "The Tithe Collector", "Every hand costs the smallest bet more, win or lose."),
    ("twins",  "The Pale Twins",      "The dealer draws to 18."),
    ("worm",   "The Grave Worm",      "Your Aces count only 1."),
    ("saint",  "The Mirror Saint",    "Your relics are silent."),
]
for _k, _n, _c in [LIGHTLESS] + GREATER:
    WARDEN_NAMES[_k] = _n
    WARDEN_CURSES[_k] = _c
LIGHTLESS_DREAD = 3
BRIDE_HANDS = 2

# ==== phase 4: awards and pilgrims

# ---- awards: earned once, kept across every descent (save "awards"). Some open pilgrims.
AWARDS = [
    # (key, name, how)
    ("chamber",   "First Light",          "Win a table's toll"),
    ("warden",    "Warden-Slayer",        "Beat a Warden"),
    ("floor3",    "Deeper Still",         "Reach floor 3"),
    ("floor5",    "Far From the Sun",     "Reach floor 5"),
    ("bottom",    "The Bottom of the Dark", "Beat the Lightless One"),
    ("deep",      "Into the Deep",        "Reach floor 10"),
    ("blackjack", "Wickjack",             "Be dealt a blackjack"),
    ("thrice",    "Thrice Blessed",       "Three blackjacks at one table"),
    ("double",    "Double or Nothing",    "Win a doubled hand"),
    ("split3",    "Many Hands",           "Play three hands at once"),
    ("charlie",   "Five Candles",         "Win a hand of five cards"),
    ("spotless",  "Spotless",             "Beat a Warden without losing a hand"),
    ("last",      "Last Breath",          "Win a toll on the table's last hand"),
    ("relics",    "Collector",            "Carry 4 relics at once"),
    ("broken",    "Broken",               "Have your nerve break"),
    ("resolve",   "Resolute",             "Find Resolve when your nerve breaks"),
    ("rites",     "Ritualist",            "Use 5 rites in one descent"),
    ("miser",     "Miser",                "Hold 300 gold at once"),
]
AWARD_INFO = {k: (n, w) for k, n, w in AWARDS}
THRICE = 3
MISER = 300
RITES_FOR_AWARD = 5
FAR_FLOORS = {3: "floor3", 5: "floor5", 10: "deep"}

# ---- pilgrims: who goes down. (key, name, what they bring, the award that opens them)
PILGRIMS = [
    ("lamplighter", "The Lamplighter", "A full purse, a full shoe and a steady hand.", None),
    ("gravedigger", "The Gravedigger", "The shoe's Twos and Threes are buried. Starts with the Gravedigger's Spade, but 85 gold.", "floor3"),
    ("thief",       "The Thief",       "Starts with the Crow's Eye: the dealer's hidden card shows. But only 75 gold.", "miser"),
    ("penitent",    "The Penitent",    "Starts with the Rosary of Teeth and a Candlemass rite. Tables add 2 less Dread.", "broken"),
    ("alchemist",   "The Alchemist",   "Starts with Gilding and Waxing rites. The Peddler's rites cost a third less.", "rites"),
    ("heretic",     "The Heretic",     "Starts with the Blood Chalice and the Fear-Eater, and the Shaking scar.", "bottom"),
]
PILGRIM_INFO = {k: (n, w, a) for k, n, w, a in PILGRIMS}
GRAVEDIGGER_BURIES = (2, 3)
GRAVEDIGGER_PURSE = 85
THIEF_PURSE = 75
PENITENT_CALM = 2
ALCHEMIST_RITES = 2 / 3     # what a rite costs the Alchemist, of its price
