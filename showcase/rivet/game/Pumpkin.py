# object: Pumpkin
# parent: Enemy
# sprite: pumpkin
# depth: 0
# A rolling pumpkin: a stomp splits it into two little ones; a stomp flattens those.

# === create
super().on_create()
self.small = False
self.vx = -PUMPKIN_SPEED

# === step
if enemy_common(self):
    return
size = 0.6 if self.small else 1
if self.move_and_collide(self.vx, 0):
    self.vx = -self.vx
self.vy = min(self.vy + GRAVITY, MAX_FALL)
if self.move_and_collide(0, self.vy):
    self.vy = 0
self.image_index = (clock() // 8) % 4
self.image_xscale = -size if self.vx > 0 else size
