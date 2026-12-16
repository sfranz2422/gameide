# object: Piece
# depth: -10
# A piece on the board. Which piece it is (`p`: 1-6, minus for the dark's) and its square (`s`)
# are set by acts.sync_pieces, which matches instances to the board after every move; this only
# slides to its square and fades when taken. In the fog (Fearful) a piece of the dark's on a
# square you can't see isn't drawn: the rules decide what's seen (descent.can_see), not this.

# === create
self.p = 0
self.s = 0
self.tx, self.ty = self.x, self.y
self.leaving = False
self.fade = 1.0

# === step
self.x += (self.tx - self.x) * 0.25
self.y += (self.ty - self.y) * 0.25
if abs(self.tx - self.x) < 0.5 and abs(self.ty - self.y) < 0.5:
    self.x, self.y = self.tx, self.ty
if self.leaving:
    self.fade -= 0.06
    if self.fade <= 0:
        self.destroy()

# === draw
run = run_now()
if run is not None and self.p != 0:
    hidden = self.p < 0 and not self.leaving and not can_see(run, self.s)
    dragged = getattr(global_vars, "drag", None) == self.s and not self.leaving
    if not hidden and not dragged:
        ghost = self.p > 0 and self.s == unruly(run) and not self.leaving
        draw_piece(self.p, self.x, self.y, self.fade * (0.55 if ghost else 1), "#ff8070" if ghost else "white")
