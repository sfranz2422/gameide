# object: Bolt
# sprite: bolt
# depth: 6
# A brass bolt to collect: a hundred is a life.

# === create
self.image_speed = 0.15

# === step
p = player()
if p and not p.dead and overlaps(self, 28, 24, p, body_h(p.power, p.crouch), BIG_W):
    add_bolt(self.x, self.y)
    particles(self.x, self.y - 16, count=5, color=["#ffe08a", "#ffffff"], speed=1.2, size=2, life=14)
    self.destroy()
