# object: BeatBlock
# sprite: beat_block
# depth: 4
# A music-box block: solid only while its colour has the beat (`colour`, 1 or 2; a tick
# warns before they swap). One that Rivet is inside waits for him to be clear.

# === create
self.colour = 1
self.image_speed = 0

# === step
on = beat_now() == self.colour
if on and not self.solid:
    p = player()
    if p is None or abs(p.x - self.x) > 16 + BIG_W / 2 or p.y <= self.y - 32 or p.y - body_h(p.power, p.crouch) >= self.y:
        self.solid = True
elif not on:
    self.solid = False
self.image_index = (self.colour - 1) * 2 + (0 if self.solid else 1)
