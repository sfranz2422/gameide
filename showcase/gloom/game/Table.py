# object: Table
# depth: 1000
# A chamber: the altar the cards are played on, the column on the left (where you
# are, the target, the score, the hand being made, plays and throws, gold, the
# Dread candle), the buttons, a hand being scored, and the chamber cleared.

# === create
global_vars.focus = None
global_vars.show = None
global_vars.picked = []
global_vars.hands_open = False
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.play_b = make_button(PANEL_W + 70, 540, 170, 30, "Play hand", "play", None, 15)
self.play_b.hot = True
self.throw_b = make_button(PANEL_W + 252, 540, 130, 30, "Throw", "throw", None, 15)
self.sort_b = make_button(PANEL_W + 394, 540, 130, 30, "Sort: rank", "sort", None, 13)
self.hands_b = make_button(PANEL_W + 536, 540, 110, 30, "Hands", "hands", None, 13)
self.on_b = make_button(VIEW_W / 2 + PANEL_W / 2 - 100, 372, 200, 42, "Onward", "onward", None, 18)
self.on_b.hot = True
self.on_b.shown = False
# the rites you carry, above the pile: pressing one uses it on the picked cards
self.rite_b = []
for i in range(RITE_SLOTS):
    b = make_button(DECK_X - 8, 318 + i * 40, 100, 32, "", "rite", i, 12)
    self.rite_b.append(b)
global_vars.said = None
# a broken nerve's notice, read before going on
# (above the cards in hand: over them, one click both closed it and picked a card)
self.notice_b = make_button(VIEW_W / 2 + PANEL_W / 2 - 110, 340, 220, 42, "Steel yourself", "notice_ok", None, 17)
self.notice_b.hot = True
# the bottom of the dark: go home a winner, or on into the Deep (Onward)
self.surface_b = make_button(VIEW_W / 2 + PANEL_W / 2 - 110, 424, 220, 38, "Return to the surface", "surface", None, 15)
sync_cards()
self.skip_t = 0

# === step
global_vars.t += 1
run = run_now()
show = getattr(global_vars, "show", None)
# Questions only between hands: never while one is being scored.
question_ok(show is None)
if show is not None:
    show_step()
    # Space, Enter or a click hurries a hand being scored along
    if act("ok") or act("play") or mouse_check_pressed("left"):
        self.skip_t += 1
        if self.skip_t >= 1:
            global_vars.show["t"] = max(global_vars.show["t"], global_vars.show["count_at"] + SHOW_COUNT)
else:
    self.skip_t = 0
    run_controls(self.notice_b if run.get("notice") else self.play_b)
    if run["stage"] == "table" and not global_vars.hands_open and not run.get("notice"):
        if act("play"):
            play_picked()
        elif act("throw"):
            throw_picked()
    if global_vars.hands_open and (keyboard_check_pressed("escape") or act("throw")):
        global_vars.hands_open = False
noticing = bool(run.get("notice")) and getattr(global_vars, "show", None) is None
won = run["stage"] == "won" and getattr(global_vars, "show", None) is None and not noticing
in_play = run["stage"] == "table" and getattr(global_vars, "show", None) is None and not noticing
p = picked()
self.play_b.off = not (in_play and can_play(run, p))
self.throw_b.off = not (in_play and can_throw(run, p))
self.play_b.shown = self.throw_b.shown = self.sort_b.shown = not won and not global_vars.hands_open
self.hands_b.shown = not won
self.sort_b.words = "Sort: rank" if run["sort"] == "rank" else "Sort: suit"
self.hands_b.words = "Close" if global_vars.hands_open else "Hands"
self.on_b.shown = won
bottom = won and bool((run.get("cleared") or {}).get("bottom"))
self.on_b.words = "Into the Deep" if bottom else "Onward"
self.surface_b.shown = bottom
self.notice_b.shown = noticing
if noticing:
    self.play_b.shown = self.throw_b.shown = self.sort_b.shown = self.hands_b.shown = False
for i, b in enumerate(self.rite_b):
    b.shown = i < len(run["rites"]) and not global_vars.hands_open
    if b.shown:
        key = run["rites"][i]
        b.words = RITE_INFO[key][0]
        b.off = showing() or not rite_ok(run, key, picked())
if getattr(global_vars, "said", None) is not None:
    global_vars.said[1] -= 1
    if global_vars.said[1] <= 0:
        global_vars.said = None

# === draw
t = global_vars.t
run = run_now()
draw_sprite("table", 0, 0, 0)
# the glow of the candles painted at the table's top right (the left has none)
flicker(t + 40, 928, 104, 200, "#f0a040", 0.05)
vignette(0.6 + 0.5 * dread_level(run))
haunt_tint(run)
whispers(run, t)
# The Warden looks on from the top of the table in their own chamber, right of the relics.
cur = curse(run)
if cur:
    wx = SHELF_X + RELIC_SLOTS * (SLOT + SLOT_GAP) + 16
    draw_set_color("#1a120c")
    draw_rect(wx, 10, wx + 96, 106)
    draw_sprite_ext(f"warden_{cur}", 0, wx + 3, 13, 90 / 256, 90 / 256, 0, "white", 1)
    draw_set_color("#8a2a20")
    draw_rect(wx, 10, wx + 96, 106, True)
    text(wx + 108, 22, WARDEN_NAMES[cur], RED, 18, "left", None, TITLE_FONT)
    text(wx + 108, 50, WARDEN_CURSES[cur], INK, 14, "left", VIEW_W - wx - 120)
# the pile, bottom right
left = len(run["pile"])
for k in range(min(4, max(1, left // 10))):
    draw_card(None, DECK_X - k * 2, DECK_Y - k * 2, True, 1 if left else 0.3)
text(DECK_X + CARD_W / 2, DECK_Y + CARD_H + 8, f"{left} left", DIM, 14, "center")

# === draw_gui
t = global_vars.t
run = run_now()
show = getattr(global_vars, "show", None)
panel(0, 0, PANEL_W, VIEW_H, 0.93)
ch = chamber(run)
title(16, 12, f"Floor {run['floor']}", GOLD, 24)
text(16, 46, CHAMBER_NAMES[ch], INK, 18)
y = 72
cur = curse(run)
if cur:
    text(16, y, WARDEN_NAMES[cur], RED, 16)
    text(16, y + 20, WARDEN_CURSES[cur], DIM, 13, "left", PANEL_W - 28)
    y += 58
elif run.get("omen"):
    text(16, y, f"Omen: {OMEN_NAMES[run['omen']]}", "#b89ad0", 16)
    text(16, y + 20, OMEN_WORDS[run["omen"]], DIM, 13, "left", PANEL_W - 28)
    y += 58
else:
    y += 8
# target and score
panel(10, y, PANEL_W - 10, y + 82, 0.9, "#0e0a08")
text(20, y + 8, "Reach", DIM, 13)
# the Deep's targets run to nine digits: smaller, they stay clear of the label
text(PANEL_W - 20, y + 4, number(target(run)), GOLD, 24 if target(run) < 10 ** 7 else 19, "right")
text(20, y + 44, "Score", DIM, 13)
text(PANEL_W - 20, y + 40, number(shown_score()), INK, 24 if shown_score() < 10 ** 7 else 19, "right")
y += 94
# the hand being made, or being scored
name, light, flame, note = "", None, None, ""
pv = None
if show is not None:
    r = show["result"]
    name = HAND_NAMES[r["hand"]]
    light, flame = shown_sum()
    if r["silenced"]:
        note = r.get("why") or "Silenced"
else:
    pv = preview()
    if pv is not None:
        name, light, flame = HAND_NAMES[pv["hand"]], pv["light"], pv["flame"]
        if pv["silenced"]:
            note = pv["why"] + ": scores nothing"
    elif picked():
        name = "A card is face down"
hk = (show["result"]["hand"] if show is not None else (pv["hand"] if pv is not None else None))
if hk and level_of(run, hk) > 1:
    name += f"  (level {level_of(run, hk)})"
text(PANEL_W / 2, y, name or "Pick up to 5 cards", INK if name else DIM, 16, "center")
draw_set_color("#1d3a5a")
draw_rect(16, y + 26, PANEL_W / 2 - 14, y + 64)
draw_set_color("#7a2418")
draw_rect(PANEL_W / 2 + 14, y + 26, PANEL_W - 16, y + 64)
text(PANEL_W / 4 + 1, y + 32, "-" if light is None else number(light), INK, 22, "center")
text(PANEL_W / 2, y + 32, "×", GOLD, 22, "center")
text(PANEL_W * 3 / 4 - 1, y + 32, "-" if flame is None else flame_words(flame), INK, 22, "center")
text(PANEL_W / 4 + 1, y + 66, "Light", DIM, 12, "center")
text(PANEL_W * 3 / 4 - 1, y + 66, "Flame", DIM, 12, "center")
if note:
    text(PANEL_W / 2, y + 84, note, RED, 13, "center")
y += 106
# plays, throws, gold
text(20, y, "Hands", DIM, 13)
text(20, y + 16, str(run["plays"]), "#8fb3e0", 26)
text(PANEL_W / 2 - 20, y, "Throws", DIM, 13)
text(PANEL_W / 2 - 20, y + 16, str(run["discards"]), "#e08a6a", 26)
text(PANEL_W - 20, y, "Gold", DIM, 13, "right")
text(PANEL_W - 20, y + 16, str(run["gold"]), GOLD, 26, "right")
# Dread
dread_candle(run, 14, VIEW_H - 152, t)
lvl = dread_level(run)
text(90, VIEW_H - 136, "Dread", DIM, 13)
text(90, VIEW_H - 118, f"{run['dread']} · {DREAD_LEVELS[lvl][1]}", dread_colour(run), 18)
text(90, VIEW_H - 92, DREAD_LEVELS[lvl][2], DIM, 12, "left", PANEL_W - 100)

# A hand being scored: its name over the cards, each card's Light rising off it.
if show is not None:
    r = show["result"]
    cx = (PANEL_W + DECK_X) / 2
    title(cx, PLAY_Y - 54, HAND_NAMES[r["hand"]], GOLD, 26, "center")
    for k, (what, which, l, f, x) in enumerate(r["steps"]):
        at = SHOW_MOVE + k * SHOW_EACH
        if show["t"] >= at:
            rise = min(26, (show["t"] - at) * 2)
            a = 1 if show["t"] - at < 40 else max(0, 1 - (show["t"] - at - 40) / 20)
            colour = "#8fc0f0" if (l and not f and x == 1) else ("#f09070" if (f or x != 1) else DIM)
            draw_set_alpha(a)
            if what == "card":
                c = next((o for o in instances("Card") if o.card == which and not o.in_hand), None)
                if c is not None:
                    text(c.x + CARD_W / 2, PLAY_Y - 6 - rise, step_words(l, f, x), colour, 18, "center")
            else:
                i = relic_keys(run).index(which) if which in relic_keys(run) else 0
                sx, sy = shelf_xy(i)
                text(sx + SLOT / 2, sy + SLOT + 6 + rise, step_words(l, f, x), colour, 16, "center")
            draw_set_alpha(1)
    if show["t"] >= show["count_at"]:
        words = "Silenced" if r["silenced"] else number(r["total"])
        k = min(1, (show["t"] - show["count_at"]) / 10)
        title(cx, PLAY_Y + CARD_H + 18, words, RED if r["silenced"] else EMBER, round(20 + 18 * k), "center")

# The chamber cleared.
if run["stage"] == "won" and show is None:
    cl = run["cleared"] or {"gold": 0, "spare": 0, "dread": 0}
    x1, x2 = PANEL_W + 140, VIEW_W - 120
    panel(x1, 150, x2, 476 if cl.get("bottom") else 430, 0.95)
    mid = (x1 + x2) / 2
    if cl.get("bottom"):
        title(mid, 170, "The bottom of the dark", GOLD, 28, "center")
    else:
        title(mid, 170, f"{CHAMBER_NAMES[chamber(run)]} is cleared", GOLD, 28, "center")
    text(mid, 220, f"Scored {number(run['score'])} of {number(target(run))}", INK, 18, "center")
    text(mid, 252, f"+{cl['gold']} gold" + (f"   ({cl['spare']} hand{'s' if cl['spare'] != 1 else ''} to spare)" if cl["spare"] else "")
         + (f"   (+{cl['interest']} for gold held)" if cl.get("interest") else ""), GOLD, 18, "center")
    d = cl["dread"]
    if d < 0:
        dw, dc = f"Dread eases by {-d}", "#8fc0a0"
    elif d > 0:
        dw, dc = f"Dread rises by {d}" + (": won on your last hand" if cl["spare"] == 0 else ""), RED
    else:
        dw, dc = "Dread holds", DIM
    text(mid, 284, dw, dc, 17, "center")
    nxt = "The Peddler waits, then the camp and the stairs down" if run["room"] == len(CHAMBERS) - 1 \
        else f"The Peddler waits, then {CHAMBER_NAMES[CHAMBERS[run['room'] + 1]]}"
    if cl.get("bottom"):
        nxt = "The Lightless One is beaten. Go home a winner, or deeper still."
    text(mid, 330, nxt, DIM, 15, "center")

# Every hand, best first, with its Light and Flame.
if global_vars.hands_open and show is None:
    x1, x2 = PANEL_W + 60, VIEW_W - 60
    panel(x1, 30, x2, 520, 0.97)
    title((x1 + x2) / 2, 44, "Hands", GOLD, 26, "center")
    for i, (k, nm, _, _) in enumerate(HANDS):
        yy = 96 + i * 40
        l, f = hand_at(run, k)
        text(x1 + 30, yy, nm, INK, 18)
        if level_of(run, k) > 1:
            text(x1 + 230, yy + 2, f"level {level_of(run, k)}", GOLD, 14)
        text(x2 - 200, yy, f"{l}", "#8fc0f0", 18, "right")
        text(x2 - 160, yy, "×", GOLD, 18, "center")
        text(x2 - 120, yy, f"{f}", "#f09070", 18, "left")
        if k in run["used"] and curse(run) == "choir":
            text(x2 - 30, yy + 2, "sung", RED, 14, "right")
    text((x1 + x2) / 2, 494, "A card's Light: its number; Knave, Queen, King 10; Ace 11. Only the cards in the hand score.", DIM, 13, "center")

# Your relics along the top; what one does when the pointer is on it, or on a rite.
pop, pop_t = None, 0
if show is not None:
    for k, st in enumerate(show["result"]["steps"]):
        dt = show["t"] - (SHOW_MOVE + k * SHOW_EACH)
        if st[0] == "relic" and 0 <= dt < 12:
            pop, pop_t = st[1], 12 - dt
relic_shelf(run, pop, pop_t)
if show is None and not global_vars.hands_open:
    over = relic_under(run, mouse_x, mouse_y)
    if over:
        relic_tip(over, mouse_x + 14, mouse_y + 14)
    for b in self.rite_b:
        if not b.shown or b.arg >= len(run["rites"]):
            continue        # used just now: the button hides next step
        if inside(b, mouse_x, mouse_y):
            rite_tip(run["rites"][b.arg], b.x - 280, b.y - 20)
        elif keyed() and getattr(global_vars, "focus", None) is b:
            rite_tip(run["rites"][b.arg], b.x - 280, b.y - 20)
if getattr(global_vars, "said", None) is not None:
    text((PANEL_W + DECK_X) / 2, 380, global_vars.said[0], EMBER, 17, "center")

# A broken nerve: what it left you with.
if run.get("notice") and show is None:
    nt = run["notice"]
    x1, x2 = PANEL_W + 140, VIEW_W - 120
    mid = (x1 + x2) / 2
    panel(x1, 84, x2, 396, 0.96, "#160a0a", "#8a2a20")
    title(mid, 98, "Your nerve breaks", RED, 30, "center")
    if nt["key"]:
        name, words = TRAIT_INFO[nt["key"]]
        draw_sprite_ext(f"trait_{nt['key']}", 0, mid - 36, 140, 72 / 128, 72 / 128, 0, "white", 1)
        good = nt["kind"] == "resolve"
        text(mid, 218, ("Resolve! " if good else "A Scar: ") + name, "#8fc0a0" if good else RED, 22, "center")
        text(mid, 250, words + " For the rest of the descent.", INK, 16, "center", x2 - x1 - 40)
    text(mid, 290, f"Dread falls back to {run['dread']}." + ("" if nt["kind"] == "resolve" else
         " Break again while Scarred and the candle goes out."), DIM, 14, "center", x2 - x1 - 40)
draw_toasts()
