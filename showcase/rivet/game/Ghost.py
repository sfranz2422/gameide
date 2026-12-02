# object: Ghost
# parent: Enemy
# sprite: ghost
# depth: -4
# A clockwork ghost: it drifts after Rivet through anything, and stops still while a lit
# lantern is near it. It can't be stomped; a spark knocks it out.

# === create
super().on_create()

# === step
if enemy_common(self):
    return
p = player()
held = any(l.lit and abs(l.x - self.x) < LANTERN_GLOW and abs(l.y - self.y) < LANTERN_GLOW for l in instances("Lamp"))
self.image_alpha = 0.5 if held else 0.85
if p and not p.dead and not held:
    self.x += GHOST_SPEED * sign(p.x - self.x)
    self.y += GHOST_SPEED * 0.6 * sign(p.y - self.y) + math.sin(clock() / 16) * 0.8
    self.image_xscale = -1 if p.x > self.x else 1
