# object: Balloon
# parent: Enemy
# sprite: balloon
# depth: 0
# A machine under a balloon: it drifts about and drops nuts. A stomp pops it.

# === create
super().on_create()
self.home_x, self.home_y = self.x, self.y
self.drop = BALLOON_DROPS

# === step
if enemy_common(self):
    return
self.x = self.home_x + math.sin(clock() / 60 + self.home_x) * 70
self.y = self.home_y + math.sin(clock() / 35) * 12
self.drop -= 1
if self.drop <= 0:
    self.drop = BALLOON_DROPS
    n = instance_create(self.x, self.y + 6, "Nut")
    n.vx = 0
    n.vy = 0
