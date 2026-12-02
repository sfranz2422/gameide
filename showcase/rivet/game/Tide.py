# object: Tide
# depth: -25
# Lava that climbs its stretch of the level and sinks again (`left`, `right`, `low`, `high`:
# its surface), with a rumble before it rises. Its surface at any moment is tide_y.

# === create
self.left = self.right = self.x
self.low = self.high = self.y
self.t = 0
self.surface = self.y

# === step
self.t = (self.t + 1) % TIDE_STEPS
half = TIDE_STEPS / 2
share = max(0.0, math.sin((self.t / TIDE_STEPS) * math.tau - math.pi / 2))      # half its time down
self.surface = self.low + (self.high - self.low) * share
p = player()
if self.t == TIDE_STEPS // 4 - TIDE_WARN and p and self.left - 300 < p.x < self.right + 300:
    sound_play("rumble", volume=0.6)
    camera_shake(2, 30)
if p and not p.dead and self.left < p.x < self.right and p.y - 6 > self.surface:
    kill_player(p)
light((self.left + self.right) / 2, self.surface, (self.right - self.left) * 0.6, "#ff7a2a", 0.8)

# === draw
if self.surface < self.low - 2:
    draw_set_color("#ff8a2a")
    draw_rect(self.left, self.surface, self.right, room_height)
    draw_set_color("#ffd86a")
    draw_rect(self.left, self.surface, self.right, self.surface + 5)
    draw_set_color("#c43a1a")
    for k in range(int((self.right - self.left) // 40)):
        draw_rect(self.left + 12 + k * 40, self.surface + 16 + (k * 7) % 12, self.left + 26 + k * 40, self.surface + 20 + (k * 7) % 12)
