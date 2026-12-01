# object: Title
# depth: 1000
# The front of the game: the name, carrying on a saved descent or starting a new one.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
global_vars.run = None
load_run()
y = 330
self.first = None
if global_vars.run is not None:
    self.first = make_button(VIEW_W / 2 - 130, y, 260, 48, "Continue", "continue", None, 20)
    self.first.hot = True
    y += 62
b = make_button(VIEW_W / 2 - 130, y, 260, 48, "New descent", "new", None, 20)
if self.first is None:
    b.hot = True
    self.first = b
make_button(VIEW_W / 2 - 100, y + 62, 200, 38, "Awards", "awards", None, 16)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.first)

# === draw
t = global_vars.t
draw_sprite("title_art", 0, 0, 0)
flicker(t, VIEW_W / 2, 230, 260, "#f0a040", 0.06)
vignette(0.9)

# === draw_gui
title(VIEW_W / 2, 96, "GLOOMWICK", GOLD, 76, "center")
text(VIEW_W / 2, 196, "Play poker hands to light your way down. Each chamber asks for a score;", INK, 18, "center")
text(VIEW_W / 2, 222, "miss it, or let your Dread burn the candle out, and the dark takes you.", INK, 18, "center")
deepest = save_get("deepest", 0)
if deepest:
    text(VIEW_W / 2, 262, f"Deepest floor reached: {deepest}", GOLD, 17, "center")
run = global_vars.run
if run is not None:
    text(VIEW_W / 2, 288, f"A descent waits on floor {run['floor']}, {CHAMBER_NAMES[chamber(run)]}", DIM, 15, "center")
n = len(save_get("awards", []))
if n:
    text(VIEW_W / 2, 498 if global_vars.run is None else 512, f"{n} of {len(AWARDS)} awards", DIM, 14, "center")
text(VIEW_W / 2, 540, "Click cards, or arrows and Space. Enter plays, X throws.", DIM, 14, "center")
draw_toasts()
