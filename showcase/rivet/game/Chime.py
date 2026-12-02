# object: Chime
# sprite: chime
# depth: 3
# A chime bar: Rivet bounces off it, higher the faster he comes down (land_on), and it rings.

# === create
self.solid = True
self.ring = 0
self.image_speed = 0

# === step
if self.ring > 0:
    self.ring -= 1

# === draw
draw_sprite(self.sprite, 0, self.x, self.y + (math.sin(self.ring * 1.5) * 3 if self.ring else 0))
