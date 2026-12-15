# script: acts
# What every button does, by name: do_act("go"). A click, a tap and a key all end here,
# and so do the tests.

TELL_STEPS = 170


def tell(words):
    """Words that come up for a moment, over whatever's on screen."""
    global_vars.told, global_vars.told_for = words, TELL_STEPS


def make_button(x, y, wide, high, words, act, arg=None, kind="Button"):
    b = instance_create(x, y, kind)
    b.wide, b.high, b.words, b.act, b.arg = wide, high, words, act, arg
    return b


def clear_buttons():
    for b in instances("Button"):
        b.destroy()


def open_track(i):
    """Into level i's workshop."""
    global_vars.level = i
    global_vars.world = world_of(i)
    room_goto("Track")


def do_act(act, arg=None):
    if act in ("gas", "reverse"):
        return                                   # held, not pressed: see held()
    if act == "level":
        sound_play("click", volume=0.6)
        open_track(arg)
    elif act == "levels":
        sound_play("click", volume=0.6)
        room_goto("Title")
    elif act == "world":
        sound_play("click", volume=0.6)
        global_vars.world = arg
        room_restart()
    elif act == "pick":
        sound_play("click", volume=0.4)
        global_vars.tool = arg
    elif act == "go":
        go()
    elif act == "empty":
        plan().clear()
        sound_play("clatter", volume=0.5)
        plan_changed()
    elif act == "rebuild":
        sound_play("click", volume=0.6)
        open_track(global_vars.level)
    elif act == "rocket":
        fire_rocket()
    elif act == "fans":
        switch_fans()
    elif act == "balloon":
        let_go_balloon()


# ---------------------------------------------------------------- the workshop

def plan_changed():
    """After any change to the car: shown, saved, and the red ones worked out again."""
    show_plan()
    save_plan()
    for cell in loose_parts(plan()):
        global_vars.cells[cell].image_blend = "#ff8a78"


def use_tool(cell, again=False):
    """
    What a click on a cell does with the part that's picked. Clicking a part that's
    already there turns it, if it turns. `again` is a drag going over the cell: it only
    ever adds (or, with Take out, takes).
    """
    tool = global_vars.tool
    there = plan().get(cell)
    if tool == "none":
        if take(cell):
            sound_play("out", volume=0.6)
            plan_changed()
        return
    if there and there[0] == tool:
        if not again and turn_part(cell):
            sound_play("click", volume=0.6)
            plan_changed()
        return
    if again and there:
        return
    wrong = place(cell, tool)
    if wrong:
        if not again:
            sound_play("nope", volume=0.5)
            tell(wrong)
        return
    sound_play("put", volume=0.6)
    plan_changed()


def next_tool(way):
    tools = [k for k in PART_ORDER if k in level()["parts"]] + ["none"]
    global_vars.tool = tools[(tools.index(global_vars.tool) + way) % len(tools)]


def go():
    """Out of the workshop, if the car's ready."""
    wrong = not_ready(plan())
    if wrong:
        sound_play("nope", volume=0.5)
        tell(wrong)
        return
    clear_buttons()
    drive_off()
    global_vars.mode = "run"
    global_vars.steps = global_vars.idle = 0
    global_vars.far, global_vars.far_at = global_vars.driver.x, 0      # the furthest yet, and when
    camera_zoom(ROAD_ZOOM, 40)
    sound_play("go", volume=0.8)
    y = VIEW_H - 62
    x = 16
    if working("motor"):
        make_button(16, y, 110, 46, "Back up", "reverse")
        make_button(134, y, 110, 46, "Drive", "gas")
        x = 262
    for kind, act, words in (("rocket", "rocket", "Rocket"), ("fan", "fans", "Fans"), ("balloon", "balloon", "Let go")):
        if working(kind):
            b = make_button(x, y, 124, 46, words, act)
            b.icon = kind
            x += 132
    make_button(VIEW_W - 146, y, 130, 46, "Workshop", "rebuild")


def show_result():
    """The window at the end of a run, with what to do next."""
    clear_buttons()
    done = global_vars.mode == "done"
    i = global_vars.level
    y = 372
    if done and i + 1 < len(LEVELS) and open_level(i + 1):
        b = make_button(VIEW_W / 2 + 60, y, 150, 48, "Next level", "level", i + 1)
        make_button(VIEW_W / 2 - 70, y, 120, 48, "Workshop", "rebuild")
    else:
        b = make_button(VIEW_W / 2 - 70, y, 150, 48, "Workshop", "rebuild")
    make_button(VIEW_W / 2 - 210, y, 130, 48, "Levels", "levels")
    b.hot = True
    global_vars.focus = b
