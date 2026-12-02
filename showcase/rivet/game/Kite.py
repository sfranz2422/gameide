# object: Kite
# sprite: kite
# depth: 3
# A kite to ride: it swoops to and fro along its line and sags under Rivet's weight. The
# room's creation code sets the line's ends (`left`, `right`).

# === create
self.solid = True
self.left = self.right = self.x
self.line_y = self.y
self.way = 1
self.sag = 0

# === step
if self.left >= self.right:
    return
dx = self.way * KITE_SPEED
if not self.left <= self.x + dx <= self.right:
    self.way = -self.way
    dx = -dx
t = (self.x + dx - self.left) / (self.right - self.left)
y = self.line_y + math.sin(t * math.pi) * KITE_DIP + self.sag
riding = carry(self, dx, y - self.y, KITE_W, 16)
self.sag = approach(self.sag, KITE_SAG if riding else 0, 0.6)

# === draw
draw_set_color("#8a6a4a")
draw_line(self.x, self.y - 8, (self.left + self.right) / 2, room_height, 1)
draw_self()
