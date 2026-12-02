# object: Wire
# sprite: wire
# depth: -3
# A live wire: on and off by turns (it flickers just before), and it hurts while it's on.

# === create
self.image_speed = 0

# === step
t = (clock() + int(self.x)) % (WIRE_ON + WIRE_OFF)
on = t < WIRE_ON
soon = t > WIRE_ON + WIRE_OFF - 24
self.image_index = 1 if on else (clock() // 4) % 2 * 2 if soon else 0
p = player()
if on and p and not p.dead and abs(p.x - self.x) < 18 and self.y - 90 < p.y - 4 and p.y - body_h(p.power, p.crouch) < self.y:
    hurt_player(p)
