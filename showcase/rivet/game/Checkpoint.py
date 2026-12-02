# object: Checkpoint
# sprite: checkpoint
# depth: 8
# Halfway: touched, the level starts here again after a fall (until it's cleared).

# === create
self.image_speed = 0
self.reached = game()["checkpoints"].get(room_name()) is not None

# === step
self.image_index = 1 if self.reached else 0
p = player()
if not self.reached and p and not p.dead and abs(p.x - self.x) < 20 and p.y > self.y - 80:
    self.reached = True
    game()["checkpoints"][room_name()] = [self.x, self.y]
    keep()
    sound_play("checkpoint")
    effect("sparkle", self.x, self.y - 60)
