# object: Enemy
# depth: 0
# Every enemy's parent: whether it's alive, awake (they start moving only as they come
# near the screen) and what state it's in. The Player checks touching them (enemy_touch
# in the world script); each kind's Step starts with enemy_common.

# === create
self.alive = True
self.awake = False
self.state = "walk"
self.vx = -ENEMY_SPEED
self.vy = 0
self.squash = 0
self.image_speed = 0.12
