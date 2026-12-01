# object: Peddler
# depth: 1000
# The Peddler's stall, after every chamber won: two relics and two goods (tomes and
# rites) for gold, a fresh stock for a price, your relics to sell, then on.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.slots = [f"r{i}" for i in range(SHOP_RELICS)] + [f"g{i}" for i in range(SHOP_GOODS)]
self.buy_b = []
for i, slot in enumerate(self.slots):
    b = make_button(WARE_X + i * (WARE_W + WARE_GAP), 336, WARE_W, 34, "", "buy", slot, 14)
    self.buy_b.append(b)
self.sell_b = []
for i in range(RELIC_SLOTS):
    b = make_button(262 + i * 76, 498, 64, 24, "", "sell", i, 11)
    self.sell_b.append(b)
self.reroll_b = make_button(784, 440, 220, 36, "", "reroll", None, 14)
self.leave_b = make_button(784, 490, 220, 46, "", "leave", None, 17)
self.leave_b.hot = True
self.rite_b = []
for i in range(RITE_SLOTS):
    self.rite_b.append(make_button(650, 432 + i * 40, 110, 32, "", "rite", i, 12))
lines = ["Coin for comfort, pilgrim.", "Everything here was someone's. Now it could be yours.",
         "The deeper you go, the dearer the light.", "Buy, or move along. The dark doesn't wait.",
         "Bones, wax, a little luck. What'll it be?"]
run = run_now()
self.line = lines[(run["seed"] + run["floor"] * 3 + run["room"]) % len(lines)]
global_vars.said = None

# === step
global_vars.t += 1
question_ok(True)
run = run_now()
run_controls(self.leave_b)
for b, slot in zip(self.buy_b, self.slots):
    w = ware(run, slot) if run["shop"] else None
    no = why_not(run, slot) if run["shop"] else "Sold"
    b.words = f"Buy · {w[2]} gold" if not no else no
    b.off = bool(no)
    b.shown = run["shop"] is not None
for i, b in enumerate(self.sell_b):
    b.shown = i < len(run["relics"])
    if b.shown:
        b.words = f"Sell {sell_price(run['relics'][i]['key'])}"
if run["shop"]:
    self.reroll_b.words = f"New stock · {reroll_price(run)} gold"
    self.reroll_b.off = run["gold"] < reroll_price(run)
self.leave_b.words = "To the camp" if chamber(run) == "warden" else f"On to {CHAMBER_NAMES[CHAMBERS[run['room'] + 1]]}"
for i, b in enumerate(self.rite_b):
    b.shown = i < len(run["rites"])
    if b.shown:
        key = run["rites"][i]
        b.words = RITE_INFO[key][0]
        b.off = not rite_ok(run, key, [])
if getattr(global_vars, "said", None) is not None:
    global_vars.said[1] -= 1
    if global_vars.said[1] <= 0:
        global_vars.said = None

# === draw
t = global_vars.t
run = run_now()
draw_sprite("shop_art", 0, 0, 0)
vignette(0.8 + 0.4 * dread_level(run))

# === draw_gui
t = global_vars.t
run = run_now()
# the Peddler and what they say
draw_set_color("#1a120c")
draw_rect(24, 60, 236, 272)
draw_sprite_ext("peddler", 0, 27, 63, 206 / 256, 206 / 256, 0, "white", 1)
draw_set_color("#8a6a3e")
draw_rect(24, 60, 236, 272, True)
title(130, 14, "The Peddler", GOLD, 28, "center")
panel(20, 282, 240, 360, 0.9)
text(130, 290, f"“{self.line}”", INK, 15, "center", 204)
panel(20, 372, 240, 456, 0.9)
text(34, 380, "Gold", DIM, 13)
text(226, 374, str(run["gold"]), GOLD, 30, "right")
text(34, 420, f"Dread {run['dread']} · {DREAD_LEVELS[dread_level(run)][1]}", dread_colour(run), 15)
# the wares
if run["shop"]:
    for i, slot in enumerate(self.slots):
        x = WARE_X + i * (WARE_W + WARE_GAP)
        panel(x, 60, x + WARE_W, 328, 0.92)
        w = ware(run, slot)
        text(x + WARE_W / 2, 66, "Relic" if slot[0] == "r" else "Goods", DIM, 12, "center")
        if w is None:
            text(x + WARE_W / 2, 180, "Sold", DIM, 20, "center", None, TITLE_FONT)
            continue
        kind, key, price = w
        ware_icon(kind, key, x + (WARE_W - 96) / 2, 86, 96)
        name, words = ware_words(run, kind, key)
        text(x + WARE_W / 2, 190, name, GOLD, 15, "center", WARE_W - 16, TITLE_FONT)
        text(x + WARE_W / 2, 236, words, INK, 13, "center", WARE_W - 18)
# what you carry
panel(252, 384, 760, 566, 0.9)
text(264, 392, f"Your relics ({len(run['relics'])} of {RELIC_SLOTS})", DIM, 13)
for i in range(RELIC_SLOTS):
    x, y = 262 + i * 76, 418
    draw_set_color("#0e0a08")
    draw_rect(x, y, x + 64, y + 64)
    draw_set_color("#5a4632")
    draw_rect(x, y, x + 64, y + 64, True)
    if i < len(run["relics"]):
        relic_icon(run["relics"][i]["key"], x, y, 64)
text(652, 392, f"Rites ({len(run['rites'])} of {RITE_SLOTS})", DIM, 13)
if not run["rites"]:
    text(652, 440, "None", DIM, 13)
text(780, 410, "Rites that change cards are used at the table.", DIM, 12, "left", 230)
# what a thing does, under the pointer or the keys
for i in range(len(run["relics"])):
    x, y = 262 + i * 76, 418
    if x <= mouse_x <= x + 64 and y <= mouse_y <= y + 64:
        relic_tip(run["relics"][i]["key"], mouse_x + 12, mouse_y - 110, f"Sells for {sell_price(run['relics'][i]['key'])} gold")
    elif keyed() and getattr(global_vars, "focus", None) is self.sell_b[i]:
        relic_tip(run["relics"][i]["key"], x, y - 120, f"Sells for {sell_price(run['relics'][i]['key'])} gold")
for b in self.rite_b:
    if b.shown and b.arg < len(run["rites"]) and (inside(b, mouse_x, mouse_y) or (keyed() and getattr(global_vars, "focus", None) is b)):
        rite_tip(run["rites"][b.arg], b.x - 40, b.y - 110)
if getattr(global_vars, "said", None) is not None:
    text(VIEW_W / 2 + 120, 376, global_vars.said[0], EMBER, 15, "center")
draw_toasts()
