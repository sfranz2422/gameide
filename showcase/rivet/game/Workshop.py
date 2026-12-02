# object: Workshop
# depth: 0
# A workshop on the map: three covered parts, and you keep the one you pick.

# === create
self.pick = 1
self.got = None
self.t = 0
music_play("music_map", volume=0.5)

# === step
tick()
question_ok(True)
self.t += 1
if self.t < 20:
    return
if self.got:
    if confirm_pressed():
        room_goto("Map")
    return
dx, dy = dir_pressed()
if dx:
    self.pick = (self.pick + dx) % 3
    sound_play("tick", volume=0.4)
elif confirm_pressed():
    self.got = take_part(self.pick)
    if self.got:
        sound_play("powerup")
    else:
        sound_play("bump")             # no room in the bag: come back later
        room_goto("Map")

# === draw_gui
draw_set_font("Pixel", 16)
draw_set_halign("center")
draw_set_color("#ffe08a")
draw_text(VIEW_W / 2, 80, "THE WORKSHOP")
draw_set_color("#ffffff")
draw_text(VIEW_W / 2, 116, "Keep one part." if not self.got else f"{ITEM_NAMES[self.got]}! Use it on the map.")
for i in range(3):
    x = VIEW_W / 2 + (i - 1) * 140
    draw_set_color("#ffe08a" if i == self.pick else "#4a5468")
    draw_rect(x - 44, 176, x + 44, 264)
    draw_set_color("#1c2130")
    draw_rect(x - 40, 180, x + 40, 260)
    if self.got:
        draw_set_alpha(1 if i == self.pick else 0.4)
        draw_part(WORKSHOPS[game()["world"]][i], x, 236)
        draw_set_alpha(1)
    else:
        draw_set_color("#8ea2b8")
        draw_rect(x - 24, 204, x + 24, 246)
        draw_set_color("#56657c")
        draw_rect(x - 28, 196, x + 28, 206)
draw_set_color("#c0c8d8")
draw_text(VIEW_W / 2, 320, "LEFT, RIGHT, JUMP" if not self.got else "JUMP: BACK TO THE MAP")
draw_set_halign("left")
