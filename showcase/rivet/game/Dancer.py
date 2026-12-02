# object: Dancer
# parent: Enemy
# sprite: dancer
# depth: 0
# A music-box dancer: she spins across the floor (nobody can stomp her then), then
# rests a moment, dizzy, when she can be.

# === create
super().on_create()
self.beat = DANCER_SPINS
self.way = -1

# === step
if enemy_common(self):
    return
self.beat -= 1
if self.beat <= -DANCER_RESTS:
    self.beat = DANCER_SPINS
self.vx = self.way * DANCER_SPEED if self.beat > 0 else 0
self.image_speed = 0.5 if self.vx else 0
was = self.vx
walker_move(self, turn_at_ledges=True)
if was and self.vx == -was:
    self.way = -self.way
