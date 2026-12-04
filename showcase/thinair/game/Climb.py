# object: Climb
# depth: -10
# Runs the day's climb: the ready card, each prompt with its clock and typing, then
# what the answer was worth while Pip climbs. Its work is in the climb script.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.keys_in = []
c = climb()
if c["open"]:
    close_prompt(c, None, None)      # left mid-prompt (the Title button): that one's gone
global_vars.height = total(c)
self.state = "ready" if c["at"] == 0 else "between"
self.typed, self.say, self.say_colour, self.shake = "", "", SOFT, 0
self.left = SECONDS * STEPS
self.result = None
make_keyboard()
show_keyboard(False)
make_button((RX1 + RX2) / 2 - 140, 450 if self.state == "ready" else 520, 280, 64,
            "Start climbing" if self.state == "ready" else "Next prompt", "start", None, 26, GRASS)
b = make_button((RX1 + RX2) / 2 - 140, 520, 280, 64, "Next prompt", "next", None, 26, GRASS)
b.shown = False
make_button(24, VIEW_H - 76, 130, 50, "Title", "title", None, 20, SOFT)

# === step
global_vars.t += 1
climb_step(self)

# === draw_gui
c = climb()
draw_score(c)
if self.state == "ask":
    draw_ask(self, c)
elif self.state == "show":
    draw_result(self)
elif self.state == "ready":
    draw_ready(c)
else:
    card(RX1, CARD_Y1, RX2, 420)
    head((RX1 + RX2) / 2, CARD_Y1 + 60, f"Prompt {c['at'] + 1} of {PROMPTS_A_DAY}", INK, 40, "center")
    text((RX1 + RX2) / 2, CARD_Y1 + 130, "Ready? The clock starts when you go.", SOFT, 22, "center")
