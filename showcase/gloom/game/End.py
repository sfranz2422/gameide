# object: End
# depth: 1000
# The descent is over: how deep, and how it ended.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
run = run_now()
self.run = run
keep()                          # a lost descent is forgotten; the deepest floor is kept
global_vars.run = None
self.again = make_button(VIEW_W / 2 - 130, 420, 260, 48, "Descend again", "new", None, 20)
self.again.hot = True
make_button(VIEW_W / 2 - 100, 482, 200, 38, "Title", "title", None, 16)
sound_play("won" if run is not None and run.get("why") == "surface" else "lost", volume=0.6)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.again)

# === draw
if self.run is not None and self.run.get("why") == "surface":
    draw_sprite("victory_art", 0, 0, 0)
    draw_set_alpha(0.45)
    draw_set_color("#000000")
    draw_rect(0, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)
    vignette(0.6)
else:
    draw_sprite("table", 0, 0, 0)
    draw_set_alpha(0.75)
    draw_set_color("#000000")
    draw_rect(0, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)
    vignette(1.4)

# === draw_gui
run = self.run
if run is not None:
    why = "Your candle gutters out. The dark takes you." if run["why"] == "dread" else \
        f"{CHAMBER_NAMES[chamber(run)]} was too much: {number(run['score'])} of {number(target(run))}."
    if run["why"] == "surface":
        why = "You beat the Lightless One and climbed back into the light."
        title(VIEW_W / 2, 90, "You found the bottom of the dark", GOLD, 40, "center")
    elif run.get("won_game"):
        why = "The bottom of the dark was yours. The Deep was not. " + why
        title(VIEW_W / 2, 90, "Lost in the Deep", RED, 48, "center")
    else:
        title(VIEW_W / 2, 90, "The descent ends", RED, 48, "center")
    text(VIEW_W / 2, 170, why, INK, 20, "center")
    text(VIEW_W / 2, 230, f"Floor reached: {run['floor']}", GOLD, 24, "center")
    text(VIEW_W / 2, 270, f"Hands played: {run['hands_played']}   ·   Best hand: {number(run['best_hand'])}", DIM, 17, "center")
    text(VIEW_W / 2, 304, f"Deepest ever: {save_get('deepest', run['floor'])}", DIM, 17, "center")
    if run.get("traits"):
        text(VIEW_W / 2, 338, "Carried: " + trait_words(run), "#c0a0a0", 15, "center")
draw_toasts()
