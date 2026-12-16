# object: Duel
# depth: 1000
# Two students in a room playing each other: the board in the middle (turned round for
# Black), both players down the left (their Dread and clock above, yours below), the moves
# down the right. What it shows is the duel script's replay of both players' moves; what you
# do goes through do_act. Questions come only when it isn't your move, or between games.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
global_vars.sel = None
global_vars.drag = None
global_vars.pending = None
global_vars.cursor = sq(4, 1)
self.shown = None           # (game, moves played, colour, result): pieces and buttons follow it
self.buttons = None
if duel_now() is None and in_room():
    global_vars.duel = duel_new()
if duel_now() is None:
    room_goto("Title")

# === step
global_vars.t += 1
d = duel_now()
if d is not None:
    duel_tick(d, opponent())
    g = duel_game(d)
    c = colour(d)
    global_vars.flip = c == -1
    res = duel_result(d)
    now = (d["game"], len(g["san"]), c)
    if now != self.shown:
        snap = self.shown is None or self.shown[0] != d["game"] or self.shown[2] != c
        self.shown = now
        global_vars.sel = global_vars.drag = None
        sync_pieces(snap, g["pos"]["b"])
        if snap:
            global_vars.cursor = sq(4, 1 if c != -1 else 6)     # the keys' box starts by your King's pawn
        if not snap and g["last"]:
            sound_play("deal", volume=0.4)
    # the buttons change with the moment: made afresh when it changes
    moment = (d["game"], res is not None, can_claim(d), d["again"], bool(getattr(global_vars, "pending", None)), c is not None)
    if moment != self.buttons:
        self.buttons = moment
        set_buttons()
    pending = getattr(global_vars, "pending", None)
    track_mouse()
    if my_turn(d) and not pending:
        here = square_at(mouse_x, mouse_y)
        if mouse_check_pressed("left") and here is not None:
            duel_press(d, here, True)
        if mouse_check_released("left") and global_vars.drag is not None:
            if here is not None and here != global_vars.drag:
                duel_try(d, global_vars.drag, here)
            global_vars.drag = None
        for name, (df, dr) in (("left", (-1, 0)), ("right", (1, 0)), ("up", (0, 1)), ("down", (0, -1))):
            if act(name):
                if c == -1:
                    df, dr = -df, -dr           # Black's view is turned round
                cur = global_vars.cursor
                global_vars.cursor = sq(clamp(file_of(cur) + df, 0, 7), clamp(rank_of(cur) + dr, 0, 7))
        if act("ok") or act("go"):
            duel_press(d, global_vars.cursor, False)
        if act("back"):
            global_vars.sel = None
    else:
        global_vars.sel = global_vars.drag = None
        run_controls(getattr(global_vars, "first", None))
        if act("go") and res is not None:
            press(global_vars.first)
        if act("back") and pending:
            do_act("cancel")
    # A question waits for a moment that's not your move (or a game over), board still.
    question_ok((not my_turn(d) and still()) or res is not None)

# === draw
t = global_vars.t
draw_sprite("room_art", 0, 0, 0)
draw_set_alpha(0.55)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
d = duel_now()
if d is not None:
    g = duel_game(d)
    c = colour(d) or 1
    flicker(t, BX + 4 * SQ, BY + 4 * SQ, 330, "#f0a040", 0.05)
    # the board picture's frame is the same turned round; only the squares' places change
    draw_sprite("board", 0, BX - FRAME, BY - FRAME)
    pos = g["pos"]
    def shade(s, colour_, a):
        x, y = square_xy(s)
        draw_set_alpha(a)
        draw_set_color(colour_)
        draw_rect(x, y, x + SQ, y + SQ)
        draw_set_alpha(1)
    if g["last"]:
        for s in g["last"]:
            shade(s, "#e8b85a", 0.22)
    if not g["end"] and in_check(pos, c):
        shade(pos["wk"] if c == 1 else pos["bk"], "#d02a20", 0.45 + 0.15 * math.sin(t * 0.15))
    sel = global_vars.sel
    if sel is not None:
        shade(sel, "#f0d070", 0.35)
        for m in my_moves(d):
            if m[0] == sel:
                x, y = square_xy(m[1])
                draw_set_alpha(0.55)
                draw_set_color("#f0d070")
                if pos["b"][m[1]] != 0:
                    draw_rect(x + 3, y + 3, x + SQ - 3, y + SQ - 3, True)
                    draw_rect(x + 5, y + 5, x + SQ - 5, y + SQ - 5, True)
                else:
                    draw_circle(x + SQ / 2, y + SQ / 2, 9)
                draw_set_alpha(1)
    if duel_fogged(g, c):
        see = duel_sight(g, c)
        for s in SQUARES:
            if s not in see:
                x, y = square_xy(s)
                draw_set_alpha(0.78 + 0.06 * math.sin(t * 0.03 + s * 0.7))
                draw_set_color("#0c0a0c")
                draw_rect(x, y, x + SQ, y + SQ)
        draw_set_alpha(1)
    if keyed() and my_turn(d):
        x, y = square_xy(global_vars.cursor)
        draw_set_color(FOCUS_COLOUR)
        for k in range(3):
            draw_rect(x + k, y + k, x + SQ - k, y + SQ - k, True)
    vignette(0.5 + 0.35 * duel_level(g, c))
    if duel_level(g, c) >= 3:
        haunt_tint({"dread": g["dread"][c]})

# === draw_gui
d = duel_now()
t = global_vars.t
if d is not None:
    g = duel_game(d)
    c = colour(d)
    res = duel_result(d)
    # the left column: them above, you below, each with a candle and a clock
    panel(0, 0, PANEL_W, VIEW_H, 0.9)
    title(18, 14, f"Duel · room {d['room']}", GOLD, 18)
    text(18, 42, f"Game {d['game'] + 1}", DIM, 14)
    if c is not None:
        mine_turn = g["pos"]["turn"] == c and res is None
        for who, y, side, left in ((d["name"] or "Your opponent", 70, -c, their_left(d)), ("You", 316, c, d["left"])):
            title(18, y, who, INK, 17)
            text(18, y + 26, "White" if side == 1 else "Black", DIM, 13)
            ticking = res is None and g["pos"]["turn"] == side
            text(PANEL_W - 18, y, clock_words(left), GOLD if ticking else DIM, 22, "right", None, TITLE_FONT)
            dread_box({"dread": g["dread"][side]}, 14, y + 52, t)
        if opponent() is None and res is None:
            text(18, 278, "Away (a question, or gone). Your clock waits.", "#c0a0a0", 13, "left", PANEL_W - 30)
        whispers({"dread": g["dread"][c], "seed": 7}, t)
    dd = global_vars.drag
    if dd is not None and my_turn(d):
        draw_piece(g["pos"]["b"][dd], mouse_x - SQ / 2, mouse_y - SQ / 2)
    # the right-hand column: whose move, the moves so far
    panel(RIGHT_X - 10, 0, VIEW_W, VIEW_H, 0.9)
    x = RIGHT_X
    if c is None:
        text(x, 82, "Waiting for a second player…", DIM, 15, "left", VIEW_W - x - 12)
    elif res is None:
        if my_turn(d):
            text(x, 82, "Your move." + (" Check!" if in_check(g["pos"], c) else ""), GOLD, 16)
            u = duel_unruly(g, duel_seed(d))
            if u is not None:
                text(x, 106, f"Your {PIECE_WORDS[abs(g['pos']['b'][u])]} on {name_of(u)} won't obey.", "#e07a6a", 13, "left", VIEW_W - x - 12)
        else:
            text(x, 82, f"{d['name'] or 'They'} is thinking…" if opponent() is not None else "Waiting for them…", DIM, 15, "left", VIEW_W - x - 12)
    moves = g["san"]
    first = max(0, (len(moves) + 1) // 2 - 14)
    fog = c is not None and duel_fogged(g, c)
    for i in range(first, (len(moves) + 1) // 2):
        y = 140 + (i - first) * 22
        text(x, y, f"{i + 1}.", DIM, 14)
        for k, dx in ((0, 34), (1, 110)):
            if 2 * i + k < len(moves):
                theirs = (1 if k == 0 else -1) != (c or 1)
                text(x + dx, y, "?" if (fog and theirs) else moves[2 * i + k], "#c09a90" if theirs else INK, 14)
    if c is None:
        panel(BX + 40, BY + 4 * SQ - 80, BX + 8 * SQ - 40, BY + 4 * SQ + 60, 0.94)
        title(BX + 4 * SQ, BY + 4 * SQ - 64, "A duel in the dark", GOLD, 28, "center")
        text(BX + 4 * SQ, BY + 4 * SQ - 20, f"Waiting for someone to join room {d['room']}.", INK, 17, "center")
        text(BX + 4 * SQ, BY + 4 * SQ + 10, "Each of you has a candle of Dread. A clock each: 10 minutes.", DIM, 14, "center")
    elif res is not None:
        r, why = res
        panel(BX + 56, BY + 4 * SQ - 90, BX + 8 * SQ - 56, BY + 4 * SQ + 120, 0.94)
        head = {"won": "Victory", "drawn": "A draw", "lost": "Defeat"}[r]
        title(BX + 4 * SQ, BY + 4 * SQ - 74, head, GREEN if r == "won" else (DIM if r == "drawn" else RED), 34, "center")
        if why == "dread":
            why = "Dread filled you" if r == "lost" else "Dread filled them"
        text(BX + 4 * SQ, BY + 4 * SQ - 26, RESULT_WORDS.get(why, why).capitalize(), INK, 17, "center")
        t_ = d["theirs"] or {}
        if t_.get("again") == d["game"] + 1 and d["again"] != d["game"] + 1:
            text(BX + 4 * SQ, BY + 4 * SQ + 8, f"{d['name'] or 'They'} would play again.", GOLD, 15, "center")
    if getattr(global_vars, "pending", None):
        panel(BX + 4 * SQ - 150, BY + 3.5 * SQ - 70, BX + 4 * SQ + 150, BY + 3.5 * SQ + 84, 0.95)
        text(BX + 4 * SQ, BY + 3.5 * SQ - 60, "Your pawn becomes…", GOLD, 16, "center")
draw_toasts()                   # a new award, told on any screen
