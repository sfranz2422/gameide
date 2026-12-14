# object: Bandit
# sprite: part_driver
# parent: Part
# depth: -12
# The driver: a raccoon in a bucket seat. Feels every bump.

# === create
super().on_create()
self.was_h = self.was_v = 0
self.face = 0

# === step
if self.going:
    hit = point_distance(self.was_h, self.was_v, self.hspeed, self.vspeed)
    if hit > 3:
        sound_play("thud", volume=min(1, hit / 8))
        camera_shake(min(7, hit), 12)
        self.face = 25
    self.was_h, self.was_v = self.hspeed, self.vspeed
    self.face -= 1
    if global_vars.mode == "done":
        self.image_index = 2      # cheering
    elif global_vars.mode == "lost":
        self.image_index = 3      # dizzy
    else:
        self.image_index = 1 if self.face > 0 or self.vspeed > 5 else 0      # eyes wide
