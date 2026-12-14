# script: track
# What the Track does each step in the workshop and on the road, and what it draws.

STUCK_AFTER = 240        # steps without getting anywhere before the game says R starts again


def build_step(t):
    """The workshop: the pointer or the keys put parts into the grid's cells."""
    cell = cell_at(mouse_x, mouse_y)
    if mouse_check_pressed("right") and cell:
        if take(cell):
            sound_play("out", volume=0.6)
            plan_changed()
    if mouse_check_pressed("left"):
        # A press on a button is the button's, wherever the grid is behind it.
        buttons = [b for b in instances("Button") if over(b)]
        t.dragging = cell if not buttons else "shop" if buttons[0].act == "pick" else None
        if t.dragging not in (None, "shop"):
            global_vars.at = cell
            use_tool(cell)
    elif mouse_check_released("left"):
        # A part dragged out of the shop drops into the cell it's let go over.
        if t.dragging == "shop" and cell:
            global_vars.at = cell
            use_tool(cell, True)
        t.dragging = None
    elif mouse_check("left") and t.dragging not in (None, "shop") and cell and cell != t.dragging:
        t.dragging = global_vars.at = cell          # dragging from cell to cell paints
        use_tool(cell, True)
    c, r = global_vars.at
    across, up = level()["grid"]
    for name, dc, dr in (("left", -1, 0), ("right", 1, 0), ("up", 0, -1), ("down", 0, 1)):
        if pressed(name):
            global_vars.at = (clamp(c + dc, 0, across - 1), clamp(r + dr, 0, up - 1))
    if pressed("before"):
        next_tool(-1)
    if pressed("after"):
        next_tool(1)
    if pressed("put"):
        use_tool(global_vars.at)
    if pressed("turn") and turn_part(cell if cell and not keyed() else global_vars.at):
        sound_play("click", volume=0.6)
        plan_changed()
    if pressed("out") and take(global_vars.at):
        sound_play("out", volume=0.6)
        plan_changed()
    if pressed("go"):
        go()


def run_step(t):
    """On the road: the driver's keys, what broke, and whether it's over."""
    global_vars.steps += 1
    if pressed("rebuild"):
        do_act("rebuild")
        return
    check_joints()
    drive((1 if held("gas") else 0) - (1 if held("reverse") else 0))
    if pressed("rocket"):
        fire_rocket()
    if pressed("fans"):
        switch_fans()
    if pressed("balloon"):
        let_go_balloon()
    d = global_vars.driver
    if d.x > global_vars.far + 24:
        global_vars.far, global_vars.far_at = d.x, global_vars.steps
    if d.x >= global_vars.road["finish"]:
        finish_run()
    elif d.y > global_vars.road["low"] + PIT:
        lose_run("Into the pit!")
    elif d.x < START_X - 400:
        lose_run("Wrong way, Bandit!")


def stuck():
    return global_vars.mode == "run" and global_vars.steps - global_vars.far_at > STUCK_AFTER


# ---------------------------------------------------------------- drawing: the room

def draw_workshop():
    """The grid, and the part that's picked, faint, where it would go."""
    across, up = level()["grid"]
    x1, y1 = START_X, GROUND_Y - up * CELL
    x2, y2 = START_X + across * CELL, GROUND_Y
    draw_set_alpha(0.32)
    draw_set_color("#1c2a38")
    draw_rect(x1, y1, x2, y2)
    draw_set_alpha(0.5)
    draw_set_color("#bfe0ff")
    for c in range(across + 1):
        draw_line(x1 + c * CELL, y1, x1 + c * CELL, y2, 1)
    for r in range(up + 1):
        draw_line(x1, y1 + r * CELL, x2, y1 + r * CELL, 1)
    draw_set_alpha(1)


def draw_over_grid():
    """Over the parts: where each fan and rocket points, and the cell you're on."""
    for cell, (kind, turn) in plan().items():
        if PARTS[kind].get("turns"):
            x, y = cell_xy(*cell)
            a = math.radians(turn * 90)
            tip, dx, dy = 13, math.cos(a), -math.sin(a)
            draw_set_color("#ffffff")
            draw_triangle(x + dx * tip, y + dy * tip, x + dx * 6 - dy * 5, y + dy * 6 + dx * 5, x + dx * 6 + dy * 5, y + dy * 6 - dx * 5)
    cell = global_vars.at if keyed() else cell_at(mouse_x, mouse_y)
    if cell is None:
        return
    x, y = cell_xy(*cell)
    tool = global_vars.tool
    if tool != "none" and cell not in plan():
        draw_set_alpha(0.5)
        draw_sprite_ext("part_" + tool, 0, x, y, 0.5, 0.5)
        draw_set_alpha(1)
    draw_set_color(BAD if tool == "none" else GOLD)
    for k in (0, 1):
        draw_rect(x - CELL / 2 + k, y - CELL / 2 + k, x + CELL / 2 - k, y + CELL / 2 - k, True)


# ---------------------------------------------------------------- drawing: the glass

def draw_shop():
    l = level()
    left = l["money"] - spent(plan())
    panel(4, 4, 216, VIEW_H - 66)
    text(16, 12, f"${left}", GOOD if left else GOLD, 26, font="Lilita")
    text(206, 18, f"of ${l['money']}", DIM, 16, "right")


def draw_goals(x1, y1):
    """The three stars and what each one's for."""
    i = global_vars.level
    had = stars_of(i)
    panel(x1, y1, VIEW_W - 4, y1 + 92)
    for k, words in enumerate(("Cross the line", "Nothing falls off", goal_words(i))):
        draw_sprite_ext("star", 0 if had[k] else 1, x1 + 20, y1 + 20 + k * 26, 0.34, 0.34)
        text(x1 + 38, y1 + 10 + k * 26, words, GOLD if had[k] else INK, 16)


def draw_build_gui():
    l = level()
    draw_shop()
    panel(224, 4, 726, 96)
    title(236, 8, f"{global_vars.level + 1}. {l['name']}", GOLD, 22)
    draw_map(240, 34, 714, 92)
    draw_goals(734, 4)
    text(475, 102, l["tip"], INK, 17, "center", 480)
    tool = global_vars.tool
    words = PARTS[tool]["tell"] if tool != "none" else "Click a part to take it out. A right click does too, whatever is picked."
    if tool != "none" and PARTS[tool].get("turns"):
        words += " Click it again to turn it."
    panel(4, VIEW_H - 62, VIEW_W - 376, VIEW_H - 4)
    text(16, VIEW_H - 54, words, INK, 15, "left", VIEW_W - 400)
    wrong = not_ready(plan())
    if plan() and wrong:
        text(VIEW_W / 2 + 110, VIEW_H - 92, wrong, GOLD, 16, "center")


def draw_run_gui():
    panel(4, 4, 224, 44)
    text(14, 12, f"{run_seconds():.1f}", INK, 22, font="Lilita")
    lost = global_vars.lost
    text(214, 14, "All in one piece" if not lost else f"{lost} fell off", GOOD if not lost else BAD, 16, "right")
    panel(232, 4, 728, 60, 0.6)
    draw_map(244, 6, 716, 58)
    if stuck():
        text(VIEW_W / 2, 92, "Stuck? Press R to go back to the workshop.", GOLD, 20, "center")
    if question_waiting():
        text(VIEW_W / 2, 66, "Python question after this run", GOLD, 14, "center")


def draw_result_gui():
    if global_vars.wait > 0:
        return
    panel(VIEW_W / 2 - 240, 120, VIEW_W / 2 + 240, 440, 0.95)
    if global_vars.mode == "lost":
        title(VIEW_W / 2, 150, global_vars.why, BAD, 42, "center")
        text(VIEW_W / 2, 220, "Change something and try again.", INK, 20, "center")
        return
    won = global_vars.won
    title(VIEW_W / 2, 134, "Over the line!", GOLD, 42, "center")
    stars(VIEW_W / 2, 222, won, 58, 72)
    i = global_vars.level
    lost = global_vars.lost
    lines = (("Nothing fell off" if not lost else "1 part fell off" if lost == 1 else f"{lost} parts fell off", won[1]),
             (f"{run_seconds():.1f} seconds" if level()["goal"][0] == "time" else f"Spent ${spent(plan())}", won[2]))
    for k, (words, ok) in enumerate(lines):
        text(VIEW_W / 2, 268 + k * 26, words, GOOD if ok else DIM, 18, "center")
    if not won[2]:
        text(VIEW_W / 2, 322, f"Third star: {goal_words(i).lower()}", INK, 16, "center")
    if global_vars.new_stars:
        text(VIEW_W / 2, 344, f"{global_vars.new_stars} new star" + ("s" if global_vars.new_stars > 1 else ""), GOLD, 16, "center")


def draw_told():
    if global_vars.told_for > 0 and global_vars.told:
        draw_set_alpha(min(1, global_vars.told_for / 20))
        title(VIEW_W / 2 + 60, 408, global_vars.told, INK, 22, "center")
        draw_set_alpha(1)
