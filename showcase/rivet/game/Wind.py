# object: Wind
# depth: 200
# Wind over some columns of a level: a gust (fx: 1 right, -1 left) or an updraught (fy: 1).
# What it does to Rivet is blow(), in the world script; this shows it, as streaks.

# === create
self.left = self.right = self.x
self.fx = self.fy = 0

# === draw
draw_set_color("#ffffff")
draw_set_alpha(0.35)
wide, t = self.right - self.left, clock()
for i in range(max(3, int(wide / 48))):
    a, b = (i * 97) % wide, (i * 61) % 432
    if self.fy:
        x, y = self.left + a, room_height - (b + t * 4) % room_height
        draw_line(x, y, x, y + 26, 2)
    else:
        x, y = self.left + (a + t * 4 * self.fx) % wide, room_height - 60 - b * 0.8
        draw_line(x, y, x - 30 * self.fx, y, 2)
draw_set_alpha(1)
