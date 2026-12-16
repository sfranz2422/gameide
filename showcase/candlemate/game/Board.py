# object: Board
# depth: 1000
# A match: the board in the middle, the descent down the left, the moves down the right.
# You move by clicking a piece and then its square, by dragging it, or with the keys (arrows
# move the box, Space picks up and puts down). The dark's move is a thought run a few chunks a
# step (mind script), so the game never stops while it thinks. Everything it shows is `run`;
# everything it does goes through do_act.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
global_vars.sel = None
global_vars.drag = None
global_vars.pending = None
global_vars.cursor = sq(4, 1)
self.thought = None         # the dark's thought in progress (a generator), and its move once done
self.chosen = None
self.waited = 0
self.stage = None
run = run_now()
if run is None:
    room_goto("Title")
else:
    sync_pieces(True)
    set_buttons()

# === step
global_vars.t += 1
run = run_now()
if run is not None:
    if self.stage != run["stage"]:
        self.stage = run["stage"]
        set_buttons()
    pending = getattr(global_vars, "pending", None)
    track_mouse()
    # ---- the dark's turn: think a little each step, and move once the pieces are still
    if run["stage"] == "play" and not yours(run):
        global_vars.sel = global_vars.drag = None
        if self.thought is None and self.chosen is None:
            if the_dark_yields(run):
                keep()
                sound_play("won", volume=0.6)
            else:
                self.thought, self.waited = dark_thought(run), 0
        if self.thought is not None:
            try:
                for _ in range(THINK_STEPS):
                    next(self.thought)
            except StopIteration as done:
                self.chosen, self.thought = done.value, None
        self.waited += 1
        if self.chosen is not None and self.waited >= THINK_LEAST and still():
            took = position(run)["b"][self.chosen[1]] != 0
            play(run, self.chosen)
            self.chosen = None
            keep()
            sync_pieces()
            sound_play("throw" if took else "deal", volume=0.5)
    # ---- your turn
    elif run["stage"] == "play" and not pending:
        here = square_at(mouse_x, mouse_y)
        if mouse_check_pressed("left") and here is not None:
            press_square(run, here, True)
        if mouse_check_released("left") and global_vars.drag is not None:
            if here is not None and here != global_vars.drag:
                try_move(run, global_vars.drag, here)
            global_vars.drag = None
        for name, (df, dr) in (("left", (-1, 0)), ("right", (1, 0)), ("up", (0, 1)), ("down", (0, -1))):
            if act(name):
                c = global_vars.cursor
                f, r = clamp(file_of(c) + df, 0, 7), clamp(rank_of(c) + dr, 0, 7)
                global_vars.cursor = sq(f, r)
        if act("ok") or act("go"):
            press_square(run, global_vars.cursor, False)
        if act("back"):
            global_vars.sel = None
    else:
        run_controls(getattr(global_vars, "first", None))
        if act("go") and run["stage"] in ("over", "lost"):
            do_act("on")
        if act("back") and pending:
            do_act("cancel")
    # A question waits for your move to be yours and the board still: never mid-move, never
    # while the dark thinks or a piece is in your hand.
    question_ok((yours(run) and still() and global_vars.drag is None and not pending) or run["stage"] != "play")

# === draw
t = global_vars.t
draw_sprite("room_art", 0, 0, 0)
draw_set_alpha(0.55)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
run = run_now()
if run is not None:
    flicker(t, BX + 4 * SQ, BY + 4 * SQ, 330, "#f0a040", 0.05)
    draw_sprite("board", 0, BX - FRAME, BY - FRAME)
    pos = position(run)
    def shade(s, colour, a):
        x, y = square_xy(s)
        draw_set_alpha(a)
        draw_set_color(colour)
        draw_rect(x, y, x + SQ, y + SQ)
        draw_set_alpha(1)
    if run["last"]:
        for s in run["last"]:
            shade(s, "#e8b85a", 0.22)
    if run["stage"] == "play" and in_check(pos, 1):
        shade(pos["wk"], "#d02a20", 0.45 + 0.15 * math.sin(t * 0.15))
    sel = global_vars.sel
    if sel is not None:
        shade(sel, "#f0d070", 0.35)
        for m in your_moves(run):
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
    # the fog: squares you can't see, dark and drifting
    if fogged(run):
        see = seen(run)
        for s in SQUARES:
            if s not in see:
                x, y = square_xy(s)
                draw_set_alpha(0.78 + 0.06 * math.sin(t * 0.03 + s * 0.7))
                draw_set_color("#0c0a0c")
                draw_rect(x, y, x + SQ, y + SQ)
        draw_set_alpha(1)
    if keyed() and run["stage"] == "play":
        x, y = square_xy(global_vars.cursor)
        draw_set_color(FOCUS_COLOUR)
        for k in range(3):
            draw_rect(x + k, y + k, x + SQ - k, y + SQ - k, True)
    vignette(0.5 + 0.35 * dread_level(run))
    haunt_tint(run)

# === draw_gui
run = run_now()
t = global_vars.t
if run is not None:
    side_panel(run, t)
    whispers(run, t)
    d = global_vars.drag
    if d is not None and run["stage"] == "play":
        draw_piece(position(run)["b"][d], mouse_x - SQ / 2, mouse_y - SQ / 2)
    # the right-hand column: whose move, what happened, the moves so far
    panel(RIGHT_X - 10, 0, VIEW_W, VIEW_H, 0.9)
    x = RIGHT_X
    w = warden(run)
    title(x, 54, WARDEN_NAMES[w] if w else "The Dark", RED if w else DIM, 16)
    if run["stage"] == "play":
        if yours(run):
            words = "Your move." + (" Check!" if in_check(position(run), 1) else "")
        else:
            words = "The dark is thinking…"
        text(x, 82, words, GOLD if yours(run) else DIM, 16)
        u = unruly(run)
        if u is not None:
            text(x, 106, f"Your {PIECE_WORDS[abs(position(run)['b'][u])]} on {name_of(u)} won't obey.", "#e07a6a", 13, "left", VIEW_W - x - 12)
    for k, s in enumerate(run["said"]):
        text(x, 140 + 20 * k, s, EMBER, 14)
    moves = run["moves"]
    first = max(0, (len(moves) + 1) // 2 - 14)
    for i in range(first, (len(moves) + 1) // 2):
        y = 176 + (i - first) * 22
        text(x, y, f"{i + 1}.", DIM, 14)
        text(x + 34, y, moves[2 * i], INK, 14)
        if 2 * i + 1 < len(moves):
            shown = moves[2 * i + 1] if not fogged(run) else "?"
            text(x + 110, y, shown, "#c09a90", 14)
    if run["stage"] in ("over", "lost"):
        panel(BX + 56, BY + 4 * SQ - 90, BX + 8 * SQ - 56, BY + 4 * SQ + 120, 0.94)
        r = run["result"]
        head = {"won": "Victory", "drawn": "A draw", "lost": "Defeat"}.get(r, "Defeat")
        title(BX + 4 * SQ, BY + 4 * SQ - 74, head, GREEN if r == "won" else (DIM if r == "drawn" else RED), 34, "center")
        text(BX + 4 * SQ, BY + 4 * SQ - 26, RESULT_WORDS.get(run["why"], run["why"]).capitalize(), INK, 17, "center")
        if run["stage"] == "lost":
            text(BX + 4 * SQ, BY + 4 * SQ + 4, "Dread has filled you.", RED, 15, "center")
    if getattr(global_vars, "pending", None):
        panel(BX + 4 * SQ - 150, BY + 3.5 * SQ - 70, BX + 4 * SQ + 150, BY + 3.5 * SQ + 84, 0.95)
        text(BX + 4 * SQ, BY + 3.5 * SQ - 60, "Your pawn becomes…", GOLD, 16, "center")
