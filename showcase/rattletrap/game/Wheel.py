# object: Wheel
# parent: Part
# depth: -11
# What every wheel does: turn. The motors do the turning (drive, in the car script).

# === create
super().on_create()
self.radius = PARTS[self.kind]["radius"]
