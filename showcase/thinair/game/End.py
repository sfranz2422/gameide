# object: End
# depth: -10
# The day's climb, prompt by prompt, the total and where Pip got to; then the wait for
# tomorrow's prompts.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.keys_in = []
c = climb()
global_vars.height = total(c)
make_button(RX2 - 220, VIEW_H - 84, 200, 56, "Title", "title", None, 22, SKY)
if total(c) > 0:
    sound_play("summit", volume=0.5)

# === step
global_vars.t += 1
question_ok(True)
keys = typed_keys()
if "enter" in keys or "escape" in keys:
    do_act("title")

# === draw_gui
c = climb()
draw_score(c)
card(RX1, 24, RX2, VIEW_H - 104)
head((RX1 + RX2) / 2, 40, "Today's climb" if done(c) else "So far today", INK, 36, "center")
y = 100
for i, pid in enumerate(c["ids"]):
    p = prompt_by_id(pid)
    a = c["answers"][i] if i < len(c["answers"]) else None
    text(RX1 + 28, y, p["words"], SOFT, 16, "left", 360)
    if a and a["tier"]:
        draw_set_font(HEAD, 22)
        size = 22 if string_width(a["said"]) <= 220 else 17      # a long answer, smaller, clear of its points
        head(RX1 + 400, y - 4 + (22 - size) / 2, a["said"], INK, size, "left")
        text(RX2 - 28, y, f"+{a['points']}", TIER_COLOURS[a["tier"]] if a["tier"] != "worn" else SOFT, 20, "right", None, HEAD)
    elif a:
        text(RX1 + 400, y, "Time ran out", "#aab2c2", 18)
    y += 62
mid = (RX1 + RX2) / 2
if done(c):
    left = seconds_to_tomorrow()
    text(mid, y + 6, f"New prompts in {left // 3600}h {left % 3600 // 60}m", SOFT, 18, "center", None, HEAD)
