# object: LevelCard
# parent: Button
# depth: -200
# On the title: one level and the stars won on it. Off until the one before is finished.

# === create
super().on_create()
self.lift = 13

# === draw_gui
super().on_draw_gui()
stars(self.x + self.wide / 2, self.y + self.high - 21, stars_of(self.arg), 24, 30)
