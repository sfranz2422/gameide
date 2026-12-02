# object: Brick
# parent: Block
# sprite: block
# depth: 5
# A rusty brick: a geared Rivet breaks it; a small one only bumps it. Some hide
# a bolt, a run of bolts or a power (then they act as a crate).

# === create
super().on_create()
self.holds = None
