# object: Item
# sprite: items
# depth: 6
# A power out of a crate: it rises, then a gear or a battery rolls away (a spark plug
# stays put). Frames of "items": 0 gear, 1 spark plug, 2 battery.

# === create
self.kind = "gear"
self.rise = ITEM_RISE
self.vx = ITEM_SPEED
self.vy = 0
self.image_speed = 0
self.start_y = self.y

# === step
if self.kind == "prop":
    self.sprite = "item_prop"
else:
    self.image_index = ["gear", "spark", "battery"].index(self.kind)
if self.rise > 0:
    self.rise -= 1
    self.y = self.start_y - 32 * (1 - self.rise / ITEM_RISE) + 16
    return
if self.kind not in ("spark", "prop"):
    if self.move_and_collide(self.vx, 0):
        self.vx = -self.vx
    self.vy = min(self.vy + GRAVITY, MAX_FALL)
    if self.move_and_collide(0, self.vy):
        self.vy = 0
if self.y > room_height + 64:
    self.destroy()
    return
p = player()
if p and not p.dead and overlaps(self, 28, 28, p, body_h(p.power, p.crouch), BIG_W):
    power_up(p, self.kind, self.x, self.y)
    self.destroy()
