# object: Rocket
# sprite: part_rocket
# parent: Part
# depth: -10
# A shaken-up bottle of soda: once lit it pushes the way it points until it's empty,
# whether or not it's still on the car.

# === create
super().on_create()
self.fuel = PARTS[self.kind]["burn"]
self.lit = False

# === step
if self.lit and self.fuel > 0:
    self.fuel -= 1
    a = math.radians(self.image_angle)
    self.push(math.cos(a) * self.force, -math.sin(a) * self.force)
    particles(self.x - math.cos(a) * 18, self.y + math.sin(a) * 18, 3, choose(["#fff2d8", "#c98a4a", "#f0d0a0"]), 5, 4, 20, 0.1, 26, self.image_angle + 180, "circle")
    if self.fuel == 0:
        self.image_index = 1      # empty
