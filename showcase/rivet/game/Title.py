# object: Title
# depth: 0
# The title: Continue (when there's a game saved) or a New game. The best score is on show.

# === create
if touring():
    set_tour(False)          # back on the title, the real game is back
self.has_save = save_get("game") is not None
self.choice = 0
self.options = (["Continue", "New game"] if self.has_save else ["Start"]) + ["Awards"]
music_play("music_title", volume=0.5)

# === step
tick()
question_ok(True)
dx, dy = dir_pressed()
if dy:
    self.choice = (self.choice + dy) % len(self.options)
    sound_play("tick", volume=0.4)
if confirm_pressed():
    pick = self.options[self.choice]
    if pick == "Awards":
        sound_play("enter")
        room_goto("Awards")
        return
    if pick != "Continue":
        best = game()["best"] if self.has_save else 0
        global_vars.game = new_game()
        global_vars.game["best"] = best
        keep()
    else:
        game()
    sound_play("enter")
    room_goto("Map")

# === draw
draw_sprite("title_art", 0, 0, 0)

# === draw_gui
draw_set_alpha(0.6)
draw_set_color("#10131c")
draw_rect(VIEW_W / 2 - 160, 228, VIEW_W / 2 + 160, 232 + 34 * len(self.options))
draw_rect(0, 362, VIEW_W, 398)
draw_set_alpha(1)
draw_set_font("Pixel", 32)
draw_set_halign("center")
draw_set_color("#3a1c08")
draw_text(VIEW_W / 2 + 4, 84, "CLOCKWORK")
draw_text(VIEW_W / 2 + 4, 128, "RIVET")
draw_set_color("#ffe08a")
draw_text(VIEW_W / 2, 80, "CLOCKWORK")
draw_set_color("#ffffff")
draw_text(VIEW_W / 2, 124, "RIVET")
draw_set_font("Pixel", 16)
for i, o in enumerate(self.options):
    on = i == self.choice
    draw_set_color("#ffe08a" if on else "#d0d6e0")
    draw_text(VIEW_W / 2, 240 + i * 32, ("> " if on else "") + o.upper() + (" <" if on else ""))
draw_set_color("#ffffff")
if self.has_save:
    draw_text(VIEW_W / 2, 336, f"BEST {game()['best']:07d}")
draw_set_color("#c0c8d8")
draw_text(VIEW_W / 2, 372, "ARROWS MOVE  Z / SPACE JUMP  X RUN")
draw_set_halign("left")
