# script: acts
# What every Button and key does. All of it is here, so a click, a tap, Space, Enter and a
# pad's button end up in the same place. The rules (descent script) decide; this applies
# them, saves, and changes the room.
import random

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
        keep_awards(run)            # first, so one earned by the move that ends a descent is kept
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
    return "Board"


def go_on():
    """To the room that shows where the descent is now."""
    want = room_for(run_now())
    if room_name() != want:
        room_goto(want)


# ---- the pieces on the board

def sync_pieces(snap=False, b=None):
    """Piece instances for exactly the pieces on the board. A piece still on its square stays;
    one that's gone from a square slides to the nearest new square a piece of its kind has
    appeared on (so castling and every ordinary move slide); one with nowhere to go fades (taken).
    `snap` puts them all straight in place (a new match, a reload)."""
    if b is None:
        b = position(run_now())["b"]
    have = [o for o in instances("Piece") if not o.leaving]
    standing = {o.s: o for o in have}
    gone = [o for s, o in standing.items() if b[s] != o.p]
    new = [s for s in SQUARES if b[s] != 0 and (s not in standing or standing[s].p != b[s])]
    for s in new:
        same = [o for o in gone if o.p == b[s]]
        if same:
            o = min(same, key=lambda o: abs(file_of(o.s) - file_of(s)) + abs(rank_of(o.s) - rank_of(s)))
            gone.remove(o)
        else:
            # a pawn just promoted: the pawn that left for here becomes the new piece
            pawns = [o for o in gone if abs(o.p) == PAWN and o.p * b[s] > 0 and file_of(o.s) - file_of(s) in (-1, 0, 1)]
            if pawns:
                o = pawns[0]
                gone.remove(o)
                o.p = b[s]
            else:
                x, y = square_xy(s)
                o = instance_create(x, y, "Piece")
                o.p = b[s]
        o.s = s
        o.tx, o.ty = square_xy(s)
    for o in gone:
        o.leaving = True
    if snap:
        for o in instances("Piece"):
            if o.leaving:
                o.destroy()
            else:
                # from its square afresh: a piece left standing keeps the place it had, and when the
                # board has turned round (a duel's next game, colours swapped) that place is the
                # other side's, so pieces were drawn on top of each other
                o.tx, o.ty = square_xy(o.s)
                o.x, o.y = o.tx, o.ty


def still():
    """Every piece where it belongs (questions and the dark's reply wait for this)."""
    return all(abs(o.x - o.tx) < 1 and abs(o.y - o.ty) < 1 for o in instances("Piece") if not o.leaving)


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
    # ---- duels: two students in a room
    elif name == "duel":
        if in_room():
            global_vars.duel = duel_new()
            room_goto("Duel")
    elif name == "dmove":
        d = duel_now()
        if d is not None and duel_move(d, arg):
            sound_play("deal", volume=0.5)
            global_vars.sel = None
            set_buttons()
        else:
            sound_play("nope", volume=0.5)
    elif name == "dyield":
        if duel_yield(duel_now()):
            set_buttons()
    elif name == "dagain":
        if want_again(duel_now()):
            set_buttons()
    elif name == "dclaim":
        if duel_claim(duel_now()):
            set_buttons()
    elif name == "continue":
        go_on()
    elif name == "title":
        keep()
        room_goto("Title")
    elif name == "sit":
        sit(run)
        keep()
        go_on()
    elif name == "move":
        m = move_named_for(run, arg)
        if m is not None and your_move(run, m):
            sound_play("deal", volume=0.5)
            after_move(run)
        else:
            sound_play("nope", volume=0.5)
    elif name == "promote":
        pending = getattr(global_vars, "pending", None)
        global_vars.pending = None
        if pending:
            do_act("dmove" if room_name() == "Duel" else "move", pending + PIECE_LETTERS[arg].lower())
        set_buttons()
    elif name == "cancel":
        global_vars.pending = None
        set_buttons()
    elif name == "yield":
        if you_yield(run):
            keep()
            set_buttons()
    elif name == "on":
        if run["stage"] == "lost":
            go_on()
        elif leave_match(run):
            keep()
            go_on()
    # ---- phase 2: the stall, the camp, rites and relics at the board
    elif name == "buy":
        if buy(run, arg):
            sound_play("coin", volume=0.6)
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
    elif name == "leave":
        if leave_shop(run):
            keep()
            go_on()
    elif name == "camp":
        if make_camp(run, arg):
            sound_play("flame", volume=0.6)
            keep()
            go_on()
        else:
            sound_play("nope", volume=0.5)
    elif name == "rite":
        if use_rite(run, arg):
            sound_play("rite", volume=0.6)
            after_change(run)
        else:
            sound_play("nope", volume=0.5)
    elif name == "candles":
        if use_candles(run):
            sound_play("silence", volume=0.6)
            after_change(run)
    # ---- phase 3: a broken nerve read, the bottom of the dark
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
    elif name == "hint":
        if hint_ready(run):
            global_vars.hint_thought = hint_thought(run)
            keep()
            set_buttons()


def move_named_for(run, name):
    """Your move with this name (e2e4, e7e8n), if you may make it now."""
    for m in your_moves(run):
        if move_name(m) == name:
            return m
    return None


def after_move(run):
    global_vars.hint = None
    keep()
    sync_pieces()
    set_buttons()


def after_change(run):
    """The board changed outside a move (a rite, a take-back): keep it and show it."""
    global_vars.sel = None
    global_vars.hint = None
    keep()
    if room_name() == "Board":
        sync_pieces()
        set_buttons()


# ---- the board's buttons, for each moment

def set_buttons():
    """The buttons the board shows now (made afresh whenever the moment changes)."""
    if room_name() == "Duel":
        return set_duel_buttons()
    run = run_now()
    for b in instances("Button"):
        b.destroy()
    global_vars.focus = None
    first = None
    make_button(VIEW_W - 118, 10, 106, 34, "Title", "title", None, 14)
    pending = getattr(global_vars, "pending", None)
    if run["stage"] == "play" and pending:
        # a pawn reaching the far side: what it becomes (only Knights under the Weeping Choir)
        choices = [KNIGHT] if curse(run) == "choir" else [QUEEN, ROOK, BISHOP, KNIGHT]
        x0 = BX + 4 * SQ - len(choices) * 66 / 2
        for i, q in enumerate(choices):
            o = make_button(x0 + i * 66, BY + 3.5 * SQ - 30, 60, 60, "", "promote", q, 14)
            o.piece = q
            if i == 0:
                first = o
                o.hot = True
        make_button(BX + 4 * SQ - 50, BY + 3.5 * SQ + 40, 100, 30, "Not yet", "cancel", None, 13)
    elif run["stage"] == "play":
        make_button(RIGHT_X, VIEW_H - 54, VIEW_W - RIGHT_X - 12, 38, "Yield the match", "yield", None, 14)
        if has(run, "twin_candles"):
            make_button(RIGHT_X, VIEW_H - 140, VIEW_W - RIGHT_X - 12, 36, "Take back a move", "candles", None, 14)
        if has(run, "raven_quill"):
            make_button(RIGHT_X, VIEW_H - 98, VIEW_W - RIGHT_X - 12, 36, "Ask the Raven Quill", "hint", None, 14)
    if run["stage"] in ("play", "over"):
        for i in range(len(run["rites"])):
            make_button(14, RITE_Y + i * 30, PANEL_W - 28, 26, "", "rite", i, 13)
    # its own `if`, not an `elif`: a won or drawn match is "over" too, and as an elif of the rites'
    # line above it never got here, so a match won by mouse had no way on (Enter still went on).
    if run["stage"] in ("over", "lost"):
        words = "The candle goes out…" if run["stage"] == "lost" else "On, deeper"
        first = make_button(BX + 4 * SQ - 120, BY + 4 * SQ + 50, 240, 50, words, "on", None, 20)
        first.hot = True
    global_vars.first = first


# ---- your hand on the board

def press_square(run, s, by_mouse):
    """A click (or Space) on a square: pick up one of your pieces, or put the one you hold
    down there. With the mouse, picking up also starts a drag."""
    b = position(run)["b"]
    sel = global_vars.sel
    movable = {m[0] for m in your_moves(run)}
    if sel is not None and sel != s and any(m[0] == sel and m[1] == s for m in your_moves(run)):
        try_move(run, sel, s)
        return
    if b[s] > 0 and s in movable:
        global_vars.sel = s
        if by_mouse:
            global_vars.drag = s
        sound_play("tick", volume=0.3)
        return
    if b[s] > 0 and s == unruly(run):
        run["said"] = ["It won't obey you."]
        sound_play("nope", volume=0.5)
    global_vars.sel = None


def try_move(run, s, t):
    """Your piece from s to t: a promotion asks what it becomes first."""
    options = [m for m in your_moves(run) if m[0] == s and m[1] == t]
    if not options:
        if s != t:
            sound_play("nope", volume=0.4)
        return
    global_vars.sel = None
    if any(m[2] for m in options):
        global_vars.pending = name_of(s) + name_of(t)
        set_buttons()
        return
    do_act("move", move_name(options[0]))


# ---- awards, kept across descents

def keep_awards(run):
    """Awards earned on this descent join those kept across every descent; each new one is
    told (a toast) once."""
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


# ---- the duel's buttons and your hand on its board

def set_duel_buttons():
    d = duel_now()
    for b in instances("Button"):
        b.destroy()
    global_vars.focus = None
    first = None
    make_button(VIEW_W - 118, 10, 106, 34, "Title", "title", None, 14)
    pending = getattr(global_vars, "pending", None)
    over = duel_result(d) is not None
    if pending and not over:
        choices = [QUEEN, ROOK, BISHOP, KNIGHT]
        x0 = BX + 4 * SQ - len(choices) * 66 / 2
        for i, q in enumerate(choices):
            o = make_button(x0 + i * 66, BY + 3.5 * SQ - 30, 60, 60, "", "promote", q, 14)
            o.piece = q * (colour(d) or 1)
            if i == 0:
                first = o
                o.hot = True
        make_button(BX + 4 * SQ - 50, BY + 3.5 * SQ + 40, 100, 30, "Not yet", "cancel", None, 13)
    elif over:
        words = "Waiting for them…" if d["again"] == d["game"] + 1 else "Play again"
        first = make_button(BX + 4 * SQ - 120, BY + 4 * SQ + 50, 240, 50, words, "dagain", None, 20)
        first.off = d["again"] == d["game"] + 1
        first.hot = True
    elif colour(d) is not None:
        make_button(RIGHT_X, VIEW_H - 54, VIEW_W - RIGHT_X - 12, 38, "Yield the match", "dyield", None, 14)
        if can_claim(d):
            make_button(RIGHT_X, VIEW_H - 98, VIEW_W - RIGHT_X - 12, 36, "Claim the match", "dclaim", None, 14)
    global_vars.first = first


def duel_press(d, s, by_mouse):
    """A click (or Space) on a square in a duel: as on the board against the dark."""
    b = duel_game(d)["pos"]["b"]
    c = colour(d) or 1
    sel = global_vars.sel
    moves = my_moves(d)
    if sel is not None and sel != s and any(m[0] == sel and m[1] == s for m in moves):
        duel_try(d, sel, s)
        return
    if b[s] * c > 0 and any(m[0] == s for m in moves):
        global_vars.sel = s
        if by_mouse:
            global_vars.drag = s
        sound_play("tick", volume=0.3)
        return
    global_vars.sel = None


def duel_try(d, s, t):
    options = [m for m in my_moves(d) if m[0] == s and m[1] == t]
    if not options:
        if s != t:
            sound_play("nope", volume=0.4)
        return
    global_vars.sel = None
    if any(m[2] for m in options):
        global_vars.pending = name_of(s) + name_of(t)
        set_buttons()
        return
    do_act("dmove", move_name(options[0]))
