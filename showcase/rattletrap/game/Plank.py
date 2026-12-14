# object: Plank
# sprite: plank
# depth: 5
# One board of a bridge. build_bridge (the run script) hinges them together.

# === create
self.physics = True
self.image_xscale = self.image_yscale = 0.5
self.weight = PLANK_WEIGHT
self.friction = ROAD_GRIP
