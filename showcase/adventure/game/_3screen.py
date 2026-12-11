# script: screen
# Words, panels, bars and tokens, shared by every screen. Pictures are sprites named
# as the build names them:
#   title_art  scene_<pic> (448 × 576, beside the page)  portrait_<class>
#   token_<class> and token_<monster> (round, 96 px; drawn at a square's size)
#   floor_<name>, wall_<name> (48 px, a few frames each to vary the ground)
#   d20 (an empty twenty-sided die; the number is written over it)
import math

INK, SHADOW, GOLD, DIM, RED, GHOST = "#ece3cf", "#07060a", "#e3b05a", "#9c93a6", "#c8443e", "#9fe0c0"
PAGE, EDGE, NIGHT = "#16131c", "#4c4058", "#0c0a10"
GOOD, BAD = "#8fd49a", "#e0645a"
TITLE_FONT, WORD_FONT = "Pirata", "Crimson"
PIC_W = 448                         # the scene's picture, left; the page is the rest
PAGE_X = PIC_W
TEXT_X, TEXT_W = PIC_W + 34, VIEW_W - PIC_W - 68


def text(x, y, words, colour=INK, size=18, align="left", width=None, font=WORD_FONT):
    """Words with a shadow, so they read on a dark, busy picture."""
    draw_set_font(font, size)
    draw_set_halign(align)
    draw_set_color(SHADOW)
    draw_text(x + 1, y + 2, words, width)
    draw_set_color(colour)
    draw_text(x, y, words, width)
    draw_set_halign("left")


def title(x, y, words, colour=GOLD, size=30, align="left"):
    text(x, y, words, colour, size, align, None, TITLE_FONT)


def tall(words, size, width, font=WORD_FONT):
    """How tall these words would be, wrapped to this width."""
    draw_set_font(font, size)
    return string_height(string_wrap(words, width))


def panel(x1, y1, x2, y2, alpha=0.9, fill=PAGE, edge=EDGE):
    """A dark slab with a thin worn edge."""
    draw_set_alpha(alpha)
    draw_set_color(fill)
    draw_rect(x1, y1, x2, y2)
    draw_set_alpha(1)
    draw_set_color(edge)
    draw_rect(x1, y1, x2, y2, True)
    draw_set_color("#241e2c")
    draw_rect(x1 + 3, y1 + 3, x2 - 3, y2 - 3, True)


def bar(x, y, w, h, frac, colour, back="#2a2230"):
    frac = max(0.0, min(1.0, frac))
    draw_set_color(back)
    draw_rect(x, y, x + w, y + h)
    draw_set_color(colour)
    draw_rect(x, y, x + w * frac, y + h)
    draw_set_color("#000000")
    draw_rect(x, y, x + w, y + h, True)


def hp_colour(frac):
    return GOOD if frac > 0.5 else ("#e0b050" if frac > 0.25 else BAD)


def vignette(strength=1.0):
    """The dark closing in from the edges."""
    bands = 10
    for i in range(bands):
        a = strength * (1 - i / bands) * 0.12
        d = i * 12
        draw_set_alpha(a)
        draw_set_color("#000000")
        draw_rect(0, 0, VIEW_W, d + 12)
        draw_rect(0, VIEW_H - d - 12, VIEW_W, VIEW_H)
        draw_rect(0, 0, d + 12, VIEW_H)
        draw_rect(VIEW_W - d - 12, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)


def mist(t, y0, y1, alpha=0.08):
    """Slow bands of fog drifting across."""
    for i in range(5):
        y = y0 + (y1 - y0) * (i + 0.5) / 5 + math.sin(t * 0.01 + i * 1.7) * 14
        x = (t * (0.25 + i * 0.07) + i * 230) % (VIEW_W + 400) - 400
        draw_set_alpha(alpha)
        draw_set_color("#c8c4d8")
        draw_ellipse(x, y - 18, x + 420, y + 18)
        draw_ellipse(x + 160, y - 10, x + 560, y + 26)
    draw_set_alpha(1)


def token(kind, x, y, size=44, alpha=1.0, ring=None):
    """A round token (top left x, y). `ring`: a colour to circle it with."""
    if ring:
        draw_set_alpha(alpha)
        draw_set_color(ring)
        draw_circle(x + size / 2, y + size / 2, size / 2 + 3)
        draw_set_alpha(1)
    draw_sprite_ext(f"token_{kind}", 0, x, y, size / 96, size / 96, 0, "white", alpha)


def hero_strip(h, x, y):
    """The hero at a glance: name, class and level, hit points, gold and what they carry."""
    c = CLASSES[h["cls"]]
    token(h["cls"], x, y, 40)
    text(x + 50, y - 2, f"{h['name']}, level {h['level']} {c['name']}", INK, 17)
    bar(x + 50, y + 24, 150, 10, h["hp"] / h["max_hp"], hp_colour(h["hp"] / h["max_hp"]))
    text(x + 208, y + 19, f"{h['hp']}/{h['max_hp']} HP", DIM, 14)
    stuff = f"{h['gold']} gold"
    for k in ("potion", "holy_water"):
        if h["items"].get(k):
            stuff += f"  ·  {h['items'][k]} {ITEMS[k]['name'].replace('Potion of Healing', 'potion').replace('Holy Water', 'holy water')}"
    text(x + 290, y + 19, stuff, GOLD, 14)


def draw_toasts(x=VIEW_W / 2):
    """Notes ("+25 XP", "Level 2!") rise and fade near the top, one after another, centred
    on x. Called from every screen's draw_gui, so none is missed. The story page has
    them over its picture: over the words, they hid the page's first line."""
    toasts = getattr(global_vars, "toasts", None)
    if not toasts:
        return
    shown = 0
    for tst in toasts[:4]:
        words, left = tst
        tst[1] -= 1
        a = min(1, left / 25, (150 - left) / 10 + 0.01)
        y = 70 + shown * 30 - (150 - left) * 0.1
        colour = GOLD if "Level" in words or "renown" in words or words.startswith("Award") else (BAD if words.startswith("-") else GOOD)
        draw_set_alpha(a * 0.85)
        draw_set_color("#000000")
        draw_set_font(WORD_FONT, 19)
        w = string_width(words) + 30
        draw_rect(x - w / 2, y - 3, x + w / 2, y + 26)
        draw_set_alpha(a)
        text(x, y, words, colour, 19, "center")
        draw_set_alpha(1)
        shown += 1
    global_vars.toasts = [t for t in toasts if t[1] > 0]


def toast(notes):
    h = hero()
    if h is not None:
        notes = list(notes or []) + news(h)     # awards the deeds just completed
    if not notes:
        return
    if not hasattr(global_vars, "toasts") or global_vars.toasts is None:
        global_vars.toasts = []
    for n in notes:
        global_vars.toasts.append([n, 150 + 30 * len(global_vars.toasts)])
        if n.startswith("Level"):
            sound_play("levelup", volume=0.6)


def draw_d20(x, y, size, number, colour=INK, alpha=1.0, angle=0):
    """The die, centred on (x, y), with a number on its face."""
    k = size / 128
    r = math.radians(angle)
    # draw_sprite_ext turns about the sprite's origin (its top left): put the middle at (x, y)
    ox = -64 * k * math.cos(r) - 64 * k * math.sin(r)
    oy = 64 * k * math.sin(r) - 64 * k * math.cos(r)
    draw_sprite_ext("d20", 0, x + ox, y + oy, k, k, angle, "white", alpha)
    draw_set_alpha(alpha)
    text(x, y - size * 0.2, str(number), colour, size * 0.34, "center", None, TITLE_FONT)
    draw_set_alpha(1)


def draw_awards():
    """Every award, earned ones in gold: two columns over a dark panel (the Title's)."""
    draw_set_alpha(0.86)
    draw_set_color("#000000")
    draw_rect(60, 40, VIEW_W - 60, VIEW_H - 90)
    draw_set_alpha(1)
    title(VIEW_W / 2, 52, "Awards", GOLD, 48, "center")
    got = earned()
    half = (len(AWARDS) + 1) // 2
    for i, a in enumerate(AWARDS):
        x = 100 if i < half else VIEW_W / 2 + 20
        y = 116 + (i % half) * 44          # eight rows a column fit above the Close button
        mine = a["key"] in got
        # plain words, no symbols: the game's fonts have no stars in them
        text(x, y, a["name"], GOLD if mine else DIM, 19)
        text(x, y + 22, a["words"], INK if mine else "#6a6370", 14, "left", VIEW_W / 2 - 140)
