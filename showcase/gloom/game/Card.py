# object: Card
# depth: -10
# A card on the table: in the hand (in_hand), or played and being scored, or
# leaving. Which card it is is `card`, an id in the descent's deck; whether it's
# face down is read from the descent each step, never kept here. It slides to
# (tx, ty); acts.sync_cards says where.

# === create
self.card = 0
self.tx, self.ty = self.x, self.y
self.wide = CARD_W
self.high = CARD_H
self.in_hand = True
self.shown = True
self.off = False
self.leaving = False
self.delay = 0          # steps before a newly drawn card sets off from the pile
self.pop = 0            # scored just now: it swells a moment
self.fade = 1.0

# === step
if self.delay > 0:
    self.delay -= 1
else:
    self.x += (self.tx - self.x) * 0.22
    self.y += (self.ty - self.y) * 0.22
if self.pop > 0:
    self.pop -= 1
if self.leaving:
    self.fade -= 0.06
    if self.fade <= 0:
        self.destroy()
# Picking: a press on the visible part of a card in hand (cards overlap, so each
# card's box is only as wide as the gap to the next).
if self.in_hand and not self.leaving and mouse_check_pressed("left") and not showing() \
        and run_now()["stage"] == "table" and not getattr(global_vars, "hands_open", False) \
        and not run_now().get("notice"):
    lift = LIFT if self.card in picked() else 0
    if self.x <= mouse_x <= self.x + self.wide and self.y - lift <= mouse_y <= self.y - lift + self.high:
        global_vars.focus = self
        pick(self.card)

# === draw
run = run_now()
if run is not None:
    c = card(run, self.card)
    down = self.in_hand and self.card in run["hidden"]
    lift = LIFT if (self.in_hand and self.card in picked()) else 0
    if self.in_hand and not lift and not showing() and self.x <= mouse_x <= self.x + self.wide \
            and self.y <= mouse_y <= self.y + self.high and not keyed():
        lift = 6
    size = 1 + 0.12 * math.sin(math.pi * self.pop / 12) if self.pop else 1
    # Haunted: your hands tremble
    dx0 = math.sin(global_vars.t * 0.9 + self.card) * 0.9 if (dread_level(run) >= 3 and self.in_hand) else 0
    dx, dy = (CARD_W * (size - 1)) / 2 - dx0, (CARD_H * (size - 1)) / 2
    glow = GOLD if lift == LIFT else (EMBER if self.pop else None)
    draw_card(c, self.x - dx, self.y - lift - dy, down, self.fade, size, glow)
    if not down:
        draw_mark(c, self.x - dx, self.y - lift - dy, self.fade, size)
    draw_focus(self, lift, CARD_W)
