# object: Junk
# depth: 0
# Something lying on the road, that physics moves. Its children are the kinds.

# === create
self.physics = True
self.image_speed = 0
self.image_xscale = self.image_yscale = 0.5
self.weight = JUNK[self.object_name]["weight"]
self.friction = JUNK[self.object_name]["grip"]
self.wet = 0
self.tall = JUNK[self.object_name]["tall"]
