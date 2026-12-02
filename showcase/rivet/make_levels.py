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
                f"time: {self.time}", f"music: {self.music}"] + ([f"boss: {self.boss}"] if self.boss else []) + ["",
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


LEVELS = [w1_1, w1_2, w1_3, w1_4, w1_tower, w1_5, w1_6, w1_clock]


def main():
    out = HERE / "levels"
    out.mkdir(exist_ok=True)
    for make in LEVELS:
        L = make()
        (out / f"{L.room}.txt").write_text(L.text())
        print(f"  {L.room}  {L.W} × {L.H}  {L.title}")


if __name__ == "__main__":
    main()
