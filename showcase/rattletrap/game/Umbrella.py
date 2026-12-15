# object: Umbrella
# sprite: part_umbrella
# parent: Part
# depth: -13
# Opens by itself when it falls, and holds back the fall: the faster, the harder.

# === create
super().on_create()
self.open = False

# === step
if self.going:
    if not self.open and self.vspeed > 2.6 and height_at(self.x) - self.y > 60:
        self.open = True
        sound_play("whoosh", volume=0.25)
    elif self.open and self.vspeed < 0.6:
        self.open = False
    if self.open:
        # It pulls back against the way it's going, not only down, as a parachute does.
        self.push(-self.hspeed * self.force * 0.1, -self.vspeed * self.force)

# === draw
if self.open:
    a = math.radians(self.image_angle)
    draw_sprite_ext("part_umbrella", 1, self.x - math.sin(a) * 10, self.y - math.cos(a) * 10, 0.95, 0.95, self.image_angle)
else:
    draw_self()
