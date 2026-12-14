# object: Button
# depth: -200
# A plate with words on it. What it does is its `act` (and `arg`), in the acts script,
# so a click, a tap and a key do the same thing. `off` greys it out, and pressing it
# then says `why`. `icon` is a kind of part to draw beside the words.

# === create
self.words, self.small = "", ""
self.act, self.arg = "", None
self.off, self.why = False, ""
self.wide, self.high = 130, 44
self.icon = None
self.hot = False        # the one to press next, drawn gold
self.price = None       # dollars, at its right (the shop): red when there isn't that much left
self.lift = 0           # how far above the middle the words sit
self.lit = False        # chosen (the part picked in the workshop)

# === step
if mouse_check_pressed("left") and over(self):
    global_vars.focus = self
    press(self)

# === draw_gui
on = over(self) and not self.off
x, y, w, h = self.x, self.y, self.wide, self.high
down = 2 if on and mouse_check("left") else 0
draw_set_alpha(0.45)
draw_set_color("#000000")
draw_rect(x + 2, y + 4, x + w + 2, y + h + 4)
draw_set_alpha(1)
fill = "#4a403a" if self.off else "#d8862a" if self.hot or self.lit else "#6a5040"
draw_set_color("#8a6a50" if on and not (self.hot or self.lit) else "#f0a040" if on else fill)
draw_rect(x, y + down, x + w, y + h + down)
draw_set_alpha(0.12)
draw_set_color("#ffffff")
draw_rect(x, y + down, x + w, y + h * 0.45 + down)
draw_set_alpha(1)
draw_set_color(SHADOW)
draw_rect(x, y + down, x + w, y + h + down, True)
left = x + 10
if self.icon:
    draw_sprite_ext("part_" + self.icon if self.icon != "none" else "take_out", 0, x + 22, y + h / 2 + down, 0.5, 0.5, 0, "#777777" if self.off else "white")
    left = x + 44
colour = "#948a80" if self.off else INK
ty = y + h / 2 - (17 if self.small else 10) - self.lift + down
if self.icon or self.small:
    text(left, ty, self.words, colour, 15)
    if self.price is not None:
        left_over = level()["money"] - spent(plan())
        text(x + w - 8, ty, f"${self.price}" if self.price else "free", INK if self.price <= left_over else BAD, 15, "right")
    if self.small:
        text(left, ty + 18, self.small, "#8a8078" if self.off else GOLD, 13)
else:
    text(x + w / 2, ty, self.words, colour, 15 if len(self.words) > 18 else 17, "center")
if keyed() and getattr(global_vars, "focus", None) is self and global_vars.mode not in ("build", "run"):
    draw_set_color(GOLD)
    for k in range(3):
        draw_rect(x - 3 - k, y - 3 - k, x + w + 3 + k, y + h + 3 + k, True)
