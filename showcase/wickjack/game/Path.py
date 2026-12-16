# object: Path
# depth: 1000
# Between tables: the floor's three doors, how the last table went, and what waits
# behind the next door (its toll and, at a Warden's, the curse).

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
run = run_now()
if run is None:
    room_goto("Title")
else:
    self.first = make_button(VIEW_W / 2 - 150, 470, 300, 52, f"Sit at {CHAMBER_NAMES[chamber(run)]}", "sit", None, 20)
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
        if lit and run.get("omen"):     # the omen hangs on the door ahead
            draw_sprite_ext(f"omen_{run['omen']}", 0, x + 40, 96, 60 / 128, 60 / 128, 0, "white", 0.85 + 0.15 * math.sin(t * 0.08))
    vignette(0.6 + 0.3 * dread_level(run))

# === draw_gui
run = run_now()
t = global_vars.t
if run is not None:
    title(VIEW_W / 2, 24, f"Floor {run['floor']}", GOLD, 40, "center")
    for k, ch in enumerate(CHAMBERS):
        x = VIEW_W / 2 + (k - 1) * 200
        text(x, 330, CHAMBER_NAMES[ch], GOLD if k == run["room"] else DIM, 16, "center", None, TITLE_FONT)
        text(x, 352, f"Toll {toll_of(run['floor'], ch)}", INK if k == run["room"] else DIM, 14, "center")
    c = run.get("cleared")
    if c:
        if c["made"]:
            said = f"{CHAMBER_NAMES[c['chamber']]}'s toll won: {c['won']} gold, and {c['bonus']} more for it."
        else:
            said = f"{CHAMBER_NAMES[c['chamber']]}'s toll was not met. Dread rises."
            if c["taken"]:
                said += f" The Warden took {c['taken']} gold."
        text(VIEW_W / 2, 84, said, GREEN if c["made"] else RED, 17, "center")
    w = warden(run)
    if w:
        draw_sprite_ext(f"warden_{w}", 0, VIEW_W / 2 - 250, 382, 72 / 256, 72 / 256, 0, "white", 1)
        text(VIEW_W / 2 - 166, 386, WARDEN_NAMES[w], RED, 18, "left", None, TITLE_FONT)
        text(VIEW_W / 2 - 166, 414, f"Curse: {WARDEN_CURSES[w]}", INK, 15)
    else:
        text(VIEW_W / 2, 400, f"{hands_at_table(run)} hands to win {toll(run)} gold. Bets {min_bet(run['floor'])} to {max_bet(run['floor'])}.", INK, 16, "center")
        o = run.get("omen")
        if o:
            text(VIEW_W / 2, 418, f"An omen on the door: {OMEN_NAMES[o]}", PURPLE, 16, "center", None, TITLE_FONT)
            words = OMEN_WORDS[o] if omen_now(run) else "The Censer of Myrrh wards it off."
            text(VIEW_W / 2, 442, words, INK if omen_now(run) else GREEN, 14, "center")
    draw_sprite_ext("purse", 0, 18, 16, 36 / 64, 36 / 64, 0, "white", 1)
    text(58, 24, f"{run['purse']}", GOLD, 20)
    dread_box(run, 14, 400, t)
draw_toasts()                   # a new award, told on any screen
