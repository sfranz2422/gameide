# object: Drum
# sprite: drum
# depth: 20
# The middle of a music-box drum: three pins ride round it (it makes them).

# === create
self.pins = []

# === step
if not self.pins:
    for i in range(3):
        n = instance_create(self.x, self.y, "Pin")
        n.cx, n.cy, n.turn = self.x, self.y - 16, i * math.tau / 3
        n.x, n.y = n.cx + math.cos(n.turn) * DRUM_R, n.cy + math.sin(n.turn) * DRUM_R
        self.pins.append(n)
self.image_angle -= math.degrees(DRUM_TURN)
