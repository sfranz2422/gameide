# object: Press
# sprite: press
# depth: -6
# A scrap press: it shakes, slams down, and winds slowly back up. Under it is no place to be.

# === create
self.top = self.y
self.state = "wait"
self.t = PRESS_WAIT + int(self.x) % 50

# === step
p = player()
if self.state == "wait":
    self.t -= 1
    if self.t <= 0:
        self.state = "fall"
elif self.state == "fall":
    self.y += PRESS_FALL
    if self.y >= self.top + PRESS_DROP:
        self.y = self.top + PRESS_DROP
        self.state = "rise"
        if on_screen(self.x):
            camera_shake(3, 8)
            sound_play("bump", volume=0.6)
else:
    self.y -= PRESS_RISE
    if self.y <= self.top:
        self.y, self.state, self.t = self.top, "wait", PRESS_WAIT
if self.state == "fall" and p and not p.dead and abs(p.x - self.x) < 38 and p.y - body_h(p.power, p.crouch) < self.y and self.y - 20 < p.y:
    hurt_player(p)

# === draw
draw_set_color("#56657c")
draw_rect(self.x - 6, self.top - 60, self.x + 6, self.y - 40)
draw_sprite(self.sprite, 0, self.x + (1 if self.state == "wait" and self.t < 24 and self.t % 4 < 2 else 0), self.y)
