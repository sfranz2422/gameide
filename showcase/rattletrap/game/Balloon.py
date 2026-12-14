# object: Balloon
# sprite: part_balloon
# parent: Part
# depth: -14
# Pulls up on the rope it's tied by. Let go, it floats off for good.

# === create
super().on_create()
self.tied = None

# === step
if self.going:
    self.push(0, -self.force)
    self.hspeed *= 0.97
    self.vspeed = max(self.vspeed * 0.99, -7)
    if self.y < view_y - 400:
        self.destroy()

# === draw
if self.going and self.tied is not None:
    draw_set_color("#f4e8d0")
    a = math.radians(self.image_angle)
    draw_line(self.x - math.sin(a) * 15, self.y + math.cos(a) * 15, self.tied.x, self.tied.y, 1.5)
draw_self()
