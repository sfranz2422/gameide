# object: Create
# depth: 1000
# Making a hero, in three steps: a class, ability scores (the standard set, or 4d6 with
# the lowest dropped, rolled once), and a name.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.rebuild = True
making()

# === step
global_vars.t += 1
question_ok(True)
m = making()
if global_vars.rebuild:
    global_vars.rebuild = False
    clear_buttons()
    first = None
    if m["step"] == "class":
        for i, k in enumerate(CLASS_ORDER):
            b = make_button(40 + i * 240, 470, 220, 44, f"Be a {CLASSES[k]['name']}", "pick_class", k, 19)
            b.hot = k == m["cls"]
            if first is None or k == m["cls"]:
                first = b
        make_button(20, 524, 120, 36, "Back", "title", None, 15)
    elif m["step"] == "scores":
        a = make_button(560, 380, 210, 44, "Standard set", "scores", "standard", 18)
        r = make_button(784, 380, 210, 44, "Roll 4d6 x 6", "scores", "roll", 18)
        a.lit, r.lit = m["how"] == "standard", m["how"] == "roll"
        if m["rolled"] is not None:
            r.words = "Keep my roll"
        nx = make_button(674, 470, 210, 44, "Next: a name", "to_names", None, 18)
        nx.hot = True
        nx.off = m["scores"] is None
        nx.why = "Choose the standard set or roll first."
        first = nx if m["scores"] else a
        make_button(20, 524, 120, 36, "Back", "make_back", None, 15)
    else:
        for i, n in enumerate(NAMES[m["cls"]]):
            b = make_button(560 + (i % 2) * 220, 250 + (i // 2) * 56, 200, 44, n, "pick_name", n, 19)
            b.lit = n == m["name"]
        go = make_button(616, 420, 320, 50, "Into the fen", "begin", None, 21)
        go.hot = True
        go.off = m["name"] is None
        go.why = "Choose a name first."
        first = go if m["name"] else None
        make_button(20, 524, 120, 36, "Back", "make_back", None, 15)
    global_vars.focus = first
run_controls()

# === draw
t = global_vars.t
draw_sprite("title_art", 0, 0, 0)
draw_set_alpha(0.72)
draw_set_color(NIGHT)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
mist(t, 420, 560, 0.05)

# === draw_gui
m = making()
if m["step"] == "class":
    title(VIEW_W / 2, 22, "Who goes into the dark?", GOLD, 44, "center")
    for i, k in enumerate(CLASS_ORDER):
        c = CLASSES[k]
        x = 40 + i * 240
        panel(x, 92, x + 220, 458, 0.9)
        draw_sprite_ext(f"portrait_{k}", 0, x + 14, 104, 192 / 224, 192 / 224, 0, "white", 1)
        # the name and numbers sit on the painting's lower part: darken it under them, or
        # they're lost in a lantern or a robe (the Gemini portraits are busy there)
        draw_set_color("#0c0a10")
        for j in range(12):
            draw_set_alpha(0.07 * j)
            draw_rect(x + 14, 268 + j * 7, x + 206, 275 + j * 7)
        draw_set_alpha(1)
        title(x + 110, 300, c["name"], GOLD if k == m["cls"] else INK, 28, "center")
        h = new_hero(k, "", 1)
        text(x + 110, 338, f"{h['max_hp']} hit points  ·  AC {armor_class(h)}", DIM, 15, "center")
        text(x + 14, 362, c["blurb"], INK, 15, "left", 192)
else:
    c = CLASSES[m["cls"]]
    panel(30, 30, 510, 546, 0.92)
    draw_sprite_ext(f"portrait_{m['cls']}", 0, 60, 54, 1, 1, 0, "white", 1)
    title(300, 60, c["name"], GOLD, 34)
    text(300, 108, c["blurb"], INK, 16, "left", 190)
    sc = place_scores(m["cls"], m["scores"]) if m["scores"] else None
    y = 360
    for i, ab in enumerate(ABILITIES):
        x = 60 + (i % 3) * 150
        yy = y + (i // 3) * 82
        text(x, yy, ABILITY_NAMES[ab], DIM, 15)
        if sc:
            v = sc[ab]
            title(x, yy + 20, str(v), INK, 34)
            text(x + 52, yy + 32, f"{modifier(v):+d}", GOOD if modifier(v) > 0 else (BAD if modifier(v) < 0 else DIM), 20)
        else:
            title(x, yy + 20, "—", DIM, 34)
    if m["step"] == "scores":
        title(560, 40, "Ability scores", GOLD, 36)
        text(560, 96, "Six scores, from 3 to 18. Each gives a modifier, added to a d20 when you try something: "
             "10 or 11 is +0, and every 2 more is +1. Your best go where a "
             f"{c['name']} needs them most.", INK, 17, "left", 430)
        text(560, 226, "The standard set is 15, 14, 13, 12, 10, 8. Or roll four six-sided dice six times, dropping "
             "the lowest die each time. You roll once: keep it, or take the set.", DIM, 16, "left", 430)
        if m["rolled"]:
            text(560, 438, "You rolled: " + ", ".join(str(v) for v in m["rolled"]), GOLD, 17)
    else:
        title(560, 40, "And your name?", GOLD, 36)
        h = new_hero(m["cls"], m["name"] or "", 1, m["scores"])
        text(560, 100, f"{h['max_hp']} hit points (a hero alone: the hit die twice at level 1), Armor Class {armor_class(h)}.",
             INK, 16, "left", 430)
        text(560, 150, "Trained in: " + ", ".join(skill_name(s) for s in c["skills"]) + ".", DIM, 15, "left", 430)
draw_toasts()
