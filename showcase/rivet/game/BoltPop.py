# object: BoltPop
# sprite: bolt
# depth: 4
# A bolt jumping out of a crate (already counted when it was bumped): just the show.

# === create
self.vy = -10
self.image_speed = 0.5

# === step
self.vy += 0.7
self.y += self.vy
if self.vy > 6:
    particles(self.x, self.y - 16, count=4, color=["#ffe08a", "#ffffff"], speed=1, size=2, life=12)
    self.destroy()
