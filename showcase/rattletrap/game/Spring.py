# object: Spring
# sprite: part_spring
# parent: Part
# depth: -10
# A wheel hung from this gives up and down (the "shock" joint). It's drawn squashed by
# however far the wheel has come up into it.

# === create
super().on_create()
self.wheel = None

# === draw
if self.wheel is None or not self.going or not self.on_car or not self.wheel.on_car:
    draw_self()
else:
    a = math.radians(self.image_angle)
    down_x, down_y = math.sin(a), math.cos(a)          # the way its foot points
    far = (self.wheel.x - self.x) * down_x + (self.wheel.y - self.y) * down_y
    squash = clamp(far - CELL, -18, 8) if far > 4 else 0
    draw_sprite_ext("part_spring", 0, self.x + down_x * squash / 2, self.y + down_y * squash / 2, 0.5, 0.5 * (CELL + squash) / CELL, self.image_angle)
