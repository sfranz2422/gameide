# object: Block
# sprite: block
# depth: 5
# Every block Rivet's head can bump (Crate, Brick, Hidden). Its frame of "block":
# 0-3 a crate glinting, 4 spent, 5 a brick. What it holds is set by the level
# (the room gives it creation code): "bolt", "bolts", "power", "prop", "life" or None.

# === create
self.solid = True
self.holds = "bolt"
self.used = False
self.bump = 0            # steps of the little jump a bumped block makes
self.left = MULTI_BOLTS  # a bolt crate's bolts
self.image_speed = 0

# === step
if self.bump > 0:
    self.bump -= 1

# === draw
lift = math.sin(math.pi * self.bump / 8) * 10 if self.bump else 0
draw_sprite(self.sprite, block_frame(self), self.x, self.y - lift)
if self.holds == "trick" and not self.used and (clock() // 40) % 3:
    draw_set_color("#ff4a3a")             # a trick: its eyes glow
    draw_rect(self.x - 8, self.y - 22 - lift, self.x - 4, self.y - 18 - lift)
    draw_rect(self.x + 4, self.y - 22 - lift, self.x + 8, self.y - 18 - lift)
