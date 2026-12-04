# object: Unlimited
# depth: -10
# Unlimited mode's screen: a ready card, then prompt after prompt with the clock and the
# keyboard, what each answer was worth while Pip climbs, until the balloons are gone. Its
# work is in the unlimited script.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.keys_in = []
global_vars.run = new_run()
global_vars.height = 0
self.state = "ready"
self.typed, self.say, self.shake = "", "", 0
self.left = SECONDS * STEPS
self.result = None
make_keyboard()
show_keyboard(False)
make_button((RX1 + RX2) / 2 - 140, 330, 280, 64, "Start", "start", None, 26, GRASS)
b = make_button((RX1 + RX2) / 2 - 140, 520, 280, 64, "Next prompt", "next", None, 26, GRASS)
b.shown = False
b = make_button((RX1 + RX2) / 2 - 140, 470, 280, 64, "Play again", "again", None, 26, GRASS)
b.shown = False
make_button(24, VIEW_H - 76, 130, 50, "Title", "title", None, 20, SOFT)

# === step
global_vars.t += 1
unlimited_step(self)

# === draw_gui
r = run_now()
draw_unlimited_score(r)
if self.state == "ask":
    draw_unlimited_ask(self, r)
elif self.state == "show":
    draw_result(self)
elif self.state == "over":
    draw_unlimited_over(r)
else:
    draw_unlimited_ready()
