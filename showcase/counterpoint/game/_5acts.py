# script: acts
# What every Button does. All of it is here, so a click, a tap, Space and a pad's A
# end up in the same place. The case script decides; this applies it, saves, and puts
# up the buttons the moment needs.

_order = [0]


def make_button(x, y, wide, high, words, act, arg=None, size=18):
    b = instance_create(x, y, "Button")
    b.wide, b.high, b.words, b.act, b.arg, b.size = wide, high, words, act, arg, size
    _order[0] += 1
    b.order = _order[0]
    return b


def clear_buttons():
    for b in instances("Button"):
        b.destroy()
    global_vars.focus = None


# ---- kept

def case_now():
    return getattr(global_vars, "cs", None)


def keep():
    """Save the case as it is now (or nothing, once it's solved)."""
    cs = case_now()
    save_set("case", cs if cs is not None and not cs["solved"] else None)


def load_case():
    cs = save_get("case", None)
    if cs is not None and cs.get("case") not in CASES:
        cs = None           # a case that's no longer in the game
    if cs is not None:
        up_to_date(cs)
    global_vars.cs = cs
    return cs


def solved_cases():
    return [k for k in save_get("solved", []) if k in CASES]


def finish_case(cs):
    """A case solved: on the list (once), on the board, and the save cleared."""
    done = solved_cases()
    first = cs["case"] not in done
    if first:
        done.append(cs["case"])
        save_set("solved", done)
    high_score(len(done))
    global_vars.cs = None
    save_set("case", None)
    toast(f"Case solved: {CASES[cs['case']]['title']}!" if first else "Case solved again!")
    keep_awards(cs, done)


# ---- what each button does

def do_act(what, arg=None):
    cs = case_now()
    if what == "title":
        room_goto("Title")
        return
    if what == "play":
        global_vars.cs = new_case(arg)
        global_vars.menu = None
        keep()
        room_goto("Case")
        return
    if what == "continue":
        room_goto("Case")
        return
    if what == "awards":
        room_goto("Awards")
        return
    if what == "sure":
        global_vars.sure = arg
        global_vars.rebuild = True
        return
    if cs is None:
        return
    if what == "next":
        next_beat(cs)
    elif what == "menu":
        global_vars.menu = arg
        if arg == "examine":
            global_vars.glass = [VIEW_W / 2, 220]
    elif what == "talk":
        global_vars.menu = None
        talk(cs, arg)
    elif what == "go":
        global_vars.menu = None
        move(cs, arg)
        sound_play("step", volume=0.5)
    elif what == "look":
        # still examining once it's said (until Done looking): one click per spot, not two
        if arg is None:
            look_at(cs, *global_vars.glass)
        elif isinstance(arg, list):
            look_at(cs, arg[0], arg[1])
        else:
            look(cs, arg)
    elif what == "record":
        global_vars.record = {"pick": (cs["evidence"] or [None])[-1] if getattr(global_vars, "record", None) is None
                              else global_vars.record["pick"]}
    elif what == "close_record":
        global_vars.record = None
    elif what == "pick":
        rec = getattr(global_vars, "record", None) or {}
        if rec.get("combine") and arg != rec["combine"]:
            # the second piece of a deduction: put the two together
            global_vars.record = None
            if combine(cs, rec["combine"], arg):
                sound_play("got", volume=0.6)
        else:
            global_vars.record = {"pick": arg}
    elif what == "combine":
        global_vars.record = {"pick": arg, "combine": arg}
    elif what == "let_go":
        let_go(cs)
    elif what == "point":
        point_at(cs, arg[0], arg[1])
    elif what == "present":
        global_vars.record = None
        global_vars.menu = None
        knot = (beat(cs) or [None])[0] == "knot"
        if present(cs, arg) and knot:
            sound_play("got", volume=0.6)
            toast("A knot comes loose!")
    elif what == "press":
        press_statement(cs)
    elif what == "stmt":
        step_statement(cs, arg)
    elif what == "answer":
        answer(cs, arg)
    keep()
    global_vars.rebuild = True


# ---- the buttons for the moment

RECORD_BUTTON = (VIEW_W - 172, 12, 156, 36)


def set_buttons(cs):
    """Every button the moment needs, made afresh."""
    clear_buttons()
    for s in instances("Spot"):
        s.destroy()
    if cs is None or cs["solved"]:
        return
    rec = getattr(global_vars, "record", None)
    if rec is not None:
        record_buttons(cs, rec)
        return
    b = beat(cs)
    first = None
    menu = getattr(global_vars, "menu", None)
    if menu == "examine" and (cs["mode"] == "court" or not place(cs) or cs["bg"]):
        global_vars.menu = menu = None      # what a look said took us on: to court, or a scene
    if b is None:
        # investigating freely: the four things to do, or the list one of them opened
        if menu == "talk":
            topics = talks(cs)
            y = 150
            for n, topic, done in topics:
                left = knots_left(cs, n)
                t = make_button(VIEW_W - 380, y, 340, 44, topic + (f"  (tied in {left} knot{'s' * (left > 1)})" if left
                                                                     else ""), "talk", n, 17 if left else 18)
                t.ticked = done and not left
                t.knotted = left > 0
                first = first or t
                y += 52
            make_button(VIEW_W - 380, y + 10, 340, 40, "Back", "menu", None, 17)
        elif menu == "move":
            y = 150
            for to in place(cs)["go"]:
                t = make_button(VIEW_W - 380, y, 340, 44, case_of(cs)["places"][to]["name"], "go", to, 18)
                first = first or t
                y += 52
            make_button(VIEW_W - 380, y + 10, 340, 40, "Back", "menu", None, 17)
        elif menu == "examine":
            for n, spot, seen in looks(cs):
                s = instance_create(spot["rect"][0], spot["rect"][1], "Spot")
                s.n, s.name, s.seen = n, spot["name"], seen
                s.wide, s.high = spot["rect"][2] - spot["rect"][0], spot["rect"][3] - spot["rect"][1]
            first = make_button(BOX_X2 - 180, LOOK_BOTTOM + 14, 160, 44, "Done looking", "menu", None, 18)
        else:
            x, w = BOX_X1 + 30, 214
            things = [("Examine", "examine"), ("Talk", "talk"), ("Move", "move")]
            for words, m in things:
                t = make_button(x, BOX_Y1 + 70, w, 50, words, "menu", m, 22)
                if m == "talk" and not talks(cs):
                    t.off, t.why = True, "There's nobody here to talk to."
                first = first or t
                x += w + 14
            make_button(x, BOX_Y1 + 70, w, 50, "Court Record", "record", None, 22)
        global_vars.focus = first
        return
    v = b[0]
    if v == "testimony":
        y = BOX_Y1 - 58
        x = VIEW_W - 36 - 4 * 150 - 3 * 10
        for words, act_, arg in (("< Back", "stmt", -1), ("Press", "press", None), ("Present", "record", None),
                                 ("Next >", "stmt", 1)):
            t = make_button(x, y, 150, 46, words, act_, arg, 20)
            t.hot = act_ == "record"
            if act_ == "press":
                first = t
            x += 160
    elif v == "present":
        first = make_button(VIEW_W / 2 - 130, BOX_Y1 - 62, 260, 48, "Present evidence", "record", None, 21)
        first.hot = True
    elif v == "knot":
        first = make_button(VIEW_W / 2 - 280, BOX_Y1 - 62, 260, 48, "Present evidence", "record", None, 21)
        first.hot = True
        make_button(VIEW_W / 2 + 20, BOX_Y1 - 62, 260, 48, "Let it go for now", "let_go", None, 19)
    elif v == "point":
        global_vars.glass = getattr(global_vars, "glass", None) or [VIEW_W / 2, 220]
    elif v == "choose":
        opts = answers(cs)
        y = 210 - len(opts) * 30
        for n, words in enumerate(opts):
            t = make_button(VIEW_W / 2 - 330, y, 660, 50, words, "answer", n, 19)
            first = first or t
            y += 60
    if v in ("say", "get", "testimony", "present", "choose", "knot"):
        x, y, w, h = RECORD_BUTTON
        make_button(x, y, w, h, "Court Record", "record", None, 17)
    global_vars.focus = first


def record_buttons(cs, rec):
    """The Court Record: a button for each piece of evidence, and Present when it's wanted."""
    ev = cs["evidence"]
    cols = 4
    first = None
    for k, e in enumerate(ev):
        x = 60 + (k % cols) * 104
        y = 110 + (k // cols) * 104
        t = make_button(x, y, 92, 92, "", "pick", e, 14)
        t.icon = case_of(cs)["evidence"][e]["icon"]
        t.lit = e == rec["pick"]
        if t.lit:
            first = t
    close = make_button(VIEW_W - 216, VIEW_H - 74, 170, 46, "Close", "close_record", None, 19)
    if can_present(cs) and rec["pick"]:
        p = make_button(VIEW_W - 406, VIEW_H - 74, 180, 46, "Present", "present", rec["pick"], 21)
        p.hot = True
    elif can_combine(cs) and rec["pick"] and len(ev) > 1 and case_of(cs).get("deductions"):
        # a deduction: this piece, then the one it goes with
        if rec.get("combine"):
            c = make_button(VIEW_W - 406, VIEW_H - 74, 180, 46, "Cancel", "pick", rec["pick"], 19)
        else:
            c = make_button(VIEW_W - 446, VIEW_H - 74, 220, 46, "Combine with...", "combine", rec["pick"], 19)
            c.hot = True
    global_vars.focus = first or close
