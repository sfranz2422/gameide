# object: Camp
# depth: 1000
# After each Warden, a fire in the dark before the stairs down: rest, read, or search.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.choice_b = []
for i, (key, words, _) in enumerate(CAMP):
    b = make_button(92 + i * 290, 420, 260, 46, words, "camp", key, 16)
    self.choice_b.append(b)
self.choice_b[0].hot = True

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.choice_b[0])

# === draw
t = global_vars.t
run = run_now()
draw_sprite("camp_art", 0, 0, 0)
flicker(t, VIEW_W / 2, 300, 240, "#f08030", 0.06)
vignette(0.7)

# === draw_gui
run = run_now()
title(VIEW_W / 2, 20, f"Floor {run['floor']} is behind you", GOLD, 32, "center")
text(VIEW_W / 2, 70, f"A fire in the dark before the stairs down. Choose one.   Gold {run['gold']}  ·  Dread {run['dread']}", INK, 16, "center")
for i, (key, words, does) in enumerate(CAMP):
    x = 92 + i * 290
    panel(x, 236, x + 260, 410, 0.88)
    draw_sprite_ext(f"camp_{key}", 0, x + 82, 248, 96 / 128, 96 / 128, 0, "white", 1)
    if key == "study":
        h = most_played(run)
        does = f"{HAND_NAMES[h]} goes up to level {level_of(run, h) + 1}"
    text(x + 130, 356, does, INK, 16, "center", 230)
draw_toasts()
