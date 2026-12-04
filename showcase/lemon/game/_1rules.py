# script: rules
# Every number in Squeeze is here. Money is in CENTS (whole numbers) everywhere,
# so the ledger adds up exactly: with dollars as decimals, $0.10 + $0.20 isn't
# $0.30 to a computer, and a student checking the sums would find a cent missing.

VIEW_W, VIEW_H = 1024, 576
# No last day (the teacher's ask, 2026-11-18: a summer used to end on day 30). The
# weather follows a summer's arc every MONTH days, each with its own heat wave, rainy
# spell and parade, for as long as the stand stays open.
MONTH = 30
# Days whose whole ledger the save keeps (2026-12-04: a student's summer stopped saving on day
# 461, its save over the 1 MB a game may keep, from every day's ledger kept for ever). Older days
# live on only in `totals` and `best`, which the trophies and the best day read.
KEEP_DAYS = 60
START_MONEY = 2000           # $20.00 to start
START_REP = 0.3              # reputation, 0 (nobody trusts you) to 1 (the best on the block)

# ---- supplies: what a pack holds, and what it costs (cents), lowest and highest
# A day's prices are somewhere between, different each day (summer_plan).
SUPPLIES = [
    # key       name      pack  unit        low  high
    ("lemons", "Lemons",  12,  "lemons",    200, 320),
    ("sugar",  "Sugar",   20,  "scoops",    150, 240),
    ("ice",    "Ice",     60,  "cubes",     100, 160),
    ("cups",   "Cups",    25,  "cups",      100, 150),
]
SUPPLY_KEYS = [s[0] for s in SUPPLIES]
BUY_MOST = 999               # packs of one thing in a morning: as many as you can pay for (it was 9,
                             # and on a hot day with two stands nine packs of ice weren't enough)
LEMON_DAYS = 3               # a lemon bought on day 1 is usable days 1, 2 and 3, and soft on day 4
ICE_KEPT_OVERNIGHT = 0.0     # without a cooler every cube has melted by morning
COOLER_KEPT_OVERNIGHT = 0.5  # ...with one, half are still there
ICE_MELT_LOW, ICE_MELT_HIGH = 0.05, 0.5   # the share of the ice melting over a day, at 55°F and at 100°F
COOLER_MELT = 0.5            # a cooler halves that

# ---- the recipe
CUPS_PER_PITCHER = 8
RECIPE_MAX = 8               # lemons and scoops a pitcher, cubes a cup, at most
PRICE_MIN, PRICE_MAX, PRICE_STEP = 25, 300, 5     # 25¢ to $3.00, in 5¢ steps
JUICER_SAVES = 0.75          # with a juicer, a pitcher needs three quarters of the lemons (squeezed harder)

# ---- places: a crowd (customers on a good day), rent (each day you're there),
# what it costs to start selling there, where feet are on its picture's path (ground),
# how rain changes the crowd, and who comes
# by (customer types, CUSTOMERS below; listed twice is twice as likely).
PLACES = [
    {"key": "park",     "name": "The Park",     "crowd": 70,  "rent": 0,    "unlock": 0,    "ground": 500,
     "rain": 0.40, "budget": (80, 220),  "types": [0, 1, 3, 5, 8, 9, 0, 3, 5, 11]},
    {"key": "beach",    "name": "The Beach",    "crowd": 105, "rent": 600,  "unlock": 2000, "ground": 520,
     "rain": 0.15, "budget": (90, 250),  "types": [4, 9, 3, 7, 4, 9, 0, 8]},
    {"key": "ballpark", "name": "The Ballpark", "crowd": 95,  "rent": 900,  "unlock": 4000, "ground": 522,
     "rain": 0.55, "budget": (110, 280), "types": [10, 10, 2, 7, 6, 3, 4, 1]},
    {"key": "downtown", "name": "Downtown",     "crowd": 120, "rent": 1300, "unlock": 6000, "ground": 520,
     "rain": 0.75, "budget": (110, 300), "types": [2, 2, 6, 11, 1, 4, 7, 5]},
]

# ---- customers: 12 kinds (the three customer sheets, four a sheet, in order).
# kid: likes it sweeter and has less to spend.
CUSTOMERS = [
    {"name": "jogger",      "kid": False, "budget": 1.0},
    {"name": "grandmother", "kid": False, "budget": 1.1},
    {"name": "office worker", "kid": False, "budget": 1.3},
    {"name": "skater",      "kid": True,  "budget": 0.6},
    {"name": "tourist",     "kid": False, "budget": 1.3},
    {"name": "dog walker",  "kid": False, "budget": 1.0},
    {"name": "builder",     "kid": False, "budget": 1.1},
    {"name": "teenager",    "kid": True,  "budget": 0.8},
    {"name": "parent",      "kid": False, "budget": 1.0},
    {"name": "beach-goer",  "kid": False, "budget": 0.9},
    {"name": "fan",         "kid": False, "budget": 1.2},
    {"name": "mail carrier", "kid": False, "budget": 0.9},
]

# ---- who stops, and what they think
THIRST_LOW, THIRST_HIGH = 55, 100   # °F: nobody's thirsty below the first; everyone above the second
THIRSTY_ENOUGH = 0.15               # thirst below this: they walk past without a look
NOTICE = 0.6                        # the chance someone looking notices your stand...
NOTICE_SIGN = 0.15                  # ...more with a sign...
NOTICE_REP = 0.2                    # ...and more the better you're known (times reputation)
PAY_BASE, PAY_THIRST = 0.45, 0.65   # what they'd pay: budget x (PAY_BASE + PAY_THIRST x thirst)...
PAY_REP = 0.3                       # ...x (0.85 + PAY_REP x reputation)
PINK_FANS = 0.35                    # the share of customers who love pink lemonade...
PINK_PAYS = 1.25                    # ...and will pay this much more for it
QUEUE_MAX = 6                       # nobody joins a queue longer than this...
QUEUE_SECOND_STAND = 4              # ...four more with a second stand
RIVAL_STEALS = 0.4                  # a rival cheaper than you takes this share of those who'd buy

# A taste is off when the recipe is this far from what they like (lemons, sugar, ice).
TASTE_SLACK = 2
# What each verdict does to your reputation.
REP_CHANGE = {"perfect": 0.006, "love": 0.010, "sour": -0.006, "sweet": -0.006, "watery": -0.006,
              "warm": -0.004, "pricey": -0.002, "thirsty": -0.004}
VERDICTS = ["perfect", "love", "sour", "sweet", "watery", "warm", "pricey", "thirsty"]
VERDICT_WORDS = {"perfect": "Perfect!", "love": "Love the pink!", "sour": "Too sour", "sweet": "Too sweet",
                 "watery": "Watery", "warm": "Too warm", "pricey": "Too pricey", "thirsty": "Sold out!"}
# Which thought bubble picture each verdict shows (the bubble sheet's order).
BUBBLE = {"sour": 0, "sweet": 1, "watery": 2, "warm": 2, "pricey": 3, "perfect": 4, "love": 4, "thirsty": 5}

# ---- crowd: how temperature and sky change it
CROWD_TEMP_LOW, CROWD_TEMP_HIGH = 0.55, 1.6     # at 60°F (and colder: 0.4 left winter empty) and at 100°F and above
SKY_CROWD = {"sunny": 1.0, "cloudy": 0.85}       # rain is each place's own "rain"
CROWD_REP_BASE, CROWD_REP = 0.7, 0.6             # x (0.7 + 0.6 x reputation)
SIGN_CROWD = 1.15
PARADE_CROWD = 2.5                               # downtown on parade day

# ---- the weather: a summer arc, noise, and events
TEMP_MID, TEMP_ARC, TEMP_NOISE = 74, 12, 6       # °F: the middle of summer is TEMP_MID + TEMP_ARC
RAIN_CHANCE, CLOUD_CHANCE = 0.12, 0.25
FORECAST_TEMP_ERROR = 4                          # forecasts are this many °F out, at most
HEAT_WAVE_DAYS, HEAT_WAVE_EXTRA = 3, 12
RAINY_WEEK_DAYS = 4
RIVAL_CHANCE = 0.2                               # days a rival sets up beside you (from day 4)
RIVAL_PRICE = (50, 80)                           # what they charge, cents

# ---- upgrades: (key, name, cost, what it does)
# Every one shows at your stand once it's yours (the kids' ask, 2026-11-19): where, STAND_SPOTS.
UPGRADES = [
    ("register", "Cash register",  1200, "Serving is a third quicker"),
    ("cooler",   "Cooler",         1500, "Ice melts half as fast, and half lasts the night"),
    ("fridge",   "Mini fridge",    1800, "Lemons stay fresh 5 days, not 3"),
    ("sign",     "Big sign",       2000, "More people notice your stand"),
    ("juicer",   "Juicer",         2500, "A pitcher needs fewer lemons"),
    ("icemaker", "Ice maker",      2800, "Makes a pack of ice free every night"),
    ("pink",     "Pink lemonade",  3000, "Some customers love it, and pay more"),
    ("blender",  "Blender",        3200, "Frozen lemonade: pays more at 85°F or hotter"),
    ("helper",   "Helper",         3500, "Pours twice as fast at your stand; a longer queue"),
    ("popcorn",  "Popcorn machine", 4000, "Sell popcorn too: it's salty, so buyers get thirsty"),
    ("second",   "Second stand",   5000, "A helper sells at another of your places"),
]
REGISTER_SAVES = 2 / 3       # a cup takes two thirds as long with a cash register
FRIDGE_LEMON_DAYS = 5        # with a mini fridge, a lemon keeps this many days
ICE_MAKER_CUBES = 60         # a pack of ice, made each night
FROZEN_FROM = 85             # °F: frozen lemonade pays more from here up...
FROZEN_PAYS = 1.3            # ...this much more; and frozen is never "too warm"

# ---- popcorn (the popcorn machine): kernels and bags bought in the morning, popped in
# batches as people ask; popped popcorn goes stale overnight, kernels and bags keep.
POP_SUPPLIES = [
    # key        name               pack  unit             low  high
    ("kernels", "Popcorn kernels",  30,  "bags' worth",   150, 240),
    ("bags",    "Popcorn bags",     30,  "bags",           80, 130),
]
POP_KEYS = [s[0] for s in POP_SUPPLIES]
POP_BATCH = 10               # bags a batch pops
POP_STEPS = 110              # popping a batch
HAND_STEPS = 18              # handing over a bag
POP_WANT, POP_WANT_KID = 0.35, 0.55   # the chance someone who notices you wants popcorn (kids more)
POP_PAY = 0.9                # what they'd pay for a bag: budget x this x (0.85 + PAY_REP x reputation)
POP_THIRST = 0.3             # popcorn's salt: thirst goes up this much, so more of them buy lemonade too

# Where each thing shows at your stand: (across from the stand's middle, up from its foot).
# The counter's things stand on it; the rest stand on the ground to the stand's right,
# clear of the queue (on the left). The helper stands behind the counter beside you.
# Measured on Gemini's bare stand (sheet 13): its counter top, its awning's top.
COUNTER_Y = 65
STAND_SPOTS = {
    "sign": (0, 211), "register": (-84, COUNTER_Y), "cocoa": (-52, COUNTER_Y), "pitcher": (-20, COUNTER_Y), "juicer": (40, COUNTER_Y),
    "blender": (80, COUNTER_Y), "helper": (66, 45),   # stands where you do (OWNER_LIFT)
    "cooler": (152, 0), "fridge": (220, 0), "icemaker": (286, 0), "popcorn": (364, 0),
}

# ---- the second stand: run by a helper at another place you sell at, with what you
# send it from your shelf (enough for its cups, at your recipe). It sells by the same
# rules as yours; what's left comes back in the evening.
SECOND_WAGE = 500            # $5.00 a day for the helper running it
SECOND_MOST = 250            # cups a helper can pour in a day (it was 120: a busy place ran out)
SECOND_STEP = 5              # cups to send, in steps of this

# ---- the day on the street
DAY_STEPS = 4800             # 80 seconds at 1x
SPAWN_UNTIL = 0.9            # customers stop coming at nine tenths of the day
WALK = 1.6                   # pixels a step a customer walks
SERVE_STEPS = 40             # pouring one cup
PITCHER_STEPS = 100          # making a pitcher
DRINK_STEPS = 70             # drinking, by the stand, before they say what they think
SPEEDS = [1, 2, 4]
STAND_X = 470                # the stand's middle (left of the middle: what you buy stands to its right)
DECIDE_X = 250               # where a passer-by decides whether to stop
QUEUE_GAP = 44               # between people in the queue
OWNER_LIFT = 45              # you stand this far above the stand's foot: your lower half behind the counter, your hat under the awning

# Names for how you're doing, by the money you have.
RANKS = [(0, "Sour Start"), (4000, "Squeezer"), (15000, "Lemon Pro"), (40000, "Lemonade Tycoon"), (80000, "Lemon Legend"),
         (200000, "Lemon Mogul"), (500000, "Lemonade Royalty")]


def money(cents):
    """Cents as dollars, the way a price tag says it: 125 -> "$1.25"; minus in front."""
    sign = "-" if cents < 0 else ""
    cents = abs(int(cents))
    return f"{sign}${cents // 100}.{cents % 100:02d}"


def rank_of(cents):
    out = RANKS[0][1]
    for at, name in RANKS:
        if cents >= at:
            out = name
    return out

# ---- 2026-11-19, the teacher's list: advertising, combos, contracts, bad luck, the
# Monday paper (part 1); seasons and cocoa, staff, stand upgrades, trophies (part 2).

# Advertising, chosen each morning, paid as the stand opens: (key, name, cost, crowd ×).
ADS = [("none", "No ad", 0, 1.0), ("flyers", "Flyers", 500, 1.15),
       ("paper", "Paper ad", 1500, 1.3), ("radio", "Radio ad", 4000, 1.6)]

# Snack combos: a cup and a bag together, at one price. Someone buying only one of them
# takes the combo when what it costs on top is no more than COMBO_PULL × what they'd pay
# for the other (they hadn't wanted it, so they value it less).
COMBO_PULL = 0.6
COMBO_START = 175

# Contracts: some evenings an offer for tomorrow. Accepted, its cups (and bags) are
# taken from your shelf at your recipe as the stand opens, and paid for in the evening.
# Not enough on the shelf, and it falls through: your reputation pays.
CONTRACT_FROM = 3            # no offers before day 4
CONTRACT_CHANCE = 0.3
CONTRACT_DONE_REP = 0.03
CONTRACT_FAIL_REP = -0.08
CONTRACTS = [
    # kind        who                          cups        cents a cup  bags     needs
    ("party",    "A birthday party",           (30, 60),   (130, 170),  (0, 0),   None),
    ("ballpark", "The Ballpark's snack bar",   (100, 180), (70, 90),    (0, 0),   None),
    ("wedding",  "A wedding",                  (50, 90),   (180, 230),  (0, 0),   "pink"),
    ("office",   "An office party",            (40, 70),   (110, 140),  (20, 40), "popcorn"),
]
CONTRACT_BAG_PAY = 120       # cents a bag of popcorn in a contract

# Bad luck: some days from day 6, known in the morning's forecast.
TROUBLE_FROM = 5
TROUBLE_CHANCE = 0.16
TROUBLES = ["lemon_shortage", "sugar_shortage", "wasps", "roadworks", "inspector"]
SHORTAGE_PRICE = 2.0         # a shortage doubles that supply's price for the day
WASPS_CROWD = 0.6            # wasps at a place: this share of its crowd still comes
ROADWORKS_CROWD = 0.45
INSPECTOR_ICE = 3            # the inspector wants this many cubes a cup at least (or a cooler)
INSPECTOR_PASS_REP = 0.04
INSPECTOR_FINE = 1000        # $10, and the reputation below
INSPECTOR_FAIL_REP = -0.05

# The Monday paper: every WEEK days, before the morning.
WEEK = 7

# ---- part 2: seasons and hot cocoa. The year turns every MONTH days: summer, autumn,
# winter, spring, and round again. Each season moves the day's temperature by its shift;
# heat waves come only in summer; rain in winter falls as snow. A summer saved before
# seasons keeps summer for the month it's in (`season_from`).
SEASONS = [
    # tint: a wash over the street's picture, and how strong (light blue at 0.28 didn't show).
    {"key": "summer", "name": "Summer", "shift": 0,   "tint": None,      "tint_alpha": 0,    "icon": "sun"},
    {"key": "autumn", "name": "Autumn", "shift": -13, "tint": "#e8782a", "tint_alpha": 0.24, "icon": "leaf"},
    {"key": "winter", "name": "Winter", "shift": -27, "tint": "#eef4ff", "tint_alpha": 0.45, "icon": "snowflake"},
    {"key": "spring", "name": "Spring", "shift": -9,  "tint": "#ffb8dc", "tint_alpha": 0.16, "icon": "blossom"},
]
# Hot cocoa (the cocoa urn): cocoa mix and a cup a mug. Wanted by the cold: chill is how
# far below COCOA_FROM it is (over COCOA_RANGE), and what they'd pay grows with it.
COCOA_SUPPLY = ("cocoa", "Cocoa mix", 20, "mugs' worth", 180, 260)
COCOA_FROM, COCOA_RANGE = 66, 26
COCOA_WANT = 1.0             # times chill: the chance someone who notices you wants a mug
COCOA_PAY = (0.45, 0.85)     # budget × (first + second × chill)
COCOA_STEPS = 30             # pouring a mug
UPGRADES.insert(4, ("cocoa", "Hot cocoa urn", 2000, "Sell hot cocoa: the colder, the more it sells"))

# ---- more upgrades (2026-12-04, the teacher's ask: a long summer had bought everything)
UPGRADES += [
    ("tipjar",  "Tip jar",        4500,  "Customers who love it leave a tip"),
    ("radio",   "Radio",          6000,  "Music: more passers-by notice you"),
    ("fan",     "Misting fan",    8000,  "Hot days (85°F+) bring a bigger crowd"),
    ("tree",    "Lemon tree",     9000,  "Grows a dozen fresh lemons every night"),
    ("loyalty", "Loyalty cards",  10000, "Praise lifts your reputation more, complaints dent it less"),
    ("bulk",    "Bulk buying",    12000, "Every morning's shopping costs a fifth less"),
]
BUY_SLOTS = 16                         # the evening lists this many things to buy, at most
TIPS = {"perfect": 10, "love": 25}     # cents a happy customer leaves in the tip jar
NOTICE_RADIO = 0.08                    # the radio: this much likelier to be noticed
FAN_FROM, FAN_CROWD = 85, 1.2          # °F: a misting fan brings this many times the crowd
TREE_LEMONS = 12                       # the lemon tree's night's crop
LOYAL_GOOD, LOYAL_BAD = 1.5, 0.5       # loyalty cards: good words count this much, bad ones this much
BULK_OFF = 0.2                         # bulk buying: the shopping's this much cheaper
STAND_SPOTS.update({"tipjar": (10, COUNTER_Y), "tree": (262, 0), "fan": (436, 0), "bulk": (500, 0),
                    "radio": (-104, 150), "loyalty": (-104, 96)})

# ---- part 2: staff. Your helper (the Helper upgrade) and the second stand's are trained
# a level at a time, for good: yours serves faster each level; the second stand's pours
# more a day.
STAFF = {"helper": {"name": "Sam", "about": "Helps at your stand"},
         "second": {"name": "Jo", "about": "Runs your second stand"}}
TRAIN_COST = [0, 1500, 3500]          # to reach level 2, then 3
TRAIN_FASTER = 0.8                    # each level, your helper's serving takes this much as long
TRAIN_SECOND_MORE = 100               # each level, the second stand pours this many more a day
STAFF_TOP = 3

# ---- part 2: the stand itself. Each one bought in turn; each brings more people
# (NOTICE more), and a longer queue.
STAND_TIERS = [
    {"name": "Wooden stand",  "cost": 0,     "notice": 0.0,  "crowd": 1.0,  "queue": 0},
    {"name": "Painted stand", "cost": 2500,  "notice": 0.04, "crowd": 1.06, "queue": 1},
    {"name": "Lemonade cart", "cost": 6000,  "notice": 0.08, "crowd": 1.12, "queue": 2},
    {"name": "Lemonade kiosk", "cost": 15000, "notice": 0.12, "crowd": 1.2,  "queue": 3},
]

# Each stand's counter and sign, up or down from the wooden one's (measured on Gemini's).
# (Measured on Gemini's sheet 16: the cart's counter is its top, the kiosk's its window's sill.)
TIER_COUNTER = [0, -2, 42, 19]       # how much higher its counter is than COUNTER_Y (you stand that much higher too)
TIER_SIGN = [0, -6, 75, None]        # how much higher the sign sits (the cart's umbrella); None: no room (the kiosk's lemon)
TIER_SQUEEZE = [1, 1, 1, 0.6]        # what's on the counter drawn this much closer in (the kiosk's sill is narrow)

# ---- part 2: goals and trophies. Each goal has three trophies (bronze, silver, gold),
# won once each as it's reached, for a prize; read from the history and the summer.
GOALS = [
    # key          name                   about                         goals                   unit
    ("cups",      "Lemonade lover",      "Cups sold",                  (100, 1000, 5000),      ""),
    ("best_day",  "Big day",             "Profit in one day",          (2000, 10000, 30000),   "money"),
    ("money",     "Savings",             "Money in the bank",          (10000, 100000, 1000000), "money"),
    ("stars",     "Five stars",          "Reputation (stars)",         (3, 4, 5),              ""),
    ("places",    "Everywhere",          "Places you sell at",         (2, 3, 4),              ""),
    ("contracts", "Deal maker",          "Contracts delivered",        (1, 5, 20),             ""),
    ("popcorn",   "Popcorn king",        "Bags of popcorn sold",       (50, 500, 2000),        ""),
    ("cocoa",     "Cocoa cosy",          "Mugs of cocoa sold",         (25, 250, 1000),        ""),
    ("combos",    "Combo master",        "Combos sold",                (10, 100, 500),         ""),
    ("days",      "Open for business",   "Days open",                  (7, 30, 120),           ""),
]
TROPHY_PRIZE = [500, 2000, 5000]      # cents: bronze, silver, gold
EXTRA_SUPPLIES = POP_SUPPLIES + [COCOA_SUPPLY]       # bought on the Extras screen, priced by pop_prices
EXTRA_KEYS = [x[0] for x in EXTRA_SUPPLIES]
