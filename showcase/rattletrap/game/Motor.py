# object: Motor
# sprite: part_motor
# parent: Part
# depth: -10
# Turns the wheels while the gas is on. Puffs and shakes while it does.

# === step
if self.running:
    self.image_index = (self.image_index + 0.25) % 2
    if choose(range(8)) == 0:
        particles(self.x - 10, self.y - 14, 1, "#8a8078", 1, 5, 26, -0.04, 60, 110, "circle")
