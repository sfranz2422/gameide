# object: Sheet
# depth: 1000
# The hero's character sheet: scores and modifiers, skills, saves, armour, hit points,
# level and XP, what the class can do, spells and slots, things carried, renown.

# === create
global_vars.rebuild = True

# === step
question_ok(True)
if global_vars.rebuild:
    global_vars.rebuild = False
    clear_buttons()
    b = make_button(VIEW_W - 180, VIEW_H - 56, 160, 42, "Back", "back_to_story", None, 18)
    b.hot = True
    global_vars.focus = b
run_controls()
if act("back"):
    do_act("back_to_story")

# === draw
draw_set_color(NIGHT)
draw_rect(0, 0, VIEW_W, VIEW_H)

# === draw_gui
h = hero()
c = CLASSES[h["cls"]]
panel(16, 16, VIEW_W - 16, VIEW_H - 16, 0.95)
draw_sprite_ext(f"portrait_{h['cls']}", 0, 36, 36, 150 / 224, 150 / 224, 0, "white", 1)
title(200, 30, h["name"], GOLD, 40)
text(200, 82, f"Level {h['level']} {c['name']}   ·   XP {h['xp']}" +
     (f" (level {h['level'] + 1} at {XP_AT[h['level']]})" if h["level"] < LEVEL_MOST else ""), INK, 18)
text(200, 110, f"Hit points {h['hp']} / {h['max_hp']}   ·   Armor Class {armor_class(h)} ({c['armor']['name']})   ·   "
     f"Proficiency {prof(h):+d}", INK, 17)
text(200, 136, f"Gold {h['gold']}   ·   Renown {renown()}", GOLD, 17)
# abilities
for i, ab in enumerate(ABILITIES):
    x = 40 + i * 78
    panel(x, 204, x + 70, 284, 0.9)
    text(x + 35, 210, ab.upper(), DIM, 14, "center")
    title(x + 35, 226, str(h["scores"][ab]), INK, 28, "center")
    text(x + 35, 262, f"{mod(h, ab):+d}", GOOD if mod(h, ab) > 0 else (BAD if mod(h, ab) < 0 else DIM), 15, "center")
text(40, 296, "Saving throws: " + ", ".join(f"{ABILITY_NAMES[a]} {skill_bonus(h, a, 'save'):+d}" for a in ABILITIES), DIM, 14, "left", 460)
title(40, 340, "Skills", GOLD, 22)
y = 372
for s in sorted(SKILLS, key=lambda s: (s not in c["skills"], s)):
    if s in c["skills"] or y < 540:
        trained = s in c["skills"]
        if y < 540:
            text(40 + (0 if y < 540 else 0), y, f"{skill_name(s)} ({SKILLS[s]}) {skill_bonus(h, SKILLS[s], s):+d}" +
                 (" ★★" if s in c.get("expert", []) else (" ★" if trained else "")), INK if trained else DIM, 14)
            y += 19
# features, spells, things
x = 540
title(x, 196, "What you can do", GOLD, 22)
y = 228
for lv, fs in sorted(FEATURES[h["cls"]].items()):
    for f in fs:
        if lv <= h["level"]:
            words = FEATURE_WORDS[f]
            text(x, y, words, INK if f not in h["used"] else DIM, 14, "left", 440)
            y += tall(words, 14, 440) + 6
spells = known_spells(h)
if spells:
    title(x, y + 6, "Spells", GOLD, 22)
    y += 38
    slots = h["slots"]
    full = slot_list(h)
    text(x, y, "Slots: " + ", ".join(f"level {i + 1}: {slots[i]} of {full[i]}" for i in range(len(full))) +
         f"   ·   Spell save DC {spell_dc(h)}, attack {spell_attack(h):+d}", DIM, 14, "left", 440)
    y += 24
    for k in spells:
        s = SPELLS[k]
        words = f"{s['name']} ({'cantrip' if s['slot'] == 0 else 'level ' + str(s['slot'])}): {s['words']}"
        text(x, y, words, INK, 14, "left", 440)
        y += tall(words, 14, 440) + 4
if h["items"]:
    title(x, y + 6, "Carried", GOLD, 22)
    y += 38
    for k, n in h["items"].items():
        text(x, y, f"{n} × {ITEMS[k]['name']}: {ITEMS[k]['words']}", INK, 14, "left", 440)
        y += 20
draw_toasts()
