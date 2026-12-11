# object: Battle
# depth: 1000
# A fight on the grid. The rules are the battle script; what's shown is the fight
# script's playback of their events. On the left, the hero and what they can do this
# turn; on top, whose turn it is; below the grid, the last of the log.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.rebuild = True
global_vars.mode = None
if hero() is None:
    load_hero()
fx_reset(hero()["battle"])
self.cur = None             # the keys' square on the grid
keep()

# === step
global_vars.t += 1
h = hero()
b = h["battle"]
track_mouse()
busy = showing()
if busy:
    fx_step(b)
    if not showing():
        global_vars.rebuild = True
# Questions only between moves on the hero's own turn, never while anything is moving.
question_ok(not busy and (heros_turn(b) or b["done"] is not None))
if global_vars.rebuild and not showing():
    global_vars.rebuild = False
    clear_buttons()
    first = None
    if b["done"]:
        words = {"won": "Onward", "lost": "...", "fled": "Get away"}[b["done"]]
        first = make_button(VIEW_W / 2 + 128 - 110, 330, 220, 46, words, "finish", None, 20)
        first.hot = True
    elif heros_turn(b):
        mode = current_mode(b, h)
        y = 112
        for n, (words, what, arg, why) in enumerate(battle_buttons(b, h)):
            bt = make_button(14, y, 228, 30, words, what, arg, 15)
            bt.off = bool(why)
            bt.why = why
            bt.align = "left"
            bt.num = str((n + 1) % 10) if n < 10 else ""
            bt.lit = what == "mode" and arg == mode and mode[1] is not None
            if what == "end_turn":
                bt.hot = not b["action"] and b["moves"] == 0
            y += 34
    global_vars.focus = first
if not busy and b["done"] is None and heros_turn(b):
    # the grid: the mouse, or the arrows' box and Space
    if act("back"):
        global_vars.mode = None
        global_vars.rebuild = True
    elif act("end"):
        do_act("end_turn")
    else:
        for n, bt in enumerate(controls()):
            if n < 10 and keyboard_check_pressed(str((n + 1) % 10)):
                global_vars.keyed = True
                press(bt)
                break
        for name, (dx, dy) in (("left", (-1, 0)), ("right", (1, 0)), ("up", (0, -1)), ("down", (0, 1))):
            if act(name):
                u = hero_unit(b)
                cx, cy = self.cur if self.cur else (u["x"], u["y"])
                self.cur = (max(0, min(b["w"] - 1, cx + dx)), max(0, min(b["h"] - 1, cy + dy)))
        if act("ok") and self.cur is not None:
            click_square(b, h, *self.cur)
        elif mouse_check_pressed("left") and not any(inside(o, mouse_x, mouse_y) for o in controls()):
            sq = square_at(b, mouse_x, mouse_y)
            if sq:
                click_square(b, h, *sq)
elif b["done"] and not busy:
    run_controls()

# === draw
t = global_vars.t
h = hero()
b = h["battle"]
if b is None:
    # "Onward" ended the fight in this step; the room changes after the step, but this
    # frame still draws (and reading the fight that was gone was a TypeError)
    return
draw_set_color(NIGHT)
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_grid(b, t)
mode = current_mode(b, h)
mine = heros_turn(b) and not showing()
if mine:
    if b["moves"] > 0:
        for (x, y), cost in moves_for(b).items():
            tint_square(b, x, y, "#9fc8ff", 0.16 if cost <= b["moves"] else 0)
    if mode[0] == "spell" and SPELLS[mode[1]].get("cone"):
        sq = square_at(b, mouse_x, mouse_y) if not keyed() else self.cur
        if sq:
            for f in cone(b, hero_unit(b), sq[0], sq[1], SPELLS[mode[1]]["cone"]):
                tint_square(b, f["x"], f["y"], "#ff8040", 0.35)
    if mode[0] == "spell" and SPELLS[mode[1]].get("burst"):
        # where a Fireball would burst: every square it reaches, so nobody burns themselves by surprise
        sq = square_at(b, mouse_x, mouse_y) if not keyed() else self.cur
        if sq:
            r = SPELLS[mode[1]]["burst"]
            for y in range(sq[1] - r, sq[1] + r + 1):
                for x in range(sq[0] - r, sq[0] + r + 1):
                    if cell(b, x, y) != "#" and sight(b, {"x": sq[0], "y": sq[1]}, {"x": x, "y": y}):
                        tint_square(b, x, y, "#ff6020", 0.22)
if b.get("guardians"):
    u = hero_unit(b)
    r = SPELLS["spirit_guardians"]["aura"]
    for y in range(u["y"] - r, u["y"] + r + 1):
        for x in range(u["x"] - r, u["x"] + r + 1):
            if cell(b, x, y) != "#":
                tint_square(b, x, y, "#fff0a0", 0.08 + 0.04 * math.sin(t / 10))
draw_units(b, t, targets_for(b, h, mode) if mine else set())
draw_dark(b)
if mine:
    sq = self.cur if keyed() else square_at(b, mouse_x, mouse_y)
    if sq:
        px, py = screen_of(b, *sq)
        draw_set_color(GOLD)
        draw_rect(px + 1, py + 1, px + SQUARE - 1, py + SQUARE - 1, True)
        draw_rect(px + 2, py + 2, px + SQUARE - 2, py + SQUARE - 2, True)
draw_pops(b)
draw_dice(b)

# === draw_gui
h = hero()
b = h["battle"]
if b is None:
    # "Onward" ended the fight in this step; the room changes after the step, but this
    # frame still draws (and reading the fight that was gone was a TypeError)
    return
f = fx()
u = hero_unit(b)
panel(0, 0, GRID_X - 4, VIEW_H, 0.96)
token(h["cls"], 12, 12, 40)
text(60, 8, h["name"], INK, 18)
hp = f["hp"][u["id"]]
bar(60, 34, 150, 10, hp / u["max"], hp_colour(hp / u["max"]))
text(216, 29, f"{hp}", DIM, 14)
text(14, 60, f"AC {u['ac']}", DIM, 15)
if heros_turn(b) and not showing():
    dots = [("Action", b["action"]), ("Bonus", b["bonus"])]
    x = 70
    for name, ok in dots:
        draw_set_color(GOOD if ok else "#3a3440")
        draw_circle(x, 70, 5)
        text(x + 9, 60, name, INK if ok else "#5e5666", 15)
        x += 70
    text(14, 82, f"Moves left: {b['moves']}" + (f"   ·   slots {'/'.join(str(n) for n in h['slots'])}" if h["slots"] else ""), DIM, 14)
# the top bar
draw_set_alpha(0.85)
draw_set_color(PAGE)
draw_rect(GRID_X, 0, VIEW_W, GRID_Y - 4)
draw_set_alpha(1)
whose = f.get("whose")
who = "" if whose is None else ("Your turn" if unit(b, whose)["side"] == 0 else MONSTERS[unit(b, whose)["kind"]]["name"] + "'s turn")
title(GRID_X + 12, 4, FIGHTS[b["fight"]]["name"], GOLD, 24)
text(VIEW_W - 16, 2, f"Round {b['round']}   {who}", INK, 16, "right")
text(VIEW_W - 16, 22, hint(b, h), DIM, 13, "right", VIEW_W - GRID_X - 260)
draw_log(b)
# what's under the mouse
sq = square_at(b, mouse_x, mouse_y)
over = unit_at(b, *sq) if sq else None
if over and over["side"] == 1 and not showing():
    m = MONSTERS[over["kind"]]
    lines = [m["name"], f"HP {over['hp']} / {over['max']}   AC {over['ac']}"]
    if m.get("resist"):
        lines.append("Resists " + ", ".join(m["resist"]))
    if m.get("vulnerable"):
        lines.append("Vulnerable to " + ", ".join(m["vulnerable"]))
    if m.get("undead"):
        lines.append("Restless: holy things harm it")
    x, y = min(mouse_x + 16, VIEW_W - 250), min(mouse_y + 16, VIEW_H - 20 - 20 * len(lines))
    panel(x, y, x + 240, y + 12 + 20 * len(lines), 0.95)
    for k, line in enumerate(lines):
        text(x + 10, y + 5 + 20 * k, line, GOLD if k == 0 else INK, 15)
if b["done"] and not showing():
    words = {"won": ("Victory", f"The last of them falls. +{b['xp']} XP."),
             "lost": ("You fall...", "The dark closes over you."),
             "fled": ("You got away", "You live to try again.")}[b["done"]]
    panel(GRID_X + 128, 170, VIEW_W - 128, 400, 0.95)
    title(VIEW_W / 2 + 128, 196, words[0], GOOD if b["done"] == "won" else BAD, 52, "center")
    text(VIEW_W / 2 + 128, 270, words[1], INK, 19, "center")
draw_toasts()
