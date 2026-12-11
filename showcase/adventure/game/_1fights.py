# script: fights
# Every fight's map, its foes, and what it pays besides XP (gold, and a deed's renown).
# A map is rows of letters, at most GRID_W across and GRID_H down:
#   #  wall, grave, pillar (blocks walking and sight)     ~  difficult ground
#   x  a way out (stand on it to flee)                    .  floor
#   @  where the hero starts      any other letter: one of the fight's `foes`
# `floor` is the picture the ground is drawn from, `wall` the walls'.

FIGHTS = {
    "cellar_rats": {
        "name": "The Lantern's cellar", "floor": "cellar", "wall": "brick",
        "map": [
            "############",
            "#..~~r.#...#",
            "#......#..r#",
            "#......~...#",
            "##.##......#",
            "#@.........#",
            "#x.........#",
            "############",
        ],
        "foes": {"r": "giant_rat"}, "gold": 3, "deed": ["fight:cellar", 2],
    },
    "yard_dead": {
        "name": "The churchyard", "floor": "grass", "wall": "grave",
        "map": [
            "################",
            "#x.....#.....z.#",
            "#@..#.....#....#",
            "#......~~......#",
            "#..#..~~~~..#..#",
            "#......~~...z..#",
            "#.#.........#..#",
            "#....#..#......#",
            "#..............#",
            "################",
        ],
        "foes": {"z": "zombie"}, "gold": 0, "deed": ["fight:yard", 3],
    },
    "crypt_stair": {
        "name": "The crypt stair", "floor": "flagstone", "wall": "crypt",
        "map": [
            "##############",
            "#@.#.........#",
            "#x.#..s......#",
            "#..#.....##..#",
            "#........##.a#",
            "#..#.........#",
            "#..#..~~.....#",
            "#..#.........#",
            "##############",
        ],
        "foes": {"s": "skeleton", "a": "skeleton_archer"}, "gold": 6, "deed": ["fight:stair", 3],
    },
    "ossuary": {
        "name": "The ossuary", "floor": "flagstone", "wall": "bones",
        "map": [
            "##############",
            "#x@....#.....#",
            "#......#..h..#",
            "#..##........#",
            "#..##...~~...#",
            "#.......~~.#.#",
            "#......#.....#",
            "#......#.....#",
            "##############",
        ],
        "foes": {"h": "shadow"}, "gold": 8, "deed": ["fight:ossuary", 4],
    },
    "bell_crypt": {
        "name": "The bell-ringer's crypt", "floor": "flagstone", "wall": "crypt",
        "map": [
            "################",
            "#.............c#",
            "#.##........##.#",
            "#.##........##.#",
            "#@.....~~......#",
            "#x.....~~...S..#",
            "#.##........##.#",
            "#.##........##.#",
            "#.............c#",
            "################",
        ],
        "foes": {"S": "hollow_sexton"}, "gold": 20, "deed": ["fight:sexton", 10],
    },
}

# The same fight with Abel half-remembering who he was: he calls no help.
FIGHTS["bell_crypt_calm"] = dict(FIGHTS["bell_crypt"], calm=True)

# ---- chapter two: the fen and the wood

FIGHTS.update({
    "weir_reeds": {
        "name": "The reed-beds", "floor": "mud", "wall": "water",
        "map": [
            "################",
            "#x..~~~..##...f#",
            "#@..~~~.......~#",
            "#...~~...~~~..~#",
            "##.....f.~~~...#",
            "#..##..........#",
            "#..##.~~~...##.#",
            "#.....~~~.f.##.#",
            "#..............#",
            "################",
        ],
        "foes": {"f": "giant_frog"}, "gold": 0, "deed": ["fight:reeds", 3],
    },
    "weir_lights": {
        "name": "The ring of stones", "floor": "grass", "wall": "stones",
        "map": [
            "################",
            "#~~~~~~~~~~~~~~#",
            "#~~..#....#..~~#",
            "#x...........~~#",
            "#@.#...w...#.~~#",
            "#~...........~~#",
            "#~~..#....#..~~#",
            "#~~~~~~~~~~~~~~#",
            "################",
        ],
        "foes": {"w": "will_o_wisp"}, "gold": 12, "deed": ["fight:lights", 8],
    },
    "wood_wolves": {
        "name": "The edge of the wood", "floor": "forest", "wall": "trees",
        "map": [
            "################",
            "#x....#....#..w#",
            "#@..........~~.#",
            "#....##..#.....#",
            "#..~~....#..w..#",
            "#..~~..........#",
            "#.....#...##...#",
            "#.##...........#",
            "#......~~......#",
            "################",
        ],
        "foes": {"w": "wolf"}, "gold": 0, "deed": ["fight:wolves", 4],
    },
    "wood_spider": {
        "name": "The charcoal kilns", "floor": "forest", "wall": "trees",
        "map": [
            "################",
            "#x....~~~......#",
            "#@...##..##....#",
            "#....##..##.~~.#",
            "#..~~....~~....#",
            "#....##..##..s.#",
            "#....##..##....#",
            "#......~~~.....#",
            "################",
        ],
        "foes": {"s": "giant_spider"}, "gold": 15, "deed": ["fight:spider", 6],
    },
    "wood_den": {
        "name": "The wolves' den", "floor": "forest", "wall": "trees",
        "map": [
            "################",
            "#x....#####....#",
            "#@.............#",
            "#...~~......D..#",
            "#...~~..#......#",
            "#.......#......#",
            "#..##..........#",
            "#..............#",
            "################",
        ],
        "foes": {"D": "dire_wolf"}, "gold": 10, "deed": ["fight:den", 8],
    },
})

# ---- chapter three: Mourning Vale

FIGHTS.update({
    "vale_shades": {
        "name": "The empty village", "floor": "ash", "wall": "ruins",
        "map": [
            "################",
            "#x....#....h...#",
            "#@....#........#",
            "#.....~~...##..#",
            "#..##......##..#",
            "#..##..~~......#",
            "#........#.....#",
            "#........#.....#",
            "################",
        ],
        "foes": {"h": "specter"}, "gold": 12, "deed": ["fight:shades", 6],
    },
    "foundry_yard": {
        "name": "The foundry yard", "floor": "foundry", "wall": "moulds",
        "map": [
            "################",
            "#x......##.....#",
            "#@......##..a..#",
            "#..............#",
            "#...~~....~~...#",
            "#...~~....~~...#",
            "#..............#",
            "#......##...a..#",
            "#......##......#",
            "################",
        ],
        "foes": {"a": "animated_armor"}, "gold": 15, "deed": ["fight:armour", 6],
    },
    "foundry_hall": {
        "name": "The casting hall", "floor": "foundry", "wall": "moulds",
        "map": [
            "################",
            "#x.....#.....A.#",
            "#@.....#.......#",
            "#..........##..#",
            "#..~~......##..#",
            "#..~~...W......#",
            "#......#.......#",
            "#......#.......#",
            "################",
        ],
        "foes": {"W": "wight", "A": "skeleton_archer"}, "gold": 25, "deed": ["fight:wight", 8],
    },
    "bell_pit": {
        "name": "The bell pit", "floor": "foundry", "wall": "moulds",
        "map": [
            "################",
            "#c............c#",
            "#..##......##..#",
            "#..##..~~..##..#",
            "#@.....~~...F..#",
            "#x.....~~......#",
            "#..##......##..#",
            "#..##......##..#",
            "#c............c#",
            "################",
        ],
        "foes": {"F": "bellfounder"}, "gold": 40, "deed": ["fight:founder", 15],
    },
})
