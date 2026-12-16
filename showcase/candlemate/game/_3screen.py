# script: screen
# Words, panels and the candle, shared by every screen: Gloomwick's look. Pictures are sprites
# named as the build names them:
#   piece (12 frames: White's pawn, knight, bishop, rook, queen, king, then Black's)
#   board (the 8 x 8 squares inside a 24-pixel frame)  title_art  path_art  room_art
#   warden_<key>  door_<chamber>  candlestick (the holder: the wax is drawn)
# Pieces are drawn at half the picture's size, so they stay sharp at full screen.
import math

INK, SHADOW, GOLD, DIM, RED, EMBER = "#efe6d2", "#0b0806", "#e8b85a", "#a89a86", "#c8423a", "#f08a3a"
BLOOD, BONE, VOID, GREEN = "#7a1a16", "#d9d2bf", "#0e0b0a", "#8fc08a"
PURPLE = "#b48ad0"          # omens
TITLE_FONT, WORD_FONT = "Cinzel", "Alegreya"
PANEL_W = 236                     # the left-hand column
SQ = 64                           # a square of the board
BX, BY = 262, 32                  # the board's top-left square's corner (a1 is bottom left)
FRAME = 24                        # the board picture's frame round the squares
RIGHT_X = BX + 8 * SQ + FRAME + 12   # the right-hand column (past the frame): the moves so far


def flipped():
    """Black's view in a duel: the board turned round, Black at the bottom."""
    return getattr(global_vars, "flip", False)


def square_xy(s):
    """The top left of square s on the screen: White at the bottom (Black, flipped)."""
    f, r = file_of(s), rank_of(s)
    if flipped():
        f, r = 7 - f, 7 - r
    return BX + f * SQ, BY + (7 - r) * SQ


def square_at(x, y):
    """The square under a point, or None off the board."""
    f = int((x - BX) // SQ)
    r = 7 - int((y - BY) // SQ)
    if 0 <= f < 8 and 0 <= r < 8 and x >= BX and y >= BY:
        return sq(7 - f, 7 - r) if flipped() else sq(f, r)
    return None


def piece_frame(p):
    return (p - 1) if p > 0 else (-p - 1 + 6)


def draw_piece(p, x, y, alpha=1.0, colour="white"):
    draw_sprite_ext("piece", piece_frame(p), x, y, SQ / 128, SQ / 128, 0, colour, alpha)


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
        x = BX + 30 + h % (8 * SQ - 200)
        y = BY + 140 + (h // 7) % 200 - age * 0.15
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


RELIC_Y = 262                     # the left column's rows: your relics…
RITE_Y = 316                      # …and your rites (buttons, made by set_buttons)
SLOT = 40


def side_panel(run, t):
    """The left-hand column during a match: where you are, the Warden and their curse, your
    gold, relics and rites, and Dread."""
    panel(0, 0, PANEL_W, VIEW_H, 0.9)
    title(18, 14, f"Floor {run['floor']}", GOLD, 26)
    text(18, 52, CHAMBER_NAMES[chamber(run)], INK, 18, "left", None, TITLE_FONT)
    w = warden(run)
    if w:
        y = 84
        draw_sprite_ext(f"warden_{w}", 0, 14, y, 64 / 256, 64 / 256, 0, "white", 1)
        draw_set_color("#5a4632")
        draw_rect(14, y, 78, y + 64, True)
        name = WARDEN_NAMES[w]
        # one line always: the Deep's longer names, wrapped, ran into the curse under them
        text(88, y - 2, name, RED, 14 if len(name) <= 16 else 11, "left", None, TITLE_FONT)
        words = WARDEN_CURSES[w] if curse(run) else "The Censer of Myrrh wards off the curse."
        text(88, y + 20, words, INK, 12, "left", 140)
    elif run.get("omen"):
        omen_block(run, 14, 84, 64, 12)
    depth, _ = mind_of(run)
    text(18, 160, f"The dark looks {depth} move{'s' if depth > 1 else ''} ahead.", DIM, 14, "left", PANEL_W - 30)
    if run.get("traits"):
        trait_row(run, 18, TRAIT_Y)
    else:
        text(18, 182, f"Won {run['won_matches']}, drawn {run['drawn_matches']}, lost {run['lost_matches']}", DIM, 13)
    gold_line(run, 18, 212)
    relic_row(run, 14, RELIC_Y)
    dread_box(run, 14, 420, t)


def omen_block(run, x, y, size, words_size):
    """The omen on this match: its picture, name and what it does (or that it's warded off)."""
    o = run["omen"]
    draw_sprite_ext(f"omen_{o}", 0, x, y, size / 128, size / 128, 0, "white", 1)
    draw_set_color("#5a4632")
    draw_rect(x, y, x + size, y + size, True)
    text(x + size + 10, y - 2, f"Omen: {OMEN_NAMES[o]}", PURPLE, words_size + 2, "left", None, TITLE_FONT)
    words = OMEN_WORDS[o] if omen_now(run) else "The Censer of Myrrh wards it off."
    text(x + size + 10, y + words_size + 8, words, INK, words_size, "left", 140 if size < 80 else 360)


TRAIT_Y = 178
TRAIT = 26


def trait_row(run, x0, y):
    """Your Scars and Resolve, small, in the order the dark left them."""
    for i, k in enumerate(run.get("traits", [])):
        x = x0 + i * (TRAIT + 6)
        draw_sprite_ext(f"trait_{k}", 0, x, y, TRAIT / 128, TRAIT / 128, 0, "white", 1)
        draw_set_color(RED if k in SCAR_KEYS else GREEN)
        draw_rect(x - 1, y - 1, x + TRAIT + 1, y + TRAIT + 1, True)


def trait_under(run, x0, y, mx, my):
    for i, k in enumerate(run.get("traits", [])):
        x = x0 + i * (TRAIT + 6)
        if x <= mx <= x + TRAIT and y <= my <= y + TRAIT:
            return k
    return None


def trait_tip(k, x, y):
    name, words = TRAIT_INFO[k]
    tooltip(x, y, name, words, "A Scar: it lasts the descent." if k in SCAR_KEYS else "Resolve: it lasts the descent.")


def gold_line(run, x, y):
    draw_sprite_ext("coin", 0, x, y - 2, 26 / 64, 26 / 64, 0, "white", 1)
    text(x + 32, y, f"{run['gold']} gold", GOLD, 17, "left", None, TITLE_FONT)
    army = run.get("army", [])
    for i, kind in enumerate(army):            # your recruits, small, after the gold
        draw_sprite_ext("piece", piece_frame(kind), x + 112 + i * 24, y - 6, 30 / 128, 30 / 128, 0, "white", 1)


def relic_icon(key, x, y, size, alpha=1.0):
    draw_sprite_ext(f"relic_{key}", 0, x, y, size / 128, size / 128, 0, "white", alpha)


def relic_row(run, x0, y):
    """Your relics in a row, the empty slots dim."""
    for i in range(RELIC_SLOTS):
        x = x0 + i * (SLOT + 4)
        draw_set_alpha(0.55)
        draw_set_color("#0e0a08")
        draw_rect(x, y, x + SLOT, y + SLOT)
        draw_set_alpha(1)
        draw_set_color("#5a4632")
        draw_rect(x, y, x + SLOT, y + SLOT, True)
        if i < len(run["relics"]):
            key = run["relics"][i]
            relic_icon(key, x, y, SLOT, 1.0 if key in awake(run) else 0.3)     # a silenced relic is dim


def relic_under(run, x0, y, mx, my):
    for i, key in enumerate(run["relics"]):
        x = x0 + i * (SLOT + 4)
        if x <= mx <= x + SLOT and y <= my <= y + SLOT:
            return i, key
    return None


def relic_tip(run, key, x, y, foot=""):
    name, words, _ = RELIC_INFO[key]
    tooltip(x, y, name, words, foot)


def rite_tip(key, x, y, foot=""):
    name, words, _, _ = RITE_INFO[key]
    tooltip(x, y, f"Rite of {name}", words, foot)


def side_tips(run):
    """What a relic or rite in the left column does, under the pointer."""
    got = relic_under(run, 14, RELIC_Y, mouse_x, mouse_y)
    if got:
        relic_tip(run, got[1], PANEL_W + 6, RELIC_Y - 10, "" if got[1] in awake(run) else "Silent here.")
    k = trait_under(run, 18, TRAIT_Y, mouse_x, mouse_y)
    if k:
        trait_tip(k, PANEL_W + 6, TRAIT_Y - 10)
    for b in instances("Button"):
        if b.act == "rite" and b.shown and b.arg < len(run["rites"]) and inside(b, mouse_x, mouse_y):
            key = run["rites"][b.arg]
            rite_tip(key, PANEL_W + 6, b.y - 20, "One use. " + ("Any time." if RITE_INFO[key][3] == "any" else "On your move."))


def dread_box(run, x, y, t):
    dread_candle(run, x, y, t)
    lvl = dread_level(run)
    _, name, words = DREAD_LEVELS[lvl]
    text(x + 76, y + 14, f"Dread {run['dread']}", dread_colour(run), 17, "left", None, TITLE_FONT)
    text(x + 76, y + 40, name, dread_colour(run), 15)
    text(x + 76, y + 62, words, DIM, 13, "left", PANEL_W - x - 86)


def host_words(run):
    """The dark's host in words: "a knight and a bishop"."""
    names = [f"a {PIECE_WORDS[k]}" for k in host(run)]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


WARE_X, WARE_W, WARE_GAP = 262, 176, 14  # the Peddler's four wares

PIECE_WORDS = {1: "pawn", 2: "knight", 3: "bishop", 4: "rook", 5: "queen", 6: "king"}
RESULT_WORDS = {"checkmate": "by checkmate", "stalemate": "by stalemate: no move, and no check",
                "fifty moves": "fifty moves without a capture or a pawn's step",
                "repetition": "the same position three times", "too little left to mate": "too little left to mate",
                "the dark yields": "the dark yields: it can't save this game", "you yielded": "you yielded the match",
                "dread": "Dread filled you", "the light gutters out": "the light gutters out: 40 moves and no win"}


PILGRIM_X, PILGRIM_DX = 40, 322         # the Pilgrims screen's cards
PILGRIM_Y, PILGRIM_DY = 74, 236
TOAST_STEPS = 200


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
