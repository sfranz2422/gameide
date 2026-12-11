# script: rules
# Every number in Duskbell is here. The rules that use them are the hero, story and
# battle scripts; the screens only show what those rules decide.
#
# The rules are the System Reference Document 5.1's (CC-BY-4.0, credited on the title
# and in the README): ability scores and their modifiers, a d20 plus a modifier against
# a Difficulty Class, Armor Class, hit dice, proficiency, spell slots, and the monsters'
# own numbers. The world, its people and its story are Duskbell's own.
#
# The board is RENOWN: each deed (a quest done, a foe beaten, a secret found) pays its
# renown once, ever, whichever hero did it, so a new hero of another class finds more.

VIEW_W, VIEW_H = 1024, 576
FPS = 60

# ---- abilities
ABILITIES = ["str", "dex", "con", "int", "wis", "cha"]
ABILITY_NAMES = {"str": "Strength", "dex": "Dexterity", "con": "Constitution",
                 "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
STANDARD_SET = [15, 14, 13, 12, 10, 8]      # the SRD's standard array
ROLLED_DICE = 4                             # rolling: 4d6, the lowest die dropped, six times

# Skills, and the ability each uses.
SKILLS = {
    "athletics": "str",
    "acrobatics": "dex", "stealth": "dex", "thieves": "dex",
    "arcana": "int", "history": "int", "investigation": "int", "religion": "int",
    "insight": "wis", "medicine": "wis", "perception": "wis", "survival": "wis",
    "persuasion": "cha", "intimidation": "cha", "deception": "cha",
    "nature": "int", "animal": "wis",
}
SKILL_NAMES = {"thieves": "Thieves' Tools", "animal": "Animal Handling"}


def skill_name(s):
    return SKILL_NAMES.get(s, s.capitalize())


def modifier(score):
    """An ability score's modifier: 10 or 11 is +0, every 2 more is +1 (8 is -1)."""
    return (score - 10) // 2


# ---- a hero alone: the SRD's monsters are reckoned against a party of four, so a
# Duskbell hero is tougher than the book's. At 1st level their hit points are the hit
# die TWICE over, plus Constitution (the book: once). Later levels are the book's.
SOLO_FIRST_HP = 2

# ---- levels: the XP to reach each, and the proficiency bonus at each
XP_AT = [0, 300, 900, 2700, 6500]
LEVEL_MOST = 5
PROFICIENCY = [2, 2, 2, 2, 3]

# ---- the four classes
# `order`: which abilities get the biggest scores, best first. `hit`: the hit die;
# a level's hit points past the first are its average (the SRD's fixed value).
# `saves`: saving throws the class is proficient in. `armor`: base AC and whether
# Dexterity adds (`dex`: True, or the most it adds). `weapon`: the attack it makes.
CLASSES = {
    "fighter": {
        "name": "Fighter", "hit": 10, "order": ["str", "con", "dex", "wis", "cha", "int"],
        "saves": ["str", "con"], "skills": ["athletics", "intimidation", "perception"],
        "armor": {"name": "chain mail and shield", "base": 18, "dex": 0},
        "weapons": ["longsword", "handaxe"],
        "blurb": "Armour and a long blade. Hits hard, takes hits, and gets a second wind.",
    },
    "rogue": {
        "name": "Rogue", "hit": 8, "order": ["dex", "con", "int", "wis", "cha", "str"],
        "saves": ["dex", "int"], "skills": ["stealth", "thieves", "acrobatics", "perception", "investigation", "deception"],
        "expert": ["stealth", "thieves"],
        "armor": {"name": "leather armour", "base": 11, "dex": 99},
        "weapons": ["shortsword", "shortbow"],
        "blurb": "Quiet, quick and sharp. Strikes from hiding for extra damage; opens locks.",
    },
    "wizard": {
        "name": "Wizard", "hit": 6, "order": ["int", "con", "dex", "wis", "cha", "str"],
        "saves": ["int", "wis"], "skills": ["arcana", "history", "investigation"],
        "armor": {"name": "mage armour", "base": 13, "dex": 99},
        "weapons": ["quarterstaff"],
        "blurb": "Frail, but knows spells: fire from a fingertip, darts that never miss.",
    },
    "cleric": {
        "name": "Cleric", "hit": 8, "order": ["wis", "con", "str", "dex", "cha", "int"],
        "saves": ["wis", "cha"], "skills": ["religion", "medicine", "insight"],
        "armor": {"name": "chain mail and shield", "base": 18, "dex": 0},
        "weapons": ["mace"],
        "blurb": "A keeper of the dawn. Heals wounds, drives back the restless with holy light.",
    },
}
CLASS_ORDER = ["fighter", "rogue", "wizard", "cleric"]
NAMES = {
    "fighter": ["Brannoc", "Isolde", "Garrick", "Maud"],
    "rogue": ["Wren", "Corvin", "Sable", "Tibbs"],
    "wizard": ["Edda", "Fennick", "Orla", "Thessaly"],
    "cleric": ["Aldous", "Merrin", "Rosalind", "Hew"],
}

# ---- weapons: dice, damage type, which ability, reach or range (squares of 5 feet)
WEAPONS = {
    "longsword": {"name": "Longsword", "dice": "1d8", "type": "slashing", "ability": "str", "reach": 1},
    "handaxe": {"name": "Handaxe", "dice": "1d6", "type": "slashing", "ability": "str", "range": 4, "long": 12},
    "shortsword": {"name": "Shortsword", "dice": "1d6", "type": "piercing", "ability": "dex", "reach": 1},
    "shortbow": {"name": "Shortbow", "dice": "1d6", "type": "piercing", "ability": "dex", "range": 16, "long": 64},
    "quarterstaff": {"name": "Quarterstaff", "dice": "1d6", "type": "bludgeoning", "ability": "str", "reach": 1},
    "mace": {"name": "Mace", "dice": "1d6", "type": "bludgeoning", "ability": "str", "reach": 1},
}

# ---- spells: slots by level (index = hero level - 1), then the spells themselves
SLOTS = {
    "wizard": [[2], [3], [4, 2], [4, 3], [4, 3, 2]],
    "cleric": [[2], [3], [4, 2], [4, 3], [4, 3, 2]],
}
# kind: "attack" (a spell attack roll), "save" (the foe saves against your DC),
# "auto" (always hits), "heal". `slot` 0 is a cantrip: cast as often as you like.
SPELLS = {
    "fire_bolt": {"name": "Fire Bolt", "class": "wizard", "slot": 0, "kind": "attack", "dice": "1d10",
                  "type": "fire", "range": 24, "dice5": "2d10", "words": "A mote of fire. 1d10 fire (2d10 from level 5)."},
    "ray_of_frost": {"name": "Ray of Frost", "class": "wizard", "slot": 0, "kind": "attack", "dice": "1d8",
                     "type": "cold", "range": 12, "slow": True, "dice5": "2d8",
                     "words": "A pale ray. 1d8 cold (2d8 from level 5), and it slows."},
    "magic_missile": {"name": "Magic Missile", "class": "wizard", "slot": 1, "kind": "auto", "dice": "1d4+1",
                      "darts": 3, "type": "force", "range": 24, "words": "Three darts that never miss: 1d4+1 force each."},
    "burning_hands": {"name": "Burning Hands", "class": "wizard", "slot": 1, "kind": "save", "save": "dex",
                      "dice": "3d6", "type": "fire", "range": 1, "cone": 3, "half": True,
                      "words": "A fan of flame. Everything near you in a cone: 3d6 fire."},
    "scorching_ray": {"name": "Scorching Ray", "class": "wizard", "slot": 2, "kind": "attack", "dice": "2d6",
                      "rays": 3, "type": "fire", "range": 24, "words": "Three rays, each 2d6 fire."},
    "sacred_flame": {"name": "Sacred Flame", "class": "cleric", "slot": 0, "kind": "save", "save": "dex",
                     "dice": "1d8", "type": "radiant", "range": 12, "dice5": "2d8",
                     "words": "Holy light falls on a foe: 1d8 radiant (2d8 from level 5)."},
    "guiding_bolt": {"name": "Guiding Bolt", "class": "cleric", "slot": 1, "kind": "attack", "dice": "4d6",
                     "type": "radiant", "range": 24, "words": "A bolt of light: 4d6 radiant."},
    "cure_wounds": {"name": "Cure Wounds", "class": "cleric", "slot": 1, "kind": "heal", "dice": "1d8",
                    "range": 0, "words": "Heals 1d8 + Wisdom (+3 more: Life cleric)."},
    "spiritual_weapon": {"name": "Spiritual Weapon", "class": "cleric", "slot": 2, "kind": "attack", "dice": "1d8",
                         "type": "force", "range": 12, "words": "A blade of light strikes: 1d8 + Wisdom force."},
    # Fireball catches everything within `burst` squares of where it lands, YOU too
    "fireball": {"name": "Fireball", "class": "wizard", "slot": 3, "kind": "save", "save": "dex",
                 "dice": "8d6", "type": "fire", "range": 24, "burst": 4, "half": True,
                 "words": "8d6 fire to everything within 4 squares of where it bursts (you too!)."},
    # Spirit Guardians: an aura. A foe starting its turn within `aura` squares is hurt and slowed.
    "spirit_guardians": {"name": "Spirit Guardians", "class": "cleric", "slot": 3, "kind": "aura", "save": "wis",
                         "dice": "3d8", "type": "radiant", "aura": 3, "rounds": 10, "half": True, "range": 0,
                         "words": "Bright spirits circle you for 10 rounds: a foe starting its turn within 3 squares takes 3d8 radiant (half if it saves) and is slowed."},
}
LIFE_BONUS = 2              # a Life cleric's healing spell adds 2 + the slot's level

# ---- class features, by the level they come at
FEATURES = {
    "fighter": {1: ["second_wind"], 2: ["action_surge"], 3: ["improved_critical"], 4: ["asi"], 5: ["extra_attack"]},
    "rogue": {1: ["sneak_attack"], 2: ["cunning_action"], 3: ["fast_hands"], 4: ["asi"], 5: ["uncanny_dodge"]},
    "wizard": {1: ["arcane_recovery"], 2: [], 3: [], 4: ["asi"], 5: []},
    "cleric": {1: ["life_domain"], 2: ["turn_undead"], 3: [], 4: ["asi"], 5: ["destroy_undead"]},
}
ASI_GAIN = 2                # level 4: the class's best ability goes up by this (never past 20)
DESTROY_CR = 0.5            # level 5 cleric: turned restless this weak are destroyed outright
FEATURE_WORDS = {
    "second_wind": "Second Wind: once a rest, a bonus action heals 1d10 + your level.",
    "action_surge": "Action Surge: once a rest, a second action on your turn.",
    "improved_critical": "Improved Critical: a 19 or 20 on the die is a critical hit.",
    "sneak_attack": "Sneak Attack: once a turn, extra dice when you strike with advantage (Hide first).",
    "cunning_action": "Cunning Action: Dash, Disengage or Hide as a bonus action.",
    "fast_hands": "Fast Hands: a potion or holy water as a bonus action.",
    "arcane_recovery": "Arcane Recovery: a short rest brings back a spell slot.",
    "life_domain": "Disciple of Life: healing spells heal 2 + the spell's level more.",
    "turn_undead": "Turn Undead: the restless near you must flee from your holy symbol.",
    "asi": "Ability Score Improvement: your best ability rose by 2.",
    "extra_attack": "Extra Attack: you strike twice when you take the Attack action.",
    "uncanny_dodge": "Uncanny Dodge: once a round, the first hit on you does half damage.",
    "destroy_undead": "Destroy Undead: weak restless that fail against your Turn Undead are destroyed.",
}
SNEAK_DICE = [1, 1, 2, 2, 3]        # d6s of sneak attack at each level
TURN_RANGE = 6                      # squares: turn undead reaches this far
TURN_ROUNDS = 3

# ---- things you carry
ITEMS = {
    "potion": {"name": "Potion of Healing", "dice": "2d4+2", "price": 10,
               "words": "Drink it: heal 2d4 + 2."},
    # thrown as an improvised weapon: a ranged attack with Dexterity, no proficiency
    "holy_water": {"name": "Holy Water", "dice": "2d6", "type": "radiant", "range": 4, "price": 8,
                   "words": "Throw it at the restless (a ranged attack): 2d6 radiant."},
}

# ---- gear: armour bought at the forge, magic found on quests. `slot`: one of each kind
# is worn (a new one replaces the old). armour: `base` AC and the most Dexterity adds.
# Bonuses: `hit` and `dmg` to weapon attacks, `spell` to spell attacks, `ac`, `saves`.
# `magic` weapons overcome the resistance of creatures that shrug off ordinary steel.
GEAR = {
    "studded_leather": {"name": "Studded Leather", "slot": "armour", "classes": ["rogue"], "base": 12, "dex": 99,
                        "price": 25, "words": "Armour for a rogue: AC 12 + Dexterity."},
    "splint": {"name": "Splint Armour", "slot": "armour", "classes": ["fighter", "cleric"], "base": 19, "dex": 0,
               "price": 60, "words": "Heavy plates over mail, with your shield: AC 19."},
    "weir_blade": {"name": "The Weir-Warden's Edge", "slot": "weapon", "hit": 1, "dmg": 1, "magic": True,
                   "words": "+1 to hit and damage with your weapons, and they count as magic."},
    "rowan_wand": {"name": "Rowan Wand", "slot": "focus", "spell": 1,
                   "words": "+1 to your spell attacks and to the DC to resist your spells."},
    "cloak_of_protection": {"name": "Cloak of Protection", "slot": "cloak", "ac": 1, "saves": 1,
                            "words": "+1 to your Armor Class and saving throws."},
}

# ---- resting
INN_PRICE = 2               # gold for a bed at the Lantern: a long rest
SHORT_REST_DICE = True      # a short rest spends hit dice to heal

# ---- the battle grid
SQUARE = 48                 # pixels a square, as drawn
GRID_X, GRID_Y = 256, 48    # where the grid starts on the screen
GRID_W, GRID_H = 16, 10     # the most squares a map has across and down
SPEED = 6                   # squares a turn (30 feet)

# ---- monsters, from the SRD 5.1. `attacks`: name, to hit, dice, damage type, reach
# (or range). `xp` is the SRD's; `passive` its passive Perception (what a hiding hero's Stealth must beat). `undead` matters to holy water and Turn Undead.
MONSTERS = {
    "giant_rat": {"passive": 10, "name": "Giant Rat", "ac": 12, "hp": "2d6", "speed": 6, "dex": 2, "saves": {"wis": 0, "dex": 2},
                  "attacks": [["Bite", 4, "1d4+2", "piercing", 1]], "xp": 25, "pack": True},
    "zombie": {"passive": 8, "name": "Fen Shambler", "ac": 8, "hp": "3d8+9", "speed": 4, "dex": -2, "saves": {"wis": 0, "dex": -2},
               "attacks": [["Slam", 3, "1d6+1", "bludgeoning", 1]], "xp": 50, "undead": True, "fortitude": True, "cr": 0.25},
    "skeleton": {"passive": 9, "name": "Skeleton", "ac": 13, "hp": "2d8+4", "speed": 6, "dex": 2, "saves": {"wis": -1, "dex": 2},
                 "attacks": [["Shortsword", 4, "1d6+2", "piercing", 1]], "xp": 50, "undead": True,
                 "vulnerable": ["bludgeoning"], "immune": ["poison"], "cr": 0.25},
    "skeleton_archer": {"passive": 9, "name": "Skeleton Archer", "ac": 13, "hp": "2d8+4", "speed": 6, "dex": 2,
                        "saves": {"wis": -1, "dex": 2},
                        "attacks": [["Shortbow", 4, "1d6+2", "piercing", 16]], "xp": 50, "undead": True,
                        "vulnerable": ["bludgeoning"], "immune": ["poison"], "keeps_away": True, "cr": 0.25},
    "shadow": {"passive": 10, "name": "Shadow", "ac": 12, "hp": "3d8+3", "speed": 8, "dex": 2, "saves": {"wis": 0, "dex": 2},
               "attacks": [["Strength Drain", 4, "2d6+2", "necrotic", 1]], "xp": 100, "undead": True,
               "resist": ["fire", "cold"], "steel": True, "vulnerable": ["radiant"], "cr": 0.5},
    # Duskbell's own: the sexton who rang the bell, kept ringing by it. The rope holds
    # him back: he's slow (20 feet), but his lash reaches 10.
    "hollow_sexton": {"passive": 12, "name": "The Hollow Sexton", "ac": 13, "hp": "fixed 32", "speed": 4, "dex": 1,
                      "saves": {"wis": 2, "dex": 1},
                      "attacks": [["Bell-Rope Lash", 4, "1d8+2", "bludgeoning", 2]], "xp": 450, "undead": True,
                      "resist": ["necrotic"], "calls": {"at": 0.5, "kind": "skeleton", "n": 2}, "cr": 2},
    # ---- chapter two: the fen and the wood. An attack's sixth part is what else a hit does:
    # `knock` (a Strength save at that DC or you're knocked prone), `poison` (dice, and the
    # Constitution save DC that halves them). `glides`: rough ground doesn't slow it.
    "giant_frog": {"passive": 12, "name": "Giant Frog", "ac": 11, "hp": "4d8", "speed": 6, "dex": 1,
                   "saves": {"wis": 0, "dex": 1}, "glides": True,
                   "attacks": [["Bite", 3, "1d6+1", "piercing", 1]], "xp": 50},
    "will_o_wisp": {"passive": 12, "name": "Will-o'-Wisp", "ac": 19, "hp": "fixed 18", "speed": 10, "dex": 9,
                    "saves": {"wis": 0, "dex": 9}, "glides": True, "undead": True, "cr": 2,
                    "immune": ["lightning", "poison"], "resist": ["cold", "fire", "necrotic"], "steel": True,
                    "attacks": [["Shock", 4, "2d8", "lightning", 1]], "xp": 450},
    "wolf": {"passive": 13, "name": "Wolf", "ac": 13, "hp": "2d8+2", "speed": 8, "dex": 2,
             "saves": {"wis": 1, "dex": 2}, "pack": True,
             "attacks": [["Bite", 4, "2d4+2", "piercing", 1, {"knock": 11}]], "xp": 50},
    "dire_wolf": {"passive": 13, "name": "Dire Wolf", "ac": 14, "hp": "5d10+10", "speed": 10, "dex": 2,
                  "saves": {"wis": 1, "dex": 2}, "pack": True,
                  "attacks": [["Bite", 5, "2d6+3", "piercing", 1, {"knock": 13}]], "xp": 200},
    # the web: a ranged attack that holds you fast (Strength (Athletics) DC 12 to break free),
    # ready again on a 5 or 6
    "giant_spider": {"passive": 10, "name": "Giant Spider", "ac": 14, "hp": "4d10+4", "speed": 6, "dex": 3,
                     "saves": {"wis": 0, "dex": 3}, "glides": True,
                     "attacks": [["Bite", 5, "1d8+3", "piercing", 1, {"poison": ["2d8", 11]}]], "xp": 200,
                     "web": {"hit": 5, "range": 6, "dc": 12, "ready_on": 5}},
    # ---- chapter three: Mourning Vale. `multi`: how many times it attacks a turn.
    "specter": {"passive": 10, "name": "Specter", "ac": 12, "hp": "5d8", "speed": 10, "dex": 2,
                "saves": {"wis": 0, "dex": 2}, "glides": True, "undead": True, "cr": 1, "steel": True,
                "immune": ["necrotic", "poison"], "resist": ["acid", "cold", "fire", "lightning", "thunder"],
                "attacks": [["Chill Touch", 4, "3d6", "necrotic", 1]], "xp": 200},
    "animated_armor": {"passive": 6, "name": "Animated Armour", "ac": 18, "hp": "6d8+6", "speed": 5, "dex": 0,
                       "saves": {"wis": -4, "dex": 0}, "multi": 2, "immune": ["poison", "psychic"],
                       "attacks": [["Slam", 4, "1d6+2", "bludgeoning", 1]], "xp": 200},
    "wight": {"passive": 13, "name": "Wight", "ac": 14, "hp": "6d8+18", "speed": 6, "dex": 2,
              "saves": {"wis": 1, "dex": 2}, "undead": True, "cr": 3, "multi": 2, "steel": True,
              "resist": ["necrotic"], "immune": ["poison"],
              "attacks": [["Longsword", 4, "1d8+2", "slashing", 1]], "xp": 700},
    # Duskbell's own: the bellfounder, who casts bells to call back the ones he lost. Not
    # restless himself. His hammer reaches; every few rounds he strikes the bell he carries
    # (`toll`: everyone within `r` squares makes a Constitution save or takes the dice,
    # half on a save; ready again on a 5 or 6), and at half he calls his armour to him.
    "bellfounder": {"passive": 14, "name": "Aldric Thorne, Bellfounder", "ac": 14, "hp": "fixed 60", "speed": 6,
                    "dex": 1, "saves": {"wis": 3, "dex": 1, "con": 3}, "multi": 2,
                    "attacks": [["Founder's Hammer", 5, "1d8+3", "bludgeoning", 1]], "xp": 1800,
                    "toll": {"r": 2, "dice": "2d8", "type": "thunder", "dc": 13, "ready_on": 5},
                    "calls": {"at": 0.5, "kind": "animated_armor", "n": 1}},
}
PHYSICAL = ("bludgeoning", "piercing", "slashing")

# ---- renown: what each kind of deed pays (the scenes and fights name the deeds)
FOE_RENOWN = 1              # each kind of foe, the first time any hero of yours beats one
CLASS_FINISH = 10           # a quest finished as a class not yet used for it

# ---- awards: read from the deeds, so every hero's deeds count and an older save has
# what it earned. `all`: every one of these deeds; `any`: at least one; `prefix`: this
# many deeds starting so ("foe:" is a kind of foe beaten); `renown`: at least this much.
AWARDS = [
    {"key": "rats", "name": "Rat-Catcher", "words": "Clear the Lantern's cellar.", "all": ["quest:cellar"]},
    {"key": "bell", "name": "Bell-Silencer", "words": "Quiet the bell of Ashby Fen.", "all": ["quest:bell"]},
    {"key": "weir", "name": "Lost and Found", "words": "Bring Pell Reed home from the marsh.", "all": ["quest:weir"]},
    {"key": "wood", "name": "Shepherd", "words": "Make the high folds safe.", "all": ["quest:wood"]},
    {"key": "vale", "name": "The Last Bell", "words": "End the curse at Mourning Vale.", "all": ["quest:vale"]},
    {"key": "quiet", "name": "Light Feet", "words": "Slip past three fights unseen.",
     "prefix": ["sneak:", 3]},
    {"key": "calm", "name": "Calm Hands", "words": "Calm the wolves and their leader.", "all": ["calm:wolves", "calm:den"]},
    {"key": "mercy", "name": "Mercy", "words": "End the curse without a blow at the end.", "all": ["ending:mercy"]},
    {"key": "rung", "name": "The True Note", "words": "Ring the great bell true.", "all": ["ending:rung"]},
    {"key": "hammer", "name": "Bell-Breaker", "words": "Break the last mould.", "all": ["ending:broken"]},
    {"key": "endings", "name": "Every Ending", "words": "See all three endings.",
     "all": ["ending:mercy", "ending:rung", "ending:broken"]},
    {"key": "bestiary", "name": "Bestiary", "words": "Beat every kind of foe in Duskbell.", "prefix": ["foe:", len(MONSTERS)]},
    {"key": "classes", "name": "Four Heroes", "words": "End the curse as every class.",
     "all": ["quest:vale:fighter", "quest:vale:rogue", "quest:vale:wizard", "quest:vale:cleric"]},
    {"key": "famous", "name": "Famous", "words": "Reach 150 renown.", "renown": 150},
    {"key": "legend", "name": "Legend", "words": "Reach 350 renown.", "renown": 350},
]

# ---- the dice shown on screen
ROLL_SHOW = 54              # steps a d20 tumbles before it lands
