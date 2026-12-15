# script: screen
# Words, panels and pictures, shared by every screen. The world is zoomed (close in the
# workshop, further out on the road) and these aren't: they're drawn on the glass
# (Draw GUI, 960 x 540).
import math

INK, SHADOW, GOLD, DIM = "#fff4dc", "#241a16", "#ffc93c", "#b8a890"
GOOD, BAD = "#9be36a", "#ff6b4a"
PANEL, PANEL_EDGE = "#3a2c26", "#8a6a4a"
DIRT_FRAMES, CRUST_FRAMES = 32, 8
WORKSHOP_ZOOM, ROAD_ZOOM = 1.75, 1.0
BACK_W = 960


def zoom():
    return VIEW_W / view_width if view_width else 1


def gui_mouse():
    """The pointer on the glass, not in the room."""
    return (mouse_x - view_x) * zoom(), (mouse_y - view_y) * zoom()


def text(x, y, words, colour=INK, size=16, align="left", width=None, font="Fredoka"):
    draw_set_font(font, size)
    draw_set_halign(align)
    draw_set_color(SHADOW)
    draw_text(x + 1, y + 2, words, width)
    draw_set_color(colour)
    draw_text(x, y, words, width)
    draw_set_halign("left")


def title(x, y, words, colour=GOLD, size=30, align="left"):
    """Big letters with a dark edge all round."""
    draw_set_font("Lilita", size)
    draw_set_halign(align)
    draw_set_color(SHADOW)
    edge = max(2, size / 16)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7), (0, 2)):
        draw_text(x + dx * edge, y + dy * edge, words)
    draw_set_color(colour)
    draw_text(x, y, words)
    draw_set_halign("left")


def panel(x1, y1, x2, y2, alpha=0.88):
    """A sheet of old metal, with a screw in each corner."""
    draw_set_alpha(alpha)
    draw_set_color(PANEL)
    draw_rect(x1, y1, x2, y2)
    draw_set_alpha(1)
    draw_set_color(PANEL_EDGE)
    draw_rect(x1, y1, x2, y2, True)
    for x in (x1 + 6, x2 - 6):
        for y in (y1 + 6, y2 - 6):
            draw_circle(x, y, 2)


def stars(x, y, won, size=30, gap=34):
    """Three stars side by side from the middle x, gold where won."""
    for k in range(3):
        draw_sprite_ext("star", 0 if won[k] else 1, x + (k - 1) * gap, y, size / 64, size / 64)


def backdrop():
    """The place behind: the further back, the slower it goes by. Drawn in the room, so
    it's shrunk by however far in the view is."""
    k = 1 / zoom()
    art = world()["art"]
    # Everything reaches a little past the edges: the view moves on after this is worked out.
    draw_sprite_ext("sky" + art, 0, view_x - 24 * k, view_y - 14 * k, k * 1.05, k * 1.05)
    for name, slow, down in (("far", 0.12, 130), ("near", 0.3, 205)):
        # How far the road has climbed or dropped moves them a little too.
        lift = clamp((GROUND_Y - 380 - view_y) * slow * 0.25, -50, 50)
        off = (view_x * slow) % BACK_W
        for side in (0, 1, 2) if off > BACK_W - 30 else (0, 1):
            draw_sprite_ext(name + art, 0, view_x + (side * BACK_W - off) * k, view_y + (down + lift) * k, k, k)


def draw_map(x1, y1, x2, y2):
    """The whole road, small: hills, pits and the flag, and where Bandit is."""
    road = global_vars.road
    wide = road["finish"] + 6 * METER
    k = (x2 - x1) / wide
    mid = (y1 + y2) / 2 + 4
    tall = max(GROUND_Y - min(p[1] for l in road["lines"] for p in l), road["low"] - GROUND_Y, 1)
    v = min(k * 2, (y2 - y1) * 0.42 / tall)

    def at(x, y):
        return x1 + x * k, mid + (y - GROUND_Y) * v

    draw_set_color("#58b4d8")
    for x_1, x_2, top in road["water"]:
        (ax, ay), (bx, by) = at(x_1, top), at(x_2, top)
        draw_rect(ax, ay, bx, ay + max(3, 2.5 * METER * v))
    draw_set_color(world()["map"])
    for points in global_vars.map_lines:
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            draw_line(*at(ax, ay), *at(bx, by), 2)
    draw_set_color("#a98054")
    for b in road["bridges"]:
        draw_line(*at(b["x"], b["y"]), *at(b["x"] + b["planks"] * PLANK, b["y"]), 2)
    draw_set_color("#ff9a5c")
    for _, x, y, n in road["things"]:
        draw_circle(*at(x, y - 20 - n * 20), 1.6)
    fx, fy = at(road["finish"], ground_at(road["finish"]))
    draw_set_color(GOOD)
    draw_line(fx, fy, fx, fy - 12, 2)
    draw_triangle(fx, fy - 12, fx + 8, fy - 9, fx, fy - 6)
    who = global_vars.driver if global_vars.mode != "build" else None
    bx, by = at(min(who.x, wide), who.y) if who is not None else at(START_X + 40, GROUND_Y)
    draw_set_color("#ffffff")
    draw_circle(bx, by - 4, 3.5)


def map_lines(road):
    """The road with fewer points, for the little map: one in two, and every edge, as far as the map goes."""
    out = []
    for line in road["lines"]:
        pts = [p for p in line if p[1] < GROUND_Y + 1900 and p[0] <= road["finish"] + 5 * METER]
        out.append([p for k, p in enumerate(pts) if k % 2 == 0 or k == len(pts) - 1 or pts[k - 1][0] == p[0] or pts[k + 1][0] == p[0]])
    return out
