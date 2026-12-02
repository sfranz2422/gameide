# object: Awards
# depth: 0
# The awards earned so far, in every game.

# === create
self.t = 0

# === step
tick()
question_ok(True)
self.t += 1
if self.t > 15 and confirm_pressed():
    room_goto("Title")

# === draw_gui
kept = save_get("awards", [])
draw_set_font("Pixel", 16)
draw_set_halign("center")
draw_set_color("#ffe08a")
draw_text(VIEW_W / 2, 20, f"AWARDS {len(kept)} OF {len(AWARDS)}")
draw_set_halign("left")
for i, (key, name, how) in enumerate(AWARDS):
    x, y = 16 + (i % 2) * 376, 56 + (i // 2) * 58
    on = key in kept
    draw_set_color("#2a3448" if on else "#181c28")
    draw_rect(x, y, x + 364, y + 50)
    draw_set_font("Pixel", 12)
    draw_set_color("#ffe08a" if on else "#6a7488")
    draw_text(x + 10, y + 8, name)
    draw_set_font("Pixel", 8)
    draw_set_color("#ffffff" if on else "#6a7488")
    draw_text(x + 10, y + 32, how)
draw_set_font("Pixel", 8)
draw_set_halign("center")
draw_set_color("#c0c8d8")
draw_text(VIEW_W / 2, 412, "JUMP: BACK")
draw_set_halign("left")
