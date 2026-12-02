# object: Soldier
# parent: Enemy
# sprite: soldier
# depth: 0
# A wind-up toy soldier: it marches, and charges when it sees Rivet level with it.

# === create
super().on_create()

# === step
if enemy_common(self):
    return
p = player()
sees = p and abs(p.x - self.x) < SOLDIER_SEES and abs(p.y - self.y) < 40
if sees:
    self.vx = approach(self.vx, sign(p.x - self.x) * SOLDIER_CHARGE, 0.08)
else:
    self.vx = approach(self.vx, (sign(self.vx) or -1) * ENEMY_SPEED, 0.1)
self.image_speed = 0.3 if sees else 0.12
walker_move(self, turn_at_ledges=not sees)
