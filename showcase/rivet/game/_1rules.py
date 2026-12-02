# script: rules
# Every number in Clockwork Rivet, in one place. Change one, press Play, feel it.
# The build and the route checker (check_routes.py) read this file too, so tuning
# the jump re-checks that every level can still be finished.

VIEW_W, VIEW_H = 768, 432
TILE = 32

# ---- Rivet's body: the box around the feet (origin at the bottom middle)
SMALL_W, SMALL_H = 20, 28
BIG_W, BIG_H = 24, 52
CROUCH_H = 28            # a big Rivet crouching fits under a one-tile gap

# ---- running (pixels a step; the game runs 60 steps a second)
WALK_MAX = 3.0
RUN_MAX = 5.2            # holding Run (X / Shift)
ACCEL = 0.12             # speeding up
FRICTION = 0.18          # slowing on the ground with no key held
SKID = 0.4               # pressing the other way: the skid
AIR_TURN = 0.24          # changing direction in the air
# ---- ice: the same, slippery (ICE_GRIP of each)
ICE_ACCEL = 0.05
ICE_FRICTION = 0.024
ICE_SKID = 0.08

# ---- jumping
JUMP_SPEED = 9.2         # straight up from standing...
JUMP_RUN_BONUS = 0.3     # ...and this much more for each pixel a step of running speed
GRAVITY_HOLD = 0.36      # rising with Jump held: a long, floaty jump
GRAVITY = 1.1           # otherwise: let go early and the jump is short
MAX_FALL = 9.0
COYOTE = 5               # steps after walking off a ledge that a jump still works
JUMP_BUFFER = 6          # steps before landing that a jump press is remembered
STOMP_BOUNCE = 7.2       # off an enemy's head...
STOMP_BOUNCE_HELD = 10.4  # ...higher with Jump held
NUDGE = 10                # a jump that clips a block's corner by this much slides past it

# ---- being hurt
HURT_TIME = 100          # steps of flashing after shrinking, when nothing hurts
DEATH_WAIT = 150         # steps between dying and going back to the map

# ---- power: what Rivet is
SMALL, GEARED, SPARKED, PROP = 0, 1, 2, 3
POWER_OF = {"gear": GEARED, "spark": SPARKED, "prop": PROP}
POWER_NAMES = ["Rivet", "Geared Rivet", "Spark Rivet", "Propeller Rivet"]
PROP_FALL = 2.0          # Propeller Rivet falls no faster than this with Jump held

# ---- water: a stroke for each press of Jump, sinking gently
SWIM_MAX = 2.8
SWIM_STROKE = 5.0
SWIM_GRAVITY = 0.16
SWIM_SINK = 2.4
# ---- belts carry what stands on them; honey holds it back
BELT_SPEED = 1.4
BELT_RIGHT = 41          # the tile of a belt running right (build.py checks it)
HONEY_WALK = 0.45        # of walking and running pace
HONEY_JUMP = 0.8         # of a jump
# ---- the music-box city: blocks that swap with the beat, drums, chimes
BEAT = 130               # steps each colour of block is solid
BEAT_WARN = (45, 30, 15) # a tick this long before they swap
DRUM_R, DRUM_TURN, PIN_W = 96, 0.015, 64
CHIME_LEAST, CHIME_MOST = 9.0, 14.0
CHIME_GIVES = 1.2        # times the speed he lands at
# ---- the kite sky: wind, kites, strings
WIND_PUSH = 0.05         # in the air, each step (a gust)
WIND_TOP = 2.2
LIFT_PUSH, LIFT_TOP = 0.9, 4.2      # an updraught (the propeller goes half as fast again)
KITE_SPEED, KITE_DIP, KITE_SAG, KITE_W = 1.6, 40, 12, 80
STRING_GIVES = 11.0      # a string's bounce, with Jump held
SCROLL_SPEED = 1.3       # the level that scrolls by itself
# ---- Jack-o'-Lantern Keep: rising lava, the dark, crumbling floors, coffin lifts
TIDE_STEPS, TIDE_WARN = 540, 70      # once up and down; the rumble before it rises
DARKNESS = 0.9
GLOW, LANTERN_GLOW = 130, 190        # how far Rivet and a lit lantern light the dark
CRUMBLE_AFTER, CRUMBLE_BACK = 26, 150
COFFIN_RISE, COFFIN_SPEED, COFFIN_W = 160, 1.6, 64
COFFIN_WAIT, COFFIN_OPEN = 80, 36    # at the top it waits, and its lid is open for the last of it
# ---- Rustbolt's Scrapyard: magnets, presses, live wires
MAGNET_ON, MAGNET_OFF, MAGNET_REACH, MAGNET_PULL = 150, 110, 240, 4.0
PRESS_DROP, PRESS_RISE, PRESS_WAIT, PRESS_FALL = 128, 1.2, 60, 11.0
WIRE_ON, WIRE_OFF = 80, 100
# ---- carts: how fast they run along their track, to and fro
CART_SPEED = 1.5
CART_W = 96

# ---- sparks (Spark Rivet's throws)
SPARK_SPEED = 6.8
SPARK_BOUNCE = 5.2
SPARK_GRAVITY = 0.6
SPARKS_AT_ONCE = 2

# ---- enemies
ENEMY_SPEED = 1.0
SHELL_SPEED = 6.8
SHELL_WAKE = 420         # steps a still shell lies before its robot climbs back out
HOPPER_JUMP = 8.4
HOPPER_WAIT = 70
WAKE_DISTANCE = 80       # enemies start moving this far past the edge of the screen
SQUASH_TIME = 30
# the height of each enemy's box (their sprites stand on the origin)
ENEMY_H = {"Rustbug": 28, "Shellbot": 30, "Hopper": 40, "Spikeball": 28, "Gremlin": 56,
           "Crab": 26, "Fish": 24, "Soldier": 40, "Drone": 28,
           "Dancer": 40, "Metronome": 48, "Plane": 20, "Balloon": 44,
           "Ghost": 36, "Bat": 24, "Pumpkin": 32, "Loader": 44}
ENEMY_W = {"Gremlin": 44, "Crab": 36, "Fish": 32, "Plane": 32, "Balloon": 32, "Pumpkin": 30, "Loader": 34}   # and 24 for the rest
CRAB_DASH = 2.6
FISH_SPEED, FISH_RANGE = 1.2, 128
SOLDIER_CHARGE, SOLDIER_SEES = 3.2, 240
DRONE_SPEED, DRONE_RANGE, DRONE_BOB = 1.5, 144, 40
DANCER_SPEED, DANCER_SPINS, DANCER_RESTS = 2.4, 130, 70
ARM_LENGTH, ARM_SWING = 72, 1.1       # a metronome's arm: how long, how far (radians)
PLANE_SPEED, PLANE_SEES = 2.2, 200
BALLOON_DROPS = 130
GHOST_SPEED = 1.1
BAT_SEES, BAT_SPEED = 110, 2.4
PUMPKIN_SPEED = 1.8
BROOM_SPEED, BROOM_RANGE = 2.0, 150
SHELL_H = 24             # a shellbot pulled into its shell

# ---- items
ITEM_SPEED = 2.0
ITEM_RISE = 32           # steps an item takes to rise out of its crate

# ---- scoring
STOMP_CHAIN = [100, 200, 400, 800, 1000, 2000, 4000, 8000]   # then a life for each more
BOLT_POINTS = 50
BRICK_POINTS = 50
SPARK_POINTS = 200       # an enemy knocked out by a spark, a shell or a bumped block
POWER_POINTS = 1000
BOLTS_FOR_LIFE = 100
START_LIVES = 4
MULTI_BOLTS = 8          # a bolt crate ('C') pays out this many before it's spent
TIME_UNIT = 40           # steps in one tick of the level's clock
TIME_POINTS = 50         # each tick left when the goal is reached
# the goal post: the higher Rivet grabs it, the more it's worth (the top is a life)
GOAL_POINTS = [100, 400, 800, 2000, 5000]

# ---- bosses: hits to beat, how fast, how high they jump
# `throws`: nuts at a time; `dash`: how fast it rushes now and then (0: never).
BOSSES = {
    "tower": {"name": "Gearjaw", "hp": 3, "speed": 2.0, "jump": 9.0, "throws": 0, "dash": 0, "colour": "white"},
    "clock": {"name": "Baron Rustbolt's Lieutenant", "hp": 5, "speed": 2.6, "jump": 10.0, "throws": 1, "dash": 0, "colour": "white"},
    "barnacle": {"name": "Old Barnacle", "hp": 4, "speed": 1.6, "jump": 10.5, "throws": 2, "dash": 0, "colour": "#9fe0d0"},
    "keeper": {"name": "The Lamp Snuffer", "hp": 5, "speed": 2.2, "jump": 9.0, "throws": 1, "dash": 5.0, "colour": "#8fb8ff"},
    "boiler": {"name": "Stoker Grim", "hp": 4, "speed": 2.0, "jump": 8.0, "throws": 0, "dash": 6.0, "colour": "#ff9a7a"},
    "driver": {"name": "The Runaway Driver", "hp": 6, "speed": 2.6, "jump": 10.0, "throws": 1, "dash": 6.0, "colour": "#e0a0ff"},
    "drone": {"name": "Foreman Buzz", "hp": 5, "speed": 2.4, "jump": 11.5, "throws": 2, "dash": 0, "colour": "#ffe070"},
    "queen": {"name": "The Brass Queen", "hp": 7, "speed": 2.6, "jump": 11.0, "throws": 3, "dash": 5.5, "colour": "#ffb84a"},
    "conductor": {"name": "The Conductor", "hp": 5, "speed": 2.2, "jump": 11.0, "throws": 3, "dash": 0, "colour": "#c8a0ff"},
    "granddancer": {"name": "The Grand Dancer", "hp": 7, "speed": 2.8, "jump": 11.5, "throws": 0, "dash": 7.0, "colour": "#ffa0c8"},
    "vulture": {"name": "The Wind-Up Vulture", "hp": 6, "speed": 2.6, "jump": 13.0, "throws": 2, "dash": 0, "colour": "#a0c8ff"},
    "gale": {"name": "Captain Gale", "hp": 8, "speed": 2.8, "jump": 12.0, "throws": 2, "dash": 6.5, "colour": "#a0ffd8"},
    "hollow": {"name": "The Hollow Pumpkin", "hp": 6, "speed": 3.0, "jump": 12.0, "throws": 2, "dash": 0, "colour": "#ff9a3a"},
    "count": {"name": "The Clockwork Count", "hp": 8, "speed": 2.6, "jump": 12.0, "throws": 2, "dash": 6.5, "colour": "#b070ff", "vanish": 230},
    "junker": {"name": "Big Junker", "hp": 7, "speed": 2.4, "jump": 11.0, "throws": 3, "dash": 6.0, "colour": "#c0c0a0"},
    # The Baron: at half his hits he overwinds: faster, throwing more, and vanishing in smoke.
    "baron": {"name": "BARON RUSTBOLT", "hp": 10, "speed": 2.6, "jump": 12.0, "throws": 2, "dash": 6.0, "colour": "white", "then": "overwound"},
    "overwound": {"name": "BARON RUSTBOLT, OVERWOUND", "hp": 10, "speed": 3.6, "jump": 13.0, "throws": 3, "dash": 7.5, "colour": "#ff7a5a", "vanish": 260},
}
BOSS_HURT = 70

# ---- the worlds. Each node of a map: (key, column, row, kind, room or None).
# kind: "start", "level", "tower", "clock". A link joins two nodes in a straight line.
# Map cells are 32 pixels; the map is the screen, 24 × 13 of them.
WORLDS = [
    {
        "name": "Brass Meadows",
        "nodes": [
            ("start", 2, 10, "start", None),
            ("1-1", 5, 10, "level", "W1_1"),
            ("1-2", 5, 6, "level", "W1_2"),
            ("1-3", 9, 6, "level", "W1_3"),
            ("1-4", 9, 3, "level", "W1_4"),
            ("tower", 13, 3, "tower", "W1_T"),
            ("1-5", 13, 8, "level", "W1_5"),
            ("1-6", 18, 8, "level", "W1_6"),
            ("clock", 21, 8, "clock", "W1_C"),
        ],
        "links": [("start", "1-1"), ("1-1", "1-2"), ("1-2", "1-3"), ("1-3", "1-4"), ("1-4", "tower"),
                  ("tower", "1-5"), ("1-5", "1-6"), ("1-6", "clock")],
    },
    {
        "name": "Lighthouse Coast",
        "nodes": [
            ("start", 2, 3, "start", None), ("2-1", 5, 3, "level", "W2_1"), ("shop", 5, 7, "shop", "Workshop"),
            ("2-2", 9, 3, "level", "W2_2"), ("2-3", 9, 8, "level", "W2_3"), ("tower", 13, 8, "tower", "W2_T"),
            ("2-4", 13, 4, "level", "W2_4"), ("2-5", 17, 4, "level", "W2_5"), ("2-6", 17, 9, "level", "W2_6"),
            ("clock", 21, 9, "clock", "W2_C"),
        ],
        "links": [("start", "2-1"), ("2-1", "shop"), ("2-1", "2-2"), ("2-2", "2-3"), ("2-3", "tower"), ("tower", "2-4"),
                  ("2-4", "2-5"), ("2-5", "2-6"), ("2-6", "clock")],
    },
    {
        "name": "Toy-Train Mountain",
        "nodes": [
            ("start", 2, 9, "start", None), ("3-1", 6, 9, "level", "W3_1"), ("3-2", 10, 9, "level", "W3_2"),
            ("3-3", 10, 6, "level", "W3_3"), ("shop", 6, 6, "shop", "Workshop"), ("tower", 14, 6, "tower", "W3_T"),
            ("3-4", 18, 6, "level", "W3_4"), ("3-5", 18, 3, "level", "W3_5"), ("3-6", 13, 3, "level", "W3_6"),
            ("clock", 8, 3, "clock", "W3_C"),
        ],
        "links": [("start", "3-1"), ("3-1", "3-2"), ("3-2", "3-3"), ("3-3", "shop"), ("3-3", "tower"), ("tower", "3-4"),
                  ("3-4", "3-5"), ("3-5", "3-6"), ("3-6", "clock")],
    },
    {
        "name": "Beehive Factory",
        "nodes": [
            ("start", 2, 6, "start", None), ("4-1", 5, 6, "level", "W4_1"), ("4-2", 5, 3, "level", "W4_2"),
            ("4-3", 9, 3, "level", "W4_3"), ("tower", 12, 3, "tower", "W4_T"), ("4-4", 12, 8, "level", "W4_4"),
            ("shop", 8, 8, "shop", "Workshop"), ("4-5", 16, 8, "level", "W4_5"), ("4-6", 16, 4, "level", "W4_6"),
            ("clock", 21, 4, "clock", "W4_C"),
        ],
        "links": [("start", "4-1"), ("4-1", "4-2"), ("4-2", "4-3"), ("4-3", "tower"), ("tower", "4-4"), ("4-4", "shop"),
                  ("4-4", "4-5"), ("4-5", "4-6"), ("4-6", "clock")],
    },
    {
        "name": "Music-Box City",
        "nodes": [
            ("start", 2, 8, "start", None), ("5-1", 5, 8, "level", "W5_1"), ("5-2", 5, 4, "level", "W5_2"), ("shop", 2, 4, "shop", "Workshop"),
            ("5-3", 9, 4, "level", "W5_3"), ("tower", 9, 8, "tower", "W5_T"), ("5-4", 13, 8, "level", "W5_4"),
            ("5-5", 13, 4, "level", "W5_5"), ("5-6", 17, 4, "level", "W5_6"), ("clock", 21, 4, "clock", "W5_C"),
        ],
        "links": [("start", "5-1"), ("5-1", "5-2"), ("5-2", "shop"), ("5-2", "5-3"), ("5-3", "tower"), ("tower", "5-4"),
                  ("5-4", "5-5"), ("5-5", "5-6"), ("5-6", "clock")],
    },
    {
        "name": "Kite Sky",
        "nodes": [
            ("start", 2, 10, "start", None), ("6-1", 2, 6, "level", "W6_1"), ("6-2", 6, 6, "level", "W6_2"), ("6-3", 6, 3, "level", "W6_3"),
            ("tower", 10, 3, "tower", "W6_T"), ("6-4", 10, 9, "level", "W6_4"), ("shop", 6, 9, "shop", "Workshop"),
            ("6-5", 15, 9, "level", "W6_5"), ("6-6", 15, 5, "level", "W6_6"), ("clock", 20, 5, "clock", "W6_C"),
        ],
        "links": [("start", "6-1"), ("6-1", "6-2"), ("6-2", "6-3"), ("6-3", "tower"), ("tower", "6-4"), ("6-4", "shop"),
                  ("6-4", "6-5"), ("6-5", "6-6"), ("6-6", "clock")],
    },
    {
        "name": "Jack-o'-Lantern Keep",
        "nodes": [
            ("start", 2, 9, "start", None), ("7-1", 5, 9, "level", "W7_1"), ("7-2", 5, 5, "level", "W7_2"), ("7-3", 9, 5, "level", "W7_3"),
            ("shop", 9, 2, "shop", "Workshop"), ("tower", 13, 5, "tower", "W7_T"), ("7-4", 13, 9, "level", "W7_4"),
            ("7-5", 17, 9, "level", "W7_5"), ("7-6", 17, 5, "level", "W7_6"), ("clock", 21, 5, "clock", "W7_C"),
        ],
        "links": [("start", "7-1"), ("7-1", "7-2"), ("7-2", "7-3"), ("7-3", "shop"), ("7-3", "tower"), ("tower", "7-4"),
                  ("7-4", "7-5"), ("7-5", "7-6"), ("7-6", "clock")],
    },
    {
        "name": "Rustbolt's Scrapyard",
        "nodes": [
            ("start", 2, 4, "start", None), ("8-1", 6, 4, "level", "W8_1"), ("8-2", 6, 8, "level", "W8_2"), ("shop", 2, 8, "shop", "Workshop"),
            ("8-3", 10, 8, "level", "W8_3"), ("tower", 10, 4, "tower", "W8_T"), ("8-4", 14, 4, "level", "W8_4"),
            ("8-5", 14, 8, "level", "W8_5"), ("8-6", 18, 8, "level", "W8_6"), ("clock", 18, 4, "clock", "W8_C"),
        ],
        "links": [("start", "8-1"), ("8-1", "8-2"), ("8-2", "shop"), ("8-2", "8-3"), ("8-3", "tower"), ("tower", "8-4"),
                  ("8-4", "8-5"), ("8-5", "8-6"), ("8-6", "clock")],
    },
]
# What each node is called on the map, by world and node.
NODE_TITLES = {
    "1:1-1": "Cogwheel Hill", "1:1-2": "Spring Steps", "1:1-3": "The Old Boiler", "1:1-4": "Bolt Canyon",
    "1:tower": "Gearjaw's Tower", "1:1-5": "Frostpipe Run", "1:1-6": "Brass Bridges", "1:clock": "The Clock Tower",
    "2:2-1": "Tin Shore", "2:2-2": "The Tide Pools", "2:2-3": "Under the Pier", "2:tower": "Barnacle Keep",
    "2:2-4": "Rope Walk", "2:2-5": "The Sunken Yard", "2:2-6": "Storm Wall", "2:clock": "The Dark Lighthouse",
    "3:3-1": "Whistle Halt", "3:3-2": "The Cart Line", "3:3-3": "Tunnel Nine", "3:tower": "The Engine Shed",
    "3:3-4": "Trestle Heights", "3:3-5": "Snowplough Pass", "3:3-6": "The Long Drop", "3:clock": "The Runaway Express",
    "4:4-1": "Comb Street", "4:4-2": "The Belt Hall", "4:4-3": "Honey Works", "4:tower": "The Smoke Room",
    "4:4-4": "Night Shift", "4:4-5": "Wax Galleries", "4:4-6": "The Great Hopper", "4:clock": "The Brass Queen's Hall",
    "5:5-1": "Overture Street", "5:5-2": "Drum Row", "5:5-3": "The Chime Stairs", "5:tower": "The Rehearsal Hall",
    "5:5-4": "Velvet Alley", "5:5-5": "Counterpoint", "5:5-6": "The Comb Bridge", "5:clock": "The Lid",
    "6:6-1": "First Breeze", "6:6-2": "The String Walk", "6:6-3": "Updraught Towers", "6:tower": "The Spool Tower",
    "6:6-4": "Kite Crossing", "6:6-5": "The Long Flight", "6:6-6": "Gale Warning", "6:clock": "The Captain's Kite",
    "7:7-1": "Trick or Treat Road", "7:7-2": "The Dark Larder", "7:7-3": "Lava Cellars", "7:tower": "The Pumpkin Tower",
    "7:7-4": "Coffin Row", "7:7-5": "The Broom Cupboard", "7:7-6": "Candle Out", "7:clock": "The Count's Clock",
    "8:8-1": "The Gate of Rust", "8:8-2": "Magnet Yard", "8:8-3": "The Press Line", "8:tower": "Junker's Heap",
    "8:8-4": "Live Wires", "8:8-5": "The Sorting Floor", "8:8-6": "Everything He Broke", "8:clock": "The Baron's Mainspring",
}
# A workshop holds three covered parts; you keep the one you pick (once each workshop).
WORKSHOPS = {2: ["spark", "battery", "prop"], 3: ["prop", "gear", "spark"], 4: ["battery", "prop", "spark"],
             5: ["spark", "battery", "prop"], 6: ["battery", "spark", "prop"],
             7: ["spark", "prop", "battery"], 8: ["prop", "battery", "spark"]}
ITEM_NAMES = {"gear": "Gear", "spark": "Spark plug", "prop": "Propeller", "battery": "Battery (a life)"}
ITEMS_MOST = 6
TOUR_WORD = "tour"       # typed on the map: every level open to look round (see touring)
LAST_WORLD_BUILT = 8
# ---- awards, kept across games: (key, name, how)
AWARDS = [
    ("first", "First Winding", "Clear a level"), ("world", "Tick Tock", "Clear a world's clock tower"),
    ("half", "Half Wound", "Clear four clock towers"), ("won", "Fully Wound", "Beat Baron Rustbolt"),
    ("chain", "Chain Reaction", "Stomp 5 without landing"), ("shell", "Shell Game", "Knock out 3 with one shell"),
    ("key", "Top of the Post", "Grab a key at its highest"), ("bolts", "Pocketful", "Collect 100 bolts"),
    ("hidden", "Sharp Head", "Find a hidden crate"), ("shops", "Toolbox", "Visit all 7 workshops"),
    ("unhurt", "Not a Scratch", "Beat a boss unhurt"), ("points", "Six Figures", "Score 100,000 points"),
]
CHAIN_AWARD, SHELL_AWARD, POINTS_AWARD = 5, 3, 100000
