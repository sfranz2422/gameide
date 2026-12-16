# object: End
# depth: 1000
# The descent is over (lost, or home a winner), or the Lightless One has just fallen and
# the player chooses: home a winner, or on into the Deep.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
self.run = run_now()
self.shown = None
self.again = None

# === step
global_vars.t += 1
question_ok(True)
run = self.run
stage = run["stage"] if run is not None else "lost"
if stage != self.shown:
    # made afresh when the stage changes: choosing home turns the victory into its ending here
    self.shown = stage
    for b in instances("Button"):
        b.destroy()
    if stage == "won":
        keep()
        self.again = make_button(VIEW_W / 2 - 280, 430, 260, 50, "Home a winner", "home", None, 19)
        make_button(VIEW_W / 2 + 20, 430, 260, 50, "On into the Deep", "deep", None, 19)
        sound_play("relic", volume=0.6)
    else:
        keep()                  # a finished descent is forgotten; the deepest floor is kept
        global_vars.run = None
        self.again = make_button(VIEW_W / 2 - 130, 420, 260, 48, "Descend again", "new", None, 20)
        make_button(VIEW_W / 2 - 100, 482, 200, 38, "Title", "title", None, 16)
        sound_play("relic" if stage == "done" else "lost", volume=0.6)
    self.again.hot = True
run_controls(self.again)
if act("go"):
    press(self.again)

# === draw
t = global_vars.t
draw_sprite("table", 0, 0, 0)
draw_set_alpha(0.75)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
if self.shown in ("won", "done"):
    flicker(t, VIEW_W / 2, 250, 300, "#f0c060", 0.08)
vignette(1.4)

# === draw_gui
run = self.run
if run is not None:
    if self.shown == "won":
        draw_sprite_ext("warden_lightless", 0, VIEW_W / 2 - 64, 150, 128 / 256, 128 / 256, 0, "white", 1)
        title(VIEW_W / 2, 50, "The Lightless One falls", GOLD, 46, "center")
        text(VIEW_W / 2, 296, "The bottom of the dark, and you are still holding cards.", INK, 20, "center")
        text(VIEW_W / 2, 330, "Go home a winner, or go on down into the Deep, where the Greater Wardens wait.", DIM, 17, "center")
        text(VIEW_W / 2, 360, "The board counts the deepest floor you reach.", DIM, 15, "center")
    else:
        if self.shown == "done":
            title(VIEW_W / 2, 90, "Home a winner", GOLD, 48, "center")
            why = "You climb out of the dark with your purse and your nerve."
        else:
            title(VIEW_W / 2, 90, "The descent ends", RED, 48, "center")
            why = "Your candle gutters out. The dark takes you." if run["why"] == "dread" else \
                "Your purse is empty. The dark takes what's left of you."
        text(VIEW_W / 2, 170, why, INK, 20, "center")
        text(VIEW_W / 2, 230, f"{PILGRIM_INFO[pilgrim(run)][0]} reached floor {run['floor']}", GOLD, 24, "center")
        text(VIEW_W / 2, 270, f"Hands played: {run['hands_played']}   ·   Blackjacks: {run['blackjacks']}   ·   Most gold held: {run['best_purse']}", DIM, 17, "center")
        text(VIEW_W / 2, 304, f"Deepest ever: {save_get('deepest', run['floor'])}", DIM, 17, "center")
draw_toasts()                   # a new award, told on any screen
