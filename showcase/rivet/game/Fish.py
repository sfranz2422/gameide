# object: Fish
# parent: Enemy
# sprite: fish
# depth: 0
# A wind-up fish: it swims to and fro in the water. It can't be stomped; a spark stops it.

# === create
super().on_create()
self.home_x, self.home_y = self.x, self.y
self.vx = -FISH_SPEED

# === step
if enemy_common(self):
    return
if abs(self.x + self.vx - self.home_x) > FISH_RANGE or not self.place_free(self.x + self.vx * 4, self.y):
    self.vx = -self.vx
self.x += self.vx
self.y = self.home_y + math.sin(clock() / 24 + self.home_x) * 10
self.image_xscale = -1 if self.vx > 0 else 1
