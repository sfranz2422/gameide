# object: Mainspring
# sprite: mainspring
# depth: 6
# What a boss guards: it drops once the boss is beaten. Taken, the tower's cleared.

# === create
self.vy = 0
self.image_speed = 0.2
self.taken = False

# === step
self.vy = min(self.vy + 0.4, 6)
if self.move_and_collide(0, self.vy):
    self.vy = 0
p = player()
if not self.taken and p and not p.dead and overlaps(self, 32, 32, p, body_h(p.power, p.crouch), BIG_W):
    self.taken = True
    self.visible = False
    p.goal = True
    p.vx = 0
    global_vars.goal_reached = True
    sound_play("goal")
    effect("confetti", self.x, self.y - 16)
