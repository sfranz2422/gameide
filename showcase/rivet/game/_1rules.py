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
SMALL, GEARED, SPARKED = 0, 1, 2
POWER_NAMES = ["Rivet", "Geared Rivet", "Spark Rivet"]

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
ENEMY_H = {"Rustbug": 28, "Shellbot": 30, "Hopper": 40, "Spikeball": 28, "Gremlin": 56}
ENEMY_W = {"Gremlin": 44}   # and 24 for the rest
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
BOSSES = {
    "tower": {"name": "Gearjaw", "hp": 3, "speed": 2.0, "jump": 9.0, "throws": 0},
    "clock": {"name": "Baron Rustbolt's Lieutenant", "hp": 5, "speed": 2.6, "jump": 10.0, "throws": 1},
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
]
# What each level is called as it starts, kept beside its room (the build reads the level
# files' names; this is for the map, which has no level files).
NODE_TITLES = {
    "1-1": "Cogwheel Hill", "1-2": "Spring Steps", "1-3": "The Old Boiler", "1-4": "Bolt Canyon",
    "tower": "Gearjaw's Tower", "1-5": "Frostpipe Run", "1-6": "Brass Bridges",
    "clock": "The Clock Tower",
}
LAST_WORLD_BUILT = 1     # phase 1: worlds 2-8 come later
