# object: Story
# depth: 1000
# A page of the story: the scene's picture on the left, its words on the right, and
# the choices under them. A check's d20 is rolled over the page (`global_vars.roll`):
# the rules have already rolled it and turned the page; this only shows it landing.

# === create
global_vars.t = getattr(global_vars, "t", 0)
global_vars.rebuild = True
global_vars.roll = getattr(global_vars, "roll", None)
if hero() is None:
    load_hero()
self.fade = 0

# === step
global_vars.t += 1
h = hero()
roll = global_vars.roll
question_ok(roll is None)
if roll is not None:
    roll["t"] += 1
    if roll["t"] == ROLL_SHOW:
        sound_play("pass" if roll["r"]["ok"] else "fail", volume=0.6)
    # Space, Enter or a click hurries the die; once it has landed they go on
    if roll["t"] < ROLL_SHOW and (act("ok") or mouse_check_pressed("left")):
        roll["t"] = ROLL_SHOW - 1
    elif roll["t"] > ROLL_SHOW + 6 and (act("ok") or mouse_check_pressed("left")):
        do_act("roll_done")
elif global_vars.rebuild:
    global_vars.rebuild = False
    self.fade = 0
    clear_buttons()
    opts = choices(h)
    y = VIEW_H - 22 - len(opts) * 46
    self.choices_top = y
    first = None
    for i, c, ok in opts:
        b = make_button(TEXT_X - 6, y, TEXT_W + 12, 40, choice_words(h, c), "choose", i, 17)
        b.align = "left"
        b.off = not ok
        b.why = f"That needs {c.get('gold', 0)} gold."
        if first is None and ok:
            first = b
        y += 46
    make_button(VIEW_W - 96, 14, 80, 30, "Hero", "sheet", None, 15)
    global_vars.focus = first
    keep()
else:
    run_controls()
self.fade = min(1, self.fade + 0.06)

# === draw
t = global_vars.t
h = hero()
s = here(h)
draw_set_color(NIGHT)
draw_rect(0, 0, VIEW_W, VIEW_H)
if s["pic"]:
    draw_sprite(f"scene_{s['pic']}", 0, 0, 0)
mist(t, 330, 560, 0.05)
# the page, and a soft edge where the picture meets it
draw_set_color(PAGE)
draw_rect(PAGE_X, 0, VIEW_W, VIEW_H)
for i in range(16):
    draw_set_alpha(0.06 * i)
    draw_set_color(PAGE)
    draw_rect(PAGE_X - 16 + i, 0, PAGE_X - 15 + i, VIEW_H)
draw_set_alpha(1)

# === draw_gui
h = hero()
hero_strip(h, TEXT_X - 6, 12)
draw_set_color(EDGE)
draw_line(TEXT_X - 6, 60, VIEW_W - 26, 60)
paras = words(h)
top = getattr(self, "choices_top", VIEW_H - 200)
size = 21
while size > 14 and sum(tall(p, size, TEXT_W) + size * 0.7 for p in paras) > top - 84:
    size -= 1
y = 74
draw_set_alpha(self.fade)
for p in paras:
    text(TEXT_X, y, p, INK, size, "left", TEXT_W)
    y += tall(p, size, TEXT_W) + size * 0.7
draw_set_alpha(1)
roll = global_vars.roll
if roll is not None:
    r, t = roll["r"], roll["t"]
    draw_set_alpha(0.88)       # 0.7 left the page's words showing through the check's title
    draw_set_color("#000000")
    draw_rect(0, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)
    what = ABILITY_NAMES[r["ability"]] + (f" ({skill_name(r['skill'])})" if r["skill"] else "")
    title(VIEW_W / 2, 70, what + " check", GOLD, 38, "center")
    text(VIEW_W / 2, 124, f"Roll a d20 and add {r['bonus']:+d}. You need {r['dc']} or more.", INK, 19, "center")
    landed = t >= ROLL_SHOW
    for k, n in enumerate(r["dice"]):
        dx = (k - (len(r["dice"]) - 1) / 2) * 170
        shown = n if landed else (t * 7 + k * 11) % 20 + 1
        faded = landed and len(r["dice"]) > 1 and n != r["die"]
        bounce = 0 if landed else abs(math.sin(t * 0.22)) * 40 * (1 - t / ROLL_SHOW)
        draw_d20(VIEW_W / 2 + dx, 270 - bounce, 150, shown, GOLD if landed and n == 20 else INK,
                 0.35 if faded else 1.0, 0 if landed else t * 13)
    if len(r["dice"]) > 1:
        text(VIEW_W / 2, 360, "Advantage: roll two, keep the higher.", GHOST, 16, "center")
    if landed:
        text(VIEW_W / 2, 390, f"{r['die']} {r['bonus']:+d} = {r['total']}   against   {r['dc']}", INK, 26, "center")
        title(VIEW_W / 2, 430, "Success!" if r["ok"] else "Failure.", GOOD if r["ok"] else BAD, 52, "center")
        text(VIEW_W / 2, 512, "Click or press Space to go on", DIM, 15, "center")
draw_toasts(PIC_W / 2)
