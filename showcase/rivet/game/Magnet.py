# object: Magnet
# sprite: magnet
# depth: 2
# A scrapyard magnet: on and off by turns. On, it pulls Rivet (he's tin) up from below and
# holds him; he can still shuffle sideways.

# === create
self.image_speed = 0
self.on = False

# === step
t = clock() % (MAGNET_ON + MAGNET_OFF)
self.on = t < MAGNET_ON
self.image_index = 1 if self.on else 0
p = player()
if self.on and p and not p.dead and not p.goal and abs(p.x - self.x) < 48 and 0 < p.y - self.y < MAGNET_REACH:
    top = p.y - body_h(p.power, p.crouch)
    p.vy = -GRAVITY if top - self.y < 8 else max(p.vy - 2.6, -MAGNET_PULL)

# === draw
draw_self()
if self.on:
    draw_set_color("#7ff3ff")
    draw_set_alpha(0.25 + 0.15 * math.sin(clock() / 6))
    draw_triangle(self.x, self.y, self.x - 48, self.y + MAGNET_REACH, self.x + 48, self.y + MAGNET_REACH)
    draw_set_alpha(1)
