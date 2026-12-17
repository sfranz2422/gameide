# object: Verdict
# depth: -300
# NOT GUILTY: each word stamped down in turn, paper streamers falling. A click goes on
# once it's all there.

# === create
self.t = 0
self.bits = [[random.uniform(0, VIEW_W), random.uniform(-600, -20), random.uniform(1.5, 3.5),
              random.choice([CORAL, GOLD, TEAL, CREAM]), random.uniform(0, 6.28)] for _ in range(70)]
sound_play("gavel", volume=0.7)

# === step
self.t += 1
if self.t == 30:
    sound_play("gavel", volume=0.8)
    camera_shake(8, 14)
if self.t == 60:
    sound_play("cheer", volume=0.6)
for bit in self.bits:
    if self.t > 40:
        bit[1] += bit[2]
        bit[4] += 0.08
if self.t >= VERDICT_STEPS or (self.t > 70 and (act("ok") or mouse_check_pressed("left"))):
    do_act("next")
    self.destroy()

# === draw_gui
t = self.t
draw_set_alpha(0.55)
draw_set_color(DEEP)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
for k, word in enumerate(("NOT", "GUILTY")):
    start = k * 30
    if t >= start:
        s = 1 + max(0, start + 8 - t) * 0.25
        size = 130 * s
        draw_set_font(TITLE_FONT, size)
        draw_set_halign("center")
        y = 90 + k * 150 - (size - 130) * 0.5
        draw_set_color(NAVY)
        draw_text(VIEW_W / 2 + 6, y + 7, word)
        draw_set_color(GOLD)
        draw_text(VIEW_W / 2, y, word)
        draw_set_halign("left")
for bit in self.bits:
    if bit[1] > -10:
        w = 10 * abs(math.cos(bit[4]))
        draw_set_color(bit[3])
        draw_rect(bit[0] - w / 2, bit[1], bit[0] + w / 2, bit[1] + 16)
