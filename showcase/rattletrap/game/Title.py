# object: Title
# depth: 1000
# The front of the game: the name, the places, and a card for every level of one of them.

# === create
global_vars.mode = "title"
global_vars.t = 0
global_vars.focus = None
weather(None)
if not hasattr(global_vars, "world"):
    # Back where you were: the furthest place with a star in it.
    global_vars.world = max([0] + [world_of(i) for i in range(len(LEVELS)) if stars_of(i)[0]])
here = global_vars.world
for w, place in enumerate(WORLDS):
    b = make_button(566 + w * 130, 12, 118, 90, place["name"], "world", w, "WorldCard")
    b.off = not open_world(w)
    b.why = f"Win {place['stars']} stars, or finish level {w * LEVELS_EACH}."
self.card = None
for k in range(LEVELS_EACH):
    i = here * LEVELS_EACH + k
    b = make_button(22 + (k % 3) * 176, 198 + (k // 3) * 80, 168, 72, f"{i + 1}. {LEVELS[i]['name']}", "level", i, "LevelCard")
    b.off = not open_level(i)
    b.why = f"Finish level {i} first."
    if self.card is None or not b.off:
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
