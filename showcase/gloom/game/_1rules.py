# script: rules
# Every number in Gloomwick is here. The rules that use them are the cards script;
# the screens only show what those rules decide.
#
# A descent: each FLOOR has three chambers, the Hall, the Crypt and the Warden's.
# A chamber has a TARGET; you hold HAND_SIZE cards and have PLAYS hands and DISCARDS
# throws to reach it. A hand's score is its Light (the hand's own, plus each scoring
# card's) times its Flame. Miss a target, or let Dread reach DREAD_MOST, and the
# descent is over. The board is the deepest floor reached.

VIEW_W, VIEW_H = 1024, 576
FPS = 60

# ---- the cards: four suits of thirteen, 2 to Ace
SUITS = ["candles", "bones", "keys", "crows"]
SUIT_NAMES = {"candles": "Candles", "bones": "Bones", "keys": "Keys", "crows": "Crows"}
SUIT_COLOURS = {"candles": "#e8a33a", "bones": "#d9d2bf", "keys": "#5f8fb0", "crows": "#b57fd0"}
RANKS = list(range(2, 15))                  # 11 Knave, 12 Queen, 13 King, 14 Ace
RANK_MARKS = {11: "Kn", 12: "Q", 13: "K", 14: "A"}
RANK_NAMES = {11: "Knave", 12: "Queen", 13: "King", 14: "Ace"}
FACES = (11, 12, 13)


def card_light(rank):
    """What a scoring card adds to a hand's Light: its number, 10 for a face, 11 for an Ace."""
    return 11 if rank == 14 else (10 if rank >= 11 else rank)


# ---- hands, best first: (key, name, Light, Flame)
HANDS = [
    ("five",           "Five of a Kind",  130, 10),
    ("straight_flush", "Straight Flush",  110, 8),
    ("four",           "Four of a Kind",   65, 6),
    ("full_house",     "Full House",       45, 4),
    ("flush",          "Flush",            38, 4),
    ("straight",       "Straight",         34, 4),
    ("three",          "Three of a Kind",  32, 3),
    ("two_pair",       "Two Pair",         22, 2),
    ("pair",           "Pair",             12, 2),
    ("high",           "High Card",         6, 1),
]
HAND_NAMES = {k: n for k, n, _, _ in HANDS}

# ---- a chamber
HAND_SIZE = 8           # cards held
PLAY_MOST = 5           # cards in one hand played or thrown
PLAYS = 4               # hands a chamber gives you
DISCARDS = 3            # throws a chamber gives you
CHAMBERS = ["hall", "crypt", "warden"]
CHAMBER_NAMES = {"hall": "The Hall", "crypt": "The Crypt", "warden": "The Warden"}
CHAMBER_SIZE = {"hall": 1.0, "crypt": 1.5, "warden": 1.75}      # times the floor's target

# The floor's target for the Hall; the Crypt and the Warden are bigger (CHAMBER_SIZE).
# Tuned with relics (phase 2) by a bot that plays its best hand, throws to keep pairs and
# flushes, and buys relics and tomes for its favourite hand: it gets to floor 5-7 on most
# seeds and past 10 on a few (gloom.test.ts). Without relics these climb out of reach by
# floor 3 or 4, so the Peddler matters.
FLOOR_TARGETS = [200, 400, 800, 1500, 2600, 4400, 7000, 11000]
# Past the list's end (the Deep) each floor is FLOOR_GROWTH times the last, and the growth
# itself rises by DEEP_STEEPER a floor: floor 9 ×1.5, 10 ×1.85, 11 ×2.2… The teacher found
# the Deep endless (2026-12-03): Blooded and mirrored cards, Five of a Kind, tomes and the
# × relics multiply into a build that outgrew a steady ×1.5 a floor for ever. Now a strong
# build meets a wall somewhere around floors 13-16; floor 9 asks what it always did.
FLOOR_GROWTH = 1.5
DEEP_STEEPER = 0.35


def target_of(floor, chamber):
    if floor <= len(FLOOR_TARGETS):
        base = FLOOR_TARGETS[floor - 1]
    else:
        base = FLOOR_TARGETS[-1]
        for k in range(floor - len(FLOOR_TARGETS)):
            base *= FLOOR_GROWTH + DEEP_STEEPER * k
    t = base * CHAMBER_SIZE[chamber]
    return int(round(t / 10) * 10)


# ---- gold for a chamber won (kept for the Peddler, who comes in phase 2)
GOLD_FOR = {"hall": 3, "crypt": 4, "warden": 6}
GOLD_A_SPARE_PLAY = 1

# ---- Dread: 0 to DREAD_MOST. It rises as the dark presses in and falls when you
# win with plays to spare. At each step of DREAD_LEVELS something gets worse.
DREAD_MOST = 100
DREAD_LEVELS = [
    # (from, name, what it does)
    (0,  "Steady",  "Nothing troubles you yet."),
    (25, "Uneasy",  "The dark closes in. Nothing more, yet."),
    (50, "Fearful", "One card in each draw comes face down."),
    (75, "Haunted", "Two cards in each draw come face down, and you hold one fewer."),
]
DREAD_CHAMBER = 5        # every chamber entered: the dark presses in
DREAD_WARDEN = 10        # facing a Warden, on top of that
DREAD_LAST_GASP = 10     # a chamber won only on its last hand
DREAD_FEEBLE = 4         # a hand that scores under a FEEBLE share of the target
FEEBLE = 0.1
DREAD_SPARE = -3         # each hand left unplayed when a chamber is won
DREAD_WARDEN_BEATEN = -15   # a Warden beaten: a breath of air on the stairs down

# ---- Wardens: the third chamber of each floor has one, with a curse for that
# chamber only. Each descent meets them in an order of its own (from its seed),
# every one before any comes again.
WARDENS = [
    # (key, name, the curse in words)
    ("abbess",  "The Ashen Abbess",  "Candles give no Light."),
    ("hound",   "The Gaunt Hound",   "You hold one card fewer."),
    ("king",    "The Hollow King",   "Knaves, Queens and Kings come face down."),
    ("bell",    "The Bellwarden",    "You get one hand fewer."),
    ("choir",   "The Weeping Choir", "Each kind of hand scores only once."),
    ("lantern", "The Pale Lantern",  "Every throw adds 4 Dread."),
    ("mire",    "The Mire King",     "Cards 2 to 5 give no Light."),
]
WARDEN_NAMES = {k: n for k, n, _ in WARDENS}
WARDEN_CURSES = {k: c for k, _, c in WARDENS}
LANTERN_DREAD = 4

# ======================================================================== phase 2
# The Peddler (after every chamber won), relics, tomes, rites, and the camp (after
# each Warden). Gold buys them; relics bend the scoring for the rest of the descent.

# ---- hand levels: each tome read raises a hand by one level, adding this Light and Flame
LEVEL_UP = {
    "high": (10, 1), "pair": (15, 1), "two_pair": (20, 1), "three": (20, 2), "straight": (30, 2),
    "flush": (15, 2), "full_house": (25, 2), "four": (30, 3), "straight_flush": (40, 3), "five": (35, 3),
}
TOME_PRICE = 3

# ---- money
INTEREST_EVERY = 5      # a chamber won pays 1 gold for each this many held…
INTEREST_MOST = 5       # …up to this many
SELL_SHARE = 0.5        # a relic sells for this share of its price (rounded down)

# ---- the Peddler's stall
RELIC_SLOTS = 5         # relics you can carry
RITE_SLOTS = 2          # rites you can carry
SHOP_RELICS = 2         # relics on offer
SHOP_GOODS = 2          # tomes and rites on offer
REROLL_PRICE = 2        # a fresh stock costs this, and one more each time after

# ---- relics: (key, name, what it does in words, price, kind, number)
# kind is what the relics script does with it (relic_effect): its whole rule.
RELICS = [
    ("tallow_idol",   "Tallow Idol",        "+4 Flame",                                        5, "flame", 4),
    ("cracked_skull", "Cracked Skull",      "+30 Light",                                       4, "light", 30),
    ("ember_censer",  "Ember Censer",       "+3 Flame for each Candle that scores",            5, "suit:candles", 3),
    ("ossuary_charm", "Ossuary Charm",      "+3 Flame for each Bone that scores",              5, "suit:bones", 3),
    ("jailers_ring",  "Jailer's Ring",      "+3 Flame for each Key that scores",               5, "suit:keys", 3),
    ("crows_eye",     "Crow's Eye",         "+3 Flame for each Crow that scores",              5, "suit:crows", 3),
    ("twin_coffins",  "Twin Coffins",       "+8 Flame if the hand holds a Pair",               5, "holds:pair", 8),
    ("three_nails",   "Three Nails",        "+12 Flame if the hand holds Three of a Kind",     6, "holds:three", 12),
    ("pilgrims_road", "Pilgrim's Road",     "+12 Flame if the hand holds a Straight",          6, "holds:straight", 12),
    ("stained_glass", "Stained Glass",      "+10 Flame if the hand holds a Flush",             6, "holds:flush", 10),
    ("gilt_mask",     "Gilt Mask",          "+25 Light for each face card that scores",        5, "faces", 25),
    ("odd_bones",     "Odd Bones",          "+3 Flame for each odd card that scores (A 3 5 7 9)", 6, "odd", 3),
    ("even_wax",      "Even Wax",           "+12 Light for each even card that scores (2 to 10)", 5, "even", 12),
    ("blood_chalice", "Blood Chalice",      "Flame ×1.5",                                      8, "times", 1.5),
    ("black_mirror",  "Black Mirror",       "Flame ×3 if you play 3 cards or fewer",           8, "few", 3),
    ("last_rites",    "Last Rites",         "Flame ×3 on a chamber's last hand",               7, "last", 3),
    ("hungry_jar",    "Hungry Jar",         "Gains +1 Flame for every hand you play",          7, "grows", 1),
    ("severed_hand",  "Severed Hand",       "+1 hand in every chamber",                        7, "hands", 1),
    ("grave_spade",   "Gravedigger's Spade", "+1 throw in every chamber",                      5, "throws", 1),
    ("bone_satchel",  "Bone Satchel",       "Hold 1 more card",                                7, "hold", 1),
    ("beggars_cup",   "Beggar's Cup",       "+3 gold for every chamber won",                   5, "gold", 3),
    ("saints_ash",    "Saint's Ash",        "Chambers add 3 less Dread",                       5, "calm", 3),
    ("tooth_rosary",  "Rosary of Teeth",    "Each hand to spare eases 3 more Dread",           4, "spare", 3),
]
RELIC_INFO = {k: (n, w, p, kind, num) for k, n, w, p, kind, num in RELICS}
# what a hand "holds": a Full House holds a Pair and Three of a Kind, and so on
HOLDS = {
    "pair": {"pair", "two_pair", "three", "full_house", "four", "five"},
    "three": {"three", "full_house", "four", "five"},
    "straight": {"straight", "straight_flush"},
    "flush": {"flush", "straight_flush"},
}

# ---- rites: one use each, at the table on the cards you've picked
# (key, name, what it does, price, fewest cards, most cards)
RITES = [
    ("gilding",   "Gilding",    "Up to 2 picked cards are Gilded: +20 Light when they score",    3, 1, 2),
    ("waxing",    "Waxing",     "Up to 2 picked cards are Waxed: +4 Flame when they score",      3, 1, 2),
    ("blooding",  "Blooding",   "1 picked card is Blooded: Flame ×1.5 when it scores",           4, 1, 1),
    ("burning",   "Burning",    "Up to 2 picked cards burn: gone from your deck for good",        3, 1, 2),
    ("mirroring", "Mirroring",  "Pick 2: the left one becomes a copy of the right one",          4, 2, 2),
    ("raising",   "Raising",    "Up to 3 picked cards go up one rank (an Ace stays an Ace)",     3, 1, 3),
    ("candlemass", "Candlemass", "Dread eases by 15 (no cards needed)",                           3, 0, 0),
    ("alms",      "Alms",       "Your gold doubles, at most +15 (no cards needed)",              3, 0, 0),
]
RITE_INFO = {k: (n, w, p, lo, hi) for k, n, w, p, lo, hi in RITES}
CANDLEMASS = 15
ALMS_MOST = 15
# what a marked card adds when it scores: (Light, Flame, Flame times)
MARKS = {"gilded": (20, 0, 1), "waxed": (0, 4, 1), "blooded": (0, 0, 1.5)}
MARK_NAMES = {"gilded": "Gilded", "waxed": "Waxed", "blooded": "Blooded"}

# ---- the camp, after each Warden: one of these
CAMP = [
    ("rest",     "Rest by the fire",   "Dread eases by 25"),
    ("study",    "Read by the fire",   "Your most played hand goes up a level"),
    ("scavenge", "Search the dead",    "+8 gold"),
]
CAMP_REST = 25
CAMP_GOLD = 8

# ======================================================================== phase 3
# Dread in full: omens on chambers, breaking (scars and resolve), rot, and deeper Wardens.

# ---- omens: while you're Uneasy or worse, a Hall or Crypt may have one, decided as the
# path reaches it (shown on its door), from the seed. The chance by Dread level:
OMEN_CHANCE = [0, 0.35, 0.6, 0.85]
OMENS = [
    # (key, name, what it does in words)
    ("draught", "Cold Draught",      "One throw fewer here."),
    ("shadows", "Creeping Shadows",  "One more card in each draw comes face down."),
    ("rats",    "Rats",              "Rats have eaten 10 cards from the pile."),
    ("rot",     "Rot",               "2 cards in your deck rot as you enter, for good."),
    ("silence", "Deathly Silence",   "Your first relic is silent here."),
    ("gutter",  "Guttering Light",   "Every hand here has 2 less Flame."),
]
OMEN_NAMES = {k: n for k, n, _ in OMENS}
OMEN_WORDS = {k: w for k, _, w in OMENS}
RATS_EAT = 10
ROT_SPREADS = 2
GUTTER = 2

# ---- breaking: Dread reaching DREAD_MOST breaks your nerve instead of ending the descent.
# Usually it leaves a Scar, sometimes Resolve (RESOLVE_CHANCE), and Dread falls back. Reaching
# DREAD_MOST again with a Scar puts the candle out.
RESOLVE_CHANCE = 0.25
AFTER_SCAR = 60          # Dread after a Scar
AFTER_RESOLVE = 40       # Dread after Resolve
SCARS = [
    # (key, name, what it does) — each lasts the rest of the descent
    ("paranoid", "Paranoid",  "Hold one card fewer."),
    ("hopeless", "Hopeless",  "One hand fewer in every chamber."),
    ("shaking",  "Shaking",   "One throw fewer in every chamber."),
    ("haunted",  "Haunted Eyes", "One more card in each draw comes face down."),
]
RESOLVES = [
    ("steadfast", "Steadfast",  "One more hand in every chamber."),
    ("clear",     "Clear-eyed", "No card ever comes face down."),
    ("fervent",   "Fervent",    "+3 Flame on every hand."),
]
TRAIT_INFO = {k: (n, w) for k, n, w in SCARS + RESOLVES}
FERVENT = 3

# ---- rot: a Rotten card gives no Light and takes Flame away (burn it, or gild over it)
MARKS["rotten"] = (0, -1, 1)
MARK_NAMES["rotten"] = "Rotten"

# ---- the bottom of the dark: floor LAST_FLOOR's Warden is the Lightless One. Beat it and
# the descent is won; you may go on into the Deep, where Greater Wardens wait.
LAST_FLOOR = 8
LIGHTLESS = ("lightless", "The Lightless One", "Flame is halved on every hand, and each hand adds 3 Dread.")
GREATER = [
    ("bride",  "The Hollow Bride",    "Your first hand scores nothing."),
    ("tithe",  "The Tithe Collector", "Each hand costs 2 gold. With none, it scores nothing."),
    ("twins",  "The Pale Twins",      "Pairs and Two Pairs score nothing."),
    ("worm",   "The Grave Worm",      "Each throw rots a card in your hand."),
    ("saint",  "The Mirror Saint",    "Your relics are silent."),
]
for _k, _n, _c in [LIGHTLESS] + GREATER:
    WARDEN_NAMES[_k] = _n
    WARDEN_CURSES[_k] = _c
LIGHTLESS_DREAD = 3
TITHE = 2

# ======================================================================== phase 4
# Pilgrims (who goes down), more relics, and awards kept across every descent.

# ---- 12 more relics (the relics script's kinds, and a few new ones)
RELICS += [
    ("wax_seal",      "Wax Seal",           "+6 Flame if you play 5 cards",                    5, "many", 6),
    ("bone_lantern",  "Lantern of Bone",    "+2 Flame for every relic you carry",              6, "per_relic", 2),
    ("gamblers_die",  "Gambler's Die",      "Flame ×4 on a High Card",                         6, "high", 4),
    ("ledger",        "Ledger of Debts",    "+1 Flame for every 5 gold you hold",              6, "gold_flame", 1),
    ("death_mask",    "Death Mask",         "+2 Light for every card left in the pile",        5, "pile_light", 2),
    ("headsman_hood", "Headsman's Hood",    "Flame ×2 in a Warden's chamber",                  7, "warden", 2),
    ("fear_eater",    "Fear Eater",         "+1 Flame for every 10 Dread",                     6, "dread_flame", 1),
    ("raven_quill",   "Raven Quill",        "Flame ×1.5 for each Ace that scores",             8, "aces", 1.5),
    ("twin_candles",  "Twin Candles",       "+15 Flame if the hand holds Two Pair",            6, "holds:two_pair", 15),
    ("burial_shroud", "Burial Shroud",      "+2 throws in every chamber",                      6, "throws", 2),
    ("myrrh_censer",  "Censer of Myrrh",    "Omens have no power over you",                    5, "ward", 1),
    ("lucky_coin",    "Lucky Coin",         "+1 gold for every hand you play",                 4, "gold_hand", 1),
]
RELIC_INFO = {k: (n, w, p, kind, num) for k, n, w, p, kind, num in RELICS}
HOLDS["two_pair"] = {"two_pair", "full_house"}

# ---- awards: earned once, kept across every descent (save "awards"). Some open pilgrims.
AWARDS = [
    # (key, name, how)
    ("chamber",  "First Light",         "Clear a chamber"),
    ("warden",   "Warden-Slayer",       "Beat a Warden"),
    ("floor3",   "Deeper Still",        "Reach floor 3"),
    ("floor5",   "Far From the Sun",    "Reach floor 5"),
    ("bottom",   "The Bottom of the Dark", "Beat the Lightless One"),
    ("deep",     "Into the Deep",       "Reach floor 10"),
    ("flush",    "Stained Glass",       "Play a Flush"),
    ("full_house", "A Full House",      "Play a Full House"),
    ("four",     "Four Candles",        "Play Four of a Kind"),
    ("straight_flush", "The Pilgrim's Way", "Play a Straight Flush"),
    ("five",     "Five of a Kind",      "Play Five of a Kind"),
    ("big",      "Ten Thousand",        "Score 10,000 with one hand"),
    ("relics5",  "Collector",           "Carry 5 relics at once"),
    ("level5",   "Scholar",             "Raise a hand to level 5"),
    ("broken",   "Broken",              "Have your nerve break"),
    ("resolve",  "Resolute",            "Find Resolve when your nerve breaks"),
    ("rites",    "Ritualist",           "Use 5 rites in one descent"),
    ("miser",    "Miser",               "Hold 40 gold at once"),
]
AWARD_INFO = {k: (n, w) for k, n, w in AWARDS}
BIG_HAND = 10000
MISER = 40
RITES_FOR_AWARD = 5

# ---- pilgrims: who goes down. (key, name, what they bring, the award that opens them)
PILGRIMS = [
    ("lamplighter", "The Lamplighter", "A full deck and a steady hand.", None),
    ("gravedigger", "The Gravedigger", "No Knaves, Queens or Kings in the deck. Starts with the Gravedigger's Spade.", "floor3"),
    ("thief",       "The Thief",       "Starts with 12 gold and the Crow's Eye. Four more Crows in the deck.", "miser"),
    ("penitent",    "The Penitent",    "Starts with the Rosary of Teeth and a Candlemass rite. Chambers add 2 less Dread.", "broken"),
    ("alchemist",   "The Alchemist",   "Starts with Gilding and Waxing rites. Four cards are already Gilded.", "rites"),
    ("heretic",     "The Heretic",     "Starts with the Blood Chalice and Fear Eater, and the Paranoid scar.", "bottom"),
]
PILGRIM_INFO = {k: (n, w, a) for k, n, w, a in PILGRIMS}
PENITENT_CALM = 2
