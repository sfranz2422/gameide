# object: Ending
# depth: 0
# After the last clock tower built so far.

# === create
self.t = 0
music_play("music_clear", loop=False, volume=0.7)

# === step
tick()
question_ok(True)
self.t += 1
if self.t > 90 and confirm_pressed():
    room_goto("Title")

# === draw
draw_sprite("title_art", 0, 0, 0)

# === draw_gui
draw_set_alpha(0.75)
draw_set_color("#10131c")
draw_rect(40, 80, VIEW_W - 40, 340)
draw_set_alpha(1)
draw_set_font("Pixel", 16)
draw_set_halign("center")
draw_set_color("#ffe08a")
draw_text(VIEW_W / 2, 112, "SIX MAINSPRINGS ARE BACK!")
draw_set_color("#ffffff")
draw_text(VIEW_W / 2, 160, "Nearly all the world ticks again.", 640)
draw_text(VIEW_W / 2, 200, "Baron Rustbolt holds the last two.", 640)
draw_text(VIEW_W / 2, 240, f"SCORE {game()['score']:07d}")
draw_set_color("#c0c8d8")
draw_text(VIEW_W / 2, 300, "More worlds are on the way.")
draw_set_halign("left")
