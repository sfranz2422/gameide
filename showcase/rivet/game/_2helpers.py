# script: helpers
# What every object shares: the keys, the game kept between levels (one dict,
# saved whole), points, lives and bolts. Objects can't share methods in GameIDE,
# but they can all call the functions in a script.
import math


def approach(value, target, step):
    """Moves value towards target by at most step."""
    if value < target:
        return min(value + step, target)
    return max(value - step, target)


def sign(v):
    return (v > 0) - (v < 0)


def set_anim(inst, sprite, speed=1):
    """Changes an instance's animation from its first frame, only if it's a new one."""
    if inst.sprite != sprite:
        inst.sprite = sprite
        inst.image_index = 0
    inst.image_speed = speed


def clock():
    """Steps since the game started (each screen's controller counts them: tick())."""
    return getattr(global_vars, "t", 0)


def tick():
    global_vars.t = clock() + 1
    if getattr(global_vars, "toasts", None):
        global_vars.toast_time = getattr(global_vars, "toast_time", 0) + 1
        if global_vars.toast_time > 200:
            global_vars.toasts.pop(0)
            global_vars.toast_time = 0


def earn(key):
    """An award, kept across games and told once. Not while looking round."""
    if touring():
        return
    kept = save_get("awards", [])
    if key in kept:
        return
    save_set("awards", kept + [key])
    global_vars.toasts = getattr(global_vars, "toasts", []) + [next(n for k, n, _ in AWARDS if k == key)]
    sound_play("oneup")


def draw_toast():
    if getattr(global_vars, "toasts", None):
        draw_set_alpha(0.85)
        draw_set_color("#10131c")
        draw_rect(VIEW_W / 2 - 220, 34, VIEW_W / 2 + 220, 66)
        draw_set_alpha(1)
        draw_set_font("Pixel", 16)
        draw_set_halign("center")
        draw_set_color("#ffe08a")
        draw_text(VIEW_W / 2, 42, f"AWARD: {global_vars.toasts[0]}")
        draw_set_halign("left")


# ---------------------------------------------------------------- the keys
# Keyboard either way round, or a gamepad, so whoever plays uses what they like.

def input_x():
    right = keyboard_check("right") or keyboard_check("d") or gamepad_check("right") or gamepad_axis("left_x") > 0.4
    left = keyboard_check("left") or keyboard_check("a") or gamepad_check("left") or gamepad_axis("left_x") < -0.4
    return right - left


def input_down():
    return keyboard_check("down") or keyboard_check("s") or gamepad_check("down") or gamepad_axis("left_y") > 0.5


def jump_pressed():
    return (keyboard_check_pressed("space") or keyboard_check_pressed("z") or keyboard_check_pressed("up")
            or keyboard_check_pressed("w") or keyboard_check_pressed("k") or gamepad_check_pressed("a"))


def jump_held():
    return (keyboard_check("space") or keyboard_check("z") or keyboard_check("up")
            or keyboard_check("w") or keyboard_check("k") or gamepad_check("a"))


def run_held():
    """Run, and Spark Rivet's throw: X, Shift or J."""
    return (keyboard_check("x") or keyboard_check("shift") or keyboard_check("j")
            or gamepad_check("x") or gamepad_check("b"))


def run_pressed():
    return (keyboard_check_pressed("x") or keyboard_check_pressed("shift") or keyboard_check_pressed("j")
            or gamepad_check_pressed("x") or gamepad_check_pressed("b"))


def confirm_pressed():
    return (keyboard_check_pressed("enter") or keyboard_check_pressed("space") or keyboard_check_pressed("z")
            or keyboard_check_pressed("x") or keyboard_check_pressed("k") or gamepad_check_pressed("a")
            or gamepad_check_pressed("start"))


def dir_pressed():
    """The way an arrow was just pressed, as (dx, dy), or (0, 0)."""
    if keyboard_check_pressed("right") or keyboard_check_pressed("d") or gamepad_check_pressed("right"):
        return 1, 0
    if keyboard_check_pressed("left") or keyboard_check_pressed("a") or gamepad_check_pressed("left"):
        return -1, 0
    if keyboard_check_pressed("up") or keyboard_check_pressed("w") or gamepad_check_pressed("up"):
        return 0, -1
    if keyboard_check_pressed("down") or keyboard_check_pressed("s") or gamepad_check_pressed("down"):
        return 0, 1
    return 0, 0


# ---------------------------------------------------------------- the game between levels

def new_game():
    return {"world": 1, "node": "start", "cleared": [], "lives": START_LIVES, "score": 0,
            "bolts": 0, "power": SMALL, "checkpoints": {}, "best": 0, "items": []}


def game():
    """The game in progress (made fresh if there's none)."""
    g = getattr(global_vars, "game", None)
    if g is None:
        g = save_get("game") or new_game()
        for k, v in new_game().items():      # a save from an older version gets anything new
            g.setdefault(k, v)
        global_vars.game = g
    return g


def touring():
    """Looking round with the cheat word: every level is open, and nothing is kept: no save,
    no score on the board, no lives lost. Typing the word again puts the real game back."""
    return getattr(global_vars, "tour", False)


def set_tour(on):
    global_vars.tour = on
    real = save_get("game") or new_game()
    global_vars.game = {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v) for k, v in real.items()}
    for k, v in new_game().items():
        global_vars.game.setdefault(k, v)


def tour_typed():
    """True as the cheat word is finished, a letter at a time."""
    n = getattr(global_vars, "typed", 0)
    if keyboard_check_pressed(TOUR_WORD[n]):
        n += 1
    elif any(keyboard_check_pressed(c) for c in TOUR_WORD):
        n = 1 if keyboard_check_pressed(TOUR_WORD[0]) else 0
    done = n == len(TOUR_WORD)
    global_vars.typed = 0 if done else n
    return done


def keep():
    """Saves the game, and puts the best score on the school's board."""
    if touring():
        return
    g = game()
    g["best"] = max(g["best"], g["score"])
    if g["score"] >= POINTS_AWARD:
        earn("points")
    save_set("game", g)
    high_score(g["best"])


def add_points(n, x=None, y=None):
    g = game()
    g["score"] += n
    if x is not None:
        p = instance_create(x, y, "Popup")
        p.words = str(n)


def add_life(x=None, y=None):
    g = game()
    g["lives"] = min(99, g["lives"] + 1)
    sound_play("oneup")
    if x is not None:
        p = instance_create(x, y, "Popup")
        p.words = "+1 RIVET"


def add_bolt(x=None, y=None):
    g = game()
    g["bolts"] += 1
    g["score"] += BOLT_POINTS
    sound_play("bolt", volume=0.5)
    if g["bolts"] >= BOLTS_FOR_LIFE:
        g["bolts"] -= BOLTS_FOR_LIFE
        earn("bolts")
        add_life(x, y)


# ---------------------------------------------------------------- the map's nodes

def world_data(n=None):
    return WORLDS[(n or game()["world"]) - 1]


def node(key, w=None):
    return next(n for n in world_data(w)["nodes"] if n[0] == key)


def neighbours(key, w=None):
    out = []
    for a, b in world_data(w)["links"]:
        if a == key:
            out.append(b)
        elif b == key:
            out.append(a)
    return out


def is_cleared(key):
    g = game()
    return key == "start" or f"{g['world']}:{key}" in g["cleared"]


def can_walk(frm, to):
    """Along a path from one node to the next: past a node only once it's cleared
    (or back to one already cleared)."""
    return to in neighbours(frm) and (touring() or is_cleared(frm) or is_cleared(to))


def step_towards(frm, dx, dy):
    """The node the arrow (dx, dy) leads to from `frm`, or None."""
    _, c, r, _, _ = node(frm)
    for k in neighbours(frm):
        _, c2, r2, _, _ = node(k)
        if (dx and sign(c2 - c) == dx and r2 == r) or (dy and sign(r2 - r) == dy and c2 == c):
            return k
    return None


def map_xy(key):
    """Where a node is drawn on the map (the middle of its cell)."""
    _, c, r, _, _ = node(key)
    return c * TILE + TILE // 2, r * TILE + TILE // 2


def node_of_room(room):
    """(world, node key) of a level's room."""
    for wi, w in enumerate(WORLDS):
        for k, _, _, _, rm in w["nodes"]:
            if rm == room:
                return wi + 1, k
    return None, None


# ---------------------------------------------------------------- in a level

def player():
    found = instances("Player")
    return found[0] if found else None


def on_screen(x, margin=0):
    return view_x - margin <= x <= view_x + VIEW_W + margin


def body_h(power, crouch=False):
    return SMALL_H if power == SMALL or crouch else BIG_H


def overlaps(a, ah, aw, b, bh, bw):
    """Two bottom-middle boxes (x, y = feet) overlap: (inst, height, width) each."""
    return abs(a.x - b.x) < (aw + bw) / 2 and a.y - ah < b.y and b.y - bh < a.y


def chain_points(chain):
    """Points for the n-th enemy in a row without landing; None for a life."""
    return STOMP_CHAIN[chain] if chain < len(STOMP_CHAIN) else None


def score_chain(inst, chain, x, y):
    pts = chain_points(chain)
    if pts is None:
        add_life(x, y)
    else:
        add_points(pts, x, y)
