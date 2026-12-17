# object: Shout
# depth: -300
# "Objection!" filling the screen: a burst behind the word, the picture shaking. Who
# shouts is the shout beat's; it goes on by itself (a click hurries it once it's up).

# === create
cs = case_now()
b = beat(cs)
self.who = b[1] if b and b[0] == "shout" else "juno"
self.t = 0
sound_play("objection", volume=0.7)
camera_shake(10, 24)

# === step
self.t += 1
if self.t >= SHOUT_STEPS or (self.t > 24 and (act("ok") or mouse_check_pressed("left"))):
    do_act("next")
    self.destroy()

# === draw_gui
t = self.t
cx, cy = VIEW_W / 2, 230
grow = 1.0 + max(0, 8 - t) * 0.08
draw_set_alpha(0.35)
draw_set_color(DEEP)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
# the burst: a jagged star of triangles, a dark edge and a light middle
points = 18
for layer, colour, k in ((0, NAVY, 1.08), (1, CREAM if self.who == "juno" else "#d8e4f0", 1.0)):
    for i in range(points):
        a1 = math.radians(i * 360 / points + t * 0.3)
        a2 = math.radians((i + 0.5) * 360 / points + t * 0.3)
        a3 = math.radians((i + 1) * 360 / points + t * 0.3)
        r_in, r_out = 150 * k * grow, (240 + (i % 3) * 30) * k * grow
        draw_set_color(colour)
        draw_triangle(cx, cy, cx + math.cos(a1) * r_in * 1.6, cy + math.sin(a1) * r_in * 0.8,
                      cx + math.cos(a2) * r_out * 1.6, cy + math.sin(a2) * r_out * 0.8)
        draw_triangle(cx, cy, cx + math.cos(a2) * r_out * 1.6, cy + math.sin(a2) * r_out * 0.8,
                      cx + math.cos(a3) * r_in * 1.6, cy + math.sin(a3) * r_in * 0.8)
word_colour = CORAL if self.who == "juno" else "#3a6ea8"
size = 120 * grow
draw_set_font(TITLE_FONT, size)
draw_set_halign("center")
draw_set_color(NAVY)
draw_text(cx + 5, cy - size * 0.55 + 6, "OBJECTION!")
draw_set_color(word_colour)
draw_text(cx, cy - size * 0.55, "OBJECTION!")
draw_set_halign("left")
text(cx, cy + 74, PEOPLE[self.who]["full"], NAVY, 20, "center", None, NAME_FONT)
