# object: Card
# depth: -10
# A card on the table, the dealer's or one of yours. Which card it is is `card`, an id
# in the descent's deck; whether it's face down is read from the descent each step
# (acts.face_down), never kept here, so a card turns over the moment the rules say.
# It slides from the shoe to (tx, ty); acts.sync_cards says where.

# === create
self.card = 0
self.tx, self.ty = self.x, self.y
self.leaving = False
self.delay = 0          # steps before it sets off from the shoe
self.fade = 1.0
self.was_down = None    # to hear it turn over

# === step
if self.delay > 0:
    self.delay -= 1
else:
    self.x += (self.tx - self.x) * 0.2
    self.y += (self.ty - self.y) * 0.2
if self.leaving:
    self.fade -= 0.07
    if self.fade <= 0:
        self.destroy()

# === draw
run = run_now()
if run is not None and self.card < len(run["deck"]):
    down = face_down(run, self.card)
    if self.was_down and not down and not self.leaving:
        sound_play("tick", volume=0.4)
    self.was_down = down
    if self.delay > 0:
        draw_card(card(run, self.card), self.x, self.y, True, self.fade)
    else:
        draw_card(card(run, self.card), self.x, self.y, down, self.fade)
        # A card a curse makes count nothing (the Ashen Abbess's Candles) is greyed and
        # marked 0 where it lies: told only in the side panel, a hand of Q 10 Q reading 20
        # looked like the game adding wrong.
        mine = any(self.card in h["cards"] for h in run["hands"])
        if not down and mine and worth(run, card(run, self.card)) == 0:
            draw_set_alpha(0.55 * self.fade)
            draw_set_color("#000000")
            draw_rect(self.x, self.y, self.x + CARD_W, self.y + CARD_H)
            draw_set_alpha(self.fade)
            title(self.x + 22, self.y + CARD_H / 2 - 4, "0", "#e05a48", 34, "center")   # in the left strip: the next card covers the rest
            draw_set_alpha(1)
