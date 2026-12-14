# object: Fan
# sprite: part_fan
# parent: Part
# depth: -10
# Pushes the way it points, while it's on.

# === create
super().on_create()
self.turning = 0

# === step
if not self.on:
    self.image_index = 0
else:
    self.turning += 1
    self.image_index = 1 + self.turning // 2 % 2      # a blur, shaking
    a = math.radians(self.image_angle)
    # The faster it's going the way it blows, the less it can add, down to nothing at FAN_TOP.
    along = self.hspeed * math.cos(a) - self.vspeed * math.sin(a)
    power = self.force * clamp(1 - along / FAN_TOP, 0, 1)
    self.push(math.cos(a) * power, -math.sin(a) * power)
    if choose(range(4)) == 0:
        particles(self.x - math.cos(a) * 18, self.y + math.sin(a) * 18, 1, "#e8f4ff", 4, 2, 16, 0, 30, self.image_angle + 180)
