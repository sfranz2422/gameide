# object: Track
# depth: 1000
# Runs a level. global_vars.mode says where it's up to:
#   "build"  in the workshop, putting the car together
#   "run"    on the road
#   "done" or "lost"  how it ended, with the window that says so

# === create
global_vars.mode = "build"
global_vars.t = 0
global_vars.focus = None
global_vars.told, global_vars.told_for = "", 0
global_vars.tool = "driver"
global_vars.at = (0, level()["grid"][1] - 1)      # the cell the keys are on
global_vars.driver = None
global_vars.won = [0, 0, 0]
physics_gravity(0, 0.3)
load_plan(global_vars.level)
lay_road()
global_vars.map_lines = map_lines(global_vars.road)
plan_changed()
if plan():
    global_vars.tool = "crate"
tools = [k for k in PART_ORDER if k in level()["parts"]]
for n, kind in enumerate(tools + ["none"]):
    b = make_button(10, 54 + n * 41, 200, 38, PARTS[kind]["name"] if kind != "none" else "Take out", "pick", kind)
    b.icon = kind
    if kind != "none":
        b.price = PARTS[kind]["price"]
make_button(VIEW_W - 150, VIEW_H - 64, 134, 50, "Go!", "go").hot = True
make_button(VIEW_W - 258, VIEW_H - 60, 100, 42, "Empty", "empty")
make_button(VIEW_W - 366, VIEW_H - 60, 100, 42, "Levels", "levels")
across, up = level()["grid"]
# The grid's middle goes a little right of the screen's, clear of the shop.
self.cx = START_X + across * CELL / 2 - 110 / WORKSHOP_ZOOM
self.cy = GROUND_Y - up * CELL / 2 - 10 / WORKSHOP_ZOOM
self.dragging = None
camera_zoom(WORKSHOP_ZOOM)
music_play("tune", volume=0.2)
weather("snow" if world()["art"] == "_1" else None, 0.5)

# === step
mode = global_vars.mode
global_vars.t += 1
# A Python check question waits for a fair moment: never while the car's moving, or
# halfway through drawing parts into the grid.
question_ok((mode != "run" or stuck()) and not mouse_check("left"))
track_mouse()
if global_vars.told_for > 0:
    global_vars.told_for -= 1
if pressed("back"):
    if mode == "build":
        do_act("levels")
    else:
        do_act("rebuild")
    return
if mode == "build":
    for b in instances("Button"):
        if b.act == "pick":
            b.lit = b.arg == global_vars.tool
        elif b.act == "go":
            b.hot = not (not_ready(plan()) or advice(plan()))      # bright once there's a car that will go
    build_step(self)
elif mode == "run":
    run_step(self)
else:
    check_joints()
    float_things()
    drive(0)
    if global_vars.wait > 0:
        global_vars.wait -= 1
        if global_vars.wait == 0:
            show_result()
    else:
        run_buttons()
if global_vars.mode == "build":
    camera_set(self.cx - view_width / 2, self.cy - view_height / 2)
else:
    d = global_vars.driver
    tx = clamp(d.x + clamp(d.hspeed * 22, -90, 200), VIEW_W / 2, global_vars.road["end"] - VIEW_W / 2)
    ty = min(d.y - 40, global_vars.road["low"] - 130)
    self.cx = lerp(self.cx, tx, 0.1)
    self.cy = lerp(self.cy, ty, 0.1)
    camera_set(self.cx - view_width / 2, self.cy - view_height / 2)

# === draw
backdrop()
if global_vars.mode == "build":
    draw_workshop()

# === draw_gui
mode = global_vars.mode
if mode == "build":
    draw_build_gui()
elif mode == "run":
    draw_run_gui()
else:
    draw_run_gui()
    draw_result_gui()
draw_told()
