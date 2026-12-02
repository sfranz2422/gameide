# object: Plane
# parent: Enemy
# sprite: plane
# depth: 0
# A paper plane: it glides to and fro, and dives when Rivet is below it, then climbs again.

# === create
super().on_create()
self.home_x, self.home_y = self.x, self.y
self.vx = -PLANE_SPEED
self.diving = 0

# === step
if enemy_common(self):
    return
p = player()
if self.diving == 0 and p and not p.dead and abs(p.x - self.x) < PLANE_SEES / 2 and 30 < p.y - self.y < PLANE_SEES + 80:
    self.diving = 90
    self.vx = PLANE_SPEED * (sign(p.x - self.x) or 1)
if self.diving > 0:
    self.diving -= 1
    self.y += 3.2 if self.diving > 45 else -3.2
else:
    self.y = approach(self.y, self.home_y, 2)
    if abs(self.x + self.vx - self.home_x) > 160:
        self.vx = PLANE_SPEED * (sign(self.home_x - self.x) or 1)
self.x += self.vx
self.image_xscale = -1 if self.vx > 0 else 1
