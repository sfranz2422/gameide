# object: Spark
# sprite: spark
# depth: -5
# Spark Rivet's throw: bounces along the ground, knocks out what it hits (even a
# spikeball), and fizzles against a wall.

# === create
self.vx = SPARK_SPEED
self.vy = 2
self.image_speed = 0.4

# === step
if self.move_and_collide(self.vx, 0):
    particles(self.x, self.y - 8, count=6, color=["#ffd36b", "#ff7a2a"], speed=1.5, size=2, life=12)
    self.destroy()
    return
self.vy = min(self.vy + SPARK_GRAVITY, MAX_FALL)
if self.move_and_collide(0, self.vy):
    self.vy = -SPARK_BOUNCE if self.vy > 0 else 0
for e in instances("Enemy"):
    if e.alive and abs(e.x - self.x) < 20 and enemy_top(e) - 8 < self.y and self.y - 16 < e.y + 4:
        if e.object_name == "Gremlin":
            boss_hit(e)
        else:
            knock_out(e, self.x)
            add_points(SPARK_POINTS, e.x, e.y - 32)
        self.destroy()
        return
if not on_screen(self.x, 32) or self.y > room_height:
    self.destroy()
