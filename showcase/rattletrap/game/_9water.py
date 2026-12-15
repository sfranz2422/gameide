# script: water
# The ponds: what floats, what sinks, and how the water looks. Each is (from x, to x, the
# water's top), made by make_road.
#
# Every part is pushed up by its own FLOAT, as far as it's under. That's all a boat is
# here: enough drums to hold up what's heavy, spread out so it sits level.


def pond_at(x):
    for x1, x2, top in global_vars.road["water"]:
        if x1 <= x <= x2:
            return top
    return None


def float_things():
    """One step of the water on everything in it."""
    if not global_vars.road["water"]:
        return
    for o in instances("Part"):
        wet_one(o, 16, FLOAT[o.kind])
    for o in instances("Junk"):
        wet_one(o, o.tall / 2, JUNK[o.object_name].get("float", 0.2))
    d = global_vars.driver
    top = pond_at(d.x)
    if global_vars.mode == "run" and top is not None and d.y - 10 > top:
        global_vars.under += 1
        if global_vars.under == 12:
            tell("Keep Bandit's head up!")
    else:
        global_vars.under = 0


def wet_one(o, half, lift):
    top = pond_at(o.x)
    was = o.wet
    o.wet = clamp((o.y + half - top) / (2 * half), 0, 1) if top is not None else 0
    if not o.wet:
        return
    if not was and o.vspeed > 1.5:
        particles(o.x, top, 6, "#dff4ff", 3, 3, 22, 0.15, 70, 90, "circle")
        if global_vars.told_for == 0 or o.vspeed > 3:
            sound_play("splash", volume=min(0.6, o.vspeed / 10))
    drag = o.wet * WATER_DRAG * o.weight
    o.push(-o.hspeed * drag, -o.vspeed * drag * 2 - lift * o.wet)
    o.spin *= 1 - 0.06 * o.wet


def draw_water():
    """See-through, over the car, a column at a time down to the bed under it."""
    left, right = view_x - 32, view_x + view_width + 32
    for (x1, x2, top), bed in zip(global_vars.road["water"], global_vars.beds):
        if x2 < left or x1 > right:
            continue
        a, b = x1 + max(0, (left - x1) // STEP) * STEP, min(x2, right)
        draw_set_alpha(0.5)
        draw_set_color("#3f8fa8")
        x = a
        while x < b:
            k = int((x - x1) // STEP)
            deep = min(bed[k], bed[k + 1])
            if deep > top:
                draw_rect(x, top, x + STEP, deep + 8)
            x += STEP
        draw_set_alpha(0.9)
        draw_set_color("#d8f4f4")
        wave = lambda x: top + 1.6 * math.sin(x / 22 + global_vars.t / 14)
        x = a + (WATER_LEVEL if a == x1 else 0)
        while x < b - STEP:
            draw_line(x, wave(x), x + STEP, wave(x + STEP), 2)
            x += STEP
        draw_set_alpha(1)
