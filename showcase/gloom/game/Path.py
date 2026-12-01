# object: Path
# depth: 1000
# Between chambers: the floor's three doors, the Hall, the Crypt and the Warden's,
# with each one's target. Cleared doors are marked; the Warden's shows who waits
# there and their curse.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
run = run_now()
self.enter = make_button(VIEW_W / 2 - 130, 470, 260, 46, f"Enter {CHAMBER_NAMES[chamber(run)]}", "enter", None, 18)
self.enter.hot = True
make_button(VIEW_W / 2 - 100, 526, 200, 34, "Rest (saved)", "title", None, 14)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.enter)

# === draw
t = global_vars.t
run = run_now()
draw_sprite("path_art", 0, 0, 0)
vignette(0.7 + 0.5 * dread_level(run))
haunt_tint(run)
for i, ch in enumerate(CHAMBERS):
    x = 172 + i * 270
    flicker(t + i * 50, x + 100, 150, 150, "#f0a040", 0.05 if i == run["room"] else 0.0)

# === draw_gui
t = global_vars.t
run = run_now()
whispers(run, t)
title(VIEW_W / 2, 18, f"Floor {run['floor']}", GOLD, 34, "center")
text(VIEW_W / 2, 62, f"Gold {run['gold']}   ·   Dread {run['dread']} ({DREAD_LEVELS[dread_level(run)][1]})", DIM, 16, "center")
fear = max(0, DREAD_CHAMBER - relic_sum(run, "calm")) + (DREAD_WARDEN if chamber(run) == "warden" else 0)
if run.get("traits"):
    text(20, 20, "Carried: " + trait_words(run), "#c0a0a0", 14)
# (up here: under the doors, it ran into an omen's words)
text(VIEW_W / 2, 86, f"Going in adds {fear} Dread. Win with hands to spare to ease it.", DIM, 13, "center")
# a dark band under the doors, so their words read on the busy corridor
draw_set_alpha(0.6)
draw_set_color("#000000")
draw_rect(0, 368, VIEW_W, 470)
draw_set_alpha(1)
for i, ch in enumerate(CHAMBERS):
    x = 172 + i * 270
    y = 104
    now = i == run["room"]
    done = i < run["room"]
    a = 1 if now else (0.45 if done else 0.7)
    draw_sprite_ext(f"door_{ch}", 0, x, y, 1, 1, 0, "white", a)
    if ch == "warden":
        # who waits there, framed in the door's top corner (over the middle it hid the door)
        w = warden_of(run)
        draw_set_color("#1a120c")
        draw_rect(x + 128, y - 14, x + 216, y + 74)
        draw_sprite_ext(f"warden_{w}", 0, x + 131, y - 11, 82 / 256, 82 / 256, 0, "white", a)
        draw_set_color("#8a2a20")
        draw_rect(x + 128, y - 14, x + 216, y + 74, True)
    if now:
        draw_set_color(GOLD)
        draw_rect(x - 4, y - 4, x + 204, y + 264, True)
        draw_rect(x - 5, y - 5, x + 205, y + 265, True)
    title(x + 100, y + 272, CHAMBER_NAMES[ch], INK if not done else DIM, 20, "center")
    text(x + 100, y + 302, "Cleared" if done else f"Reach {number(target_of(run['floor'], ch))}",
         "#8fc0a0" if done else GOLD, 16, "center")
    if ch == "warden":
        w = warden_of(run)
        text(x + 100, y + 324, WARDEN_NAMES[w], RED, 15, "center")
        text(x + 100, y + 344, WARDEN_CURSES[w], DIM, 13, "center", 230)
    elif now and run.get("omen"):
        text(x + 100, y + 324, f"Omen: {OMEN_NAMES[run['omen']]}", "#b89ad0", 15, "center")
        text(x + 100, y + 344, OMEN_WORDS[run["omen"]], DIM, 13, "center", 230)
        draw_sprite_ext(f"omen_{run['omen']}", 0, x + 4, y + 4, 64 / 128, 64 / 128, 0, "white", 1)
draw_toasts()
