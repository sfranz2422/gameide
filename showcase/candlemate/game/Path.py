# object: Path
# depth: 1000
# Between matches: the floor's three doors, how the last match went, and what waits behind the
# next door (how hard the dark plays and, at a Warden's, the curse).

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
run = run_now()
if run is None:
    room_goto("Title")
else:
    self.first = make_button(VIEW_W / 2 - 150, 470, 300, 52, f"Enter {CHAMBER_NAMES[chamber(run)]}", "sit", None, 20)
    self.first.hot = True
    make_button(VIEW_W - 118, 10, 106, 34, "Title", "title", None, 14)

# === step
global_vars.t += 1
question_ok(True)
run_controls(getattr(self, "first", None))
if act("go"):
    do_act("sit")

# === draw
t = global_vars.t
draw_sprite("path_art", 0, 0, 0)
run = run_now()
if run is not None:
    for k, ch in enumerate(CHAMBERS):
        x = VIEW_W / 2 + (k - 1) * 200 - 70
        lit = k == run["room"]
        if lit:
            flicker(t, x + 70, 230, 110, "#f0a040", 0.12)
        draw_sprite_ext(f"door_{ch}", 0, x, 140, 0.7, 0.7, 0, "white", 1 if lit else (0.35 if k < run["room"] else 0.6))
    vignette(0.6 + 0.3 * dread_level(run))

# === draw_gui
run = run_now()
t = global_vars.t
if run is not None:
    title(VIEW_W / 2, 24, f"Floor {run['floor']}", GOLD, 40, "center")
    for k, ch in enumerate(CHAMBERS):
        x = VIEW_W / 2 + (k - 1) * 200
        text(x, 330, CHAMBER_NAMES[ch], GOLD if k == run["room"] else DIM, 16, "center", None, TITLE_FONT)
    c = run.get("cleared")
    if c:
        name = CHAMBER_NAMES[c["chamber"]]
        said = {"won": f"{name} is won ({RESULT_WORDS.get(c['why'], c['why'])}). Your nerve steadies.",
                "drawn": f"{name} ends in a draw ({RESULT_WORDS.get(c['why'], c['why'])}). Dread rises.",
                "lost": f"{name} is lost ({RESULT_WORDS.get(c['why'], c['why'])}). Dread rises."}[c["result"]]
        text(VIEW_W / 2, 84, said, GREEN if c["result"] == "won" else (DIM if c["result"] == "drawn" else RED), 17, "center")
    w = warden(run)
    depth, _ = mind_of(run)
    if w:
        draw_sprite_ext(f"warden_{w}", 0, VIEW_W / 2 - 250, 372, 80 / 256, 80 / 256, 0, "white", 1)
        text(VIEW_W / 2 - 158, 376, WARDEN_NAMES[w], RED, 18, "left", None, TITLE_FONT)
        text(VIEW_W / 2 - 158, 404, f"Curse: {WARDEN_CURSES[w]}" if curse(run) else "Curse: none. The Censer of Myrrh wards it off.", INK, 15)
        text(VIEW_W / 2 - 158, 428, f"The Warden looks {depth} move{'s' if depth > 1 else ''} ahead.", DIM, 14)
    elif run.get("omen"):
        omen_block(run, VIEW_W / 2 - 250, 372, 80, 15)
        text(VIEW_W / 2 - 160, 432, f"The dark looks {depth} move{'s' if depth > 1 else ''} ahead.", DIM, 14)
    else:
        text(VIEW_W / 2, 396, f"A game of chess against the dark. You play White, and move first.", INK, 16, "center")
        text(VIEW_W / 2, 420, f"The dark looks {depth} move{'s' if depth > 1 else ''} ahead.", DIM, 14, "center")
    dread_box(run, 14, 400, t)
    gold_line(run, 18, 360)
    trait_row(run, 18, 322)
    k = trait_under(run, 18, 322, mouse_x, mouse_y)
    if k:
        trait_tip(k, 60, 220)
    relic_row(run, VIEW_W - 5 * (SLOT + 4) - 10, 520)
    got = relic_under(run, VIEW_W - 5 * (SLOT + 4) - 10, 520, mouse_x, mouse_y)
    if got:
        relic_tip(run, got[1], mouse_x - 280, 420)
    hosts = host(run)
    if hosts:
        text(VIEW_W / 2, 112, f"On this floor the dark brings {host_words(run)} of its own.", EMBER, 14, "center")
draw_toasts()                   # a new award, told on any screen
