# object: Pin
# sprite: pin
# depth: 3
# A drum's pin: a platform carried round the drum, and Rivet with it.

# === create
self.solid = True
self.cx, self.cy, self.turn = self.x, self.y, 0

# === step
self.turn += DRUM_TURN
carry(self, self.cx + math.cos(self.turn) * DRUM_R - self.x, self.cy + math.sin(self.turn) * DRUM_R - self.y, PIN_W, 16)
