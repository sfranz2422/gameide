# object: Drone
# parent: Enemy
# sprite: drone
# depth: 0
# A clockwork bee: it flies to and fro, bobbing. A stomp knocks it out of the air.

# === create
super().on_create()
self.home_x, self.home_y = self.x, self.y
self.vx = -DRONE_SPEED
self.image_speed = 0.4

# === step
if enemy_common(self):
    return
if abs(self.x + self.vx - self.home_x) > DRONE_RANGE:
    self.vx = -self.vx
self.x += self.vx
self.y = self.home_y + math.sin(clock() / 20 + self.home_x) * DRONE_BOB
self.image_xscale = -1 if self.vx > 0 else 1
