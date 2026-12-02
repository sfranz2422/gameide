# object: Popup
# depth: -100
# Points rising from where they were won.

# === create
self.words = ""
self.life = 45

# === step
self.y -= 1.2
self.life -= 1
if self.life <= 0:
    self.destroy()

# === draw
draw_set_font("Pixel", 16)
draw_set_halign("center")
draw_set_color("#000000")
draw_text(self.x + 2, self.y + 2, self.words)
draw_set_color("#ffffff")
draw_text(self.x, self.y, self.words)
draw_set_halign("left")
