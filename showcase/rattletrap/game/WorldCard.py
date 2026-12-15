# object: WorldCard
# parent: Button
# depth: -200
# On the title: a postcard of a place. Dark until it opens.

# === draw_gui
on = self.arg == global_vars.world
x, y, w = self.x, self.y, self.wide
draw_set_color(GOLD if on else SHADOW)
draw_rect(x - 3, y - 3, x + w + 3, y + self.high + 3)
draw_sprite_ext("postcards", self.arg, x, y, w / 236, w / 236, 0, "#5a6068" if self.off else "white")
text(x + w / 2, y + self.high + 5, self.words if not self.off else f"{WORLDS[self.arg]['stars']} stars to open", GOLD if on else INK, 14, "center")
if keyed() and getattr(global_vars, "focus", None) is self:
    draw_set_color("#ffffff")
    for k in range(3):
        draw_rect(x - 4 - k, y - 4 - k, x + w + 4 + k, y + self.high + 4 + k, True)
