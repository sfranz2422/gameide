# script: acts
# What every Button does, and what picking a card does. All of it is here, so a
# click, a tap, Space and a pad's A end up in the same place. The rules (cards
# script) decide; this applies them, saves, and starts what the screen shows.
#
# The rules apply a hand at once; the Table then shows it being scored (`show`),
# and only the screen waits for that. A reload mid-show finds the hand already played.
import random

SHOW_MOVE = 18          # steps for played cards to rise to the middle
SHOW_EACH = 16          # steps between scoring cards
SHOW_FLAME = 22         # steps from the last card to the Flame
SHOW_COUNT = 34         # steps the total takes to count into the score
SHOW_REST = 26          # steps it rests before the cards go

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
    """Save the descent as it is now (or forget it once it's over)."""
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


# ---- the hand on the table

def hand_spot(i, n):
    """Where the i-th of n cards in hand sits (top left)."""
    left, right = PANEL_W + 24, DECK_X - 24
    gap = min(CARD_W + 10, (right - left - CARD_W) / max(1, n - 1))
    wide = CARD_W + gap * (n - 1)
    x0 = (left + right) / 2 - wide / 2
    return x0 + i * gap, HAND_Y, gap


def cards_on_table():
    return [c for c in instances("Card")]


def sync_cards():
    """Card instances for exactly the hand, each sliding to its place; new ones come
    from the pile."""
    run = run_now()
    have = {c.card: c for c in cards_on_table() if c.in_hand}
    n = len(run["hand"])
    for i, cid in enumerate(run["hand"]):
        x, y, gap = hand_spot(i, n)
        c = have.pop(cid, None)
        if c is None:
            c = instance_create(DECK_X, DECK_Y, "Card")
            c.card = cid
            c.delay = i * 3
        c.tx, c.ty = x, y
        c.wide = min(CARD_W, gap) if i < n - 1 else CARD_W
        c.depth = -10 - i
        c.in_hand = True
    for c in have.values():
        c.destroy()
    global_vars.picked = [i for i in getattr(global_vars, "picked", []) if i in run["hand"]]


def picked():
    return getattr(global_vars, "picked", [])


def pick(cid):
    """Pick a card for the next hand, or put it back. At most PLAY_MOST."""
    if showing():
        return
    p = picked()
    if cid in p:
        p.remove(cid)
        sound_play("tick", volume=0.4)
    elif len(p) < PLAY_MOST:
        p.append(cid)
        sound_play("tick", volume=0.5)
    else:
        sound_play("nope", volume=0.5)
    global_vars.picked = p


def showing():
    return getattr(global_vars, "show", None) is not None


def preview():
    """What the picked cards would make, or None (nothing picked, or a face-down card
    among them: you don't know what it is)."""
    run = run_now()
    p = picked()
    if not p or any(i in run["hidden"] for i in p):
        return None
    return score_hand(run, p)


def play_picked():
    run = run_now()
    ids = list(picked())
    if showing() or not can_play(run, ids):
        sound_play("nope", volume=0.5)
        return
    old = run["score"]
    # the order played is the order on the table, left to right
    ids.sort(key=lambda i: run["hand"].index(i))
    result = play(run, ids)
    global_vars.picked = []
    keep()
    n = len(ids)
    for k, cid in enumerate(ids):
        c = next((o for o in cards_on_table() if o.card == cid and o.in_hand), None)
        if c is not None:
            c.in_hand = False
            c.tx = (PANEL_W + DECK_X) / 2 - (n * (CARD_W + 12) - 12) / 2 + k * (CARD_W + 12)
            c.ty = PLAY_Y
            c.depth = -200 - k
    scoring = len(result["steps"])
    flame_at = SHOW_MOVE + scoring * SHOW_EACH + SHOW_FLAME
    global_vars.show = {"result": result, "t": 0, "old": old, "flame_at": flame_at,
                        "count_at": flame_at + 20, "end": flame_at + 20 + SHOW_COUNT + SHOW_REST}
    sound_play("deal", volume=0.5)


def throw_picked():
    run = run_now()
    ids = list(picked())
    if showing() or not throw(run, ids):
        sound_play("nope", volume=0.5)
        return
    global_vars.picked = []
    keep()
    for c in cards_on_table():
        if c.card in ids and c.in_hand:
            c.in_hand = False
            c.leaving = True
            c.tx, c.ty = VIEW_W + 60, HAND_Y + 40
    sound_play("throw", volume=0.5)
    sync_cards()
    after_move()


def after_move():
    """A throw can end a descent (the Pale Lantern's Dread)."""
    if run_now()["stage"] in ("lost", "done"):
        global_vars.show = None
        room_goto("End")


def show_step():
    """One step of a hand being scored. The rules have already applied it."""
    s = global_vars.show
    s["t"] += 1
    t = s["t"]
    steps = s["result"]["steps"]
    for k, st in enumerate(steps):
        if t == SHOW_MOVE + k * SHOW_EACH:
            if st[0] == "card":
                for c in cards_on_table():
                    if c.card == st[1] and not c.in_hand:
                        c.pop = 12
            sound_play(f"chime{min(k, 4)}" if st[0] == "card" else "relic", volume=0.35)
    if t == s["flame_at"]:
        sound_play("flame", volume=0.5)
    if t == s["count_at"]:
        sound_play("silence" if s["result"]["silenced"] else "tally", volume=0.5)
    if t >= s["end"]:
        finish_show()


def shown_sum():
    """The Light and Flame as the panel shows them while a hand is scored: the hand's own,
    with each step added as it's reached."""
    s = global_vars.show
    r = s["result"]
    light, flame = hand_at(run_now(), r["hand"])
    for k, (_, _, l, f, x) in enumerate(r["steps"]):
        if s["t"] >= SHOW_MOVE + k * SHOW_EACH:
            light += l
            flame = (flame + f) * x
    return light, round(flame, 2)


def step_words(l, f, x):
    """A step as the words that rise off its card or relic: +20, +4 Flame, ×1.5."""
    out = []
    if l:
        out.append(f"+{number(l)}")
    if f:
        out.append(f"+{flame_words(f)} Flame")
    if x != 1:
        out.append(f"×{flame_words(x)}")
    return "  ".join(out) or "+0"


def flame_words(f):
    return str(int(f)) if f == int(f) else f"{f:g}"


def shown_score():
    """The score as the panel shows it: counting up while a hand is being scored."""
    run = run_now()
    s = getattr(global_vars, "show", None)
    if s is None:
        return run["score"]
    k = clamp((s["t"] - s["count_at"]) / SHOW_COUNT, 0, 1)
    return s["old"] + round(s["result"]["total"] * k)


def finish_show():
    global_vars.show = None
    for c in cards_on_table():
        if not c.in_hand:
            c.leaving = True
            c.tx, c.ty = c.x, -CARD_H - 20
    run = run_now()
    if run["stage"] == "lost":
        room_goto("End")
    elif run["stage"] == "won":
        sound_play("won", volume=0.6)
    else:
        sync_cards()


# ---- what the buttons do

def do_act(name, arg=None):
    run = run_now()
    if name == "play":
        play_picked()
    elif name == "throw":
        throw_picked()
    elif name == "sort":
        set_sort(run, "suit" if run["sort"] == "rank" else "rank")
        keep()
        sync_cards()
    elif name == "hands":
        global_vars.hands_open = not getattr(global_vars, "hands_open", False)
    elif name == "enter":
        start_chamber(run)
        keep()
        room_goto("Table" if run["stage"] == "table" else "End")
    elif name == "onward":
        open_shop(run)
        keep()
        room_goto("Peddler" if run["stage"] == "shop" else "End")
    elif name == "buy":
        if buy(run, arg):
            sound_play("coin", volume=0.6)
            keep()
        else:
            sound_play("nope", volume=0.5)
    elif name == "sell":
        if sell(run, arg):
            sound_play("coin", volume=0.6)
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
        to_stage()
    elif name == "camp":
        make_camp(run, arg)
        sound_play("won", volume=0.4)
        keep()
        to_stage()
    elif name == "rite":
        use_rite_picked(arg)
    elif name == "notice_ok":
        run["notice"] = None
        keep()
    elif name == "surface":
        # the bottom of the dark reached: go home a winner (the descent is over)
        run["stage"] = "done"
        run["why"] = "surface"
        keep()
        room_goto("End")
    elif name == "new":
        room_goto("Pilgrims")
    elif name == "pilgrim":
        if not pilgrim_open(arg, save_get("awards", [])):
            sound_play("nope", volume=0.5)
            return
        global_vars.run = new_run(random.randint(1, 10 ** 9), arg)
        keep()
        room_goto("Path")
    elif name == "awards":
        room_goto("Awards")
    elif name == "continue":
        if load_run() is not None:
            to_stage()
    elif name == "title":
        keep()
        room_goto("Title")


def to_stage():
    """The room for where the descent is."""
    room_goto({"table": "Table", "won": "Table", "shop": "Peddler", "camp": "Camp", "lost": "End", "done": "End"}.get(run_now()["stage"], "Path"))


def use_rite_picked(i):
    """A rite used on the picked cards (or on none). At the table, the cards it changed
    redraw from the descent; a burnt card leaves the hand."""
    run = run_now()
    ids = list(picked()) if run["stage"] == "table" else []
    if showing() or not use_rite(run, i, ids):
        sound_play("nope", volume=0.5)
        global_vars.said = ["Pick the cards for it first" if run["stage"] == "table" else "Use it at the table", 120]
        return
    sound_play("rite", volume=0.6)
    global_vars.picked = []
    keep()
    if room_name() == "Table":
        for c in cards_on_table():
            if c.in_hand and card(run, c.card).get("gone"):
                c.in_hand = False
                c.leaving = True
                c.tx, c.ty = c.x, c.y - 120
            elif c.card in ids:
                c.pop = 12
        sync_cards()
        after_move()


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
            toasts.append([k, 200])
        global_vars.toasts = toasts
        sound_play("award", volume=0.5)
