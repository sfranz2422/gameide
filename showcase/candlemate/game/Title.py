# object: Title
# depth: 1000
# The front of the game: the name, carrying on a saved descent or starting a new one.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
global_vars.run = None
global_vars.flip = False
load_run()
y = 432
self.first = None
if in_room():
    # in a room (the lobby's): a duel against whoever joins it comes first
    self.first = make_button(VIEW_W / 2 - 130, y - 62, 260, 48, f"Duel in room {net_room()}", "duel", None, 20)
    self.first.hot = True
if global_vars.run is not None:
    b = make_button(VIEW_W / 2 - 130, y, 260, 48, "Continue", "continue", None, 20)
    if self.first is None:
        b.hot = True
        self.first = b
    y += 58
b = make_button(VIEW_W / 2 - 130, y, 260, 48, "New descent", "new", None, 20)
if self.first is None:
    b.hot = True
    self.first = b
make_button(VIEW_W - 218, 10, 206, 36, f"Awards  {len(save_get('awards', []))}/{len(AWARDS)}", "awards", None, 15)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.first)
if act("go"):
    press(self.first)

# === draw
t = global_vars.t
draw_sprite("title_art", 0, 0, 0)
flicker(t, VIEW_W / 2, 230, 260, "#f0a040", 0.06)
vignette(0.9)

# === draw_gui
title(VIEW_W / 2, 92, "CANDLEMATE", GOLD, 70, "center")
text(VIEW_W / 2, 192, "Chess in the dark. Three matches a floor, the third against a Warden and their curse.", INK, 18, "center")
text(VIEW_W / 2, 218, "Lose your pieces, and Dread burns your candle down. When it goes out, the dark takes you.", INK, 18, "center")
deepest = save_get("deepest", 0)
if deepest:
    text(VIEW_W / 2, 258, f"Deepest floor reached: {deepest}", GOLD, 17, "center")
run = global_vars.run
if run is not None:
    text(VIEW_W / 2, 290, f"A descent waits on floor {run['floor']}, {CHAMBER_NAMES[chamber(run)]}", DIM, 15, "center")
text(VIEW_W / 2, 552, "Click a piece and then its square, or drag it. Keys: arrows and Space; Escape puts a piece back.", DIM, 14, "center")
draw_toasts()                   # a new award, told on any screen
