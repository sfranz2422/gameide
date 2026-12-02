# object: Cart
# sprite: cart
# depth: 3
# A toy mine cart running to and fro along its track, carrying whoever stands on it. The
# room's creation code sets the track's ends (`left`, `right`: where its middle goes).

# === create
self.solid = True
self.left = self.right = self.x
self.way = 1

# === step
if self.left >= self.right:
    return
dx = self.way * CART_SPEED
if not self.left <= self.x + dx <= self.right:
    self.way = -self.way
    dx = -dx
p = player()
top = self.y - 32
riding = p and not p.dead and abs(p.x - self.x) < CART_W / 2 + 8 and abs(p.y - top) < 3 and p.vy >= 0
self.x += dx
if riding:
    p.move_and_collide(dx, 0)
elif p and not p.dead and not p.place_free(p.x, p.y) and abs(p.x - self.x) < CART_W / 2 + 12:
    p.move_and_collide(dx, 0)          # in its way: shoved along
