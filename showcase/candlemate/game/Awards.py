# object: Awards
# depth: 1000
# Every award, earned or not, kept across every descent; some open a pilgrim.

# === create
global_vars.focus = None
self.back = make_button(VIEW_W / 2 - 80, 530, 160, 36, "Back", "title", None, 15)
self.back.hot = True

# === step
question_ok(True)
run_controls(self.back)
if act("go"):
    press(self.back)

# === draw
draw_sprite("path_art", 0, 0, 0)
draw_set_alpha(0.65)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)

# === draw_gui
got = save_get("awards", [])
title(VIEW_W / 2, 14, f"Awards: {len(got)} of {len(AWARDS)}", GOLD, 30, "center")
for i, (key, name, how) in enumerate(AWARDS):
    x, y = 24 + (i % 3) * 330, 64 + (i // 3) * 76
    on = key in got
    panel(x, y, x + 316, y + 68, 0.9 if on else 0.75, "#1a1206" if on else "#120e0c", GOLD if on else "#4a3e32")
    draw_sprite_ext("award", 0, x + 8, y + 6, 56 / 128, 56 / 128, 0, "white", 1 if on else 0.2)
    title(x + 72, y + 8, name, GOLD if on else DIM, 15)
    text(x + 72, y + 36, how, INK if on else DIM, 13)
    opens = [n for k, n, _, a in PILGRIMS if a == key]
    if opens:
        text(x + 308, y + 40, f"opens {opens[0].replace('The ', '')}", PURPLE if on else "#6a5a7a", 11, "right")
draw_toasts()
