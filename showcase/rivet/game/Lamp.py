# object: Lamp
# sprite: lamp
# depth: 8
# A jack-o'-lantern: touched, it lights for good, showing the dark and stopping ghosts near it.

# === create
self.lit = False
self.image_speed = 0

# === step
p = player()
if not self.lit and p and not p.dead and abs(p.x - self.x) < 28 and abs(p.y - self.y) < 60:
    self.lit = True
    sound_play("checkpoint", volume=0.5)
self.image_index = 1 if self.lit else 0
if self.lit:
    light(self.x, self.y - 16, LANTERN_GLOW, "#ffb04a", 1)
