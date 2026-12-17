# script: rules
# Every number in Counterpoint is here, and every person. The cases themselves are
# cases/*.txt (made into the CASES script by the build, which checks each one can be
# solved); the case script is the rules that play them, and the screens only show.
#
# You are Juno Reyes, a new defense lawyer in the harbour city of Port Merrow. A case
# is two halves: INVESTIGATION (look round places, talk to people, gather evidence into
# the Court Record) and the TRIAL (cross-examine witnesses: press a statement to hear
# more, or present the evidence that proves it wrong, and shout "Objection!").
# A wrong objection costs some of the judge's patience; lose all of it and the court
# finds your client guilty, and you go back to the last moment the case was safe.
#
# The board is CASES SOLVED.

import math
import random

VIEW_W, VIEW_H = 1024, 576
# While examining, the words shrink to a strip along the bottom and whoever is there steps out
# of the picture, so all of it can be looked at: a place's spots must lie above the strip.
LOOK_BOTTOM = VIEW_H - 76
FPS = 60

PATIENCE = 5                # the judge's patience: a wrong objection or answer costs one
TYPE_SPEED = 1.6            # letters a step as words are written out
TYPE_FAST = 6               # ...while Space, Enter or the mouse is held
SHOUT_STEPS = 70            # how long an "Objection!" stays up
GAVEL_STEPS = 40
VERDICT_STEPS = 150
GOT_STEPS = 0               # a new piece of evidence waits for a click (it's read, not timed)

# ---- the people
# `seat`: where they stand in court (the picture behind them there), `moods`: the
# faces they have (the first is how they usually look). `colours` are the stand-ins'
# (hair, clothes, skin) until Gemini's portraits are cut in.
PEOPLE = {
    "juno":   {"name": "Juno",   "full": "Juno Reyes",      "seat": "defense",
               "moods": ["normal", "think", "shock", "confident", "sweat"],
               "colours": ("#2a1d1a", "#24406a", "#c98e66")},
    "teo":    {"name": "Teo",    "full": "Teo Lind",        "seat": "defense",
               "moods": ["normal", "happy", "worried", "think"],
               "colours": ("#d9a441", "#c2563a", "#e2b08a")},
    "judge":  {"name": "Judge",  "full": "Judge Ada Oduya", "seat": "judge",
               "moods": ["normal", "stern", "surprised"],
               "colours": ("#cfcfcf", "#1c1c22", "#7a4e33")},
    "vance":  {"name": "Vance",  "full": "Prosecutor Corwin Vance", "seat": "prosecution",
               "moods": ["normal", "smug", "angry", "shock", "worried", "grateful"],
               "colours": ("#a8b4c4", "#5a2338", "#e6c3a4")},
    "milo":   {"name": "Milo",   "full": "Milo Hart",       "seat": "witness",
               "moods": ["normal", "sad", "worried", "happy"],
               "colours": ("#6b4a2e", "#4f7a5a", "#efc9a8")},
    "pell":   {"name": "Pell",   "full": "Detective Sam Pell", "seat": "witness",
               "moods": ["normal", "think", "sweat"],
               "colours": ("#3a3a3a", "#8a6a40", "#b98563")},
    "dunn":   {"name": "Dunn",   "full": "Victor Dunn",     "seat": "witness",
               "moods": ["normal", "smug", "sweat", "angry", "broken"],
               "colours": ("#5c5c5c", "#2e3e5c", "#d9a988")},
    "odette": {"name": "Odette", "full": "Odette Crane",    "seat": "witness",
               "moods": ["normal", "worried"],
               "colours": ("#8a2f2f", "#4a4a5e", "#f0d0b8")},
    # case 2: The Regatta Cup
    "rosa":   {"name": "Rosa",   "full": "Rosa Quill",      "seat": "witness",
               "moods": ["normal", "worried", "defiant", "happy"],
               "colours": ("#c0602a", "#d8c24a", "#f2c8a8")},
    "hale":   {"name": "Hale",   "full": "Commodore Bertram Hale", "seat": "witness",
               "moods": ["normal", "smug", "sweat", "angry", "broken"],
               "colours": ("#eeeeee", "#1d2c4e", "#efc4a4")},
    "marisol": {"name": "Marisol", "full": "Marisol Vega",  "seat": "witness",
               "moods": ["normal", "nervous", "sad", "brave"],
               "colours": ("#2a1e1a", "#e8e2d4", "#c48a62")},
    # case 3: The Gull at Dawn
    "isla":   {"name": "Isla",   "full": "Isla Marsh",      "seat": "witness",
               "moods": ["normal", "think", "sad", "happy"],
               "colours": ("#dcdcdc", "#4e7a6a", "#f0d2bc")},
    "felix":  {"name": "Felix",  "full": "Felix Tarrant",   "seat": "witness",
               "moods": ["normal", "smug", "sweat", "angry", "broken"],
               "colours": ("#3a2a20", "#6a3a6a", "#e8c2a2")},
    # case 4: The Harbor Charter (Vance is the one charged: a case's `seats:` puts him at the witness stand)
    "thorne": {"name": "Thorne", "full": "Prosecutor Iris Thorne", "seat": "prosecution",
               "moods": ["normal", "smug", "angry", "shock"],
               "colours": ("#1a1a1a", "#3a4a5a", "#d8b090")},
    "bram":   {"name": "Bram",   "full": "Bram Ellery",     "seat": "witness",
               "moods": ["normal", "nervous", "sad", "brave"],
               "colours": ("#8a6a3a", "#5a6a4a", "#f0ccb0")},
    "pike":   {"name": "Pike",   "full": "Desmond Pike",    "seat": "witness",
               "moods": ["normal", "smug", "sweat", "angry", "broken"],
               "colours": ("#c8c0b0", "#2a2a2a", "#e0b894")},
}
NARRATOR = "~"              # a line nobody says: shown without a name
# While investigating you see what Juno sees: she isn't drawn while someone else is there. (Teo was once here too,
# and the opening scene at the office, just the two of them, showed an empty room.)
UNSEEN = ["juno"]

# Where each seat is in court (its picture is court_<seat>).
SEATS = ["defense", "prosecution", "witness", "judge"]

# What the evidence icons can be (stand-ins are drawn for each until Gemini's are cut in).
ICONS = ["paper", "map", "photo", "case", "boots", "notice", "mop", "prints", "statement", "lens", "key", "badge",
         "logbook", "projector", "cloth", "tin", "postcard", "paint", "receipt", "tag", "letter", "ticket", "watch",
         "camera",
         "keycard", "tube", "charter", "blueprint",
         "award_lens", "award_cup", "award_gull", "award_charter", "award_spotless", "award_eye", "award_ear",
         "award_links", "award_press", "award_comeback", "award_all", "award_record",
         "photo_boots", "photo_dinner", "photo_painting", "photo_party"]
# The first two dozen are Gemini's two icon sheets (12 each, in their order), then the third's sixteen
# (four for case 4 and the awards' twelve emblems). A "photo_" icon is one of
# Teo's photos (PHOTOS in cut_sheets.py): Gemini's polaroid with a picture in it, a piece of a place or a
# whole picture of its own. Each also has a big picture, big_<icon>, which a `> point` shows: the
# sheet's own photo showed a display case, and the boots' photo said boots.
SHEET_ICONS = 40

# The cases in the order they're played. A case past the last one built says it's coming.
CASE_ORDER = ["lens", "cup", "gull", "charter"]
COMING = []

# ---- awards: earned as a case is solved (read from the case as it ends, `awards_for`), kept across
# games (save "awards"), told once each by a toast. (key, name, what earns it, its emblem)
AWARDS = [
    ("lens", "Lights On", "Solve The Merrow Light.", "award_lens"),
    ("cup", "Fair Winds", "Solve The Regatta Cup.", "award_cup"),
    ("gull", "True Colors", "Solve The Gull at Dawn.", "award_gull"),
    ("charter", "The Town's Own", "Solve The Harbor Charter.", "award_charter"),
    ("spotless", "Spotless", "Win a trial without one wrong answer.", "award_spotless"),
    ("eye", "Eagle Eye", "Examine every spot in a case.", "award_eye"),
    ("ear", "Good Listener", "Untie every knot in a case that has some.", "award_ear"),
    ("links", "Connect the Dots", "Make every deduction in a case that has some.", "award_links"),
    ("press", "Hard Questions", "Press every statement in a trial.", "award_press"),
    ("comeback", "Second Wind", "Run out of patience, then win the case anyway.", "award_comeback"),
    ("record", "Full Record", "Win a trial with every piece of evidence found.", "award_record"),
    ("all", "Counselor of Port Merrow", "Solve every case.", "award_all"),
]
