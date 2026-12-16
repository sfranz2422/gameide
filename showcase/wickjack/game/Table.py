# object: Table
# depth: 1000
# The blackjack table: the dealer's cards along the top, yours below, the buttons for
# this moment along the bottom, the descent's state down the left. Everything it shows
# is `run`; everything it does goes through do_act.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
global_vars.dealing = 0
self.stage = None
run = run_now()
if run is None:
    room_goto("Title")
else:
    sync_cards()
    for c in instances("Card"):          # a reload: the cards are already down
        c.x, c.y, c.delay = c.tx, c.ty, 0
    global_vars.dealing = 0

# === step
global_vars.t += 1
if global_vars.dealing > 0:
    global_vars.dealing -= 1
run = run_now()
if run is not None:
    if self.stage != run["stage"]:
        self.stage = run["stage"]
        set_buttons()
    refresh_buttons()
    # A question waits for a hand to be over: never mid-hand.
    question_ok(run["stage"] in ("bet", "settled") and landed())
    run_controls(getattr(global_vars, "first", None))
    if act("hit"):
        do_act("hit")
    elif act("stand"):
        do_act("stand")
    elif act("double"):
        do_act("double")
    elif act("split"):
        do_act("split")
    elif act("give_up"):
        do_act("give_up")
    elif act("go"):
        if run["stage"] == "bet":
            do_act("bet", run["bet"] if can_bet(run, run["bet"]) else next((b for b in bets_for(run) if can_bet(run, b)), 0))
        elif run["stage"] == "settled":
            do_act("next")
    if run["stage"] == "settled" and landed() and self.stage == "settled" and not getattr(self, "told", False):
        self.told = True
        sound_play("coin" if (run["last"] or 0) > 0 else ("tick" if run["last"] == 0 else "nope"), volume=0.5)
    if run["stage"] != "settled":
        self.told = False

# === draw
t = global_vars.t
draw_sprite("table", 0, 0, 0)
# The glow of the candle painted in the table's top right corner (its flame is at about
# 926, 55 in the picture). It used to breathe in the middle of the table, over nothing.
flicker(t, 926, 55, 120, "#f0a040", 0.12)
run = run_now()
if run is not None:
    vignette(0.5 + 0.35 * dread_level(run))
    haunt_tint(run)

# === draw_gui
run = run_now()
t = global_vars.t
if run is not None:
    side_panel(run, t)
    whispers(run, t)
    relic_shelf(run)
    # the shoe: its next card face up with the Raven Quill or a Mirroring
    if sees_next(run):
        draw_card(card(run, run["pile"][-1]), SHOE_X, SHOE_Y, False, 1, 0.8, EMBER)
    else:
        draw_card(None, SHOE_X, SHOE_Y, True, 1, 0.8)
    text(SHOE_X + 34, SHOE_Y + 100, f"{len(run['pile'])}", DIM, 13, "center")
    # the dealer
    w = warden(run)
    who = WARDEN_NAMES[w] if w else "The Dealer"
    text(TABLE_MIDDLE, DEALER_Y - 30, who, RED if w else DIM, 17, "center", None, TITLE_FONT)
    if run["dealer"] and landed():
        if run["hole"]:
            up = run["dealer"][0]
            shown = "?" if up in run["hidden"] else str(card_value(card(run, up)["rank"]))
            text(TABLE_MIDDLE, DEALER_Y + CARD_H + 8, f"Shows {shown}", DIM, 16, "center")
        else:
            d, _ = total(run, run["dealer"], mine=False)
            words = "Blackjack" if is_blackjack(run, run["dealer"], mine=False) else (f"{d}: bust" if d > 21 else str(d))
            text(TABLE_MIDDLE, DEALER_Y + CARD_H + 8, words, INK, 18, "center")
    # your hands
    for k, (h, centre) in enumerate(zip(run["hands"], hand_centres(len(run["hands"])))):
        n = len(h["cards"])
        left = centre - (CARD_W + 46 * (n - 1)) / 2
        if run["stage"] == "play" and k == run["at"] and len(run["hands"]) > 1:
            draw_set_alpha(0.25 + 0.1 * math.sin(t * 0.1))
            draw_set_color(GOLD)
            draw_rect(left - 8, HANDS_Y - 8, left + CARD_W + 46 * (n - 1) + 8, HANDS_Y + CARD_H + 8)
            draw_set_alpha(1)
        if landed():
            text(centre, HANDS_Y + CARD_H + 10, hand_words(run, h), INK, 19, "center")
        coin(left - 44, HANDS_Y + 40, 30)
        text(left - 29, HANDS_Y + 74, str(h["bet"]), GOLD, 15, "center")
        if h["end"] and landed():
            words, colour = END_WORDS[h["end"]]
            title(centre, HANDS_Y - 36, words, colour, 22, "center")
    if run["stage"] == "settled" and landed() and run["last"] is not None:
        c = run["last"]
        words = f"+{c} gold" if c > 0 else (f"{c} gold" if c < 0 else "Your bet back")
        text(TABLE_MIDDLE, 238, words, GREEN if c > 0 else (RED if c < 0 else DIM), 20, "center")
        if table_over(run):
            msg = "The toll is won." if run["won"] >= toll(run) else "Your hands here are spent. The toll is not met."
            text(TABLE_MIDDLE, 258, msg, GOLD, 16, "center")
    if run["stage"] == "bet":
        text(TABLE_MIDDLE, 230, "Place your bet.", DIM, 18, "center")
    rite_tips(run)
    key = relic_under(run, mouse_x, mouse_y)
    if key:
        relic_tip(run, key, mouse_x + 12, mouse_y + 16)
    tk = trait_under(run, mouse_x, mouse_y)
    if tk:
        trait_tip(tk, mouse_x + 12, mouse_y + 16)
draw_toasts()                   # a new award, told on any screen
