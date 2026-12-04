# script: screen
# Words, panels and buttons shared by every screen. Everything here draws in screen
# pixels (on_draw_gui), so it stays put while the climb's world scrolls under it.
# Pictures are sprites named as the build names them: zone_<key> (one screen each,
# stacked from the meadow up), pip (the goat: walk 0-1, balloon 2, rocket 3).
import math

INK, SOFT, DARK, CARD = "#1f2a44", "#5a6782", "#0f1626", "#fffdf6"
SKY, SUN, GRASS, BERRY = "#4aa8ff", "#ffcf3a", "#4cbf6a", "#ff5a7a"
HEAD, BODY = "Fredoka", "FredokaBody"


def screen_mouse():
    """The mouse in screen pixels: the climb's camera moves, the buttons don't."""
    return mouse_x - view_x, mouse_y - view_y


def text(x, y, words, colour=INK, size=20, align="left", width=None, font=BODY):
    draw_set_font(font, size)
    draw_set_halign(align)
    draw_set_color(colour)
    draw_text(x, y, words, width)
    draw_set_halign("left")


def head(x, y, words, colour=INK, size=30, align="left", width=None):
    text(x, y, words, colour, size, align, width, HEAD)


def shadow_text(x, y, words, colour="#ffffff", size=30, align="left", font=HEAD):
    """Words over the sky: a soft dark edge so they read on any zone."""
    draw_set_alpha(0.6)
    text(x + 2, y + 3, words, DARK, size, align, None, font)
    draw_set_alpha(1)
    text(x, y, words, colour, size, align, None, font)


def rounded(x1, y1, x2, y2, r, colour, alpha=1.0):
    """A filled box with round corners, in pieces that never overlap: overlapping pieces
    drawn see-through show darker where they cross (the first cards had spots at each corner)."""
    r = max(1, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    draw_set_alpha(alpha)
    draw_set_color(colour)
    draw_rect(x1 + r, y1, x2 - r, y2)
    draw_rect(x1, y1 + r, x1 + r, y2 - r)
    draw_rect(x2 - r, y1 + r, x2, y2 - r)
    n = 6
    for cx, cy, a0 in ((x1 + r, y1 + r, 180), (x2 - r, y1 + r, 270), (x2 - r, y2 - r, 0), (x1 + r, y2 - r, 90)):
        for i in range(n):
            a, b = math.radians(a0 + 90 * i / n), math.radians(a0 + 90 * (i + 1) / n)
            draw_triangle(cx, cy, cx + math.cos(a) * r, cy + math.sin(a) * r, cx + math.cos(b) * r, cy + math.sin(b) * r)
    draw_set_alpha(1)


def card(x1, y1, x2, y2, colour=CARD, alpha=0.96):
    """A paper card with a soft shadow under it."""
    rounded(x1 + 3, y1 + 6, x2 + 3, y2 + 6, 18, DARK, 0.22 * alpha)
    rounded(x1, y1, x2, y2, 18, colour, alpha)


def prompt_words(x, y, words, width):
    """A prompt in big type; a little smaller when it needs two lines, so it clears the clock."""
    draw_set_font(HEAD, 34)
    head(x, y, words, INK, 34 if string_width(words) <= width else 29, "left", width)


def tier_badge(x, y, tier, size=22, align="center"):
    """A tier's name on its colour."""
    name = TIER_NAMES[tier]
    draw_set_font(HEAD, size)
    w = string_width(name) + size
    left = x - w / 2 if align == "center" else x
    rounded(left, y, left + w, y + size * 1.5, size * 0.75, TIER_COLOURS[tier])
    text(left + w / 2, y + size * 0.18, name, DARK if tier in ("worn", "thin", "find") else "#ffffff", size, "center", None, HEAD)


def zone_of(points):
    """The zone Pip is in at this many points."""
    return ZONES[min(len(ZONES) - 1, int(points // ZONE_POINTS))]


def nice(n):
    return f"{int(n):,}"


# ---------------------------------------------------------------- buttons

def make_button(x, y, wide, high, words, act, arg=None, size=22, colour=BERRY):
    b = instance_create(0, 0, "Button")
    b.bx, b.by, b.wide, b.high = x, y, wide, high
    b.words, b.act, b.arg, b.size, b.colour = words, act, arg, size, colour
    return b


def over(b):
    mx, my = screen_mouse()
    return b.bx <= mx <= b.bx + b.wide and b.by <= my <= b.by + b.high


def draw_button(b, down=False):
    lift = 0 if down else 5
    rounded(b.bx, b.by + 5, b.bx + b.wide, b.by + b.high + 5, 14, DARK, 0.35)
    fill = b.colour
    rounded(b.bx, b.by + 5 - lift, b.bx + b.wide, b.by + b.high + 5 - lift, 14, fill)
    if over(b) and not down:
        rounded(b.bx, b.by + 5 - lift, b.bx + b.wide, b.by + b.high + 5 - lift, 14, "#ffffff", 0.18)
    text(b.bx + b.wide / 2, b.by + b.high / 2 - b.size * 0.62 + 5 - lift, b.words,
         "#ffffff" if b.colour not in (CARD, SUN) else INK, b.size, "center", None, HEAD)


# ---------------------------------------------------------------- the climb

def pip_spot(h):
    """Where Pip stands at h points: up one screen every ZONE_POINTS, wandering left and
    right along the way so it looks like a path."""
    x = PIP_X + math.sin(h / 23) * PIP_WANDER
    y = WORLD_H - PIP_FOOT - h * VIEW_H / ZONE_POINTS
    return x, y


def place_pip(p):
    x, y = pip_spot(p.h)
    if abs(x - getattr(p, "x", x)) > 0.01:
        p.face = 1 if x > p.x else -1        # facing the way Pip's going
    elif not hasattr(p, "face"):
        p.face = 1
    p.x, p.y = x, y
    camera_set(0, max(0, min(WORLD_H - VIEW_H, y - PIP_ON_SCREEN)))
