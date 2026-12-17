# object: Awards
# depth: 1000
# The awards: every one, earned or not, with what earns it. Kept across games (save "awards").

# === create
clear_buttons()
b = make_button(VIEW_W - 196, VIEW_H - 58, 172, 42, "Back", "title", None, 18)
b.hot = True
global_vars.focus = b
question_ok(True)

# === step
run_controls()
if act("back"):
    do_act("title")

# === draw
draw_sprite("title_art", 0, 0, 0)
draw_set_alpha(0.78)
draw_set_color(DEEP)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)

# === draw_gui
kept = awards_kept()
title(36, 18, "AWARDS", GOLD, 56)
text(VIEW_W - 36, 34, f"{len(kept)} of {len(AWARDS)}", DIM, 20, "right")
for n, (key, name, words, emblem) in enumerate(AWARDS):
    col, row = n % 2, n // 2
    x, y = 40 + col * 486, 92 + row * 68
    got = key in kept
    panel(x, y, x + 466, y + 62, 0.7 if got else 0.45, DEEP, GOLD if got else NAVY)
    icon(emblem, x + 8, y + 4, 54, 1.0 if got else 0.22)
    text(x + 74, y + 8, name, GOLD if got else DIM, 19, "left", None, NAME_FONT)
    text(x + 74, y + 34, words, INK if got else DIM, 15)
draw_toasts()
