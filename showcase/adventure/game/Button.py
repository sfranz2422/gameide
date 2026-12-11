# object: Button
# depth: -100
# A plate with words on it. What it does is its `act` (and `arg`), in the acts
# script, so a click, a tap and Space do the same thing. `off` greys it out; pressing
# it then says `why`.

# === create
self.words = ""
self.act = ""
self.arg = None
self.off = False
self.why = ""
self.shown = True
self.wide = 200
self.high = 40
self.size = 17
self.order = 0
self.hot = False        # the button that moves you on, drawn candle-gold
self.lit = False        # chosen (a battle's current action)
self.align = "center"
self.num = ""           # a key that presses it, shown at its left (battles)

# === step
if self.shown and mouse_check_pressed("left") and inside(self, mouse_x, mouse_y):
    global_vars.focus = self
    press(self)

# === draw_gui
if self.shown:
    over = inside(self, mouse_x, mouse_y) and not self.off
    fill = "#1c1822" if self.off else ("#4a2a1c" if self.hot else ("#3a3048" if self.lit else "#2a2432"))
    if over:
        fill = "#6a3a22" if self.hot else "#3e344c"
    draw_set_alpha(0.5)
    draw_set_color("#000000")
    draw_rect(self.x + 3, self.y + 4, self.x + self.wide + 3, self.y + self.high + 4)
    draw_set_alpha(0.92)
    draw_set_color(fill)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high)
    draw_set_alpha(0.06)
    draw_set_color("#ffffff")
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high * 0.45)
    draw_set_alpha(1)
    draw_set_color(GOLD if (self.lit or self.hot) and not self.off else ("#3a3440" if self.off else "#6a5a78"))
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high, True)
    colour = "#5e5666" if self.off else (GOLD if self.hot else INK)
    left = self.x + 12
    if self.num:
        text(self.x + 8, self.y + self.high / 2 - self.size * 0.6, self.num, DIM, self.size - 2)
        left = self.x + 28
    if self.align == "left":
        text(left, self.y + self.high / 2 - self.size * 0.62, self.words, colour, self.size, "left", self.wide - (left - self.x) - 8)
    else:
        text(self.x + self.wide / 2, self.y + self.high / 2 - self.size * 0.62, self.words, colour, self.size, "center")
    draw_focus(self)
