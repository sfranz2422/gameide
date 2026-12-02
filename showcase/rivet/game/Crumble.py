# object: Crumble
# sprite: crumble
# depth: 4
# A floor that gives way a moment after Rivet steps on it, and grows back once he's clear.

# === create
self.solid = True
self.weak = 0
self.gone = 0

# === step
p = player()
if self.gone > 0:
    self.gone -= 1
    if self.gone == 0 and p and abs(p.x - self.x) < 32 and self.y - 34 < p.y < self.y + 60:
        self.gone = 10                    # he's where it would be
    if self.gone == 0:
        self.solid = self.visible = True
    return
if self.weak > 0:
    self.weak += 1
    if self.weak > CRUMBLE_AFTER:
        self.weak, self.gone = 0, CRUMBLE_BACK
        self.solid = self.visible = False
        sound_play("break", volume=0.4)
elif p and not p.dead and p.on_ground and abs(p.x - self.x) < 26 and abs(p.y - (self.y - 32)) < 3:
    self.weak = 1

# === draw
draw_sprite(self.sprite, 0, self.x + (1 if self.weak % 4 > 1 else -1 if self.weak else 0), self.y)
