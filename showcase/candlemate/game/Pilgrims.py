# object: Pilgrims
# depth: 1000
# Who goes down: six pilgrims, each bringing something different to the board. The
# Lamplighter is always open; the others are opened by awards, which this screen names.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
awards = save_get("awards", [])
self.cards = []
for i, (key, name, words, need) in enumerate(PILGRIMS):
    x, y = PILGRIM_X + (i % 3) * PILGRIM_DX, PILGRIM_Y + (i // 3) * PILGRIM_DY
    b = make_button(x + 112, y + 170, 180, 36, "Go down" if pilgrim_open(key, awards) else "Locked", "pilgrim", key, 15)
    b.off = not pilgrim_open(key, awards)
    self.cards.append(b)
self.cards[0].hot = True
make_button(VIEW_W / 2 - 80, 530, 160, 36, "Back", "title", None, 15)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.cards[0])
if act("go"):
    press(global_vars.focus)

# === draw
draw_sprite("title_art", 0, 0, 0)
draw_set_alpha(0.6)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
vignette(0.8)

# === draw_gui
awards = save_get("awards", [])
title(VIEW_W / 2, 16, "Who goes down?", GOLD, 32, "center")
for i, (key, name, words, need) in enumerate(PILGRIMS):
    x, y = PILGRIM_X + (i % 3) * PILGRIM_DX, PILGRIM_Y + (i // 3) * PILGRIM_DY
    open_ = pilgrim_open(key, awards)
    panel(x, y, x + 300, y + 218, 0.9)
    draw_set_color("#1a120c")
    draw_rect(x + 10, y + 10, x + 102, y + 102)
    draw_sprite_ext(f"pilgrim_{key}", 0, x + 12, y + 12, 88 / 256, 88 / 256, 0, "white", 1 if open_ else 0.25)
    title(x + 112, y + 12, name, GOLD if open_ else DIM, 17)
    text(x + 112, y + 42, words, INK if open_ else DIM, 13, "left", 180)
    if not open_:
        how = AWARD_INFO[need][1]
        text(x + 12, y + 120, f"Opened by the award {AWARD_INFO[need][0]}: {how[0].lower() + how[1:]}.", "#c0a0a0", 13, "left", 276)
draw_toasts()
