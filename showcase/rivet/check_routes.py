#!/usr/bin/env python3
"""
Can every level be finished? Moves a box the size of small Rivet with Rivet's own
physics (the numbers come from game/_1rules.py, worked the same way as Player.py's
step: speed, then jump and gravity, then across, then up or down, one-way ledges
landed on from above), trying walks, taps, held jumps and running jumps from every place
it can stand, and collects every place it can reach. A level passes when the goal (or a
boss's hall) is among them.

A little weaker than the real Rivet (`HUMAN`): a route that needs the last pixel of a
ledge is one a player never finds. It's a model: no enemies, small Rivet only (who can't
break bricks), blocks solid, hidden blocks not.

    python3 showcase/rivet/check_routes.py           # every level
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = {}
exec((HERE / "game" / "_1rules.py").read_text(), R)
TILE = R["TILE"]
HUMAN = 0.96
SOLID = set("#IX[]{}?MLBCPR<>huzT")
HALF_W, HEIGHT = R["SMALL_W"] / 2, R["SMALL_H"]


def read_level(path):
    meta, rows, in_map = {}, [], False
    for line in path.read_text().splitlines():
        if in_map:
            rows.append(line)
        elif line.strip() == "map:":
            in_map = True
        elif ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    width = max(len(r) for r in rows)
    return meta, [r.ljust(width) for r in rows]


class Map:
    def __init__(self, rows, pools=(), winds=()):
        self.rows, self.H, self.W = rows, len(rows), len(rows[0])
        self.solid = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in SOLID}
        self.ledge = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in "=_c-K^12"}     # tracks and lines (what rides them comes by), strings, beat blocks in their turn
        for c, r in [(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "D"]:
            for dc, dr in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):      # a drum's pins go round
                self.ledge |= {(c + dc + k, r + dr) for k in (-1, 0, 1)}
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                if ch == "v":            # a coffin lift, anywhere it goes
                    self.ledge |= {(c + k, r - up) for k in (-1, 0, 1) for up in range(0, 6)}
        self.chime = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "u"}
        self.lift = {(c, r) for a, b, fx, fy in winds if fy for c in range(a, b + 1) for r in range(self.H)}
        self.lift |= {(c + k, r + d) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "@"
                      for k in (-1, 0, 1) for d in range(1, 8)}      # a magnet pulls him up
        self.lava = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "~"}

        self.honey = {(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "h"}
        self.water = {(c, r) for c0, c1, r0 in pools for c in range(c0, c1 + 1) for r in range(r0, self.H)
                      if (c, r) not in self.solid}

    def wet(self, x, y):
        at = (int(x // TILE), int((y - 14) // TILE))
        return at in self.water or (at in self.lift and at not in self.solid and y > 40)

    def sticky(self, x, y):
        return (int(x // TILE), int((y + 4) // TILE)) in self.honey

    def blocked(self, x, y):
        x0, x1 = int((x - HALF_W) // TILE), int((x + HALF_W - 0.001) // TILE)
        y0, y1 = int((y - HEIGHT) // TILE), int((y - 0.001) // TILE)
        if x - HALF_W < 0 or x1 >= self.W:
            return True
        for r in range(max(0, y0), min(self.H - 1, y1) + 1):
            for c in range(x0, x1 + 1):
                if (c, r) in self.solid:
                    return True
        return False

    def ledge_under(self, x, y0, y1):
        """A one-way ledge's top crossed going down from feet y0 to y1, or None."""
        top = int(y1 // TILE) * TILE
        if not (y0 <= top <= y1) or y1 == y0:
            return None
        r = top // TILE
        for px in (x - HALF_W + 2, x + HALF_W - 2):
            if (int(px // TILE), r) in self.ledge:
                return top
        return None

    def standing(self, x, y):
        return self.blocked(x, y + 1) or self.ledge_under(x, y, y + 1) is not None

    def deadly(self, x, y):
        return y > self.H * TILE + 16 or (int(x // TILE), int((y - 8) // TILE)) in self.lava


def move_x(m, x, y, dx):
    if dx == 0:
        return x, False
    if not m.blocked(x + dx, y):
        return x + dx, False
    s = 1 if dx > 0 else -1
    moved = 0
    while abs(moved + s) <= abs(dx) and not m.blocked(x + moved + s, y):
        moved += s
    return x + moved, True


def jump(m, x, y, vx, steer, hold, steer_from=0, launch=None):
    """One attempt from standing at (x, y) moving at vx: jump (unless hold is None: walk
    off), keep Jump held `hold` steps, steer `steer` from step `steer_from`. Returns where
    it lands, or None (a fall, lava, or nowhere in time)."""
    top = R["RUN_MAX"] if abs(vx) > R["WALK_MAX"] + 0.01 else R["WALK_MAX"]
    vy = 0.0
    if hold is not None:
        vy = -(R["JUMP_SPEED"] + R["JUMP_RUN_BONUS"] * abs(vx)) * HUMAN * (R["HONEY_JUMP"] if m.sticky(x, y) else 1)
    if launch:
        vy = -launch
    if m.sticky(x, y):
        vx *= R["HONEY_WALK"]
    for t in range(300):
        move = steer if t >= steer_from else 0
        if move:
            if vx * move < 0:
                vx += move * R["AIR_TURN"]
            elif abs(vx) < top * HUMAN:
                vx = move * min(abs(vx) + R["ACCEL"], top * HUMAN)
        held = hold is not None and t < hold
        vy = min(vy + (R["GRAVITY_HOLD"] if (vy < 0 and held) else R["GRAVITY"]), R["MAX_FALL"])
        x, hit = move_x(m, x, y, vx)
        if hit:
            vx = 0
        if vy < 0 and m.blocked(x, y + vy):
            for d in range(1, R["NUDGE"] + 1):
                if not m.blocked(x + d, y + vy) and not m.blocked(x + d, y):
                    x += d
                    break
                if not m.blocked(x - d, y + vy) and not m.blocked(x - d, y):
                    x -= d
                    break
        ny = y + vy
        if vy > 0:
            top_y = m.ledge_under(x, y, ny)
            if top_y is not None and not m.blocked(x, top_y):
                return (x, top_y)
        if m.blocked(x, ny):
            s = 1 if vy > 0 else -1
            while not m.blocked(x, y + s):
                y += s
            if vy > 0:
                return (x, y)
            vy = 2.0
        else:
            y = ny
        if m.deadly(x, y):
            return None
        if m.wet(x, y) and t > 6:
            return (x, y)                # into the water
        if hold is None and t > 1 and m.standing(x, y):
            return (x, y)
    return None


def runway(m, x, y, back, tiles):
    for i in range(1, tiles * 2 + 1):
        bx = x + back * i * 16
        if m.blocked(bx, y) or not m.standing(bx, y) or m.deadly(bx, y):
            return False
    return True


def pools_of(meta):
    """`pools: 40-62@13 ...`: columns 40 to 62, from row 13 down, hold water."""
    out = []
    for p in meta.get("pools", "").split():
        cols, r = p.split("@")
        a, b = cols.split("-")
        out.append((int(a), int(b), int(r)))
    return out


def winds_of(meta):
    """`winds: 30-34:0:1 ...`: columns 30 to 34, blowing across (-1, 0, 1) or up (1)."""
    out = []
    for p in meta.get("winds", "").split():
        cols, fx, fy = p.split(":")
        a, b = cols.split("-")
        out.append((int(a), int(b), int(fx), int(fy)))
    return out


def reachable(rows, start, pools=(), winds=()):
    m = Map(rows, pools, winds)
    seen, cells = set(), set()
    queue = [start]
    tries = []
    for steer in (-1, 0, 1):
        for hold in (None, 0, 6, 14, 60):
            tries.append((0.0, steer, hold, 0))
            if steer and hold:
                tries.append((0.0, steer, hold, 12))       # straight up, then across
    while queue:
        x, y = queue.pop()
        key = (round(x / 8), round(y))
        if key in seen:
            continue
        seen.add(key)
        cells.add((int(x // TILE), int((y - 1) // TILE)))
        if m.wet(x, y):                  # swimming: any way, and out of the top with a jump
            for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
                if not m.blocked(x + dx, y + dy) and (m.wet(x + dx, y + dy) or m.standing(x + dx, y + dy)):
                    queue.append((x + dx, y + dy))
            in_lift = (int(x // TILE), int((y - 14) // TILE)) in m.lift
            for steer in (-1, 1):
                # out of the top of the water with a jump; out of the side of an updraught, drifting
                land = None
                if in_lift and not m.wet(x + steer * 16, y):
                    land = jump(m, x + steer * 16, y, steer * R["WALK_MAX"], steer, None)
                elif not m.wet(x, y - 32):
                    land = jump(m, x, y, 0.0, steer, 60)
                if land:
                    queue.append(land)
            if not in_lift:
                continue
        for d in (-1, 1):
            nx, hit = move_x(m, x, y, d * 8)
            if not hit and m.standing(nx, y) and not m.deadly(nx, y):
                queue.append((nx, y))
            elif not hit:
                land = jump(m, x, y, d * R["WALK_MAX"], d, None)   # walk off the edge
                if land:
                    queue.append(land)
        options = list(tries)
        if (int(x // TILE), int((y + 4) // TILE)) in m.chime:      # a chime throws him higher than a jump
            for steer in (-1, 0, 1):
                land = jump(m, x, y, 0.0, steer, 60, 0, R["CHIME_LEAST"] * 1.1)
                if land:
                    queue.append(land)
        for d in (-1, 1):
            if runway(m, x, y, -d, 1):
                for hold in (0, 14, 60):
                    options.append((d * R["WALK_MAX"], d, hold, 0))
            if runway(m, x, y, -d, 4):
                for hold in (14, 60):
                    options.append((d * R["RUN_MAX"], d, hold, 0))
        for vx, steer, hold, steer_from in options:
            land = jump(m, x, y, vx, steer, hold, steer_from)
            if land and (round(land[0] / 8), round(land[1])) not in seen:
                queue.append(land)
    return cells


def find(rows, ch):
    for r, row in enumerate(rows):
        c = row.find(ch)
        if c >= 0:
            return c, r
    return None


def check(path):
    meta, rows = read_level(path)
    s = find(rows, "S")
    start = (s[0] * TILE + TILE / 2, (s[1] + 1) * TILE)
    cells = reachable(rows, start, pools_of(meta), winds_of(meta))
    if meta.get("boss"):
        w = find(rows, "W")
        ok = any(abs(c - w[0]) <= 6 and r >= w[1] - 4 for c, r in cells)
        what = "the boss's hall"
    else:
        g = find(rows, "G")
        ok = any(c >= g[0] for c, r in cells)
        what = "the goal"
    far = max(c for c, r in cells)
    return ok, f"{meta['room']}: {what} {'reached' if ok else 'NOT REACHED'} (furthest column {far} of {len(rows[0])})"


def main(paths=None):
    paths = paths or sorted((HERE / "levels").glob("*.txt"))
    bad = []
    for p in paths:
        ok, words = check(p)
        print("  " + words)
        if not ok:
            bad.append(words)
    return bad


if __name__ == "__main__":
    import time
    t = time.time()
    bad = main([Path(a) for a in sys.argv[1:]] or None)
    print(f"  {time.time() - t:.1f} s")
    sys.exit(1 if bad else 0)
