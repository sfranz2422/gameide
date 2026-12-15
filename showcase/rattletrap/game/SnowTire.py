# object: SnowTire
# sprite: part_snow
# parent: Wheel
# depth: -11
# Spikes: it grips ice, which nothing else does. The same spikes would dig so hard into
# dirt that the car flipped over, so they only count on ice.

# === step
if self.going:
    self.friction = PARTS["snow"]["ice"] if on_ice(self.x) else PARTS["snow"]["grip"]
