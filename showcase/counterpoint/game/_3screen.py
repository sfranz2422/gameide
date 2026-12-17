# script: screen
# Colours, words and the parts every screen draws: the text box, the name tag, the
# evidence icons, the judge's patience. Pictures are sprites named as the build names them:
#   title_art, place_<pic> (1024 × 576), court_<seat> and bench_<seat> (the desk in front)
#   person_<who> (one frame a mood, in PEOPLE's order; origin at the bottom middle)
#   icon_<icon> (96 × 96), patience (one of the judge's gavels)

NAVY, DEEP, TEAL, CORAL, CREAM, GOLD = "#13243a", "#0b1626", "#2a8c8c", "#e8735a", "#f5ecd9", "#f2c14e"
INK, DIM, SHADOW, GOOD, BAD, TESTIFY = "#f5ecd9", "#9fb0c2", "#050a12", "#8fd4a0", "#e86a5a", "#9fe0b0"
TITLE_FONT, WORD_FONT, NAME_FONT = "Bangers", "Nunito", "NunitoBold"

BOX_X1, BOX_Y1, BOX_X2, BOX_Y2 = 36, 418, VIEW_W - 36, VIEW_H - 14     # the text box
TEXT_X, TEXT_Y, TEXT_W = BOX_X1 + 26, BOX_Y1 + 26, BOX_X2 - BOX_X1 - 52
TEXT_SIZE = 22
PERSON_X, PERSON_Y = VIEW_W / 2, VIEW_H         # where a person stands in court (bottom middle)
PLACE_X = 720                                   # ...and at a place, to the right: what to examine is left of them


def text(x, y, words, colour=INK, size=18, align="left", width=None, font=WORD_FONT):
    """Words with a shadow, so they read over any picture."""
    draw_set_font(font, size)
    draw_set_halign(align)
    draw_set_color(SHADOW)
    draw_text(x + 1, y + 2, words, width)
    draw_set_color(colour)
    draw_text(x, y, words, width)
    draw_set_halign("left")


def title(x, y, words, colour=GOLD, size=40, align="left"):
    text(x, y, words, colour, size, align, None, TITLE_FONT)


def panel(x1, y1, x2, y2, alpha=0.88, fill=DEEP, edge=TEAL):
    draw_set_alpha(alpha)
    draw_set_color(fill)
    draw_rect(x1, y1, x2, y2)
    draw_set_alpha(1)
    draw_set_color(edge)
    draw_rect(x1, y1, x2, y2, True)
    draw_rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, True)


def wrapped(words, size=TEXT_SIZE, width=TEXT_W):
    """The words with line breaks where they'll fall, so writing them out letter by
    letter never makes a word jump to the next line half way through."""
    draw_set_font(WORD_FONT, size)
    return string_wrap(words, width)


def text_box(who, words, shown, colour=INK):
    """The box along the bottom: a name tag (unless nobody's speaking) and the words,
    `shown` letters of them so far."""
    panel(BOX_X1, BOX_Y1, BOX_X2, BOX_Y2, 0.9)
    if who and who != NARRATOR:
        name = PEOPLE[who]["name"]
        draw_set_font(NAME_FONT, 19)
        w = string_width(name) + 34
        panel(BOX_X1 + 14, BOX_Y1 - 30, BOX_X1 + 14 + w, BOX_Y1 + 4, 0.96, CORAL if who in ("juno", "teo") else NAVY,
              CREAM)
        text(BOX_X1 + 31, BOX_Y1 - 26, name, CREAM, 19, "left", None, NAME_FONT)
    size = TEXT_SIZE
    lines = wrapped(words, size)
    text(TEXT_X, TEXT_Y, lines[:int(shown)], colour if who != NARRATOR else "#cfe2f0", size)


def blink_arrow(t):
    """The little mark that says there's more to read."""
    if (t // 20) % 2 == 0:
        draw_set_color(GOLD)
        x, y = BOX_X2 - 34, BOX_Y2 - 26
        draw_triangle(x, y, x + 16, y, x + 8, y + 10)


def icon(name, x, y, size=64, alpha=1.0):
    draw_sprite_ext(f"icon_{name}", 0, x, y, size / 96, size / 96, 0, "white", alpha)


def draw_person(who, mood, alpha=1.0, dx=0, dy=0, x=PERSON_X):
    if who is None:
        return
    frame = PEOPLE[who]["moods"].index(mood) if mood in PEOPLE[who]["moods"] else 0
    draw_sprite_ext(f"person_{who}", frame, x + dx, PERSON_Y + dy, 1, 1, 0, "white", alpha)


def draw_patience(n):
    """The judge's patience: a gavel for each wrong guess still allowed."""
    panel(12, 8, 26 + PATIENCE * 34, 66, 0.8)        # on the painted wood the gavels were lost
    text(22, 14, "Patience", DIM, 14, "left", None, NAME_FONT)
    for k in range(PATIENCE):
        draw_sprite_ext("patience", 0, 24 + k * 34, 36, 1, 1, 0, "white", 1.0 if k < n else 0.18)


def draw_toasts(x=VIEW_W / 2):
    """Notes ("Case solved!") rise and fade near the top. Called from every screen's
    draw_gui, so none is missed."""
    toasts = getattr(global_vars, "toasts", None)
    if not toasts:
        return
    for k, tst in enumerate(toasts[:3]):
        words, left = tst
        tst[1] -= 1
        a = min(1, left / 25)
        draw_set_font(NAME_FONT, 19)
        w = string_width(words) + 34
        y = 70 + k * 36
        draw_set_alpha(a * 0.9)
        draw_set_color(DEEP)
        draw_rect(x - w / 2, y - 4, x + w / 2, y + 28)
        draw_set_alpha(a)
        text(x, y, words, GOLD, 19, "center", None, NAME_FONT)
        draw_set_alpha(1)
    global_vars.toasts = [t for t in toasts if t[1] > 0]


def toast(words, steps=160):
    if getattr(global_vars, "toasts", None) is None:
        global_vars.toasts = []
    global_vars.toasts.append([words, steps])
