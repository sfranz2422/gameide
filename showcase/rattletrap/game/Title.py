# object: Title
# depth: 1000
# The front of the game: the name, and a card for every level.

# === create
global_vars.mode = "title"
global_vars.t = 0
global_vars.focus = None
self.next = 0
for i, l in enumerate(LEVELS):
    b = make_button(22 + (i % 3) * 176, 198 + (i // 3) * 80, 168, 72, f"{i + 1}. {l['name']}", "level", i, "LevelCard")
    b.off = not open_level(i)
    b.why = f"Finish level {i} first."
    if not b.off:
        self.next = i
        self.card = b
self.card.hot = True
music_play("tune", volume=0.35)

# === step
question_ok(True)
global_vars.t += 1
track_mouse()
run_buttons(self.card)
if global_vars.told_for > 0:
    global_vars.told_for -= 1

# === game_start
global_vars.told, global_vars.told_for = "", 0

# === draw
draw_sprite("title_art", 0, 0, 0)

# === draw_gui
title(22, 14, "RATTLETRAP", GOLD, 84)
text(24, 108, "Build a car out of junk. Get Bandit over the line", INK, 19)
text(24, 132, "before it falls apart.", INK, 19)
draw_sprite_ext("star", 0, 36, 178, 0.4, 0.4)
text(54, 167, f"{all_stars()} of {3 * len(LEVELS)}", GOLD, 18)
if global_vars.told_for > 0:
    title(270, 160, global_vars.told, INK, 20)
