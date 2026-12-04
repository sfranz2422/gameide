# object: Button
# depth: -1000
# A button drawn in screen pixels (so it stays put on the scrolling climb). What it does
# is its `act` and `arg`, in the acts script: a click, a tap and a key all do the same.

# === create
self.bx, self.by, self.wide, self.high = 0, 0, 200, 56
self.words, self.act, self.arg = "", "", None
self.size = 22
self.colour = BERRY
self.shown = True
self.down_at = -99           # when it was last pressed, for its little press

# === step
if self.shown and mouse_check_pressed("left") and over(self):
    self.down_at = global_vars.t
    do_act(self.act, self.arg)

# === draw_gui
if self.shown:
    draw_button(self, global_vars.t - self.down_at < 6)
