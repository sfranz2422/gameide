# object: Loader
# parent: Enemy
# sprite: loader
# depth: 0
# A scrapyard loader: the first stomp dents it (and makes it cross and quick), the second
# flattens it.

# === create
super().on_create()
self.dented = False

# === step
if enemy_common(self):
    return
walker_move(self, turn_at_ledges=True)
self.image_blend = "#ff9a8a" if self.dented else "white"
