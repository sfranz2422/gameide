# object: Part
# depth: -10
# One part of a car. In the workshop it only stands there; start_part() gives it to
# physics. Its children are the kinds of part, and what they do is in their own events.
# Its numbers are in the parts script.

# === create
self.kind = OBJECT_KIND[self.object_name]
self.strength = PARTS[self.kind]["strength"]
self.force = PARTS[self.kind].get("force", 0)
self.image_speed = 0
self.image_xscale = self.image_yscale = 0.5     # drawn at twice the size, so it's sharp up close
self.going = False      # on the road, not in the workshop
self.on_car = True      # still joined to Bandit
self.on = False
self.running = False
