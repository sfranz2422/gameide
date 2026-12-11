# script: acts
# What every Button does. All of it is here, so a click, a tap, Space and a pad's A
# end up in the same place. The rules (hero, story and battle scripts) decide; this
# applies them, saves the hero, and starts what the screen shows.
import random

_order = [0]


def make_button(x, y, wide, high, words, act, arg=None, size=17):
    b = instance_create(x, y, "Button")
    b.wide, b.high, b.words, b.act, b.arg, b.size = wide, high, words, act, arg, size
    _order[0] += 1
    b.order = _order[0]
    return b


def clear_buttons():
    for b in instances("Button"):
        b.destroy()
    global_vars.focus = None


# ---- the hero, kept

def hero():
    return getattr(global_vars, "hero", None)


def keep():
    """Save the hero as they are now."""
    h = hero()
    if h is not None:
        save_set("hero", h)


def load_hero():
    h = save_get("hero", None)
    global_vars.hero = h
    return h


def go_on():
    """To wherever the hero is: a fight in progress, or the story."""
    h = hero()
    room_goto("Battle" if h and h.get("battle") else "Story")


# ---- making a hero

def making():
    if getattr(global_vars, "make", None) is None:
        global_vars.make = {"step": "class", "cls": None, "scores": None, "rolled": None, "how": None,
                            "name": None, "seed": random.randint(1, 10 ** 9)}
    return global_vars.make


def roll_scores(m):
    """4d6 drop the lowest, six times, from this hero's seed: the same roll every time
    it's asked, so there's one roll and no rolling again until it's good."""
    if m["rolled"] is None:
        h = {"seed": m["seed"], "rolls": 0}
        m["rolled"] = rolled_scores(h)
        m["rolls_used"] = h["rolls"]
    return m["rolled"]


# ---- what each button does

def do_act(what, arg=None):
    h = hero()
    if what == "continue":
        go_on()
    elif what == "new":
        if h is not None and not getattr(global_vars, "sure", False):
            global_vars.sure = True       # the Title asks again before a hero is lost
            global_vars.rebuild = True
            return
        global_vars.make = None
        global_vars.sure = False
        room_goto("Create")
    elif what == "title":
        room_goto("Title")
    elif what == "awards":
        global_vars.awards = not getattr(global_vars, "awards", False)
        global_vars.rebuild = True
    # -- making a hero
    elif what == "pick_class":
        m = making()
        m["cls"] = arg
        m["step"] = "scores"
        global_vars.rebuild = True
    elif what == "scores":
        m = making()
        m["how"] = arg
        m["scores"] = list(STANDARD_SET) if arg == "standard" else roll_scores(m)
        if arg == "roll":
            sound_play("dice", volume=0.6)
        global_vars.rebuild = True
    elif what == "to_names":
        making()["step"] = "name"
        global_vars.rebuild = True
    elif what == "pick_name":
        making()["name"] = arg
        global_vars.rebuild = True
    elif what == "make_back":
        m = making()
        m["step"] = {"scores": "class", "name": "scores"}.get(m["step"], "class")
        global_vars.rebuild = True
    elif what == "begin":
        m = making()
        h = new_hero(m["cls"], m["name"], m["seed"], m["scores"])
        h["rolls"] = m.get("rolls_used", 0) if m["how"] == "roll" else 0
        global_vars.hero = h
        global_vars.make = None
        toast(enter(h, "start"))
        keep()
        room_goto("Story")
    # -- the story
    elif what == "choose":
        r = choose(h, arg)
        if r["kind"] == "no":
            sound_play("nope", volume=0.5)
            toast([r["why"]])
            return
        keep()
        if r["kind"] == "check":
            global_vars.roll = {"r": r["check"], "t": 0, "notes": r["notes"]}
            clear_buttons()             # the die covers the page: its buttons come back after
            sound_play("dice", volume=0.7)
        else:
            toast(r["notes"])
        if r["kind"] == "fight":
            room_goto("Battle")
        else:
            sound_play("page", volume=0.4)
            global_vars.rebuild = True
    elif what == "roll_done":
        roll = global_vars.roll
        global_vars.roll = None
        if roll is not None:
            toast(roll["notes"])
        global_vars.rebuild = True
    elif what == "sheet":
        room_goto("Sheet")
    elif what == "back_to_story":
        go_on()
    # -- a fight
    elif what == "mode":
        global_vars.mode = arg
        global_vars.rebuild = True
    elif what == "battle_do":
        battle_act(lambda b: hero_do(b, h, arg))
    elif what == "potion":
        battle_act(lambda b: hero_item(b, h, "potion"))
    elif what == "cure":
        battle_act(lambda b: hero_cast(b, h, "cure_wounds"))
    elif what == "cast_self":
        battle_act(lambda b: hero_cast(b, h, arg))
    elif what == "end_turn":
        battle_act(lambda b: end_turn(b, h) or None)
    elif what == "finish":
        to, notes = finish_battle(h)
        toast(notes + enter(h, to))
        keep()
        global_vars.mode = None
        room_goto("Story")


def battle_act(rule):
    """Apply one of the hero's moves to the battle, then save and show what happened.
    Answers why not, or None."""
    h = hero()
    b = h["battle"]
    if b is None or b["done"] or showing():
        return "Not now."
    b["events"] = []
    why = rule(b)
    if why:
        sound_play("nope", volume=0.5)
        toast([why])
        return why
    queue_events(b)
    keep()
    global_vars.rebuild = True
    return None
