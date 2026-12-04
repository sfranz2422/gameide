# object: Pip
# sprite: pip
# depth: 0
# The goat. Climbs (never jumps) to global_vars.height, the day's points so far, and the
# camera keeps Pip low on the screen. On foot to the summit, by balloon through the
# clouds and the sky, by rocket in space (pip frames: walk 0-1, balloon 2, rocket 3).

# === create
# Worked out here, not read from global_vars: Pip is made before the screen's own object
# sets the height, and read that way the title's Pip started mid-mountain, climbing.
global_vars.height = 0 if room_name() in ("Title", "Unlimited") else total(climb())
self.h = global_vars.height
self.image_speed = 0
self.visible = False         # drawn by its own draw event, bobbing
place_pip(self)

# === step
want = getattr(global_vars, "height", 0)
moving = abs(want - self.h) > 0.01
if moving:
    self.h += max(-CLIMB_SPEED, min(CLIMB_SPEED, want - self.h))
place_pip(self)
zone = zone_of(self.h)[0]
if zone in ("clouds", "sky"):
    self.frame = 2
elif zone in ("space", "moon"):
    self.frame = 3
else:
    self.frame = (global_vars.t // 10) % 2 if moving else 0
self.moving = moving

# === draw
bob = math.sin(global_vars.t / 14) * 4 if self.frame >= 2 else 0
draw_sprite_ext("pip", self.frame, self.x, self.y + bob, self.face, 1)
