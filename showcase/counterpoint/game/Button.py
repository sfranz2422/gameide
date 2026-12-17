# object: Button
# depth: -100
# A plate with words on it (or an evidence icon). What it does is its `act` (and
# `arg`), in the acts script, so a click, a tap and Space do the same thing. `off`
# greys it out; pressing it then says `why`.

# === create
self.words = ""
self.act = ""
self.arg = None
self.off = False
self.why = ""
self.shown = True
self.wide = 200
self.high = 40
self.size = 18
self.order = 0
self.hot = False        # the button that moves you on, drawn gold
self.lit = False        # chosen (the evidence picked in the Court Record)
self.ticked = False     # done already (a topic talked about): drawn dimmer
self.knotted = False    # a topic a witness won't talk about yet: its words in coral
self.icon = None        # an evidence icon instead of words

# === step
if self.shown and mouse_check_pressed("left") and inside(self, mouse_x, mouse_y):
    global_vars.focus = self
    press(self)

# === draw_gui
if self.shown:
    over = inside(self, mouse_x, mouse_y) and not self.off
    fill = "#0e1a2a" if self.off else ("#8a3a2a" if self.hot else ("#1f5a62" if self.lit else "#1a3150"))
    if over:
        fill = "#a8493a" if self.hot else "#24476e"
    draw_set_alpha(0.5)
    draw_set_color("#000000")
    draw_rect(self.x + 3, self.y + 4, self.x + self.wide + 3, self.y + self.high + 4)
    draw_set_alpha(0.95)
    draw_set_color(fill)
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high)
    draw_set_alpha(0.08)
    draw_set_color("#ffffff")
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high * 0.45)
    draw_set_alpha(1)
    draw_set_color(GOLD if (self.lit or self.hot) and not self.off else ("#2a3444" if self.off else "#5a8ab0"))
    draw_rect(self.x, self.y, self.x + self.wide, self.y + self.high, True)
    if self.icon:
        icon(self.icon, self.x + 6, self.y + 6, self.wide - 12)
    else:
        colour = "#4e5a6a" if self.off else (GOLD if self.hot else (CORAL if self.knotted else (DIM if self.ticked else INK)))
        text(self.x + self.wide / 2, self.y + self.high / 2 - self.size * 0.68, self.words, colour, self.size, "center",
             None, NAME_FONT)
    draw_focus(self)
