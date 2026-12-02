# object: Nut
# sprite: nut
# depth: -3
# A nut the clock tower's gremlin throws: it arcs and bounces once; it hurts.

# === create
self.vx = 4
self.vy = -6
self.bounces = 1
self.image_speed = 0.3

# === step
self.x += self.vx
self.vy = min(self.vy + 0.36, MAX_FALL)
if self.move_and_collide(0, self.vy):
    if self.bounces > 0:
        self.bounces -= 1
        self.vy = -5
    else:
        self.destroy()
        return
p = player()
if p and not p.dead and abs(p.x - self.x) < 18 and p.y - body_h(p.power, p.crouch) < self.y and self.y - 16 < p.y:
    hurt_player(p)
if self.y > room_height + 32 or not on_screen(self.x, 128):
    self.destroy()
