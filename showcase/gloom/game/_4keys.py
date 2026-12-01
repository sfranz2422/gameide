# script: keys
# Every screen plays from the keyboard or a gamepad as well as the mouse or a tap.
# Each action has a name, and act(name) asks the keys and the pad buttons together,
# so the two can never work differently.
#
# What can be pressed is a Button or a Card in the hand. A gold box shows which one
# the keys are on once a key is used, and hides again when the mouse moves.

ACTIONS = {
    #  name:     (keys,                       pad buttons)
    "left":    (("left", "a"),               ("left",)),
    "right":   (("right", "d"),              ("right",)),
    "up":      (("up", "w"),                 ("up",)),
    "down":    (("down", "s"),               ("down",)),
    "next":    (("tab",),                    ()),
    "ok":      (("space",),                  ("a",)),
    "play":    (("enter",),                  ("y",)),
    "throw":   (("x", "backspace"),          ("x",)),
}
FOCUS_COLOUR = "#e8b85a"


def act(name):
    """Was this action's key, or its pad button, pressed this step?"""
    keys, buttons = ACTIONS[name]
    hit = any(keyboard_check_pressed(k) for k in keys) or any(gamepad_check_pressed(b) for b in buttons)
    if hit:
        global_vars.keyed = True
    return hit


def track_mouse():
    here = (mouse_x, mouse_y)
    if getattr(global_vars, "last_mouse", here) != here:
        global_vars.keyed = False
    global_vars.last_mouse = here


def keyed():
    return getattr(global_vars, "keyed", False)


def inside(o, x, y):
    return o.x <= x <= o.x + o.wide and o.y <= y <= o.y + o.high


def controls():
    """Everything pressable on show: cards left to right, then Buttons in the order made."""
    cards = sorted([c for c in instances("Card") if c.shown and c.in_hand], key=lambda c: c.x)
    buttons = sorted([b for b in instances("Button") if b.shown], key=lambda b: b.order)
    return cards + buttons


def centre(o):
    return o.x + o.wide / 2, o.y + o.high / 2


def step_focus(items, cur, dx, dy):
    """The nearest control the way the arrow points; nothing that way, it stays."""
    cx, cy = centre(cur)
    best = None
    for o in items:
        if o is cur:
            continue
        x, y = centre(o)
        along = (x - cx) * dx + (y - cy) * dy
        across = abs(y - cy) if dx else abs(x - cx)
        if along > 1:
            score = along + 3 * across
            if best is None or score < best[0]:
                best = (score, o)
    return best[1] if best else cur


def run_controls(first=None):
    """The keys on a screen: arrows move the box, Tab goes on, Space presses."""
    track_mouse()
    items = controls()
    if not items:
        return
    cur = getattr(global_vars, "focus", None)
    if cur not in items:
        cur = first if first in items else next((o for o in items if not o.off), items[0])
    for name, (dx, dy) in (("left", (-1, 0)), ("right", (1, 0)), ("up", (0, -1)), ("down", (0, 1))):
        if act(name):
            cur = step_focus(items, cur, dx, dy)
    if act("next"):
        cur = items[(items.index(cur) + 1) % len(items)]
    global_vars.focus = cur
    if act("ok"):
        press(cur)


def press(o):
    """What a click, a tap and Space all do to a control."""
    if o is None:
        return
    if o.off:
        sound_play("nope", volume=0.5)      # can't: say so, rather than nothing at all
        return
    if o.object_name == "Button":
        sound_play("click", volume=0.5)
        do_act(o.act, o.arg)
    else:
        pick(o.card)


def draw_focus(o, lift=0, wide=None):
    """The keys' box round a control (a card's whole face: its box is only the part showing)."""
    w = o.wide if wide is None else wide
    if keyed() and getattr(global_vars, "focus", None) is o:
        draw_set_color(FOCUS_COLOUR)
        for k in range(3):
            draw_rect(o.x - 4 - k, o.y - lift - 4 - k, o.x + w + 4 + k, o.y - lift + o.high + 4 + k, True)
