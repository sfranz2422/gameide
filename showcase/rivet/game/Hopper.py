# object: Hopper
# parent: Enemy
# sprite: hopper
# depth: 0
# A robot on a spring: it waits, then bounces towards Rivet. Frame 0 waiting, 1 squashed down
# to jump, 2 in the air.

# === create
super().on_create()
self.wait = HOPPER_WAIT // 2
self.image_speed = 0

# === step
if enemy_common(self):
    return
p = player()
on_ground = not self.place_free(self.x, self.y + 1)
if on_ground and self.vy >= 0:
    self.vx = 0
    self.wait -= 1
    self.image_index = 1 if self.wait < 12 else 0
    if self.wait <= 0:
        self.wait = HOPPER_WAIT
        self.vy = -HOPPER_JUMP
        self.vx = 1.8 * (sign(p.x - self.x) if p else -1)
        sound_play("boing", volume=0.4)
else:
    self.image_index = 2
if self.vx and self.move_and_collide(self.vx, 0):
    self.vx = -self.vx
self.vy = min(self.vy + GRAVITY * 0.6, MAX_FALL)
if self.move_and_collide(0, self.vy):
    self.vy = 0
if p:
    self.image_xscale = -1 if p.x > self.x else 1
