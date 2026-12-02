#!/usr/bin/env python3
"""
Writes Clockwork Rivet's levels as text maps (levels/*.txt), one character a 16-pixel
tile. The .txt files are what the build reads; this script is how they were drawn, by
placing ground, gaps, pipes, blocks and enemies at columns, which is easier to get right
than typing 200-character rows. Run it, then build (which checks every route).

    python3 showcase/rivet/make_levels.py

The key (also at the top of each file):
  #  ground (the theme's)        I  ice (slippery)         X  metal block
  =  a ledge you can jump up through and stand on
  [ ]  a pipe's top, left and right   { }  its body
  ~  lava (towers)
  ?  crate: a bolt    M  crate: a power    L  crate: a life (seen)   H  hidden: a life
  B  brick            C  brick of bolts    P  brick hiding a power
  o  bolt             F  checkpoint        G  goal               S  start
  r  rustbug  k  shellbot  q  careful shellbot (amber)  j  hopper  x  spikeball
  W  the boss         b  bush (decor)      *  flowers (decor)
  R  crate: a propeller (a gear if small)
  < >  a belt, running left or right        h  honey
  _ c  a cart's track, and the cart         a  crab  f  fish  s  toy soldier  d  drone bee
  1 2  beat blocks (solid in turn)    D  a drum (its pins go round it)    u  a chime
  - K  a kite's line, and the kite     ^  a string to bounce on
  n  dancer  t  metronome  p  paper plane  l  balloon machine
  z  crumbling floor   v  a coffin lift   T  a trick crate   i  a lantern to light
  g  ghost  y  bat  m  pumpkin  e  broom   @  magnet  O  press  !  live wire  A  loader
  (lava that rises is the `tides:` line: columns a to b, how high; `dark:` a level in the dark)
  (wind is the `winds:` line: columns a to b, across, up; `scroll:` a level that moves by itself)
  (water is the `pools:` line: columns a to b, from a row down)
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = __doc__.split("The key (also at the top of each file):\n")[1].strip("\n")


class Level:
    def __init__(self, room, title, theme, width, height=15, time=300, music="music_meadow"):
        self.room, self.title, self.theme, self.time, self.music = room, title, theme, time, music
        self.W, self.H = width, height
        self.g = [[" "] * width for _ in range(height)]
        self.floor = height - 2          # the ground's top row
        self.pools = []
        self.winds = []
        self.scroll = None
        self.tides = []
        self.dark = False
        self.boss = None                 # "tower" or "clock" (BOSSES), for a level with a W

    def put(self, c, r, s):
        for i, ch in enumerate(s):
            if 0 <= c + i < self.W and 0 <= r < self.H:
                self.g[r][c + i] = ch

    def ground(self, c0, c1, top=None, ch="#"):
        top = self.floor if top is None else top
        for c in range(c0, c1 + 1):
            for r in range(top, self.H):
                self.g[r][c] = ch

    def gap(self, c0, c1):
        for c in range(c0, c1 + 1):
            for r in range(self.H):
                if self.g[r][c] in "#IX[]{}":
                    self.g[r][c] = " "

    def fill(self, c0, c1, r0, r1, ch):
        for c in range(c0, c1 + 1):
            for r in range(r0, r1 + 1):
                self.g[r][c] = ch

    def pipe(self, c, high, base=None):
        """A pipe two wide, `high` tiles above the ground."""
        base = self.floor if base is None else base
        top = base - high
        self.put(c, top, "[]")
        for r in range(top + 1, base):
            self.put(c, r, "{}")

    def stairs(self, c, n, up=True, start=1, base=None):
        base = self.floor if base is None else base
        for i in range(n):
            h = start + i if up else start + n - 1 - i
            for r in range(base - h, base):
                self.g[r][c + i] = "X"

    def at(self, c, r):
        return self.g[r][c]

    def stand(self, c, ch, base=None):
        """Something standing on the ground (or on `base`'s top) in column c."""
        base = self.floor if base is None else base
        self.g[base - 1][c] = ch

    def text(self):
        head = [f"room: {self.room}", f"title: {self.title}", f"theme: {self.theme}",
                f"time: {self.time}", f"music: {self.music}"] + ([f"boss: {self.boss}"] if self.boss else []) + (["pools: " + " ".join(self.pools)] if self.pools else []) + (["winds: " + " ".join(self.winds)] if self.winds else []) + ([f"scroll: {self.scroll}"] if self.scroll else []) + (["tides: " + " ".join(self.tides)] if self.tides else []) + (["dark: yes"] if self.dark else []) + ["",
                "# key:"] + [f"# {line.strip()}" for line in KEY.splitlines()] + ["", "map:"]
        return "\n".join(head + ["".join(row).rstrip() for row in self.g]) + "\n"


# ---------------------------------------------------------------- World 1: Brass Meadows

def w1_1():
    """Cogwheel Hill: up a hill in terraces, through a crate yard, over the mill race on
    girders, and along the ridge. An original layout: never lay a level out from another
    game's."""
    L = Level("W1_1", "Cogwheel Hill", "meadow", 206)
    F = L.floor
    L.ground(0, 205)
    L.stand(3, "S")
    for c in (6, 58, 120, 196):
        L.stand(c, "b")
    for c in (11, 90, 176):
        L.stand(c, "*")
    # bolts first, to teach the jump; then the hill, a terrace at a time
    L.put(9, F - 3, "o o o")
    L.ground(18, 48, top=F - 2)
    L.ground(26, 48, top=F - 4)
    L.ground(34, 42, top=F - 6)
    L.stand(22, "r", base=F - 2)
    L.put(29, F - 8, "M")
    L.put(36, F - 8, "ooooo")
    L.stand(45, "r", base=F - 4)
    # the crate yard, sunk between two walls
    L.put(53, F - 4, "?")
    L.stand(60, "r")
    L.fill(64, 65, F - 2, F - 1, "X")
    L.fill(70, 70, F - 4, F - 4, "X")
    L.put(71, F - 4, "C?C")
    L.stand(72, "k")
    L.fill(79, 80, F - 3, F - 1, "X")
    L.put(80, F - 7, "oo")
    L.stand(86, "F")
    # the mill race: girders over a wide drop, rising then falling
    L.gap(92, 113)
    L.put(93, F - 1, "====")
    L.put(99, F - 3, "====")
    L.put(100, F - 4, "oo")
    L.put(105, F - 5, "===")
    L.put(106, F - 8, "H")
    L.put(110, F - 2, "====")
    # the ridge: a long climb with a hollow under it
    L.ground(124, 160, top=F - 3)
    L.fill(130, 152, F - 2, F - 1, " ")
    L.put(132, F - 1, "o o o o o o o")
    L.gap(161, 163)
    L.stand(140, "q", base=F - 3)
    L.stand(148, "r", base=F - 3)
    L.put(143, F - 7, "P")
    L.put(150, F - 7, "?")
    L.stand(170, "j")
    L.put(178, F - 4, "BMB")
    L.stand(184, "r")
    L.fill(188, 189, F - 2, F - 1, "X")
    L.stand(198, "G")
    return L


def w1_2():
    L = Level("W1_2", "Spring Steps", "meadow", 200)
    L.ground(0, 30)
    L.ground(35, 60)
    L.ground(66, 72)
    L.ground(78, 120)
    L.ground(126, 199)
    L.stand(3, "S")
    L.stand(8, "b")
    L.put(12, 9, "?M?")
    L.stand(18, "j")
    L.stand(25, "r")
    L.put(24, 10, "===")
    L.put(28, 7, "====")
    L.put(29, 6, "oo")
    L.put(31, 9, "====")
    L.stand(40, "j")
    L.stand(46, "k")
    L.put(43, 9, "B?BCB")
    L.put(50, 5, "H")
    L.pipe(54, 3)
    L.stand(58, "j")
    L.put(61, 9, "===")
    L.put(62, 8, "oo")
    L.put(66, 9, " ")
    L.stand(69, "r")
    L.put(73, 8, "====")
    L.put(74, 7, "oo")
    L.stand(82, "F")
    L.stand(86, "q")
    L.put(88, 9, "B?B")
    L.put(92, 5, "BBMBB")
    L.stand(96, "j")
    L.stand(100, "j")
    L.stairs(104, 3)
    L.stand(108, "k")
    L.put(111, 9, "?")
    L.put(114, 9, "?")
    L.stand(117, "r")
    L.put(121, 10, "====")
    L.put(122, 9, "oo")
    L.stand(131, "j")
    L.stand(136, "j")
    L.put(140, 9, "BBB")
    L.put(140, 5, "L")
    L.stand(146, "q")
    L.pipe(152, 3)
    L.stand(158, "j")
    L.stand(160, "r")
    L.stairs(166, 6)
    L.fill(172, 173, L.floor - 6, L.floor - 1, "X")
    L.put(176, 6, "oooo")
    L.stand(188, "G")
    return L


def w1_3():
    """Inside the old boiler: a ceiling, bricks overhead, shells to kick."""
    L = Level("W1_3", "The Old Boiler", "cave", 196, music="music_cave")
    L.ground(0, 195)
    L.fill(0, 195, 0, 1, "#")
    L.gap(44, 46)
    L.gap(96, 98)
    L.gap(140, 143)
    L.fill(0, 195, 0, 1, "#")
    L.stand(3, "S")
    L.put(8, 9, "?M?")
    L.stand(14, "r")
    L.stand(16, "r")
    L.put(18, 6, "BBBBBBBBBB")
    L.put(20, 5, "oooooo")
    L.stand(24, "k")
    L.pipe(30, 3)
    L.stand(35, "x")
    L.put(38, 9, "BCB")
    L.stand(41, "r")
    L.put(48, 9, "BBBBB")
    L.put(48, 3, "BBBBBBBB")
    L.stand(52, "k")
    L.stand(55, "r")
    L.put(58, 9, "?")
    L.pipe(62, 4)
    L.stand(68, "x")
    L.stand(74, "F")
    L.put(78, 9, "BPB")
    L.put(78, 5, "oooo")
    L.stand(84, "k")
    L.stand(86, "r")
    L.stand(88, "r")
    L.put(90, 7, "XXX")
    L.stand(92, "x")
    L.pipe(100, 2)
    L.put(105, 9, "B?B?B")
    L.put(105, 5, "H")
    L.stand(110, "q")
    L.stand(114, "x")
    L.stand(117, "r")
    L.put(120, 8, "=====")
    L.put(121, 7, "ooo")
    L.stand(127, "k")
    L.put(130, 9, "BBBBB")
    L.stairs(134, 4)
    L.fill(138, 139, L.floor - 4, L.floor - 1, "X")
    L.stairs(144, 4, up=False)
    L.stand(152, "r")
    L.stand(154, "r")
    L.stand(156, "x")
    L.put(160, 9, "?L?")
    L.pipe(166, 3)
    L.stairs(172, 6)
    L.fill(178, 178, L.floor - 6, L.floor - 1, "X")
    L.stand(188, "G")
    return L


def w1_4():
    """Bolt Canyon: pits to run and jump across, ledges, red shellbots."""
    L = Level("W1_4", "Bolt Canyon", "meadow", 206)
    L.ground(0, 20)
    L.ground(25, 34)
    L.ground(39, 40, top=L.floor - 3)
    L.ground(45, 58)
    L.ground(64, 66)
    L.ground(70, 72)
    L.ground(76, 100)
    L.ground(104, 108, top=L.floor - 2)
    L.ground(113, 115, top=L.floor - 4)
    L.ground(120, 140)
    L.ground(146, 148)
    L.ground(153, 205)
    L.stand(3, "S")
    L.stand(7, "*")
    L.put(9, 9, "?M?")
    L.stand(15, "r")
    L.put(21, 8, "oooo")
    L.stand(30, "q")
    L.put(39, 6, "oo")
    L.put(49, 9, "BCB")
    L.stand(52, "k")
    L.stand(56, "j")
    L.put(60, 8, "ooo")
    L.stand(65, "r")
    L.put(67, 9, "oo")
    L.stand(71, "r")
    L.stand(80, "F")
    L.put(83, 9, "B?BPB")
    L.stand(88, "q")
    L.stand(92, "q")
    L.pipe(95, 3)
    L.put(102, 8, "ooo")
    L.stand(107, "r", base=L.floor - 2)
    L.put(110, 7, "oo")
    L.stand(114, "j", base=L.floor - 4)
    L.put(117, 6, "oo")
    L.put(124, 9, "?")
    L.put(126, 5, "?M?")
    L.stand(130, "x")
    L.stand(134, "k")
    L.put(142, 8, "ooo")
    L.stand(147, "j")
    L.put(150, 8, "ooo")
    L.stand(158, "q")
    L.stand(162, "r")
    L.stand(164, "r")
    L.put(166, 9, "H")
    L.stairs(172, 7)
    L.fill(179, 180, L.floor - 7, L.floor - 1, "X")
    L.stand(194, "G")
    return L


def w1_tower():
    """Gearjaw's tower: stone, lava, metal blocks; the boss at the end."""
    L = Level("W1_T", "Gearjaw's Tower", "tower", 150, time=300, music="music_tower")
    L.boss = "tower"
    L.ground(0, 149)
    L.fill(0, 149, 0, 1, "#")
    for c0, c1 in ((22, 24), (40, 43), (62, 64), (80, 83)):
        L.gap(c0, c1)
        L.fill(c0, c1, L.floor + 1, L.H - 1, "~")
    L.stand(3, "S")
    L.put(8, 9, "?M?")
    L.stand(13, "x")
    L.put(16, 9, "XXXX")
    L.stand(19, "x")
    L.put(25, 8, "oo")
    L.put(30, 6, "XXXXXX")
    L.put(30, 2, "XXXXXX")
    L.stand(32, "r")
    L.stand(36, "x")
    L.put(44, 9, "XX")
    L.put(50, 9, "B?B")
    L.stand(54, "k")
    L.stand(58, "x")
    L.put(62, 8, "==")
    L.stand(68, "F")
    L.put(72, 9, "XXXXXX")
    L.put(73, 8, "oooo")
    L.stand(76, "x")
    L.put(84, 9, "==")
    L.put(90, 9, "?L?")
    L.stand(94, "r")
    L.stand(96, "r")
    # the boss's hall: a wall behind, a wall ahead
    L.fill(104, 105, 2, L.floor - 3, "X")
    L.fill(146, 149, 2, L.floor - 1, "X")
    L.put(112, 9, "XX")
    L.put(136, 9, "XX")
    L.stand(130, "W")
    return L


def w1_5():
    """Frostpipe Run: ice underfoot, pipes, careful stops before the pits."""
    L = Level("W1_5", "Frostpipe Run", "ice", 200, music="music_ice")
    L.ground(0, 40, ch="I")
    L.ground(44, 70, ch="I")
    L.ground(74, 76, top=L.floor - 2, ch="I")
    L.ground(80, 110, ch="I")
    L.ground(115, 130, ch="I")
    L.ground(135, 136, top=L.floor - 3, ch="I")
    L.ground(141, 199, ch="I")
    L.stand(3, "S")
    L.put(9, 9, "?M?")
    L.stand(16, "r")
    L.pipe(20, 2)
    L.stand(25, "r")
    L.pipe(30, 3)
    L.stand(34, "k")
    L.put(41, 8, "ooo")
    L.put(48, 9, "BBCBB")
    L.stand(53, "r")
    L.stand(55, "r")
    L.pipe(60, 4)
    L.stand(65, "x")
    L.put(72, 8, "oo")
    L.put(77, 7, "oo")
    L.stand(84, "F")
    L.put(88, 9, "B?BMB")
    L.put(90, 5, "H")
    L.stand(95, "q")
    L.pipe(100, 3)
    L.stand(105, "x")
    L.put(111, 8, "ooo")
    L.stand(120, "k")
    L.put(123, 9, "???")
    L.stand(127, "r")
    L.put(132, 7, "oo")
    L.put(138, 6, "oo")
    L.stand(146, "j")
    L.pipe(150, 2)
    L.stand(155, "r")
    L.stand(157, "r")
    L.pipe(162, 4)
    L.stairs(170, 6)
    L.fill(176, 176, L.floor - 6, L.floor - 1, "X")
    L.stand(188, "G")
    return L


def w1_6():
    """Brass Bridges: ledges over long drops, a lot coming at you."""
    L = Level("W1_6", "Brass Bridges", "meadow", 210, music="music_meadow")
    L.ground(0, 18)
    L.ground(60, 72)
    L.ground(118, 128)
    L.ground(170, 209)
    L.stand(3, "S")
    L.put(9, 9, "?M?")
    L.stand(14, "r")
    # bridges: ledges over the drop
    L.put(19, 11, "======")
    L.put(28, 9, "=====")
    L.put(29, 8, "ooo")
    L.put(37, 11, "======")
    L.put(39, 10, "r")
    L.put(46, 8, "=====")
    L.put(47, 7, "q")
    L.put(54, 10, "=====")
    L.put(63, 9, "BPB")
    L.stand(68, "k")
    L.stand(70, "F")
    L.put(73, 11, "=====")
    L.put(81, 9, "====")
    L.put(82, 8, "j")
    L.put(88, 7, "====")
    L.put(89, 6, "ooo")
    L.put(95, 10, "======")
    L.put(97, 9, "r")
    L.put(104, 8, "====")
    L.put(110, 10, "======")
    L.put(112, 9, "q")
    L.put(121, 9, "?C?")
    L.put(122, 5, "H")
    L.stand(126, "x")
    L.put(129, 11, "=====")
    L.put(137, 9, "====")
    L.put(138, 8, "j")
    L.put(144, 7, "====")
    L.put(151, 9, "=====")
    L.put(153, 8, "r")
    L.put(159, 11, "======")
    L.put(160, 10, "ooo")
    L.stand(175, "k")
    L.stand(178, "r")
    L.stairs(182, 7)
    L.fill(189, 190, L.floor - 7, L.floor - 1, "X")
    L.stand(200, "G")
    return L


def w1_clock():
    """The clock tower: harder going over lava, then the Baron's lieutenant."""
    L = Level("W1_C", "The Clock Tower", "tower", 170, time=300, music="music_tower")
    L.boss = "clock"
    L.ground(0, 169)
    L.fill(0, 169, 0, 1, "#")
    for c0, c1 in ((18, 21), (32, 36), (50, 53), (66, 70), (86, 89)):
        L.gap(c0, c1)
        L.fill(c0, c1, L.floor + 1, L.H - 1, "~")
    L.stand(3, "S")
    L.put(7, 9, "?M?")
    L.stand(12, "x")
    L.stand(15, "x")
    L.put(19, 9, "==")
    L.put(23, 9, "XXX")
    L.put(23, 5, "XXX")
    L.stand(27, "q")
    L.put(33, 10, "==")
    L.put(35, 8, "oo")
    L.stand(40, "j")
    L.put(42, 9, "B?BPB")
    L.stand(46, "x")
    L.put(51, 9, "==")
    L.stand(57, "k")
    L.stand(60, "F")
    L.put(62, 9, "XXXX")
    L.put(67, 10, "==")
    L.put(68, 7, "oo")
    L.stand(74, "x")
    L.stand(77, "j")
    L.put(80, 9, "?L?")
    L.put(87, 9, "==")
    L.stand(93, "r")
    L.stand(95, "x")
    L.stand(97, "r")
    L.put(100, 9, "?M?")
    L.fill(106, 107, 2, L.floor - 3, "X")
    L.fill(166, 169, 2, L.floor - 1, "X")
    L.put(116, 9, "XX")
    L.put(126, 6, "XX")
    L.put(150, 9, "XX")
    L.stand(140, "W")
    return L


# ---------------------------------------------------------------- worlds 2 on: drawn in pieces

class Strip(Level):
    """A level drawn left to right, a piece at a time. `things` are "text@across^up" apart
    by spaces: `across` from the piece's left, `up` in tiles above its ground (1, standing
    on it, if left out). "_" in a text is an empty tile."""

    def __init__(self, room, title, theme, music="music_meadow", deep=False, time=300):
        super().__init__(room, title, theme, 420, 21 if deep else 15, time, music)
        self.floor = 13
        self.c = 0

    def things(self, text, base):
        for t in text.split():
            what, where = t.rsplit("@", 1)
            across, up = (where.split("^") + ["1"])[:2]
            for i, ch in enumerate(what):
                if ch != "_":
                    self.g[base - int(up)][self.c + int(across) + i] = ch

    def go(self, n, things="", high=0, top="#"):
        """Ground (raised `high`), its top row of `top` (a belt, honey, ice)."""
        base = self.floor - high
        self.ground(self.c, self.c + n - 1, top=base)
        if top != "#":
            self.fill(self.c, self.c + n - 1, base, base, top)
        self.things(things, base)
        self.c += n
        return self

    def pit(self, n, things="", lava=False):
        if lava:
            self.fill(self.c, self.c + n - 1, self.floor + 1, self.H - 1, "~")
        self.things(things, self.floor)
        self.c += n
        return self

    def pool(self, n, things="", down=6):
        """Water `down` deep (a deep level has room for 7), with a bed."""
        self.ground(self.c, self.c + n - 1, top=self.floor + down)
        self.pools.append(f"{self.c}-{self.c + n - 1}@{self.floor}")
        self.things(things, self.floor + down)
        self.c += n
        return self

    def cart(self, n, high=2, things=""):
        """A drop with a cart running along a track over it."""
        self.fill(self.c, self.c + n - 1, self.floor - high, self.floor - high, "_")
        self.g[self.floor - high][self.c + 2] = "c"
        self.things(things, self.floor)
        self.c += n
        return self

    def kite(self, n, high=2, things=""):
        """A drop with a kite swooping along a line over it."""
        self.fill(self.c, self.c + n - 1, self.floor - high, self.floor - high, "-")
        self.g[self.floor - high][self.c + 2] = "K"
        self.things(things, self.floor)
        self.c += n
        return self

    def drum(self, n=13, high=3, things=""):
        """A drop with a drum turning in it, its middle `high` up."""
        self.g[self.floor - high][self.c + n // 2] = "D"
        self.things(things, self.floor)
        self.c += n
        return self

    def lift(self, n, things=""):
        """A drop with an updraught all the way up it."""
        self.winds.append(f"{self.c}-{self.c + n - 1}:0:1")
        return self.pit(n, things)

    def tide(self, n, high, things=""):
        """A drop full of lava that rises to `high` tiles above the ground."""
        self.tides.append(f"{self.c}-{self.c + n - 1}@{high}")
        return self.pit(n, things, lava=True)

    def gust(self, way, *back):
        """Wind over everything drawn since column back[0] (or the whole level so far)."""
        self.winds.append(f"{back[0] if back else 0}-{self.c - 1}:{way}:0")
        return self

    def roof(self, n, things="", gap=5):
        """Ground with a ceiling `gap` tiles over it."""
        self.fill(self.c, self.c + n - 1, 0, self.floor - gap - 1, "#")
        return self.go(n, things)

    def end(self):
        self.go(16, "b@3 G@8")
        return self.done()

    def hall(self, boss):
        self.boss = boss
        self.fill(self.c + 2, self.c + 3, 2, self.floor - 4, "X")
        self.fill(self.c + 40, self.c + 43, 2, self.floor - 1, "X")
        self.go(44, "XX@11^4 W@28 XX@33^4")
        return self.done()

    def done(self):
        self.W = self.c
        self.g = [row[:self.c] for row in self.g]
        return self


def coast(n, title, **k):
    return Strip(f"W2_{n}", title, "coast", "music_coast", **k)


def train(n, title, **k):
    return Strip(f"W3_{n}", title, "train", "music_train", **k)


def hive(n, title, **k):
    return Strip(f"W4_{n}", title, "hive", "music_hive", **k)


def world2():
    yield (coast("1", "Tin Shore", deep=True)
           .go(20, "S@3 b@7 ooo@11^3 a@17").pit(3).go(14, "M@4^4 a@9", high=1).pool(14, "ooo@5^5 oo@8^3")
           .go(16, "r@6 ?C?@8^4 *@3").pit(4, "ooo@0^4").go(8, "a@5", high=2).go(10, "F@4").pool(22, "f@7^4 ooo@9^2 f@16^3 L@19^1")
           .go(18, "a@7 k@12 BPB@9^4").pit(3).go(12, "r@4 r@8", high=1).pit(5, "===@1^1 oo@2^3").end())
    yield (coast("2", "The Tide Pools", deep=True)
           .go(14, "S@3 *@8").pool(10, "oo@4^3", down=3).go(5, "a@3").pool(12, "f@6^3 ooo@4^1", down=5).go(6, "M@2^4")
           .pool(16, "XX@7^5 XX@7^4 f@3^3 f@12^3 oo@7^6").go(10, "F@4 r@7").pool(8, "ooo@2^2", down=4).go(4, "", high=2)
           .pool(14, "f@4^2 f@10^5 o@3^4 o@7^4 o@11^4").go(12, "a@4 a@9 ?R?@4^4").pool(20, "X@5^6 X@5^5 X@5^4 f@9^4 X@13^1 X@13^2 X@13^3 f@16^3 ooo@8^1")
           .go(10, "k@5 H@3^5").end())
    yield (coast("3", "Under the Pier", deep=True)
           .go(12, "S@3").roof(16, "r@6 a@12 ooo@6^3").pool(18, "f@5^4 ooo@8^2 f@13^5").roof(14, "BCB@5^4 k@9")
           .pit(4, "==@1^1").roof(10, "x@5 M@3^4").go(8, "F@3").pool(26, "X@6^6 X@6^5 X@6^4 X@6^3 f@10^2 X@14^1 X@14^2 X@14^3 f@18^5 ooo@20^2")
           .roof(18, "a@6 x@11 ?@8^4 P@9^4").pit(5, "==@0^2 ==@3^1").roof(12, "r@4 r@6 r@8").end())
    t = (coast("T", "Barnacle Keep", deep=True))
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").pool(14, "f@5^4 f@10^3").roof(12, "x@6").pit(4, "==@1^1", lava=True).go(10, "a@5 XX@4^4")
           .pool(18, "X@6^6 X@6^5 X@6^4 f@9^3 f@14^4 oo@10^1").go(10, "F@3 ?L?@5^4").pit(5, "==@0^1 ==@3^2", lava=True).go(8, "x@4")
           .hall("barnacle"))
    yield (coast("4", "Rope Walk")
           .go(14, "S@3 b@6").pit(16, "===@1^2 ====@6^4 ooo@6^5 ===@12^2").go(6, "a@3").pit(14, "===@1^3 d@6^6 ====@5^5 ===@11^3")
           .go(10, "M@3^4 F@6").pit(20, "===@1^2 ===@6^4 oo@6^5 ===@11^6 ooo@11^7 ===@16^3").go(8, "k@5", high=2)
           .pit(13, "====@1^3 a@3^4 ===@8^5").go(8, "x@5").pit(11, "==@1^2 ==@5^3 ==@8^2 oo@5^5").go(8, "r@4").end())
    yield (coast("5", "The Sunken Yard", deep=True)
           .go(10, "S@3").pool(34, "X@7^1 X@7^2 X@7^3 f@11^4 XXXX@13^5 ooo@14^6 f@18^2 X@22^6 X@22^5 X@22^4 X@22^3 f@27^3 ooo@29^1")
           .go(8, "M@3^4 F@5").pool(36, "f@5^2 f@10^5 XXXXX@8^3 ooo@9^2 X@17^1 X@17^2 X@17^3 X@17^4 f@21^5 f@26^2 X@29^6 X@29^5 X@29^4 L@32^1")
           .go(8, "a@5").pool(18, "f@4^3 f@9^4 f@14^3 ooooo@7^2").go(8, "r@4").end())
    yield (coast("6", "Storm Wall", deep=True)
           .go(14, "S@3 a@10").go(8, "x@4", high=2).go(8, "a@4 ?M?@2^4", high=4).pit(5, "oo@1^7").go(6, "", high=3).pool(12, "f@6^4")
           .go(10, "k@5 F@8").go(5, "", high=2).go(5, "", high=4).go(10, "a@3 a@7 BPB@3^4", high=5).pit(6, "===@1^5 ooo@1^7").go(8, "d@4^4", high=3)
           .pool(16, "f@4^3 f@11^5 ooo@6^2").go(12, "x@5 x@8").pit(5, "===@1^1").go(8, "a@5", high=2).end())
    t = (coast("C", "The Dark Lighthouse", deep=True))
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").go(6, "x@3", high=2).pit(5, "==@0^3 ==@3^3", lava=True).pool(20, "f@5^4 f@10^2 f@15^5 X@8^6 X@8^5 X@8^4")
           .go(8, "a@5").pit(6, "==@1^2 d@3^5", lava=True).roof(12, "x@4 x@8").go(8, "F@3 ?R?@4^4").pool(14, "f@4^4 f@9^3")
           .pit(5, "==@1^1", lava=True).go(10, "a@4 x@7").hall("keeper"))


def world3():
    yield (train("1", "Whistle Halt")
           .go(18, "S@3 b@8 ooo@11^3 s@15").cart(14, 2, "ooo@5^5").go(14, "M@4^4 s@9").pit(4, "ooo@0^4").go(12, "r@5 ?C?@5^4")
           .cart(18, 3, "oo@5^6 oo@11^6").go(10, "F@4", high=2).go(12, "s@7 k@10").cart(14, 2, "d@7^6").go(14, "r@4 r@6 BPB@6^4").end())
    yield (train("2", "The Cart Line")
           .go(14, "S@3").cart(22, 2, "ooo@5^5 ooo@12^5").go(5, "M@2^4").cart(22, 4, "d@8^8 oo@14^7").go(6, "s@4", high=2).cart(18, 3, "ooo@8^6")
           .go(9, "F@3 x@6").cart(26, 2, "X@9^5 X@9^6 X@17^5 X@17^6 oo@12^5").go(6, "L@2^4").cart(20, 4, "d@6^8 d@14^8").go(10, "s@5").end())
    yield (train("3", "Tunnel Nine")
           .go(12, "S@3").roof(18, "s@8 ooo@10^3 x@14").roof(12, "BCB@4^4 r@8").cart(12, 1, "oo@5^4").roof(16, "s@6 s@12 M@4^4")
           .pit(4, "==@1^1").roof(12, "x@4 k@8").go(8, "F@4").roof(20, "r@4 s@10 x@15 ?P?@8^4").cart(16, 2, "oo@6^5 oo@10^5").roof(14, "s@5 x@10 H@7^4").end())
    t = train("T", "The Engine Shed")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").roof(14, "s@8").cart(14, 2, "d@7^6").go(8, "x@4").pit(5, "==@1^1", lava=True).roof(12, "s@4 s@9")
           .go(8, "F@3").cart(16, 3, "X@8^7").go(10, "x@3 x@7 ?L?@4^4").hall("boiler"))
    yield (train("4", "Trestle Heights")
           .go(12, "S@3 *@6").pit(12, "===@1^2 ===@6^4 oo@6^5").go(5, "s@3", high=3).cart(16, 5, "ooo@6^8").go(6, "", high=4).pit(10, "===@2^5 ooo@2^6 ==@7^3")
           .go(10, "M@3^4 F@6 r@8").cart(18, 4, "d@9^8").go(5, "x@3", high=3).pit(11, "==@1^4 ==@5^5 oo@5^6 ==@9^3").go(8, "s@5").cart(14, 2).go(8, "k@4").end())
    yield (train("5", "Snowplough Pass")
           .go(16, "S@3 r@11", top="I").pit(3).go(14, "s@8 ?M?@4^4", top="I").cart(14, 2, "ooo@5^5").go(6, "", high=2, top="I").go(16, "x@5 s@11", top="I")
           .pit(4, "oo@1^4").go(10, "F@4", top="I").go(5, "", high=2, top="I").go(5, "", high=4, top="I").cart(16, 4, "d@8^8").go(14, "s@6 k@10 BPB@5^4", top="I")
           .pit(4).go(14, "r@5 r@8 x@11", top="I").end())
    yield (train("6", "The Long Drop")
           .go(10, "S@3").cart(16, 4, "oo@6^7").pit(2).go(4, "", high=3).cart(16, 5, "d@8^9").go(6, "M@3^4", high=4).cart(20, 2, "ooo@8^5 d@14^5")
           .go(8, "F@3 s@6").pit(9, "===@1^3 ===@5^5").go(5, "x@3", high=4).cart(22, 4, "X@8^8 X@15^8 oo@11^7").go(6, "s@4", high=2).pit(8, "==@1^3 ==@5^2").go(8, "r@4").end())
    t = train("C", "The Runaway Express")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").cart(16, 2, "d@8^6").go(5, "x@3").cart(18, 3, "d@5^7 d@13^7").go(8, "s@5").pit(5, "==@1^2", lava=True)
           .roof(14, "s@5 s@10").go(8, "F@3 ?R?@4^4").cart(20, 2, "X@9^6 oo@11^5").go(8, "x@3 x@6").hall("driver"))


def world4():
    yield (hive("1", "Comb Street")
           .go(16, "S@3 b@7 ooo@10^3").go(12, "d@6^4", top=">").pit(3).go(10, "r@5 M@3^4").go(10, "oo@4^3", top="h").go(8, "k@5").pit(4, "ooo@0^4")
           .go(14, "r@7", top="<").go(10, "F@4 ?C?@6^4").go(12, "d@4^4 d@9^5", top="h").go(6, "", high=2).pit(5, "===@1^3").go(12, "r@6 x@9", top=">").end())
    yield (hive("2", "The Belt Hall")
           .go(12, "S@3").go(14, "X@7^1 r@11", top=">").go(5, "").go(16, "X@6^1 X@11^1 X@11^2", top="<").pit(4).go(12, "x@8 M@4^4", top=">").pit(3).go(12, "ooo@5^4", top="<")
           .go(8, "F@3").go(18, "x@6 r@12 X@15^1 X@15^2", top="<").pit(4, "oo@1^4").go(14, "d@5^4 d@10^4", top=">").pit(3).go(10, "k@6", top="<").go(8, "BPB@3^4").end())
    yield (hive("3", "Honey Works")
           .go(12, "S@3").go(10, "ooo@4^3", top="h").pit(2).go(8, "d@4^4", top="h").go(6, "M@3^4").roof(16, "x@8 oo@4^3").go(10, "r@6", top="h").pit(3, "==@0^1")
           .go(8, "F@4").go(14, "d@4^5 d@10^4 X@7^1", top="h").go(8, "k@4 ?C?@3^4").pit(5, "===@1^1").go(12, "x@5 x@8", top="h").go(6, "", high=2).go(10, "d@5^4").end())
    t = hive("T", "The Smoke Room")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").go(12, "x@8", top="<").pit(4, "==@1^1", lava=True).go(10, "d@5^4", top="h").pit(4, lava=True).go(12, "x@5 x@8", top=">")
           .go(8, "F@3 ?L?@4^4").pit(6, "==@0^2 ==@4^2", lava=True).go(12, "d@6^4 X@8^1", top="<").hall("drone"))
    yield (hive("4", "Night Shift")
           .go(14, "S@3 s@11").go(10, "s@6", top=">").pit(4, "ooo@0^4").go(8, "d@4^5", high=2).go(10, "M@3^4 x@7").cart(14, 2, "d@7^6").go(10, "s@5", top="<")
           .go(8, "F@3").go(6, "", high=2).go(6, "d@3^4", high=4).pit(6, "===@1^4 oo@1^6").go(12, "s@5 s@9 BPB@4^4").go(12, "x@6", top="h").pit(3).go(8, "r@4").end())
    yield (hive("5", "Wax Galleries")
           .go(12, "S@3").pit(10, "==@1^2 ===@5^4 oo@5^5").go(6, "d@3^4", high=3).go(8, "", high=3, top="h").pit(9, "===@1^4 d@5^7 ==@6^3").go(8, "M@3^4 F@5").roof(16, "k@5 x@10 oo@7^3")
           .pit(12, "==@1^2 ==@5^3 ==@9^2 d@6^6").go(10, "x@6", top="<").go(6, "", high=2).pit(9, "==@1^3 ===@5^5 ooo@5^6").go(10, "d@5^4", high=2, top="h").go(8, "r@4 L@3^4").end())
    yield (hive("6", "The Great Hopper")
           .go(12, "S@3").go(16, "X@5^1 x@8 X@12^1 X@12^2", top="<").pit(4).go(10, "d@5^4 ?R?@4^4").cart(18, 3, "d@9^7 oo@6^6").go(8, "F@3", top="h").pit(4, "==@1^1")
           .go(14, "s@5 x@10", top=">").pit(4).go(12, "d@3^4 d@8^5", top="<").go(6, "", high=2).go(6, "x@3", high=4).pit(8, "==@1^4 ==@5^3").go(12, "k@4 s@9 ?P?@4^4").pit(4, "ooo@0^4").go(8, "x@4", top="h").end())
    t = hive("C", "The Brass Queen's Hall")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").go(12, "d@6^4 x@9", top=">").pit(5, "==@1^2", lava=True).go(8, "x@4", top="h").cart(16, 2, "d@8^6").go(8, "s@5").pit(6, "==@0^1 ==@4^2", lava=True)
           .go(14, "d@4^4 d@10^4 X@7^1", top="<").go(8, "F@3 ?R?@4^4").go(10, "x@5", top="h").pit(4, "==@1^1", lava=True).go(8, "x@5").hall("queen"))


def city(n, title, **k):
    return Strip(f"W5_{n}", title, "city", "music_city", **k)


def sky(n, title, **k):
    return Strip(f"W6_{n}", title, "sky", "music_sky", **k)


def world5():
    yield (city("1", "Overture Street")
           .go(16, "S@3 b@7 ooo@10^3").pit(8, "11@1^1 22@5^1").go(12, "n@8 M@4^4").pit(11, "11@1^1 22@4^2 11@8^1 oo@5^5").go(10, "r@6 ?C?@4^4")
           .go(5, "", high=2).pit(9, "22@1^3 11@6^3 ooo@3^6").go(12, "F@4 t@9").pit(12, "11@1^1 22@4^2 11@7^3 22@10^2").go(12, "n@5 n@9").pit(6, "==@2^1").go(8, "r@4").end())
    yield (city("2", "Drum Row")
           .go(14, "S@3").drum(13, 3, "oo@5^8").go(12, "M@3^4 r@8").drum(13, 4, "oo@5^9").go(6, "", high=2).drum(13, 4).go(10, "F@4 n@8")
           .drum(13, 3, "d@6^9").go(5, "", high=3).pit(9, "11@1^4 22@5^4").go(8, "t@5").drum(13, 3, "L@6^8").go(8, "k@5").end())
    yield (city("3", "The Chime Stairs")
           .go(14, "S@3 ooo@9^4").go(8, "uu@3 ooo@2^6").go(6, "", high=4).go(8, "uu@5", high=4).go(8, "M@3^4 n@6", high=8).pit(6, "oo@2^9").go(10, "r@6", high=4)
           .pit(12, "uu@2^1 uu@8^1 ooo@4^6").go(10, "F@4").go(8, "uu@6").go(7, "t@4", high=4).pit(10, "==@1^4 uu@6^1").go(8, "n@5", high=3).go(10, "uu@8 ?P?@3^4").go(6, "", high=4).end())
    t = city("T", "The Rehearsal Hall")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").pit(9, "11@1^1 22@5^1", lava=True).go(10, "n@6").drum(13, 3).go(8, "t@5").pit(10, "22@1^1 11@4^2 22@7^1", lava=True)
           .go(8, "F@3 ?L?@4^4").roof(14, "n@6 x@11").pit(5, "==@1^1", lava=True).go(6, "x@3").hall("conductor"))
    yield (city("4", "Velvet Alley")
           .go(14, "S@3 n@10").roof(14, "t@7 ooo@10^3").pit(8, "11@1^1 22@5^1").roof(16, "n@6 n@12 M@3^4").go(8, "uu@4 oo@3^6").go(6, "", high=4).pit(9, "22@1^5 11@5^4")
           .go(10, "F@4 s@8").roof(18, "t@6 t@13 BPB@8^4").drum(13, 3).go(12, "n@5 k@9").pit(7, "==@2^1").end())
    yield (city("5", "Counterpoint")
           .go(12, "S@3").pit(22, "11@1^1 22@4^2 11@7^3 22@10^4 11@13^3 22@16^2 11@19^1 ooo@9^7").go(8, "M@3^4 n@6").pit(14, "22@1^2 11@4^4 22@7^6 oo@7^8 11@10^4")
           .go(6, "", high=3).drum(13, 4, "d@6^10").go(8, "F@4", high=2).pit(20, "11@1^3 uu@5^1 22@8^4 11@11^5 22@14^4 11@17^2 ooo@11^8").go(10, "t@6").pit(8, "22@1^1 11@5^1").go(10, "n@6").end())
    yield (city("6", "The Comb Bridge")
           .go(12, "S@3").pit(10, "==@1^2 ==@4^3 ==@7^2").go(6, "n@3", high=2).pit(14, "uu@2^1 uu@7^1 uu@12^1 ooo@4^6").go(8, "M@3^4 t@6").drum(13, 3)
           .go(6, "", high=3).pit(16, "11@1^4 22@4^5 11@7^6 22@10^5 11@13^4 oo@7^9").go(10, "F@4 n@8").pit(12, "==@1^2 d@5^6 ==@5^4 ==@9^2").go(12, "t@4 t@9").drum(13, 4, "L@6^9").go(8, "r@4").end())
    t = city("C", "The Lid")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").pit(12, "11@1^1 22@4^2 11@8^1", lava=True).go(10, "n@6").go(8, "uu@3").go(6, "x@3", high=4).pit(9, "22@1^4 11@5^3", lava=True)
           .go(10, "t@6").drum(13, 3).go(8, "F@3 ?R?@4^4").pit(14, "11@1^1 22@5^3 11@9^1", lava=True).go(10, "n@4 x@8").hall("granddancer"))


def world6():
    yield (sky("1", "First Breeze")
           .go(16, "S@3 b@7 ooo@10^3").kite(14, 2, "ooo@5^5").go(12, "M@4^4 p@9^6").lift(5, "ooo@1^7").go(8, "", high=5).pit(5).go(12, "F@5 r@9").gust(1, 60)
           .kite(16, 3, "oo@8^6").go(10, "l@6^8 r@5").pit(8, "^^^^^^@1^1 oo@3^5").go(10, "p@5^6").end())
    yield (sky("2", "The String Walk")
           .go(12, "S@3").pit(14, "^^^^^@1^1 ^^^^^@8^2 ooo@9^5").go(5, "r@3").pit(16, "^^^^@1^2 ^^^^@7^4 oo@8^7 ^^^@12^2 p@8^9").go(8, "M@3^4 F@6")
           .pit(18, "^^^^^^@1^1 ^^^^@8^3 ^^^^@13^5 ooo@14^8 l@8^10").go(6, "", high=4).pit(14, "^^^^@1^4 ^^^^^@7^2 p@6^8").go(10, "k@6 ?P?@4^4").kite(14, 2).go(8, "r@4").end())
    yield (sky("3", "Updraught Towers")
           .go(12, "S@3").lift(5, "oo@1^6").go(8, "p@5^5", high=6).pit(5).lift(5, "oo@1^8").go(8, "M@3^4 r@6", high=7).pit(8, "==@3^4").go(8, "F@4").lift(5)
           .go(5, "", high=8).lift(5, "ooo@1^9").go(8, "l@4^6", high=6).pit(9, "==@1^5 ==@5^3").go(8, "x@5").lift(6, "L@2^10").go(8, "r@4", high=5).pit(4).go(10, "s@6").end())
    t = sky("T", "The Spool Tower")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").lift(5).go(8, "x@5", high=5).pit(6, "^^^@1^4", lava=True).go(8, "p@4^6").kite(14, 2, "l@7^8").go(8, "F@3 ?L?@4^4")
           .pit(8, "^^^^^@1^1", lava=True).go(10, "x@4 x@7").hall("vulture"))
    yield (sky("4", "Kite Crossing")
           .go(12, "S@3").kite(18, 2, "ooo@8^5").go(4, "").kite(18, 4, "p@9^9").go(6, "M@2^4", high=2).kite(20, 3, "l@10^9 ooo@6^6").go(8, "F@3 r@6").kite(16, 2).go(4, "", high=2)
           .kite(16, 5, "p@8^10").go(6, "", high=4).lift(5, "ooo@1^8").kite(16, 4).go(8, "s@5").end())
    t = sky("5", "The Long Flight")
    t.scroll = 1.3
    yield (t.go(16, "S@3 ooo@9^3").pit(6, "==@2^2").go(8, "p@5^6 M@3^4").kite(16, 2, "ooo@7^5").go(6, "", high=2).pit(8, "^^^^@2^2").go(10, "l@5^8 r@7").pit(10, "==@1^2 ==@4^4 ==@7^2 oo@4^6")
           .go(8, "?P?@3^4").lift(5, "oo@1^6").go(8, "", high=4).pit(8, "==@1^4 ==@5^3").go(8, "F@3").kite(14, 2, "p@7^8").go(8, "x@5").pit(10, "^^^^@1^1 ^^^@6^2").go(8, "r@3 r@6", high=2)
           .pit(10, "==@1^2 ==@4^1 ==@7^2 l@5^9").go(10, "").end())
    yield (sky("6", "Gale Warning")
           .go(14, "S@3 r@10").pit(4).go(10, "p@6^6").pit(4).go(10, "M@3^4 s@7").gust(-1, 0).lift(5).go(8, "l@4^7", high=6).kite(14, 5, "ooo@6^9").go(6, "", high=4).pit(5, "oo@1^7")
           .go(10, "F@4", high=2).pit(5).go(8, "k@5").pit(5).go(8, "p@4^6").gust(1, 90).kite(16, 3).go(8, "x@5").pit(10, "^^^^^^^^@1^1").go(10, "r@4 l@6^8").end())
    t = sky("C", "The Captain's Kite")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").kite(16, 2, "p@8^8").go(6, "x@3").lift(5).go(8, "", high=6).pit(8, "^^^^@2^4", lava=True).go(8, "l@4^8 F@6").kite(18, 4, "p@6^9 p@13^9")
           .go(8, "?R?@3^4 x@6").pit(6, "==@2^1", lava=True).go(8, "s@5").hall("gale"))


def keep(n, title, dark=False, **k):
    L = Strip(f"W7_{n}", title, "keep", "music_keep", **k)
    L.dark = dark
    return L


def scrap(n, title, **k):
    return Strip(f"W8_{n}", title, "scrap", "music_scrap", **k)


def world7():
    yield (keep("1", "Trick or Treat Road")
           .go(16, "S@3 i@7 ooo@10^3").go(14, "?T?@4^4 m@10").pit(4, "ooo@0^4").go(12, "M@3^4 m@6 y@9^7").pit(8, "zz@1^1 zz@5^1").go(10, "r@5 T?@4^4")
           .tide(10, 2, "==@1^3 ==@5^4 ==@8^3").go(10, "F@4 m@8").go(6, "", high=2).pit(6, "zzz@1^3").go(12, "m@5 T@3^4 ?@6^4 T@9^4").pit(4).go(8, "y@4^7").end())
    yield (keep("2", "The Dark Larder", dark=True)
           .go(14, "S@3 i@6").roof(16, "i@10 g@13^3 ooo@6^2").pit(4, "==@1^1").roof(14, "y@5^5 m@9 M@3^4").go(8, "i@4").pit(8, "zz@1^1 zz@5^1 oo@3^4").roof(14, "g@9^3 i@6 T?T@2^4")
           .go(10, "F@4 i@7").go(6, "", high=2).pit(7, "==@1^3 ==@4^2").roof(18, "i@5 y@9^5 g@14^3 x@11").pit(4).go(10, "i@4 m@8").end())
    yield (keep("3", "Lava Cellars")
           .go(12, "S@3").tide(14, 1, "zz@1^2 ==@4^3 zz@7^2 ==@10^3 ooo@6^6").go(8, "M@3^4 m@6").tide(12, 3, "==@1^2 ==@4^4 ==@8^5").go(6, "", high=4).go(8, "F@4", high=4)
           .tide(16, 4, "==@1^5 zz@4^6 ==@7^5 zz@10^6 ==@13^5").go(8, "y@4^7 x@6", high=4).pit(5).go(10, "m@4 m@8 BPB@3^4").tide(10, 2, "==@1^3 ==@5^4").go(8, "r@4").end())
    t = keep("T", "The Pumpkin Tower")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").tide(10, 2, "==@1^3 ==@5^4 ==@8^3").go(10, "m@6 y@3^7").pit(8, "zz@1^1 zz@5^1", lava=True).go(5, "v@2").go(8, "x@5", high=4)
           .pit(5, "==@1^3", lava=True).go(8, "F@3 ?L?@4^4").go(8, "m@5").hall("hollow"))
    yield (keep("4", "Coffin Row")
           .go(12, "S@3 m@9").go(5, "v@2").go(8, "y@4^7", high=5).pit(4).go(8, "M@3^4 m@6").pit(6, "v@1^1 v@4^1").go(10, "T?T@3^4 g@8^4", high=4).pit(4, "oo@1^3")
           .go(10, "F@4 i@8").go(5, "v@2 ooo@1^7").go(6, "x@4", high=5).pit(8, "zz@1^5 zz@5^4").go(6, "", high=3).pit(5).go(5, "v@2").go(8, "y@3^7 m@6", high=5).pit(5).go(8, "r@4").end())
    yield (keep("5", "The Broom Cupboard")
           .go(14, "S@3 e@10").pit(3).go(14, "e@4 e@10 M@3^4").pit(5, "==@1^1").roof(16, "e@5 m@12 ooo@8^3").pit(6, "zz@2^1").go(12, "e@6 T?@4^4").go(8, "F@4")
           .tide(10, 2, "===@1^3 ===@6^3").go(14, "e@5 y@9^7").pit(4).roof(14, "e@4 x@10 H@6^4").pit(7, "zz@1^1 zz@4^1").go(12, "e@6 m@9").end())
    yield (keep("6", "Candle Out", dark=True)
           .go(12, "S@3 i@7").pit(7, "==@1^1 ==@4^2").go(10, "i@4 g@8^4").tide(12, 2, "==@1^3 ==@5^4 ==@9^3 i@5^5").go(8, "M@3^4 y@6^7").go(5, "v@2 i@4").go(8, "g@6^4", high=5)
           .pit(8, "zz@1^5 zz@5^4").go(10, "F@4 i@7 m@9", high=2).pit(6, "zz@2^2").roof(16, "i@4 g@10^3 y@7^5 m@13").pit(5, "==@1^1").go(5, "v@2").go(8, "i@3 x@6", high=4).pit(4).go(8, "r@4").end())
    t = keep("C", "The Count's Clock", dark=False)
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").tide(12, 3, "==@1^3 ==@4^5 ==@8^4").go(8, "y@4^7 m@6").pit(9, "zz@1^1 zz@4^2 zz@7^1", lava=True).go(5, "v@2").go(8, "x@5", high=5)
           .tide(14, 4, "==@1^5 zz@5^6 ==@9^5").go(10, "F@3 ?R?@5^4", high=3).pit(5, lava=True).go(10, "m@4 y@7^7").hall("count"))


def world8():
    yield (scrap("1", "The Gate of Rust")
           .go(16, "S@3 ooo@9^3 A@13").pit(4).go(12, "M@4^4 O@8^8").pit(5, "==@1^1").go(12, "!@4 !@9 ooo@5^4").go(10, "k@5 A@8").pit(6, "@@3^8 oo@2^5").go(10, "F@4", high=4)
           .pit(5).go(14, "O@4^8 O@10^8 r@12").cart(14, 2, "d@7^6").go(10, "A@5 BPB@3^4").pit(4).go(8, "!@4").end())
    yield (scrap("2", "Magnet Yard")
           .go(12, "S@3").pit(8, "@@3^8 @@6^8 ooo@3^5").go(6, "", high=3).pit(7, "@@3^10").go(8, "M@3^4 A@6", high=4).pit(9, "@@2^10 @@6^10 oo@4^7").go(8, "F@4 s@7", high=4)
           .go(8, "x@4").pit(8, "==@1^1 @@5^9").go(6, "", high=5).pit(8, "@@3^11 d@5^8").go(8, "A@5").go(5, "@@2^9").go(8, "L@3^4 k@6", high=4).pit(6, "==@2^3").go(8, "r@4").end())
    yield (scrap("3", "The Press Line")
           .go(14, "S@3").go(16, "O@4^8 O@9^8 O@14^8", top=">").pit(4).go(12, "O@4^8 M@8^4 A@10").pit(5, "==@1^1").go(14, "O@3^8 x@8 O@11^8", top="<").go(8, "F@3")
           .roof(14, "!@4 !@9 ooo@5^3").pit(6, "zz@2^1").go(16, "O@3^8 O@8^8 O@13^8 s@10", top=">").pit(4).go(12, "A@5 A@9 ?P?@4^4").go(8, "O@4^8").end())
    t = scrap("T", "Junker's Heap")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(12, "S@3 M@8^4").go(10, "O@5^8").pit(7, "@@3^8", lava=True).go(8, "A@5", high=3).pit(5, "==@1^2", lava=True).go(12, "!@4 !@8 x@10").go(8, "F@3 ?L?@4^4")
           .pit(6, "zz@2^1", lava=True).go(8, "O@4^8").hall("junker"))
    yield (scrap("4", "Live Wires")
           .go(12, "S@3 !@9").pit(4).go(14, "!@3 !@7 !@11 ooo@4^4").pit(8, "==@1^2 ==@5^3").go(6, "!@3", high=3).go(8, "M@3^4 A@6").pit(6, "zz@2^1").roof(16, "!@4 !@8 !@12 k@14")
           .go(8, "F@4").pit(10, "==@1^2 ==@4^4 ==@7^2 d@5^8").go(12, "!@3 s@6 !@9").cart(14, 2, "oo@6^5").go(14, "!@4 A@8 !@11 T?T@5^4").pit(4).go(8, "!@4").end())
    yield (scrap("5", "The Sorting Floor")
           .go(12, "S@3").go(12, "O@5^8 A@9", top=">").pit(4).go(12, "!@4 O@8^8", top="<").pit(7, "@@3^8").go(8, "M@3^4 x@6", high=3).cart(16, 4, "l@8^10").go(8, "F@4 A@7", high=2)
           .pit(6, "11@1^2 22@4^2").go(14, "O@4^8 k@8 O@11^8", top=">").pit(8, "zz@1^1 zz@5^1").go(10, "!@3 !@7 ooo@3^4", top="<").drum(13, 3).go(8, "A@5 L@3^4").pit(4).go(8, "r@4").end())
    yield (scrap("6", "Everything He Broke", deep=True)
           .go(12, "S@3").pool(12, "f@5^3 f@9^4").go(8, "a@5 M@3^4").pit(8, "uu@1^1 uu@6^1").go(8, "n@4", high=3).lift(5, "ooo@1^6").go(8, "d@4^4", high=5).pit(5).go(8, "F@4 m@7")
           .cart(14, 2).go(8, "!@4", top=">").pit(8, "@@3^8").go(8, "O@4^8 A@6", high=2).pit(9, "11@1^3 22@5^3").go(10, "g@6^4 i@4 x@8").tide(10, 2, "==@1^3 ==@5^4").kite(14, 3, "p@7^8")
           .go(10, "A@4 s@8 ?R?@4^4").pit(6, "zz@2^1").go(8, "O@4^8").end())
    t = scrap("C", "The Baron's Mainspring")
    t.theme, t.music = "tower", "music_tower"
    yield (t.go(10, "S@3 M@7^4").go(10, "O@5^8", top=">").pit(7, "@@3^8", lava=True).go(8, "!@4", high=3).pit(8, "zz@1^3 zz@5^2", lava=True).go(10, "A@4 O@7^8").pit(8, "11@1^1 22@5^1", lava=True)
           .go(8, "!@2 !@6").go(5, "v@2").go(8, "x@5", high=5).tide(10, 3, "==@1^5 ==@5^5").go(12, "F@4 ?M?@6^4 R@10^4").hall("baron"))


LEVELS = [w1_1, w1_2, w1_3, w1_4, w1_tower, w1_5, w1_6, w1_clock]


def main():
    out = HERE / "levels"
    out.mkdir(exist_ok=True)
    for L in [make() for make in LEVELS] + [*world2(), *world3(), *world4(), *world5(), *world6(), *world7(), *world8()]:
        (out / f"{L.room}.txt").write_text(L.text())
        print(f"  {L.room}  {L.W} × {L.H}  {L.title}")


if __name__ == "__main__":
    main()
