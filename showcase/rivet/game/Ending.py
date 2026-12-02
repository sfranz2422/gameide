# object: Ending
# depth: 0
# The Baron beaten: the world wound up again, a page at a time, and how the game went.

# === create
self.page = 0
self.t = 0
self.pages = [
    "The last mainspring clicks home.",
    "Across the meadows, the coast and the mountain, the clocks begin to tick.",
    "The hive hums. The music box plays. The kites climb. The lanterns light themselves.",
    "Baron Rustbolt sits down in his scrapyard and, for the first time, mends something.",
    "Rivet winds his own key, just to be sure, and sets off home.",
]
music_play("music_title", volume=0.6)

# === step
tick()
question_ok(True)
self.t += 1
if self.t > 40 and confirm_pressed():
    self.page += 1
    self.t = 0
    sound_play("tick", volume=0.4)
    if self.page > len(self.pages):
        room_goto("Title")

# === draw
draw_sprite("title_art", 0, 0, 0)

# === draw_gui
draw_set_alpha(0.75)
draw_set_color("#10131c")
draw_rect(40, 90, VIEW_W - 40, 330)
draw_set_alpha(1)
draw_set_font("Pixel", 16)
draw_set_halign("center")
if self.page < len(self.pages):
    draw_set_color("#ffffff")
    draw_text(VIEW_W / 2, 150, self.pages[self.page], 620)
else:
    draw_set_color("#ffe08a")
    draw_text(VIEW_W / 2, 120, "THE WORLD IS WOUND!")
    draw_set_color("#ffffff")
    draw_text(VIEW_W / 2, 170, f"SCORE {game()['score']:07d}")
    draw_text(VIEW_W / 2, 204, f"AWARDS {len(save_get('awards', []))} OF {len(AWARDS)}")
    draw_text(VIEW_W / 2, 250, "THANK YOU FOR PLAYING")
draw_set_color("#c0c8d8")
draw_set_font("Pixel", 8)
draw_text(VIEW_W / 2, 306, "JUMP")
draw_set_halign("left")
draw_toast()
