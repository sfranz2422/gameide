# object: Button
# depth: -100
# A worn bronze plate with words on it. What it does is its `act` (and `arg`), in
# the acts script, so a click, a tap and Space do the same thing.

# === create
self.words = ""
self.act = ""
self.arg = None
self.off = False
self.shown = True
self.wide = 200
self.high = 44
self.size = 18
self.order = 0
self.hot = False        # the button that moves you on, drawn ember-red
self.piece = 0          # a promotion's choice: the piece drawn on it

# === step
if self.shown and mouse_check_pressed("left") and inside(self, mouse_x, mouse_y):
    global_vars.focus = self
    press(self)

# === draw_gui
if self.shown:
    over = inside(self, mouse_x, mouse_y) and not self.off
    fill = "#2a2420" if self.off else ("#7a2418" if self.hot else "#3a2e24")
    if over:
        fill = "#9a3020" if self.hot else "#4e3e30"
    draw_set_alpha(0.5)
    draw_set_color("#000000")
    draw_rect(self.x + 3, self.y + 4, self.x + self.wide + 3, self.y + self.high + 4)
    draw_set_alpha(1)
    draw_set_color(fill)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high)
    draw_set_color("#ffffff")
    draw_set_alpha(0.07)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high * 0.4)
    draw_set_alpha(1)
    draw_set_color("#8a6a3e" if not self.off else "#4a4038")
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high, True)
    draw_set_color("#1a120c")
    draw_rect(self.x + 2, self.y + 2, self.x + self.wide - 2, self.y + self.high - 2, True)
    if self.piece:
        draw_piece(self.piece, self.x + (self.wide - SQ) / 2, self.y + (self.high - SQ) / 2)
    text(self.x + self.wide / 2, self.y + self.high / 2 - self.size * 0.62, self.words,
         "#6a6058" if self.off else (GOLD if self.hot else INK), self.size, "center", None, TITLE_FONT)
    draw_focus(self)
