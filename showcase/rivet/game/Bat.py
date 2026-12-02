# object: Bat
# parent: Enemy
# sprite: bat
# depth: -2
# A wind-up bat: it hangs until Rivet passes under it, drops, and flaps after him.

# === create
super().on_create()
self.hang = True
self.vx = 0
self.image_speed = 0

# === step
if enemy_common(self):
    return
p = player()
if self.hang:
    if p and not p.dead and abs(p.x - self.x) < BAT_SEES and p.y > self.y:
        self.hang = False
        self.vy = 3
    return
self.image_speed = 0.4
if p and not p.dead:
    self.vx = approach(self.vx, BAT_SPEED * sign(p.x - self.x), 0.08)
    self.vy = approach(self.vy, 1.6 * sign(p.y - 20 - self.y), 0.1)
self.x += self.vx
self.y += self.vy
