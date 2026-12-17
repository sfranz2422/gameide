# object: Title
# depth: 1000
# The front of the game: carry on with a case, or choose one. Solved cases can be played
# again (the board counts each once).

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.sure = None
global_vars.rebuild = True
global_vars.record = None
load_case()

# === step
global_vars.t += 1
question_ok(True)
if global_vars.rebuild:
    global_vars.rebuild = False
    clear_buttons()
    cs = case_now()
    done = solved_cases()
    y = 270
    first = None
    if cs is not None:
        first = make_button(VIEW_W / 2 - 200, y, 400, 50, f"Continue: {CASES[cs['case']]['title']}", "continue", None, 21)
        first.hot = True
        y += 66
    sure = getattr(global_vars, "sure", None)
    for n, key in enumerate(CASE_ORDER):
        name = f"Case {n + 1}: {CASES[key]['title']}" + ("  (solved)" if key in done else "")
        # a case in progress is lost by starting one: asked again first
        act_, arg = ("sure", key) if cs is not None and sure != key else ("play", key)
        b = make_button(VIEW_W / 2 - 200, y, 400, 46, name if sure != key else "Yes: start it over", act_, arg, 19)
        if n > 0 and CASE_ORDER[n - 1] not in done:
            b.off, b.why = True, "Solve the case before it first."
        first = first or b
        y += 56
    a = make_button(VIEW_W - 216, 14, 200, 38, f"Awards: {len(awards_kept())} of {len(AWARDS)}", "awards", None, 16)
    first = first or a
    for n, name in enumerate(COMING):
        b = make_button(VIEW_W / 2 - 200, y, 400, 40, f"Case {len(CASE_ORDER) + n + 1}: coming soon", "", None, 17)
        b.off, b.why = True, "That case isn't written yet."
        y += 48
    global_vars.focus = first
run_controls()

# === draw
t = global_vars.t
draw_sprite("title_art", 0, 0, 0)
draw_set_alpha(0.45)
draw_set_color(DEEP)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)

# === draw_gui
title(VIEW_W / 2, 52, "COUNTERPOINT", GOLD, 104, "center")
text(VIEW_W / 2, 176, "A new defense lawyer in the harbor town of Port Merrow. Find the evidence, then find the lie.",
     INK, 19, "center")
cs = case_now()
if getattr(global_vars, "sure", None) is not None and cs is not None:
    text(VIEW_W / 2, 226, f"Start over? The case you're in the middle of will be lost.", CORAL, 18, "center")
else:
    text(VIEW_W / 2, 226, f"Cases solved: {len(solved_cases())}", DIM, 18, "center")
draw_toasts()
