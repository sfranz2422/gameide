# object: Crab
# parent: Enemy
# sprite: crab
# depth: 0
# A tin crab: it waits, then scuttles a burst sideways, turning at walls and drops.

# === create
super().on_create()
self.beat = 60
self.way = -1

# === step
if enemy_common(self):
    return
self.beat -= 1
if self.beat <= 0:
    self.beat = 90
    p = player()
    self.way = sign(p.x - self.x) or 1 if p else -self.way
if self.beat > 50:
    self.vx = self.way * CRAB_DASH
    if not_ground_ahead(self):
        self.way, self.vx = -self.way, -self.vx
else:
    self.vx = 0
was = self.vx
walker_move(self)
if was and self.vx == -was:
    self.way = -self.way
