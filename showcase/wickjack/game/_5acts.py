# script: acts
# What every Button and key does. All of it is here, so a click, a tap, Space, a
# key of its own (H S D P Enter) and a pad's button end up in the same place. The rules
# (table script) decide; this applies them, saves, and changes the room.
import random

DEAL_GAP = 9            # steps between cards leaving the shoe

_order = [0]


def make_button(x, y, wide, high, words, act, arg=None, size=16):
    b = instance_create(x, y, "Button")
    b.wide, b.high, b.words, b.act, b.arg, b.size = wide, high, words, act, arg, size
    _order[0] += 1
    b.order = _order[0]
    return b


# ---- the descent, kept

def run_now():
    return getattr(global_vars, "run", None)


def keep():
    """Save the descent as it is now (or forget it once it's over). Its awards are kept
    first, so one earned by the hand that ended it is never lost."""
    run = run_now()
    if run is not None:
        keep_awards(run)
    if run is None or run["stage"] in ("lost", "done"):
        save_delete("run")
    else:
        save_set("run", run)
    if run is not None and run["floor"] > save_get("deepest", 0):
        save_set("deepest", run["floor"])


def load_run():
    run = save_get("run", None)
    if run is not None:
        bring_up_to_date(run)
    global_vars.run = run
    return run


def room_for(run):
    if run is None:
        return "Title"
    if run["stage"] in ("lost", "won", "done"):
        return "End"
    if run.get("broke"):
        return "Broken"
    if run["stage"] == "path":
        return "Path"
    if run["stage"] == "shop":
        return "Peddler"
    if run["stage"] == "camp":
        return "Camp"
    return "Table"


def go_on():
    """To the room that shows where the descent is now."""
    want = room_for(run_now())
    if room_name() != want:
        room_goto(want)


# ---- the cards on the table

def spots(n, centre, y, gap=46):
    """Where each of n overlapping cards sits (top left), the row centred on `centre`."""
    wide = CARD_W + gap * (n - 1)
    return [(centre - wide / 2 + k * gap, y) for k in range(n)]


DEALER_Y, HANDS_Y = 84, 318
RITE_Y = 318            # the rites' buttons, down the left-hand column
TABLE_MIDDLE = (PANEL_W + VIEW_W) / 2


def hand_centres(n):
    if n == 1:
        return [TABLE_MIDDLE]
    if n == 2:
        return [TABLE_MIDDLE - 170, TABLE_MIDDLE + 170]
    return [TABLE_MIDDLE - 250, TABLE_MIDDLE, TABLE_MIDDLE + 250]


def face_down(run, cid):
    """Is this card shown face down? Hidden from you by Dread or a curse, or the dealer's
    hole card while it's still turned over."""
    if cid in run["hidden"]:
        return True
    if run["hole"] and len(run["dealer"]) > 1 and cid == run["dealer"][1]:
        return not sees_hole(run)
    return False


def sees_hole(run):
    """The Crow's Eye, or a Mirroring this hand: the dealer's hole card shows."""
    return has(run, "crows_eye") or run.get("mirror", False)


def sees_next(run):
    """The Raven Quill, or a Mirroring this hand: the shoe's next card shows."""
    return (has(run, "raven_quill") or run.get("mirror", False)) and bool(run["pile"])


def sync_cards():
    """Card instances for exactly the cards on the table, each sliding to its place; new
    ones come from the shoe in the order dealt."""
    run = run_now()
    have = {c.card: c for c in instances("Card") if not c.leaving}
    want = []
    for (x, y), cid in zip(spots(len(run["dealer"]), TABLE_MIDDLE, DEALER_Y), run["dealer"]):
        want.append((cid, x, y))
    for h, centre in zip(run["hands"], hand_centres(len(run["hands"]))):
        for (x, y), cid in zip(spots(len(h["cards"]), centre, HANDS_Y), h["cards"]):
            want.append((cid, x, y))
    new = 0
    for k, (cid, x, y) in enumerate(want):
        c = have.pop(cid, None)
        if c is None:
            c = instance_create(SHOE_X, SHOE_Y, "Card")
            c.card = cid
            c.delay = new * DEAL_GAP
            new += 1
        c.tx, c.ty = x, y
        c.depth = -10 - k
    for c in have.values():
        c.leaving = True
    global_vars.dealing = new * DEAL_GAP + 14       # steps until the last new card has landed


def landed():
    """Every card on the table where it belongs (results wait for this)."""
    return getattr(global_vars, "dealing", 0) <= 0


# ---- acts

def do_act(name, arg=None):
    run = run_now()
    if name == "new":
        global_vars.run = None
        room_goto("Pilgrims")
    elif name == "pilgrim":
        if not pilgrim_open(arg, save_get("awards", [])):
            sound_play("nope", volume=0.5)
            return
        global_vars.run = set_out(new_run(random.randint(1, 10 ** 9)), arg)
        keep()
        room_goto("Path")
    elif name == "awards":
        room_goto("Awards")
    elif name == "continue":
        go_on()
    elif name == "title":
        keep()
        room_goto("Title")
    elif name == "sit":
        sit(run)
        keep()
        go_on()
    elif name == "read":
        read_break(run)
        keep()
        go_on()
    elif name == "home":
        if go_home(run):
            keep()
    elif name == "deep":
        if go_deeper(run):
            keep()
            go_on()
    elif name == "bet":
        if deal(run, arg):
            sound_play("deal", volume=0.5)
            after_move(run)
        else:
            sound_play("nope", volume=0.5)
    elif name in ("hit", "stand", "double", "split", "give_up"):
        if not landed():
            return
        ok = {"hit": hit, "stand": stand, "double": double, "split": split, "give_up": give_up}[name](run)
        if ok:
            if name != "stand":
                sound_play("deal", volume=0.5)
            after_move(run)
        else:
            sound_play("nope", volume=0.5)
    elif name == "rite":
        if not landed() and run["stage"] == "play":
            return
        if use_rite(run, arg):
            sound_play("rite", volume=0.5)
            keep()
            if room_name() == "Table":
                sync_cards()
                set_buttons()
        else:
            sound_play("nope", volume=0.5)
    elif name == "buy":
        if buy(run, arg):
            sound_play("relic", volume=0.5)
            keep()
        else:
            sound_play("nope", volume=0.5)
    elif name == "sell":
        if sell(run, arg):
            sound_play("coin", volume=0.5)
            keep()
    elif name == "reroll":
        if reroll(run):
            sound_play("deal", volume=0.5)
            keep()
        else:
            sound_play("nope", volume=0.5)
    elif name == "leave":
        leave_shop(run)
        keep()
        go_on()
    elif name == "camp":
        if make_camp(run, arg):
            keep()
            go_on()
        else:
            sound_play("nope", volume=0.5)
    elif name == "next":
        if not landed():
            return
        if run.get("broke"):            # read what Dread did first; the table waits
            go_on()
            return
        next_hand(run)
        keep()
        if run["stage"] == "bet":
            sync_cards()
            set_buttons()
        else:
            go_on()


def after_move(run):
    keep()
    sync_cards()
    set_buttons()


# ---- the table's buttons, for each stage

def set_buttons():
    """The buttons the table shows now (made afresh whenever the stage changes)."""
    run = run_now()
    for b in instances("Button"):
        b.destroy()
    global_vars.focus = None
    first = None
    make_button(VIEW_W - 118, 10, 106, 34, "Leave", "title", None, 14)
    y = 500
    if run["stage"] == "bet":
        bets = bets_for(run)
        w = 150
        x = TABLE_MIDDLE - (len(bets) * (w + 14) - 14) / 2
        for b in bets:
            o = make_button(x, y, w, 50, f"Bet {b}", "bet", b, 20)
            o.off = b > run["purse"]
            if b == run["bet"] and not o.off:
                o.hot = True
                first = o
            x += w + 14
        if first is None:
            first = next((o for o in instances("Button") if o.act == "bet" and not o.off), None)
            if first is not None:
                first.hot = True
    elif run["stage"] == "play":
        names = [("Hit", "hit"), ("Stand", "stand"), ("Double", "double"), ("Split", "split")]
        if has(run, "grave_spade"):
            names.append(("Give up", "give_up"))
        w = 140 if len(names) == 4 else 118
        x = TABLE_MIDDLE - (len(names) * (w + 12) - 12) / 2
        for words, act_name in names:
            o = make_button(x, y, w, 50, words, act_name, None, 20)
            if act_name == "hit":
                first = o
            x += w + 12
    elif run["stage"] == "settled":
        words = "Your nerve breaks…" if run.get("broke") else ("Leave the table" if table_over(run) else "Next hand")
        first = make_button(TABLE_MIDDLE - 110, y, 220, 50, words, "next", None, 20)
        first.hot = True
    for i in range(len(run["rites"])):
        make_button(14, RITE_Y + i * 40, PANEL_W - 28, 32, "", "rite", i, 14)
    global_vars.first = first
    refresh_buttons()


def refresh_buttons():
    """Grey out what can't be done right now."""
    run = run_now()
    if run is None:
        return
    for b in instances("Button"):
        if b.act == "rite":
            b.shown = b.arg < len(run["rites"])
            if b.shown:
                b.words = f"Rite of {RITE_INFO[run['rites'][b.arg]][0]}"
                b.off = not rite_ok(run, run["rites"][b.arg])
    if run["stage"] != "play":
        return
    can = {"hit": can_hit(run), "stand": can_hit(run), "double": can_double(run), "split": can_split(run),
           "give_up": can_give_up(run)}
    for b in instances("Button"):
        if b.act in can:
            b.off = not can[b.act]


def keep_awards(run):
    """Awards earned on this descent join those kept across every descent; each new one
    is told (a toast) once."""
    check_held(run)
    kept = save_get("awards", [])
    new = [k for k in run.get("earned", []) if k not in kept]
    if new:
        save_set("awards", kept + new)
        toasts = getattr(global_vars, "toasts", None) or []
        for k in new:
            toasts.append([k, TOAST_STEPS])
        global_vars.toasts = toasts
        sound_play("award", volume=0.5)
