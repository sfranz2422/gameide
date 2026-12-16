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
TITLE_FONT, WORD_FONT = "Cinzel", "Alegreya"
PANEL_W = 236                     # the left-hand column
SQ = 64                           # a square of the board
BX, BY = 262, 32                  # the board's top-left square's corner (a1 is bottom left)
FRAME = 24                        # the board picture's frame round the squares
RIGHT_X = BX + 8 * SQ + FRAME + 12   # the right-hand column (past the frame): the moves so far


def square_xy(s):
    """The top left of square s on the screen: White at the bottom."""
    return BX + file_of(s) * SQ, BY + (7 - rank_of(s)) * SQ


def square_at(x, y):
    """The square under a point, or None off the board."""
    f = int((x - BX) // SQ)
    r = 7 - int((y - BY) // SQ)
    if 0 <= f < 8 and 0 <= r < 8 and x >= BX and y >= BY:
        return sq(f, r)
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


def side_panel(run, t):
    """The left-hand column during a match: where you are, the Warden and their curse, and Dread."""
    panel(0, 0, PANEL_W, VIEW_H, 0.9)
    title(18, 14, f"Floor {run['floor']}", GOLD, 26)
    text(18, 52, CHAMBER_NAMES[chamber(run)], INK, 18, "left", None, TITLE_FONT)
    y = 88
    w = warden(run)
    if w:
        draw_sprite_ext(f"warden_{w}", 0, 14, y, 72 / 256, 72 / 256, 0, "white", 1)
        draw_set_color("#5a4632")
        draw_rect(14, y, 86, y + 72, True)
        text(96, y, WARDEN_NAMES[w], RED, 14, "left", 128, TITLE_FONT)
        text(96, y + 36, WARDEN_CURSES[w], INK, 13, "left", 130)
        y += 104
    depth, _ = mind_of(run)
    text(18, y, f"The dark looks {depth} move{'s' if depth > 1 else ''} ahead.", DIM, 14, "left", PANEL_W - 30)
    text(18, y + 26, f"Matches won {run['won_matches']}, drawn {run['drawn_matches']}, lost {run['lost_matches']}", DIM, 13, "left", PANEL_W - 30)
    dread_box(run, 14, 400, t)


def dread_box(run, x, y, t):
    dread_candle(run, x, y, t)
    lvl = dread_level(run)
    _, name, words = DREAD_LEVELS[lvl]
    text(x + 76, y + 14, f"Dread {run['dread']}", dread_colour(run), 17, "left", None, TITLE_FONT)
    text(x + 76, y + 40, name, dread_colour(run), 15)
    text(x + 76, y + 62, words, DIM, 13, "left", PANEL_W - x - 86)


PIECE_WORDS = {1: "pawn", 2: "knight", 3: "bishop", 4: "rook", 5: "queen", 6: "king"}
RESULT_WORDS = {"checkmate": "by checkmate", "stalemate": "by stalemate: no move, and no check",
                "fifty moves": "fifty moves without a capture or a pawn's step",
                "repetition": "the same position three times", "too little left to mate": "too little left to mate",
                "the dark yields": "the dark yields: it can't save this game", "you yielded": "you yielded the match",
                "dread": "Dread filled you"}
