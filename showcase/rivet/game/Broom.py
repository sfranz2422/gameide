# object: Broom
# sprite: broom
# depth: -3
# A broom sweeping to and fro: it doesn't hurt, it sweeps Rivet along.

# === create
self.home_x = self.x
self.way = 1

# === step
if abs(self.x + self.way * BROOM_SPEED - self.home_x) > BROOM_RANGE:
    self.way = -self.way
self.x += self.way * BROOM_SPEED
self.image_xscale = self.way
p = player()
if p and not p.dead and abs(p.x - self.x) < 30 and self.y - 60 < p.y <= self.y + 4:
    p.move_and_collide(self.way * (BROOM_SPEED + 1.2), 0)
