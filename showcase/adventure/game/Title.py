# object: Title
# depth: 1000
# The front of the game: the name, carrying on with a saved hero or making a new one.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.sure = False
global_vars.awards = False
global_vars.rebuild = True
load_hero()

# === step
global_vars.t += 1
question_ok(True)
if global_vars.rebuild:
    global_vars.rebuild = False
    clear_buttons()
    h = hero()
    y = 330
    first = None
    if global_vars.awards:
        b = make_button(VIEW_W / 2 - 80, VIEW_H - 70, 160, 42, "Close", "awards", None, 18)
        b.hot = True
        global_vars.focus = b
        run_controls()
        return
    if h is not None:
        first = make_button(VIEW_W / 2 - 140, y, 280, 46, f"Continue as {h['name']}", "continue", None, 20)
        first.hot = True
        y += 58
    if getattr(global_vars, "sure", False):
        b = make_button(VIEW_W / 2 - 140, y, 280, 46, "Yes: a new hero", "new", None, 18)
        make_button(VIEW_W / 2 - 140, y + 54, 280, 40, "No, keep my hero", "continue", None, 16)
    else:
        b = make_button(VIEW_W / 2 - 140, y, 280, 46, "A new hero", "new", None, 20)
    if first is None:
        b.hot = True
        first = b
    got = len(earned())
    make_button(VIEW_W / 2 - 90, 446, 180, 36, f"Awards  {got}/{len(AWARDS)}", "awards", None, 16)
    global_vars.focus = first
run_controls()

# === draw
t = global_vars.t
draw_sprite("title_art", 0, 0, 0)
mist(t, 380, 560, 0.06)
vignette(1.0)

# === draw_gui
title(VIEW_W / 2, 70, "DUSKBELL", GOLD, 96, "center")
if global_vars.awards:
    draw_awards()
    draw_toasts()
    return
text(VIEW_W / 2, 196, "At dusk the bell of Ashby Fen tolls by itself, and the churchyard stirs.", INK, 21, "center")
text(VIEW_W / 2, 224, "Make a hero, roll the dice, and find out why.", INK, 21, "center")
h = hero()
if getattr(global_vars, "sure", False):
    text(VIEW_W / 2, 284, f"Start again? {h['name']} will be gone (your renown stays).", RED, 18, "center")
elif h is not None:
    text(VIEW_W / 2, 284, f"{h['name']}, level {h['level']} {CLASSES[h['cls']]['name']}, waits in Ashby Fen.", DIM, 17, "center")
text(VIEW_W / 2, 500, f"Renown: {renown()}", GOLD, 20, "center")
text(VIEW_W / 2, 540, "Includes material from the System Reference Document 5.1 by Wizards of the Coast LLC (CC-BY-4.0). The world and story are Duskbell's own.",
     DIM, 12, "center")
draw_toasts()

