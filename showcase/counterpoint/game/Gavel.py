# object: Gavel
# depth: -300
# The judge's gavel coming down: a flash and a jolt, then on by itself.

# === create
self.t = 0
sound_play("gavel", volume=0.7)
camera_shake(6, 12)

# === step
self.t += 1
if self.t == 14:
    sound_play("gavel", volume=0.5)
if self.t >= GAVEL_STEPS:
    do_act("next")
    self.destroy()

# === draw_gui
t = self.t
draw_set_alpha(max(0, 0.5 - t * 0.03))
draw_set_color(CREAM)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
swing = max(0, 6 - t) * 8 if t < 14 else max(0, 20 - t) * 8
draw_sprite_ext("gavel_big", 0, VIEW_W / 2, 190, 1, 1, swing, "white", 1)
