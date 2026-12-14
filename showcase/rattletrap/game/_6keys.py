# script: keys
# Every screen plays from the keyboard or a gamepad as well as the mouse or a tap.
# Each action has a name, and pressed(name) and held(name) ask the keys and the pad
# together, so the two can never work differently.

ACTIONS = {
    #  name:     (keys,                        pad buttons)
    "left":    (("left", "a"),                ("left",)),
    "right":   (("right", "d"),               ("right",)),
    "up":      (("up", "w"),                  ("up",)),
    "down":    (("down", "s"),                ("down",)),
    "ok":      (("space", "enter"),           ("a",)),
    "back":    (("escape",),                  ("select",)),
    # in the workshop
    "put":     (("space",),                   ("a",)),
    "out":     (("x", "backspace"),           ("b",)),
    "turn":    (("r",),                       ("x",)),
    "before":  (("q",),                       ("lb",)),
    "after":   (("e",),                       ("rb",)),
    "go":      (("enter",),                   ("start",)),
    # on the road
    "gas":     (("right", "d"),               ("right", "rt")),
    "reverse": (("left", "a"),                ("left", "lt")),
    "rocket":  (("space",),                   ("a",)),
    "fans":    (("up", "w"),                  ("y",)),
    "balloon": (("down", "s"),                ("b",)),
    "rebuild": (("r", "enter"),               ("start",)),
}


def pressed(name):
    """Was this action's key, or its pad button, pressed this step?"""
    keys, buttons = ACTIONS[name]
    hit = any(keyboard_check_pressed(k) for k in keys) or any(gamepad_check_pressed(b) for b in buttons)
    if hit:
        global_vars.keyed = True
    return hit


def held(name):
    """Is it down now? Or is the button on screen that does it being held?"""
    keys, buttons = ACTIONS[name]
    if any(keyboard_check(k) for k in keys) or any(gamepad_check(b) for b in buttons):
        return True
    return mouse_check("left") and any(b.act == name and over(b) for b in instances("Button"))


def track_mouse():
    """The gold box that shows where the keys are hides when the mouse moves."""
    here = gui_mouse()
    was = getattr(global_vars, "last_mouse", here)
    if abs(was[0] - here[0]) + abs(was[1] - here[1]) > 1:
        global_vars.keyed = False
    global_vars.last_mouse = here


def keyed():
    return getattr(global_vars, "keyed", False)


def over(o):
    """Is the pointer on this button?"""
    x, y = gui_mouse()
    return o.x <= x <= o.x + o.wide and o.y <= y <= o.y + o.high


def button_centre(o):
    return o.x + o.wide / 2, o.y + o.high / 2


def step_focus(items, cur, dx, dy):
    """The nearest button the way the arrow points; nothing that way, it stays."""
    cx, cy = button_centre(cur)
    best = None
    for o in items:
        x, y = button_centre(o)
        along = (x - cx) * dx + (y - cy) * dy
        across = abs(y - cy) if dx else abs(x - cx)
        if o is not cur and along > 1:
            score = along + 3 * across
            if best is None or score < best[0]:
                best = (score, o)
    return best[1] if best else cur


def run_buttons(first=None):
    """The keys on a page of buttons: arrows move the box, Space or Enter presses."""
    items = instances("Button")
    if not items:
        return
    cur = getattr(global_vars, "focus", None)
    if cur not in items:
        cur = first if first in items else items[0]
    for name, dx, dy in (("left", -1, 0), ("right", 1, 0), ("up", 0, -1), ("down", 0, 1)):
        if pressed(name):
            cur = step_focus(items, cur, dx, dy)
    global_vars.focus = cur
    if pressed("ok"):
        press(cur)


def press(o):
    """What a click, a tap and Space all do to a button."""
    if o.off:
        sound_play("nope", volume=0.5)
        if o.why:
            tell(o.why)
        return
    do_act(o.act, o.arg)
