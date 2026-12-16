# script: screen
# Words, panels, cards and the candle, shared by every screen: Gloomwick's look. Pictures
# are sprites named as the build names them:
#   card (52 frames: suit by suit, 2 to Ace, in SUITS and RANKS order)  card_back
#   table  title_art  path_art  warden_<key>  candlestick (the holder: the wax is drawn)
#   door_<chamber>  coin (a stack, for bets)  purse
# Cards are drawn at half the picture's size, so they stay sharp at full screen.
import math

INK, SHADOW, GOLD, DIM, RED, EMBER = "#efe6d2", "#0b0806", "#e8b85a", "#a89a86", "#c8423a", "#f08a3a"
BLOOD, BONE, VOID, GREEN = "#7a1a16", "#d9d2bf", "#0e0b0a", "#8fc08a"
PURPLE = "#b89ad8"          # omens
TITLE_FONT, WORD_FONT = "Cinzel", "Alegreya"
CARD_W, CARD_H = 84, 118          # a card as drawn
CARD_SCALE = 0.5                  # the picture is twice that
PANEL_W = 236                     # the left-hand column
SHOE_X, SHOE_Y = 900, 185         # where cards come from: under the painted candle, not over it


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
        x = PANEL_W + 60 + h % (VIEW_W - PANEL_W - 260)
        y = 230 + (h // 7) % 60 - age * 0.15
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


# ---- Wickjack's own

def coin(x, y, size=24):
    draw_sprite_ext("coin", 0, x, y, size / 64, size / 64, 0, "white", 1)


def bar(x1, y1, x2, y2, share, colour):
    draw_set_color("#0e0a08")
    draw_rect(x1, y1, x2, y2)
    if share > 0:
        draw_set_color(colour)
        draw_rect(x1 + 2, y1 + 2, x1 + 2 + (x2 - x1 - 4) * min(1, share), y2 - 2)
    draw_set_color("#5a4632")
    draw_rect(x1, y1, x2, y2, True)


def side_panel(run, t):
    """The left-hand column at the table: where you are, the toll, your purse and Dread."""
    panel(0, 0, PANEL_W, VIEW_H, 0.9)
    title(18, 14, f"Floor {run['floor']}", GOLD, 26)
    text(18, 52, CHAMBER_NAMES[chamber(run)], INK, 18, "left", None, TITLE_FONT)
    y = 84
    w = warden(run)
    if w:
        draw_sprite_ext(f"warden_{w}", 0, 14, y, 72 / 256, 72 / 256, 0, "white", 1)
        draw_set_color("#5a4632")
        draw_rect(14, y, 86, y + 72, True)
        text(96, y, WARDEN_NAMES[w], RED, 14, "left", 128, TITLE_FONT)
        if curse(run):
            text(96, y + 36, WARDEN_CURSES[w], INK, 13, "left", 130)
        else:
            text(96, y + 36, "Their curse can't touch you (the Censer of Myrrh).", GREEN, 13, "left", 130)
        y += 86
    elif run.get("omen"):
        o = run["omen"]
        draw_sprite_ext(f"omen_{o}", 0, 14, y, 72 / 128, 72 / 128, 0, "white", 1)
        text(96, y, f"Omen: {OMEN_NAMES[o]}", PURPLE, 14, "left", 128, TITLE_FONT)
        if omen_now(run):
            text(96, y + 36, OMEN_WORDS[o], INK, 13, "left", 130)
        else:
            text(96, y + 36, "It can't touch you (the Censer of Myrrh).", GREEN, 13, "left", 130)
        y += 86
    won, need = run["won"], toll(run)
    text(18, y, f"Toll: {max(0, won)} of {need}" if won >= 0 else f"Toll: {won} of {need}",
         GREEN if won >= need else INK, 17)
    bar(18, y + 26, PANEL_W - 18, y + 40, max(0, won) / need, GREEN if won >= need else GOLD)
    text(18, y + 50, f"Hands left: {run['hands_left']}", INK, 16)
    draw_sprite_ext("purse", 0, 14, y + 74, 34 / 64, 34 / 64, 0, "white", 1)
    text(52, y + 82, f"Purse: {run['purse']}", GOLD, 18)
    text(18, y + 114, f"Bets {min_bet(run['floor'])} to {max_bet(run['floor'])}", DIM, 14)
    dread_box(run, 14, 400, t)


def dread_box(run, x, y, t):
    dread_candle(run, x, y, t)
    lvl = dread_level(run)
    _, name, words = DREAD_LEVELS[lvl]
    text(x + 76, y + 14, f"Dread {run['dread']}", dread_colour(run), 17, "left", None, TITLE_FONT)
    text(x + 76, y + 40, name, dread_colour(run), 15)
    text(x + 76, y + 62, words, DIM, 13, "left", PANEL_W - x - 86)


def hand_words(run, h):
    """What a hand of yours shows under it: its total, soft or not, or ? while a card is down."""
    k = known_total(run, h)
    if k is None:
        return "?"
    t, soft = k
    if t > 21:
        return f"{t}: bust"
    if is_blackjack(run, h):
        return "Blackjack!"
    return f"soft {t}" if soft and t != 21 else str(t)


END_WORDS = {"won": ("Won", GREEN), "blackjack": ("Blackjack!", GOLD), "push": ("Push", DIM),
             "lost": ("Lost", RED), "bust": ("Bust", RED), "gave up": ("Given up", DIM)}


# ---- phase 2: relics and rites

SHELF_X, SHELF_Y, SLOT = PANEL_W + 14, 8, 44


def relic_icon(key, x, y, size, alpha=1.0):
    draw_sprite_ext(f"relic_{key}", 0, x, y, size / 128, size / 128, 0, "white", alpha)


def relic_shelf(run):
    """Your relics in a row along the top of the table, the empty slots dim."""
    for i in range(RELIC_SLOTS):
        x = SHELF_X + i * (SLOT + 6)
        draw_set_alpha(0.55)
        draw_set_color("#0e0a08")
        draw_rect(x, SHELF_Y, x + SLOT, SHELF_Y + SLOT)
        draw_set_alpha(1)
        draw_set_color("#5a4632")
        draw_rect(x, SHELF_Y, x + SLOT, SHELF_Y + SLOT, True)
        if i < len(run["relics"]):
            key = run["relics"][i]
            relic_icon(key, x, SHELF_Y, SLOT, 1 if has(run, key) else 0.3)   # silenced, dim
    # scars and resolve, after a gap: red-edged for a Scar, green for Resolve
    for i, key in enumerate(run["traits"]):
        x = TRAIT_X + i * (SLOT + 6)
        draw_set_color(RED if key in SCAR_KEYS else GREEN)
        draw_rect(x - 2, SHELF_Y - 2, x + SLOT + 2, SHELF_Y + SLOT + 2, True)
        draw_sprite_ext(f"trait_{key}", 0, x, SHELF_Y, SLOT / 128, SLOT / 128, 0, "white", 1)


TRAIT_X = SHELF_X + RELIC_SLOTS * (SLOT + 6) + 24


def trait_under(run, mx, my):
    for i, key in enumerate(run["traits"]):
        x = TRAIT_X + i * (SLOT + 6)
        if x <= mx <= x + SLOT and SHELF_Y <= my <= SHELF_Y + SLOT:
            return key
    return None


def relic_under(run, mx, my):
    for i, key in enumerate(run["relics"]):
        x = SHELF_X + i * (SLOT + 6)
        if x <= mx <= x + SLOT and SHELF_Y <= my <= SHELF_Y + SLOT:
            return key
    return None


def relic_tip(run, key, x, y, foot=""):
    name, words, _ = RELIC_INFO[key]
    if not foot and key in run["relics"] and not has(run, key):
        foot = "Silent here."
    tooltip(x, y, name, words, foot)


def trait_tip(key, x, y):
    name, words = TRAIT_INFO[key]
    tooltip(x, y, name, words, "A Scar: full Dread again puts your candle out." if key in SCAR_KEYS else "Resolve: it lasts the descent.")


def rite_tip(key, x, y, foot=""):
    name, words, _, _ = RITE_INFO[key]
    tooltip(x, y, f"Rite of {name}", words, foot)


def rite_tips(run):
    """What a rite does, under the pointer or the keys' box."""
    for b in instances("Button"):
        if b.act == "rite" and b.shown and b.arg < len(run["rites"]):
            if inside(b, mouse_x, mouse_y) or (keyed() and getattr(global_vars, "focus", None) is b):
                rite_tip(run["rites"][b.arg], b.x + b.wide + 8, b.y - 20, "One use. " + ("Any time." if RITE_INFO[run["rites"][b.arg]][3] == "any" else "On a hand you're playing."))

WARE_X, WARE_W, WARE_GAP = 262, 176, 14  # the Peddler's four wares


# ---- phase 4: award toasts, and where the pilgrims stand

TOAST_STEPS = 200
PILGRIM_X, PILGRIM_DX = 40, 322
PILGRIM_Y, PILGRIM_DY = 74, 236


def draw_toasts():
    """A new award, one at a time, sliding in at the top; each shows a few seconds. Called
    at the end of every screen's draw_gui, so one earned anywhere is seen."""
    toasts = getattr(global_vars, "toasts", None)
    if not toasts:
        return
    key, left = toasts[0]
    toasts[0][1] -= 1
    if toasts[0][1] <= 0:
        toasts.pop(0)
    a = min(1, left / 20, (TOAST_STEPS - left) / 15 + 0.01)
    x1, x2 = VIEW_W / 2 - 200, VIEW_W / 2 + 200
    y = 8 - (1 - a) * 40
    draw_set_alpha(a)
    panel(x1, y, x2, y + 58, 0.96, "#1a1206", GOLD)
    draw_sprite_ext("award", 0, x1 + 8, y + 5, 48 / 128, 48 / 128, 0, "white", a)
    name, how = AWARD_INFO[key]
    title(x1 + 66, y + 6, f"Award: {name}", GOLD, 17)
    text(x1 + 66, y + 32, how, INK, 14)
    draw_set_alpha(1)
