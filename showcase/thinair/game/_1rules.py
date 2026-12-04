# script: rules
# Thin Air: every number in the game. A word game of rare answers: each prompt asks
# for one thing in a group ("Name a country in Africa"); any right answer counts,
# and the rarer it is, the more it scores and the higher Pip the goat climbs, from
# the meadow up the mountain, past the summit, through the clouds and out to space.
#
# How rare an answer is comes from the lists (the lists scripts): each list is written
# most familiar first, and an answer's tier is where it falls in its prompt's own
# answers (TIER_SHARES). Nothing anyone types is kept or sent anywhere.

VIEW_W, VIEW_H = 1280, 720

# ---- a day's climb: the same PROMPTS_A_DAY prompts for everyone that day
PROMPTS_A_DAY = 7
SECONDS = 25                # to answer each prompt
STEPS = 60                  # steps a second

# ---- tiers: (key, name, points, share of a prompt's answers, most familiar first)
TIERS = [
    ("worn",  "Well-worn",  10, 0.15),
    ("find",  "Good find",  25, 0.20),
    ("rare",  "Rare",       50, 0.25),
    ("vrare", "Very rare",  75, 0.25),
    ("thin",  "Thin Air",  100, 0.15),
]
TIER_NAMES = {k: n for k, n, _, _ in TIERS}
TIER_POINTS = {k: p for k, _, p, _ in TIERS}
TIER_COLOURS = {"worn": "#9aa7b0", "find": "#5cc46a", "rare": "#3aa0f0", "vrare": "#b06af0", "thin": "#ffcf3a"}
MOST_POINTS = PROMPTS_A_DAY * TIERS[-1][2]

# ---- answers: a little spelling is forgiven (edits, i.e. a letter wrong, missing,
# extra or two swapped), more for longer words; short words must be exact
FORGIVE = [(5, 1), (9, 2)]       # (from this many letters, this many edits)
LONGEST_ANSWER = 30

# ---- prompts: a prompt needs at least this many answers, so tiers mean something
FEWEST_ANSWERS = 8
LETTER_FEWEST = 12               # a "starts with" prompt is made for letters with this many
LETTERS_A_DAY = 3                # "starts with" prompts in one day, at most

# ---- the climb: Pip's height is the day's points; the world is ZONES stacked up,
# each ZONE_POINTS of the climb tall and one screen high
ZONE_POINTS = 100
ZONES = [
    # (key, name)
    ("meadow",   "The Meadow"),
    ("foothills", "The Foothills"),
    ("slopes",   "The High Slopes"),
    ("summit",   "The Summit"),
    ("clouds",   "Above the Clouds"),
    ("sky",      "The High Sky"),
    ("space",    "Space"),
    ("moon",     "The Moon"),
]
ZONE_NAMES = {k: n for k, n in ZONES}
WORLD_H = VIEW_H * len(ZONES)
CLIMB_SPEED = 0.6                # points' worth of height Pip climbs a step, at most
PIP_X, PIP_WANDER = 270, 90      # Pip's path on the screen's left (the panels are on the right)
PIP_FOOT = 120                   # Pip's feet at 0 points, above the world's bottom
PIP_ON_SCREEN = 540              # the camera keeps Pip's feet this far down the screen

# ---- saving
SAVE_DAY = "day"                 # today's climb, as far as it's gone
SAVE_BEST = "best"
SAVE_DAYS = "days"               # {ordinal: total} of every day climbed

# ---- the lists and prompts (filled by the lists scripts, read by the words script)
LISTS = {}       # key -> {"one": "a country", "text": "Display|alias:tag, ..."}
PROMPTS = []     # (list key, filter, words): see the words script for filters
LETTERS = []     # list keys that get "starts with" prompts made for them


def add_list(key, one, text):
    """A list: `one` names one of it ("a country"); `text` is its answers, most familiar
    first, separated by commas or new lines. An answer is "Shown|other way|other way:tag tag"."""
    LISTS[key] = {"one": one, "text": text}


def ask(key, filt, words):
    PROMPTS.append((key, filt, words))

# ---- unlimited (the kids' ask, 2026-12-04): random prompts one after another for as long as
# you last; time running out pops one of your balloons, and the run ends with the last. Its
# own board, UNLIMITED_BOARD (the most points in one run), beside the daily one.
UNLIMITED_BOARD = "Unlimited"
UNLIMITED_LIVES = 3
UNLIMITED_SCALE = 4              # a run's points per point of Pip's height: the moon is 4 × 700 away
SAVE_UNLIMITED_BEST = "unlimited_best"
