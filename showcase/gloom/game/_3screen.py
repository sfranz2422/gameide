# script: screen
# Words, panels, cards and the candle, shared by every screen. Pictures are sprites
# named as the build names them:
#   card (52 frames: suit by suit, 2 to Ace, in SUITS and RANKS order)  card_back
#   table  title_art  path_art  warden_<key>  candlestick (the holder: the wax is drawn)
#   suit_<suit>  door_<chamber>
# Cards are drawn at half the picture's size, so they stay sharp at full screen.
import math

INK, SHADOW, GOLD, DIM, RED, EMBER = "#efe6d2", "#0b0806", "#e8b85a", "#a89a86", "#c8423a", "#f08a3a"
BLOOD, BONE, VOID = "#7a1a16", "#d9d2bf", "#0e0b0a"
TITLE_FONT, WORD_FONT = "Cinzel", "Alegreya"
CARD_W, CARD_H = 84, 118          # a card as drawn
CARD_SCALE = 0.5                  # the picture is twice that
PANEL_W = 236                     # the left-hand column
HAND_Y = 410                      # top of the cards in hand
LIFT = 26                         # a picked card rises this much
PLAY_Y = 196                      # top of the cards being scored
DECK_X, DECK_Y = 930, 410         # the pile, bottom right


def text(x, y, words, colour=INK, size=16, align="left", width=None, font=WORD_FONT):
    """Words with a shadow, so they read on a dark, busy picture."""
    draw_set_font(font, size)
    draw_set_halign(align)
    draw_set_color(SHADOW)
    draw_text(x + 2, y + 2, words, width)
    draw_set_color(colour)
    draw_text(x, y, words, width)
    draw_set_halign("left")


def title(x, y, words, colour=GOLD, size=28, align="left"):
    text(x, y, words, colour, size, align, None, TITLE_FONT)


def panel(x1, y1, x2, y2, alpha=0.88, fill="#17110e", edge="#5a4632"):
    """A dark slab with a worn bronze edge."""
    draw_set_alpha(alpha)
    draw_set_color(fill)
    draw_rect(x1, y1, x2, y2)
    draw_set_alpha(1)
    draw_set_color(edge)
    draw_rect(x1, y1, x2, y2, True)
    draw_set_color("#2a2018")
    draw_rect(x1 + 3, y1 + 3, x2 - 3, y2 - 3, True)


def frame_of(c):
    return SUITS.index(c["suit"]) * len(RANKS) + RANKS.index(c["rank"])


def draw_card(c, x, y, down=False, alpha=1.0, size=1.0, glow=None):
    """A card with its top left at (x, y). Face down shows its back. `glow` is a
    colour to ring it with (picked, or scoring)."""
    w, h = CARD_W * size, CARD_H * size
    draw_set_alpha(0.45 * alpha)
    draw_set_color("#000000")
    draw_rect(x + 4, y + 6, x + w + 4, y + h + 6)
    draw_set_alpha(1)
    if glow:
        draw_set_alpha(0.5 * alpha)
        draw_set_color(glow)
        draw_rect(x - 4, y - 4, x + w + 4, y + h + 4)
        draw_set_alpha(1)
    if down:
        draw_sprite_ext("card_back", 0, x, y, CARD_SCALE * size, CARD_SCALE * size, 0, "white", alpha)
    else:
        draw_sprite_ext("card", frame_of(c), x, y, CARD_SCALE * size, CARD_SCALE * size, 0, "white", alpha)


def card_words(c):
    r = c["rank"]
    return f"{RANK_NAMES.get(r, str(r))} of {SUIT_NAMES[c['suit']]}"


def number(n):
    """12345 → 12,345"""
    return f"{int(n):,}"


def vignette(strength):
    """The dark closing in from the edges: bands of black, thicker as Dread grows."""
    bands = 10
    for i in range(bands):
        a = strength * (1 - i / bands) * 0.12
        d = i * 14
        draw_set_alpha(a)
        draw_set_color("#000000")
        draw_rect(0, 0, VIEW_W, d + 14)
        draw_rect(0, VIEW_H - d - 14, VIEW_W, VIEW_H)
        draw_rect(0, 0, d + 14, VIEW_H)
        draw_rect(VIEW_W - d - 14, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)


def flicker(t, x, y, r, colour="#f0a040", strength=0.12):
    """Candlelight: soft rings that breathe unevenly."""
    k = 0.85 + 0.1 * math.sin(t * 0.13) + 0.05 * math.sin(t * 0.37 + 1.7)
    for i, f in enumerate((1.0, 0.7, 0.45)):
        draw_set_alpha(strength * (i + 1) / 3)
        draw_set_color(colour)
        draw_circle(x, y, r * f * k)
    draw_set_alpha(1)


def dread_candle(run, x, y, t):
    """The Dread meter: a candle burning down as Dread rises, its flame at the top,
    with the level's name under it. (x, y) is the top left of a 64 × 150 box."""
    d = run["dread"] / DREAD_MOST
    lvl = dread_level(run)
    top = y + 26 + d * 92                  # the wax's top falls as Dread rises
    if run["dread"] < DREAD_MOST:
        flicker(t, x + 32, top - 6, 46 - lvl * 6, "#f0a040", 0.10 + 0.03 * (3 - lvl))
    # the wax: drawn here, so it can burn down; the holder is a picture
    draw_set_color("#cfc2a0")
    draw_rect(x + 20, top, x + 44, y + 124)
    draw_set_color("#e6dcbc")
    draw_rect(x + 22, top, x + 28, y + 124)
    draw_set_color("#b8a882")
    draw_rect(x + 38, top + 4, x + 42, top + 16 + 6 * lvl)      # a drip, longer as fear grows
    draw_set_color("#2a2018")
    draw_line(x + 32, top, x + 32, top - 6)                     # the wick
    draw_sprite_ext("candlestick", 0, x, y + 104, 1, 1, 0, "white", 1)
    if run["dread"] < DREAD_MOST:
        wob = math.sin(t * 0.2) * 1.5
        draw_set_color("#ffcf6a")
        draw_ellipse(x + 26 + wob, top - 26, x + 38 + wob, top - 6)
        draw_set_color("#fff4c8")
        draw_ellipse(x + 29 + wob, top - 18, x + 35 + wob, top - 8)


def dread_colour(run):
    return [DIM, "#d0b070", EMBER, RED][dread_level(run)]


# ---- phase 2: relics, rites, tomes, marks

WARE_X, WARE_W, WARE_GAP = 262, 176, 14  # the Peddler's four wares
SHELF_X, SHELF_Y = PANEL_W + 16, 12     # the relics you carry, along the top of the table
SLOT = 64
SLOT_GAP = 8


def shelf_xy(i):
    return SHELF_X + i * (SLOT + SLOT_GAP), SHELF_Y


def relic_icon(key, x, y, size=SLOT, alpha=1.0):
    """A relic's picture in a size × size box, top left (x, y)."""
    draw_sprite_ext(f"relic_{key}", 0, x, y, size / 128, size / 128, 0, "white", alpha)


def relic_shelf(run, pop=None, pop_t=0):
    """Your relics in their slots, the empty ones dim; `pop` is a relic just now adding
    to a hand, which swells a moment."""
    for i in range(RELIC_SLOTS):
        x, y = shelf_xy(i)
        draw_set_alpha(0.55)
        draw_set_color("#0e0a08")
        draw_rect(x, y, x + SLOT, y + SLOT)
        draw_set_alpha(1)
        draw_set_color("#5a4632")
        draw_rect(x, y, x + SLOT, y + SLOT, True)
        if i < len(run["relics"]):
            r = run["relics"][i]
            k = 1 + 0.18 * math.sin(math.pi * pop_t / 12) if (pop == r["key"] and pop_t) else 1
            s = SLOT * k
            relic_icon(r["key"], x + (SLOT - s) / 2, y + (SLOT - s) / 2, s)
            if RELIC_INFO[r["key"]][3] == "grows" and r.get("n", 0):
                text(x + SLOT - 4, y + SLOT - 18, f"+{r['n']}", EMBER, 12, "right")


def relic_under(run, mx, my):
    """The relic on the shelf under the pointer, or None."""
    for i, r in enumerate(run["relics"]):
        x, y = shelf_xy(i)
        if x <= mx <= x + SLOT and y <= my <= y + SLOT:
            return r["key"]
    return None


def tooltip(x, y, head, words, foot=""):
    """A dark note with a name and what it does, kept on the screen."""
    w = 270
    h = 64 + (18 if foot else 0) + 18 * (len(words) // 38)
    x = clamp(x, 6, VIEW_W - w - 6)
    y = clamp(y, 6, VIEW_H - h - 6)
    panel(x, y, x + w, y + h, 0.97, "#120d0a", "#8a6a3e")
    text(x + 12, y + 8, head, GOLD, 16, "left", None, TITLE_FONT)
    text(x + 12, y + 34, words, INK, 14, "left", w - 24)
    if foot:
        text(x + 12, y + h - 24, foot, DIM, 13)


def relic_tip(key, x, y, foot=""):
    name, words, price, _, _ = RELIC_INFO[key]
    tooltip(x, y, name, words, foot)


def rite_tip(key, x, y, foot=""):
    name, words, *_ = RITE_INFO[key]
    tooltip(x, y, f"Rite of {name}", words, foot)


def ware_icon(kind, key, x, y, size):
    if kind == "relic":
        relic_icon(key, x, y, size)
    elif kind == "rite":
        draw_sprite_ext(f"rite_{key}", 0, x, y, size / 128, size / 128, 0, "white", 1)
    else:
        draw_sprite_ext("tome", 0, x, y, size / 128, size / 128, 0, "white", 1)


def ware_words(run, kind, key):
    """(name, what it does) for anything the Peddler sells."""
    if kind == "relic":
        return RELIC_INFO[key][0], RELIC_INFO[key][1]
    if kind == "rite":
        return f"Rite of {RITE_INFO[key][0]}", RITE_INFO[key][1]
    dl, df = LEVEL_UP[key]
    return f"Tome: {HAND_NAMES[key]}", f"{HAND_NAMES[key]} goes up to level {level_of(run, key) + 1}: +{dl} Light, +{df} Flame"


MARK_COLOURS = {"gilded": "#e8b85a", "waxed": "#d0503a", "blooded": "#9a1a2a", "rotten": "#5a7a3a"}


def draw_mark(c, x, y, alpha=1.0, size=1.0):
    """A marked card's ribbon across its foot, in the mark's colour, with its name."""
    m = c.get("mark")
    if not m:
        return
    w, h = CARD_W * size, CARD_H * size
    draw_set_alpha(0.9 * alpha)
    draw_set_color(MARK_COLOURS[m])
    draw_rect(x + 4, y + h - 22 * size, x + w - 4, y + h - 6 * size)
    draw_rect(x + 1, y + 1, x + w - 1, y + h - 1, True)
    draw_rect(x + 2, y + 2, x + w - 2, y + h - 2, True)
    draw_set_alpha(alpha)
    text(x + w / 2, y + h - 22 * size, MARK_NAMES[m], "#1a0e08" if m == "gilded" else INK, round(11 * size), "center")
    draw_set_alpha(1)


# ---- phase 3: fear you can see

WHISPERS = ["turn back", "it sees you", "the light is dying", "you were never meant to be here",
            "closer", "it is hungry", "no one is coming", "listen", "the candle lies", "stay"]


def whispers(run, t):
    """Words that drift up out of the dark once you're Fearful, more of them Haunted: each
    lives a few seconds at a place chosen from its own number, so they come and go."""
    lvl = dread_level(run)
    if lvl < 2:
        return
    many = 2 if lvl == 2 else 4
    life = 240
    for k in range(many):
        n = (t + k * life // many) // life
        age = (t + k * life // many) % life
        h = (n * 7919 + k * 104729 + run["seed"]) % 100000
        x = PANEL_W + 60 + h % (VIEW_W - PANEL_W - 160)
        y = 150 + (h // 7) % 200 - age * 0.15
        a = min(1, age / 40, (life - age) / 40) * (0.35 if lvl == 2 else 0.55)
        draw_set_alpha(a)
        text(x, y, WHISPERS[h % len(WHISPERS)], "#b8a0a0", 15, "left", None, TITLE_FONT)
    draw_set_alpha(1)


def haunt_tint(run):
    """Haunted: the room goes a little red."""
    if dread_level(run) >= 3:
        draw_set_alpha(0.12)
        draw_set_color("#5a0a08")
        draw_rect(0, 0, VIEW_W, VIEW_H)
        draw_set_alpha(1)


def trait_words(run):
    return ", ".join(TRAIT_INFO[k][0] for k in run.get("traits", []))


# ---- phase 4: award toasts

def draw_toasts():
    """A new award, one at a time, sliding in at the top; each shows a few seconds. Called
    from every screen's draw_gui, so one earned anywhere is seen."""
    toasts = getattr(global_vars, "toasts", None)
    if not toasts:
        return
    key, left = toasts[0]
    toasts[0][1] -= 1
    if toasts[0][1] <= 0:
        toasts.pop(0)
    a = min(1, left / 20, (200 - left) / 15 + 0.01)
    x1, x2 = VIEW_W / 2 - 200, VIEW_W / 2 + 200
    y = 8 - (1 - a) * 40
    draw_set_alpha(a)
    panel(x1, y, x2, y + 58, 0.96, "#1a1206", GOLD)
    draw_sprite_ext("award", 0, x1 + 8, y + 5, 48 / 128, 48 / 128, 0, "white", a)
    name, how = AWARD_INFO[key]
    text(x1 + 66, y + 6, f"Award: {name}", GOLD, 17, "left", None, TITLE_FONT)
    text(x1 + 66, y + 32, how, INK, 14)
    draw_set_alpha(1)
