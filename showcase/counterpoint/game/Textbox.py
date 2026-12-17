# object: Textbox
# depth: -50
# The words along the bottom: a line written out letter by letter (Space or a click
# finishes it, then goes on), a statement being cross-examined, a question, or what
# can be done here. `done` says the line is all written (the Stage reads it).

# === create
self.key = None
self.shown = 0.0
self.full = 0
self.done = False

# === step
cs = case_now()
b = beat(cs) if cs is not None else None
words = None
if b is not None:
    if b[0] == "say":
        words = b[3]
    elif b[0] == "testimony":
        words = statement(cs)[0]
    elif b[0] in ("present", "choose", "knot", "point"):
        words = b[1]
    elif b[0] == "get":
        words = f"{case_of(cs)['evidence'][b[1]]['name']} added to the Court Record."
key = (cs["label"], cs["i"], len(cs["inline"]), cs["at"], words) if cs is not None else None
if key != self.key:
    self.key = key
    self.shown = 0.0
    self.full = len(wrapped(words)) if words else 0
before = int(self.shown)
self.shown = min(self.full, self.shown + TYPE_SPEED)
self.done = self.shown >= self.full
# a soft blip as a voice speaks (narration is silent)
if b is not None and b[0] in ("say", "testimony") and int(self.shown) // 3 != before // 3 and not self.done:
    who = b[1] if b[0] == "say" else b[2]
    if who != NARRATOR:
        sound_play("blip_low" if who in ("vance", "dunn", "pell", "judge") else "blip", volume=0.18)

# === draw_gui
cs = case_now()
if cs is not None and global_vars.record is None and not cs["solved"]:
    b = beat(cs)
    t = global_vars.t
    if b is None:
        menu = global_vars.menu
        if menu == "examine":
            # a strip, so the whole picture can be examined (spots lie above LOOK_BOTTOM)
            panel(BOX_X1, LOOK_BOTTOM + 6, BOX_X2, BOX_Y2, 0.9)
            text(TEXT_X, LOOK_BOTTOM + 14, "Click on anything that catches your eye. Or move the glass with the "
                 "arrows, and Space looks.", DIM, 17, "left", TEXT_W - 200)
        else:
            panel(BOX_X1, BOX_Y1, BOX_X2, BOX_Y2, 0.9)
            say = {"talk": "Talk about what?", "move": "Go where?"}.get(menu, "What now?")
            text(TEXT_X, TEXT_Y, say, DIM, 20, "left", TEXT_W - 200)
    elif b[0] == "say":
        text_box(b[1], b[3], self.shown)
        if self.done:
            blink_arrow(t)
    elif b[0] == "get":
        e = case_of(cs)["evidence"][b[1]]
        text_box(None, f"{e['name']} added to the Court Record.", self.shown, GOLD)
        panel(VIEW_W / 2 - 270, 70, VIEW_W / 2 + 270, 300, 0.94, DEEP, GOLD)
        icon(e["icon"], VIEW_W / 2 - 254, 90, 120)
        text(VIEW_W / 2 - 118, 86, e["name"], GOLD, 24, "left", 370, NAME_FONT)
        text(VIEW_W / 2 - 118, 124, e["words"], INK, 16, "left", 370)
        if self.done:
            blink_arrow(t)
    elif b[0] == "testimony":
        n, of = cs["at"] % len(b[3]) + 1, len(b[3])
        panel(VIEW_W / 2 - 250, 16, VIEW_W / 2 + 250, 62, 0.85, DEEP, TESTIFY)
        title(VIEW_W / 2, 18, f"Cross-examination: {b[1]}", TESTIFY, 32, "center")
        text_box(b[2], b[3][cs["at"] % len(b[3])][0], self.shown, TESTIFY)
        text(BOX_X2 - 20, BOX_Y2 - 30, f"{n} of {of}", DIM, 14, "right")
    elif b[0] in ("present", "choose", "knot"):
        text_box(None, b[1], self.shown, GOLD)
    elif b[0] == "point":
        # a strip, as examining, so the whole photo shows
        panel(BOX_X1, LOOK_BOTTOM + 6, BOX_X2, BOX_Y2, 0.9)
        text(TEXT_X, LOOK_BOTTOM + 14, b[1] + "  (Click it, or move the glass with the arrows and press Space.)", GOLD,
             17, "left", TEXT_W)
