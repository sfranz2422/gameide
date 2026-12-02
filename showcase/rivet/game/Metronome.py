# object: Metronome
# parent: Enemy
# sprite: metronome
# depth: 0
# A big metronome: it stands still, its arm swinging. The weight at the arm's end hurts.

# === create
super().on_create()
self.vx = 0

# === step
if enemy_common(self):
    return
a = math.sin(clock() / 28) * ARM_SWING
self.wx, self.wy = self.x + math.sin(a) * ARM_LENGTH, self.y - 30 - math.cos(a) * ARM_LENGTH
p = player()
if p and not p.dead and abs(p.x - self.wx) < 20 and p.y - body_h(p.power, p.crouch) < self.wy + 8 and self.wy - 8 < p.y:
    hurt_player(p)

# === draw
draw_self()
if self.alive and self.awake and hasattr(self, "wx"):
    draw_set_color("#221d2e")
    draw_line(self.x, self.y - 30, self.wx, self.wy, 5)
    draw_set_color("#cf9a3e")
    draw_circle(self.wx, self.wy, 9)
