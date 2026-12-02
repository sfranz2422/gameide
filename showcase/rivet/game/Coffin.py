# object: Coffin
# sprite: coffin
# depth: 3
# A coffin lift: up, a wait (its lid shakes, then drops open), and down again.

# === create
self.solid = True
self.low = self.y
self.way = -1
self.wait = 0

# === step
if self.wait > 0:
    self.wait -= 1
    self.solid = not (self.way > 0 and self.wait < COFFIN_OPEN)
    if self.wait == 0:
        self.solid = True
    return
carry(self, 0, self.way * COFFIN_SPEED, COFFIN_W, 24)
if self.y <= self.low - COFFIN_RISE or self.y >= self.low:
    self.y = max(self.low - COFFIN_RISE, min(self.low, self.y))
    self.way = -self.way
    self.wait = COFFIN_WAIT

# === draw
shake = 1 if self.way > 0 and COFFIN_OPEN <= self.wait < COFFIN_OPEN + 24 and self.wait % 4 < 2 else 0
draw_sprite_ext(self.sprite, 0, self.x + shake, self.y, 1, 1, 0, "white", 1 if self.solid else 0.35)
