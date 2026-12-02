# object: Hidden
# parent: Block
# sprite: block
# depth: 5
# A crate nobody can see until a head bumps it from below (the Player checks
# for these as he rises, because something that isn't solid can't stop him).

# === create
super().on_create()
self.holds = "life"
self.solid = False
self.visible = False
