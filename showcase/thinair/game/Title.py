# object: Title
# depth: -10
# The front: the name, today's climb (start, carry on, or see it), and the best so far.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.keys_in = []
global_vars.how = False
c = climb()
words = "See today's climb" if done(c) else ("Carry on climbing" if c["answers"] else "Start today's climb")
make_button(VIEW_W / 2 + 40, 410, 360, 72, words, "climb", None, 30, GRASS)
make_button(VIEW_W / 2 + 40, 500, 175, 52, "Unlimited", "unlimited", None, 20, BERRY)
make_button(VIEW_W / 2 + 225, 500, 175, 52, "How to play", "how", None, 20, SKY)

# === step
global_vars.t += 1
question_ok(True)
keys = typed_keys()
if "enter" in keys or "space" in keys:
    do_act("climb")

# === draw_gui
cx = VIEW_W / 2 + 220
shadow_text(cx, 150, "Thin Air", "#ffffff", 110, "center")
c = climb()
shadow_text(cx, 300, "Name things. The rarer the answer, the higher you climb.", "#ffffff", 22, "center")
best = save_get(SAVE_BEST, 0)
run = streak()
words = []
if best:
    words.append(f"Best day: {nice(best)} points")
if run > 1:
    words.append(f"{run} days in a row")
ubest = save_get(SAVE_UNLIMITED_BEST, 0)
if ubest:
    words.append(f"Best unlimited: {nice(ubest)}")
if words:
    shadow_text(cx, 350, "   ·   ".join(words), SUN, 22, "center", HEAD)
if global_vars.how:
    card(60, 120, 540, 640, CARD, 0.97)
    head(300, 142, "How to play", INK, 34, "center")
    lines = [f"Every day there are {PROMPTS_A_DAY} new prompts, the same for everyone:",
             "\"Name a country in Africa\", \"Name a bone\"…",
             "",
             f"Type an answer and press Enter. You have {SECONDS} seconds.",
             "Any right answer counts, and a wrong one costs nothing:",
             "try again while the clock runs.",
             "",
             "Rare answers score more. Everyone says Egypt;",
             "almost no one says Eswatini. Think of the answer",
             "no one else will!",
             "",
             "Your best day goes on the school's board.",
             "",
             f"Unlimited: prompt after prompt while your {UNLIMITED_LIVES}",
             "balloons last, on a board of its own."]
    for i, line in enumerate(lines):
        text(300, 192 + i * 28, line, INK, 19, "center")
