# object: Stage
# depth: 1000
# The case being played: investigating (a place's picture, and what to do there) or in
# court (the part of the courtroom whoever's speaking stands in). It reads where the
# case's script is (the case script decides everything) and puts up what the moment
# needs: buttons, spots to examine, a shout. The people, the words and the Court
# Record are objects of their own.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.menu = None
global_vars.record = None
global_vars.rebuild = True
global_vars.glass = [VIEW_W / 2, 220]
self.moment = None
if case_now() is None:
    load_case()
instance_create(0, 0, "Person")
instance_create(0, 0, "Textbox")

# === step
global_vars.t += 1
cs = case_now()
if cs is None:
    room_goto("Title")
    return
if cs["solved"]:
    finish_case(cs)
    room_goto("Title")
    return
b = beat(cs)
rec = global_vars.record
moment = (cs["label"], cs["i"], len(cs["inline"]), cs["place"], global_vars.menu, rec is not None)
if moment != self.moment or global_vars.rebuild:
    new_beat = moment[:4] != (self.moment or (None,) * 6)[:4]
    self.moment = moment
    global_vars.rebuild = False
    set_buttons(cs)
    for r in instances("Record"):
        r.destroy()
    if rec is not None:
        instance_create(0, 0, "Record")
    if new_beat and b is not None and b[0] in ("shout", "gavel", "verdict"):
        instance_create(0, 0, {"shout": "Shout", "gavel": "Gavel", "verdict": "Verdict"}[b[0]])
box = instances("Textbox")[0]
over_button = any(o.shown and inside(o, mouse_x, mouse_y) for o in instances("Button"))
if rec is not None:
    run_controls()
    if act("back") or act("record"):
        do_act("close_record")
elif b is not None and b[0] == "point":
    # pointing at the proof in a photo: a click, or the glass and Space, as examining
    track_mouse()
    g = global_vars.glass
    for keys, pads, dx, dy in ((("left", "a"), ("left",), -1, 0), (("right", "d"), ("right",), 1, 0),
                               (("up", "w"), ("up",), 0, -1), (("down", "s"), ("down",), 0, 1)):
        if any(keyboard_check(k) for k in keys) or any(gamepad_check(p) for p in pads):
            global_vars.keyed = True
            g[0] = clamp(g[0] + dx * 7, 0, VIEW_W)
            g[1] = clamp(g[1] + dy * 7, 0, LOOK_BOTTOM - 4)
    if act("ok"):
        do_act("point", list(g))
    elif act("record"):
        do_act("record")
    elif mouse_check_pressed("left") and not over_button and mouse_y < LOOK_BOTTOM:
        do_act("point", [mouse_x, mouse_y])
elif b is None and global_vars.menu == "examine":
    # examining: the arrows move a magnifying glass, Space looks where it is
    track_mouse()
    g = global_vars.glass
    for keys, pads, dx, dy in ((("left", "a"), ("left",), -1, 0), (("right", "d"), ("right",), 1, 0),
                               (("up", "w"), ("up",), 0, -1), (("down", "s"), ("down",), 0, 1)):
        if any(keyboard_check(k) for k in keys) or any(gamepad_check(p) for p in pads):
            global_vars.keyed = True
            g[0] = clamp(g[0] + dx * 7, 0, VIEW_W)
            g[1] = clamp(g[1] + dy * 7, 0, LOOK_BOTTOM - 4)
    if act("ok"):
        do_act("look", None)
    elif act("back"):
        do_act("menu", None)
    elif mouse_check_pressed("left") and not over_button and mouse_y < LOOK_BOTTOM and \
            not any(inside(s, mouse_x, mouse_y) for s in instances("Spot")):
        do_act("look", [mouse_x, mouse_y])
    else:
        run_controls()
elif b is None:
    run_controls()
    if act("record"):
        do_act("record")
    elif act("back") and global_vars.menu is not None:
        do_act("menu", None)
elif b[0] in ("say", "get"):
    track_mouse()
    if act("record"):
        do_act("record")
    elif act("ok") or (mouse_check_pressed("left") and not over_button):
        if box.done:
            do_act("next")
        else:
            box.shown = 10 ** 6
elif b[0] in ("testimony", "present", "choose", "knot"):
    run_controls()
    if act("record"):
        do_act("record")
busy = any(True for _ in instances("Shout")) or any(True for _ in instances("Gavel")) or any(True for _ in instances("Verdict"))
# A question waits for a moment with nothing moving: a line fully written, or a choice.
question_ok(not busy and (b is None or b[0] in ASKING or box.done))

# === draw
cs = case_now()
if cs is not None:
    b = beat(cs)
    if b is not None and b[0] == "point":
        # the photo, big, in front of the court
        draw_sprite(f"big_{case_of(cs)['evidence'][b[2]]['icon']}", 0, 0, 0)
    elif cs["mode"] == "court":
        draw_sprite(f"court_{seat_now(cs)}", 0, 0, 0)
    else:
        p = place(cs)
        pic = cs["bg"] or (p["pic"] if p else None)
        if pic:
            draw_sprite(f"place_{pic}", 0, 0, 0)

# === draw_gui
cs = case_now()
if cs is not None and global_vars.record is None:
    if cs["mode"] == "court":
        draw_patience(cs["patience"])
    b = beat(cs)
    if b is not None and b[0] == "knot" and cs["talking"]:
        n = int(cs["talking"].split(":")[2])
        left = knots_left(cs, n)
        panel(VIEW_W / 2 - 170, 14, VIEW_W / 2 + 170, 60, 0.85, DEEP, GOLD)
        title(VIEW_W / 2, 16, f"Tied in {left} knot{'s' * (left != 1)}", GOLD, 32, "center")
    elif place(cs) and not cs["bg"]:
        got, need = found(cs)
        panel(14, 12, 330, 70, 0.8)
        text(28, 18, place(cs)["name"], GOLD, 22, "left", None, NAME_FONT)
        text(28, 46, f"Evidence found: {got} of {need}", DIM, 14)
    pointing = (beat(cs) or [None])[0] == "point"
    if pointing:
        panel(VIEW_W / 2 - 300, 14, VIEW_W / 2 + 300, 60, 0.85, DEEP, CORAL)
        title(VIEW_W / 2, 16, "Point to the proof", CORAL, 34, "center")
    if ((global_vars.menu == "examine" and beat(cs) is None) or pointing) and keyed():
        g = global_vars.glass
        draw_set_color(GOLD)
        draw_circle(g[0], g[1], 22, True)
        draw_circle(g[0], g[1], 23, True)
        draw_line(g[0] + 16, g[1] + 16, g[0] + 32, g[1] + 32, 4)
draw_toasts()
