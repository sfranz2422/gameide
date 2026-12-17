# object: Spot
# depth: -50
# Somewhere in a place's picture that can be examined, while examining. It lights up
# under the mouse (or the keys' magnifying glass), with a tick once looked at; a click
# looks. `n` is which of the place's looks it is.

# === create
self.n = 0
self.name = ""
self.seen = False
self.wide = 10
self.high = 10

# === step
if mouse_check_pressed("left") and inside(self, mouse_x, mouse_y) and not any(
        b.shown and inside(b, mouse_x, mouse_y) for b in instances("Button")):
    do_act("look", self.n)

# === draw_gui
g = global_vars.glass
over = inside(self, mouse_x, mouse_y) if not keyed() else inside(self, g[0], g[1])
if over:
    draw_set_alpha(0.16)
    draw_set_color(GOLD)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high)
    draw_set_alpha(1)
    draw_set_color(GOLD)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high, True)
    text(self.x + self.wide / 2, self.y - 26, self.name, GOLD, 17, "center", None, NAME_FONT)
if self.seen:
    draw_set_color(GOOD)
    cx, cy = self.x + self.wide - 18, self.y + 14
    draw_line(cx - 7, cy, cx - 2, cy + 6, 3)
    draw_line(cx - 2, cy + 6, cx + 8, cy - 6, 3)
