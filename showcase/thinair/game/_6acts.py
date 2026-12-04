# script: acts
# What every button does, by its act: clicks, taps and keys all come here.


def do_act(name, arg=None):
    if name == "climb":
        c = climb()
        room_goto("End" if done(c) else "Climb")
    elif name == "title":
        room_goto("Title")
    elif name == "key":
        # an on-screen key: typed as if on the keyboard
        global_vars.keys_in = getattr(global_vars, "keys_in", []) + [arg]
    elif name == "start":
        for d in instances("Climb"):
            climb_ask(d)
        for d in instances("Unlimited"):
            unlimited_ask(d)
    elif name == "next":
        for d in instances("Climb"):
            climb_next(d)
        for d in instances("Unlimited"):
            unlimited_ask(d)
    elif name == "again":
        for d in instances("Unlimited"):
            unlimited_again(d)
    elif name == "unlimited":
        room_goto("Unlimited")
    elif name == "how":
        global_vars.how = not getattr(global_vars, "how", False)


TYPEABLE = list("abcdefghijklmnopqrstuvwxyz0123456789") + ["space", "backspace", "enter"]


def typed_keys():
    """This step's keys, the keyboard's and the on-screen keyboard's, in order."""
    try:
        got = keyboard_typed()
    except NameError:
        # A GameIDE from before keyboard_typed (2026-12-03): the game crashed at the title
        # there. Pressed keys instead, which can't tell "ab" from "ba" in one step.
        got = [k for k in TYPEABLE if keyboard_check_pressed(k)]
    got = got + getattr(global_vars, "keys_in", [])
    global_vars.keys_in = []
    return got


def apply_keys(words, keys):
    """Typing into words: letters, digits and spaces go in, backspace takes one out.
    Returns (words, entered): entered when Enter was pressed."""
    entered = False
    for k in keys:
        if k == "enter":
            entered = True
        elif k == "backspace":
            words = words[:-1]
        elif k == "space":
            if words and not words.endswith(" ") and len(words) < LONGEST_ANSWER:
                words += " "
        elif len(k) == 1 and len(words) < LONGEST_ANSWER:
            words += k
    return words, entered
