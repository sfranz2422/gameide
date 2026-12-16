# object: Camp
# depth: 1000
# After each Warden's match, a fire in the dark before the stairs down: rest, read, or search.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.choice_b = [make_button(92 + i * 290, 420, 260, 46, words, "camp", key, 16) for i, (key, words, _) in enumerate(CAMP)]
self.choice_b[0].hot = True
make_button(VIEW_W - 118, 10, 106, 34, "Title", "title", None, 14)

# === step
global_vars.t += 1
question_ok(True)
run = run_now()
run_controls(self.choice_b[0])
if run is not None:
    self.choice_b[1].off = len(run["rites"]) >= RITE_SLOTS

# === draw
t = global_vars.t
draw_sprite("camp_art", 0, 0, 0)
flicker(t, VIEW_W / 2, 300, 240, "#f08030", 0.06)
vignette(0.7)

# === draw_gui
run = run_now()
if run is not None and run["stage"] == "camp":
    title(VIEW_W / 2, 20, f"Floor {run['floor'] - 1} is behind you", GOLD, 32, "center")
    text(VIEW_W / 2, 70, f"A fire in the dark before the stairs down. Choose one.   Gold {run['gold']}  ·  Dread {run['dread']}", INK, 16, "center")
    for i, (key, words, does) in enumerate(CAMP):
        x = 92 + i * 290
        panel(x, 236, x + 260, 410, 0.88)
        draw_sprite_ext(f"camp_{key}", 0, x + 82, 248, 96 / 128, 96 / 128, 0, "white", 1)
        if key == "study":
            does = f"The Rite of {RITE_INFO[camp_rite(run)][0]}, free" if len(run["rites"]) < RITE_SLOTS else "No room for another rite"
        text(x + 130, 356, does, INK, 16, "center", 230)
    hosts = host(run)
    if hosts:
        text(VIEW_W / 2, 500, f"Below, the dark brings {host_words(run)} of its own.", DIM, 15, "center")
draw_toasts()                   # a new award, told on any screen
