# object: Spikeball
# parent: Enemy
# sprite: spikeball_walk
# depth: 0
# A spiked ball on little legs: it can't be stomped (that hurts), only knocked out by a
# spark or a shell. It turns at ledges.

# === create
super().on_create()

# === step
if enemy_common(self):
    return
walker_move(self, turn_at_ledges=True)
