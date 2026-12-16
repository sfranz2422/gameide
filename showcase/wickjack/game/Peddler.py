# object: Peddler
# depth: 1000
# The Peddler's stall, after every table: two relics and two rites for gold out of your
# purse (the gold you bet with), a fresh stock for a price, your relics to sell, then on.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.slots = [f"r{i}" for i in range(SHOP_RELICS)] + [f"g{i}" for i in range(SHOP_RITES)]
self.buy_b = [make_button(WARE_X + i * (WARE_W + WARE_GAP), 336, WARE_W, 34, "", "buy", slot, 14)
              for i, slot in enumerate(self.slots)]
self.sell_b = [make_button(262 + i * 76, 498, 64, 24, "", "sell", i, 11) for i in range(RELIC_SLOTS)]
self.rite_b = [make_button(560, 424 + i * 40, 190, 32, "", "rite", i, 13) for i in range(RITE_SLOTS)]
self.reroll_b = make_button(784, 440, 220, 36, "", "reroll", None, 14)
self.leave_b = make_button(784, 490, 220, 46, "", "leave", None, 17)
self.leave_b.hot = True
lines = ["Coin for comfort, gambler.", "Everything here was someone's luck. Now it could be yours.",
         "The deeper the table, the dearer the light.", "Buy, or move along. The dealer doesn't wait.",
         "Bones, wax, a little luck. What'll it be?"]
run = run_now()
self.line = lines[(run["seed"] + run["floor"] * 3 + run["room"]) % len(lines)]

# === step
global_vars.t += 1
question_ok(True)
run = run_now()
run_controls(self.leave_b)
if act("go"):
    press(self.leave_b)
if run is not None and run["stage"] == "shop":
    for b, slot in zip(self.buy_b, self.slots):
        w = ware(run, slot)
        no = why_not(run, slot)
        b.words = f"Buy · {w[2]} gold" if not no else no
        b.off = bool(no)
    for i, b in enumerate(self.sell_b):
        b.shown = i < len(run["relics"])
        if b.shown:
            b.words = f"Sell {sell_price(run, run['relics'][i])}"
    self.reroll_b.words = f"New stock · {reroll_price(run)} gold"
    self.reroll_b.off = run["purse"] < reroll_price(run)
    self.leave_b.words = "To the camp" if run["after_warden"] else f"On to {CHAMBER_NAMES[chamber(run)]}"
    refresh_buttons()

# === draw
run = run_now()
draw_sprite("shop_art", 0, 0, 0)
if run is not None:
    vignette(0.8 + 0.4 * dread_level(run))

# === draw_gui
run = run_now()
if run is not None and run["stage"] == "shop":
    draw_set_color("#1a120c")
    draw_rect(24, 60, 236, 272)
    draw_sprite_ext("peddler", 0, 27, 63, 206 / 256, 206 / 256, 0, "white", 1)
    draw_set_color("#8a6a3e")
    draw_rect(24, 60, 236, 272, True)
    title(130, 14, "The Peddler", GOLD, 28, "center")
    panel(20, 282, 240, 360, 0.9)
    text(130, 290, f"“{self.line}”", INK, 15, "center", 204)
    panel(20, 372, 240, 456, 0.9)
    draw_sprite_ext("purse", 0, 30, 380, 36 / 64, 36 / 64, 0, "white", 1)
    text(226, 374, str(run["purse"]), GOLD, 30, "right")
    text(34, 422, f"Dread {run['dread']} · {DREAD_LEVELS[dread_level(run)][1]}", dread_colour(run), 15)
    text(34, 470, f"Next: bets {min_bet(run['floor'])} to {max_bet(run['floor'])}", DIM, 14)
    for i, slot in enumerate(self.slots):
        x = WARE_X + i * (WARE_W + WARE_GAP)
        panel(x, 60, x + WARE_W, 328, 0.92)
        w = ware(run, slot)
        text(x + WARE_W / 2, 66, "Relic" if slot[0] == "r" else "Rite", DIM, 12, "center")
        if w is None:
            text(x + WARE_W / 2, 180, "Sold", DIM, 20, "center", None, TITLE_FONT)
            continue
        kind, key, price = w
        if kind == "relic":
            relic_icon(key, x + (WARE_W - 96) / 2, 86, 96)
            name, words, _ = RELIC_INFO[key]
        else:
            draw_sprite_ext(f"rite_{key}", 0, x + (WARE_W - 96) / 2, 86, 96 / 128, 96 / 128, 0, "white", 1)
            name, words = f"Rite of {RITE_INFO[key][0]}", RITE_INFO[key][1]
        text(x + WARE_W / 2, 190, name, GOLD, 15, "center", WARE_W - 16, TITLE_FONT)
        text(x + WARE_W / 2, 236, words, INK, 13, "center", WARE_W - 18)
    panel(252, 384, 770, 566, 0.9)
    text(264, 392, f"Your relics ({len(run['relics'])} of {RELIC_SLOTS})", DIM, 13)
    for i in range(RELIC_SLOTS):
        x, y = 262 + i * 76, 418
        draw_set_color("#0e0a08")
        draw_rect(x, y, x + 64, y + 64)
        draw_set_color("#5a4632")
        draw_rect(x, y, x + 64, y + 64, True)
        if i < len(run["relics"]):
            relic_icon(run["relics"][i], x, y, 64)
    text(560, 392, f"Rites ({len(run['rites'])} of {RITE_SLOTS})", DIM, 13)
    if not run["rites"]:
        text(560, 430, "None", DIM, 13)
    text(784, 392, "Rites for a hand are used at the table.", DIM, 12, "left", 220)
    for i in range(len(run["relics"])):
        x, y = 262 + i * 76, 418
        if (x <= mouse_x <= x + 64 and y <= mouse_y <= y + 64) or (keyed() and getattr(global_vars, "focus", None) is self.sell_b[i]):
            relic_tip(run, run["relics"][i], x, y - 120, f"Sells for {sell_price(run, run['relics'][i])} gold")
    for b in self.rite_b:
        if b.shown and b.arg < len(run["rites"]) and (inside(b, mouse_x, mouse_y) or (keyed() and getattr(global_vars, "focus", None) is b)):
            rite_tip(run["rites"][b.arg], b.x - 40, b.y - 110)
draw_toasts()                   # a new award, told on any screen
