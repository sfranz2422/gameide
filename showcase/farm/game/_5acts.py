# script: acts
# What every Button does, and what a tap or a drag does on the map. All of it is
# here, so a click, a tap on a phone, the keys and a pad end up in the same place.
#
#   Tap bare soil        it's chosen, and the seed bar opens: tap a seed to plant it
#   Drag from a seed     every bare field the pointer crosses is planted
#   Tap a ripe field     it's harvested; drag from it and every ripe field crossed is
#   Tap a growing field  how long it has left
#   Tap the barn         what's in it, to sell; the board: the orders
#   Tap an animal home   collect what's ready and feed the hungry; nothing to do: its window
#   Tap a factory        collect what's finished; nothing finished: its window, to make more
#   Tap a house          collect its rent; not ready: its window. The farm stand: its visitors
#   Build window         Farm, Factories, Industry, Houses and Town tabs; Move picks up something built and puts it down
#   Upgrade              in a factory's, an animal home's or a house's window (a town building: tap it)
#   Tap a tree or rock   cleared with its tool from the kit; on land not bought yet: the land's window
#   Tap a fruit tree     its fruit picked; the station: the train's window
#   The trophy           the Awards window: this week's event, the season, the achievements
#   Drag anywhere else   the map moves (laying roads, the drag lays them)
import math
import random

SHOP_ROW = 44               # the Build window's rows: ten of them fit the screen
SHOP_ONE_COLUMN = 10        # more rows than this (13 factories), and they go in two columns


def shop_layout(n):
    """The Build window's width and columns for n rows."""
    return (980, 2) if n > SHOP_ONE_COLUMN else (660, 1)


def shop_slot(i, n, x1, y1):
    """Where row i of n starts, and how wide its words and button are."""
    w, cols = shop_layout(n)
    per = -(-n // cols)
    col, row = divmod(i, per)
    col_w = w // cols
    return {"x": x1 + col * col_w, "y": y1 + 56 + row * SHOP_ROW,
            "words": 370 if cols == 1 else 270, "button_x": x1 + col * col_w + (450 if cols == 1 else 330),
            "button_w": 180 if cols == 1 else 150}
DRAG_START = 10             # pixels a press must move before it's a drag, not a tap
HUD_H = 52                  # the bar along the top
PAN_KEYS = 12               # pixels a step the arrows move the view when it follows the cursor

_order = [0]


def farm():
    return global_vars.farm


def make_button(x, y, wide, high, words, act, arg=None, size=16, in_panel=False):
    b = instance_create(x, y, "Button")
    b.wide, b.high, b.words, b.act, b.arg, b.size, b.in_panel = wide, high, words, act, arg, size, in_panel
    _order[0] += 1
    b.order = _order[0]
    return b


def say(words, colour=INK):
    global_vars.said = [words, colour, 150]


# ---- townspeople walking the roads (each a Person)

# Where visitors wait by the farm stand (fractions of tiles: a little queue beside it).
VISITOR_SPOTS = [(11.1, 4.3), (11.55, 3.75), (12.0, 3.2), (12.45, 2.65)]


def start_walk(o, f):
    """A walker starts on a road tile (the town's own if there are any), going nowhere yet."""
    roads = sorted(all_roads(f))
    mine = [tuple(r) for r in f["roads"]]
    o.at = o.to = random.choice(mine or roads)
    o.came = None
    o.k = WALK_STEPS
    o.wx, o.wy = tile_xy(*o.at)


def walk_step(o, f):
    """One step of the game along the way; at a tile, the next one: any road next to it
    but the one it came from (back only at a dead end). A road taken away from under
    it, it starts again somewhere else."""
    o.k += 1
    if o.k >= WALK_STEPS:
        roads = all_roads(f)
        o.came, o.at = o.at, o.to
        if o.at not in roads:
            start_walk(o, f)
            return
        ways = [(o.at[0] + a, o.at[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        ways = [w for w in ways if w in roads]
        onward = [w for w in ways if w != o.came]
        o.to = random.choice(onward or ways or [o.at])
        o.k = 0
    a = o.k / WALK_STEPS
    x0, y0 = tile_xy(*o.at)
    x1, y1 = tile_xy(*o.to)
    o.wx, o.wy = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a


# ---- trees, rocks and signs standing still (Props)

def make_prop(owner, kind, gx, gy):
    """A Prop standing on a tile; a tree or rock goes in the Farm's `props`, to be found
    again when it's cleared."""
    x, y = tile_xy(gx, gy)
    o = instance_create(x, y, "Prop")
    o.sprite = kind
    o.gx, o.gy = gx, gy
    o.depth = -y
    if kind != "sign":
        owner.props[(gx, gy)] = o
    return o


def shade_props(owner):
    """What stands on land not bought yet is drawn darker, with the land under it."""
    f = farm()
    for (gx, gy), o in owner.props.items():
        o.image_blend = "#767676" if is_locked(f, gx, gy) else "white"


# ---- the camera

def move_camera(x, y):
    global_vars.cam = [clamp(x, 0, WORLD_W - VIEW_W), clamp(y, 0, WORLD_H - VIEW_H)]


def look_at(gx, gy):
    """The view moves just enough to keep a tile on screen (the keys' cursor)."""
    x, y = tile_xy(gx, gy)
    cx, cy = global_vars.cam
    margin = 140
    nx = min(max(cx, x - VIEW_W + margin), x - margin)
    ny = min(max(cy, y - VIEW_H + margin), y - margin - HUD_H)
    move_camera(nx, ny)


# ---- what's on a tile

def building_at(gx, gy):
    for kind, bx, by in START_FARM:
        if (gx, gy) in footprint_tiles(kind, bx, by):
            return kind
    return None


BUILDING_WORDS = {
    "house": "Your farmhouse.",
    "silo": "The silo, full of grain for the winter.",
    "truck": "The farm truck: it takes your orders to town.",
}
TOOL_WORDS = {"axe": "an axe", "pickaxe": "a pickaxe", "shovel": "a shovel"}


def tap_tile(t):
    """A tap on the map (or Space on the keys' cursor)."""
    f = farm()
    if t is None:
        global_vars.sel = None
        return
    home, mill = home_of(f, *t), mill_of(f, *t)
    if home is not None:
        tap_home(home)
        return
    if mill is not None:
        tap_mill(mill)
        return
    i = town_of(f, *t)
    if i is not None:
        tap_town(i)
        return
    kind = building_at(*t)
    if kind == "station":
        if train_open(f):
            open_panel("train")
        else:
            say(f"The railway station. The train starts coming at level {TRAIN_LEVEL}.", DIM)
        return
    plot = land_at(*t)
    if plot is not None and locked(f, plot):
        open_panel("land", plot)
        return
    if wild_at(f, *t) is not None:
        tap_wild(t)
        return
    i = tree_at(f, *t)
    if i is not None:
        tap_tree(i)
        return
    i = decor_at(f, *t)
    if i is not None:
        info = DECORATIONS[f["decor"][i]["kind"]]
        say(f"A {info['name'].lower()}" + (": it cleans the air." if info["clean"] else ". Pretty!"), DIM)
        return
    if kind == "stand":
        if not f["visitors"]:
            say("The farm stand. Visitors come here once people live in your town.", DIM)
        else:
            open_panel("visitors")
        return
    if kind == "barn":
        open_panel("barn")
        return
    if kind == "board":
        open_panel("orders")
        return
    if kind is not None:
        say(BUILDING_WORDS[kind], DIM)
        global_vars.sel = None
        return
    fl = field_at(f, *t)
    if fl is None:
        global_vars.sel = None
        return
    if ready(fl):
        harvest_field(fl)
        return
    global_vars.sel = t
    sound_play("click", volume=0.3)


def tap_wild(t):
    """A tree or a rock: cleared, if the kit has its tool."""
    f = farm()
    kind = wild_at(f, *t)
    tool = CLEAR[kind]
    res, gained = clear_wild(f, *t)
    if res == "cleared":
        sound_play("plant", volume=0.7)
        x, y = tile_xy(*t)
        effect("dust", x, y - 20, None, 1.2)
        global_vars.pops.append(["coin", x, y - 50, 0, CLEAR_COINS])
        level_up(gained)
        keep(f)
    else:
        sound_play("nope", volume=0.5)
        say(f"Clearing this needs {TOOL_WORDS[tool]}. Tools come by train, from the mine, and sometimes with a harvest.", RED)


def tap_tree(i):
    """A fruit tree: its fruit picked if it's ready; if not, how long it has left."""
    f = farm()
    tr = f["trees"][i]
    info = TREES[tr["kind"]]
    res, gained = pick_fruit(f, i)
    if res == "picked":
        sound_play("harvest", volume=0.6)
        x, y = tile_xy(tr["gx"], tr["gy"])
        global_vars.pops.append([info["fruit"], x, y - 60, 0, info["yield"]])
        level_up(gained)
        found(x, y)
        keep(f)
    elif res == "full":
        sound_play("nope", volume=0.5)
        say("The barn is full! Sell something, or fill an order.", RED)
    else:
        say(f"{info['name']}: fruit in {clock_words(fruit_left(tr))}.", DIM)


def found(x, y):
    """Now and then, something for the kit turns up (`lucky`), and rises off where it was found."""
    item = lucky(farm())
    if item is not None:
        global_vars.pops.append([item, x + 40, y - 30, -10, 1])
        say(f"You found {KIT[item]['name'].lower()}!", GOLD)


def pop(item, b, n=1):
    """A good rising off the building it came from: n of it."""
    x, y = building_xy(b["kind"], b["gx"], b["gy"])
    global_vars.pops.append([item, x, y - 60, 0, n])


def tap_home(home):
    """Collect what's ready, feed who's hungry; if there was nothing to do, its window."""
    f = farm()
    info = home_info(home["kind"])
    got, gained = collect_home(f, home)
    fed = feed_home(f, home)
    if got:
        sound_play("harvest", volume=0.6)
        pop(info["makes"], home, got)
        level_up(gained)
        found(*building_xy(home["kind"], home["gx"], home["gy"]))
    if fed:
        sound_play("plant", volume=0.5)
    if got or fed:
        keep(f)
        if any(animal_state(home, i) == "ready" for i in range(len(home["animals"]))) and barn_free(f) == 0:
            say("The barn is full! Sell something, or fill an order.", RED)
        return
    open_panel("home", f["homes"].index(home))


def tap_mill(mill):
    """Collect what's finished; if nothing was, its window, to make more."""
    f = farm()
    item = mill["queue"][0]["item"] if mill["queue"] else None
    got, gained = collect_mill(f, mill)
    if got:
        sound_play("harvest", volume=0.6)
        pop(item, mill, got)
        level_up(gained)
        found(*building_xy(mill["kind"], mill["gx"], mill["gy"]))
        keep(f)
        return
    if mill_done(mill) and barn_free(f) == 0:
        sound_play("nope", volume=0.5)
        say("The barn is full! Sell something, or fill an order.", RED)
        return
    open_panel("mill", f["mills"].index(mill))


def tap_town(i):
    """A house: its rent if it's ready, its window if not. A community building: what it does."""
    f = farm()
    b = f["town"][i]
    if b["kind"] in COMMUNITY:
        # What it does, and its upgrade (it has no other window).
        open_panel("upgrade", ("town", i))
        return
    coins, gained = collect_rent(f, i)
    if coins:
        sound_play("coin", volume=0.7)
        x, y = building_xy(b["kind"], b["gx"], b["gy"])
        global_vars.pops.append(["coin", x, y - 60, 0, coins])
        level_up(gained)
        keep(f)
        return
    open_panel("house", i)


def harvest_field(fl):
    f = farm()
    crop = fl["crop"]
    res, gained = harvest(f, fl)
    if res == "harvested":
        sound_play("harvest", volume=0.6)
        x, y = tile_xy(fl["gx"], fl["gy"])
        particles(x, y - 20, 10, ["#ffd23f", "#9ff0a0", "#ffffff"], speed=3, size=4, life=30, gravity=0.2, spread=120, direction=90, shape="circle")
        global_vars.pops.append([crop, x, y - 30, 0, CROPS[crop]["yield"]])
        level_up(gained)
        found(x, y)
        keep(f)
    elif res == "full":
        sound_play("nope", volume=0.5)
        say("The barn is full! Sell something, or fill an order.", RED)
    return res


def plant_field(fl, crop):
    f = farm()
    res = plant(f, fl, crop)
    if res == "planted":
        sound_play("plant", volume=0.5)
        global_vars.last_crop = crop
        keep(f)
    elif res == "coins":
        sound_play("nope", volume=0.5)
        say(f"{CROPS[crop]['name']} seeds cost {CROPS[crop]['seed']} coins.", RED)
    elif res == "locked":
        sound_play("nope", volume=0.5)
        say(f"{CROPS[crop]['name']} opens at level {CROPS[crop]['level']}.", RED)
    return res


def level_up(gained):
    for level in gained:
        global_vars.levelup = [level, 240]
        sound_play("levelup", volume=0.6)
        effect("confetti", view_x + VIEW_W / 2, view_y + 120, None, 1.5)


# ---- the seed bar: shown while bare soil is chosen

SEED_W, SEED_H = 92, 92


def seed_bar_open():
    t = global_vars.sel
    if t is None or global_vars.panel or global_vars.placing:
        return False
    fl = field_at(farm(), *t)
    return fl is not None and fl["crop"] is None


def seed_chips():
    """The seed bar's chips on the screen: (crop, x, y)."""
    keys = list(CROPS)
    x0 = VIEW_W / 2 - len(keys) * (SEED_W + 8) / 2
    return [(k, x0 + i * (SEED_W + 8), VIEW_H - SEED_H - 14) for i, k in enumerate(keys)]


def chip_at(sx, sy):
    if not seed_bar_open():
        return None
    for k, x, y in seed_chips():
        if x <= sx <= x + SEED_W and y <= sy <= y + SEED_H:
            return k
    return None


# ---- the pointer

def over_gui(sx, sy):
    """Is the screen point on the HUD, a button, or an open window?"""
    if sy < HUD_H:
        return True
    if any(b.shown and inside(b, sx, sy) for b in instances("Button")):
        return True
    box = global_vars.panel_box
    return bool(global_vars.panel and box and box[0] <= sx <= box[2] and box[1] <= sy <= box[3])


def dragged():
    return global_vars.drag


def pointer():
    """Once a step on the farm: a press, a drag, a let-go."""
    d = global_vars.drag
    sx, sy = gui_mouse()
    if mouse_check_pressed("left"):
        d = None
        chip = chip_at(sx, sy)
        if over_gui(sx, sy):
            if global_vars.panel and not any(b.shown and inside(b, sx, sy) for b in instances("Button")):
                box = global_vars.panel_box
                if not (box[0] <= sx <= box[2] and box[1] <= sy <= box[3]):
                    close_panel()
        elif global_vars.panel:
            close_panel()               # a press on the map puts the window away
        elif chip is not None:
            d = {"mode": "plant", "crop": chip}
        else:
            t = tile_at(mouse_x, mouse_y)
            fl = field_at(farm(), *t) if t else None
            if global_vars.placing == "road":
                d = {"mode": "road", "done": set()}
            elif global_vars.placing:
                d = {"mode": "place", "tile": t}
            elif fl is not None and ready(fl):
                d = {"mode": "harvest", "done": set()}
            else:
                d = {"mode": "pan", "tile": t}
        if d is not None:
            d.update({"sx": sx, "sy": sy, "cam": list(global_vars.cam), "moved": False})
        global_vars.drag = d
    if d is None:
        return
    if abs(sx - d["sx"]) + abs(sy - d["sy"]) > DRAG_START:
        d["moved"] = True
    t = tile_at(mouse_x, mouse_y)
    if d["mode"] == "pan" or (d["mode"] == "place" and d["moved"]):
        if d["moved"]:
            move_camera(d["cam"][0] - (sx - d["sx"]), d["cam"][1] - (sy - d["sy"]))
    elif d["mode"] == "harvest" and t is not None and t not in d["done"]:
        d["done"].add(t)
        fl = field_at(farm(), *t)
        if fl is not None and ready(fl):
            if harvest_field(fl) == "full":
                d["mode"] = "stopped"
    elif d["mode"] == "road" and t is not None and t not in d["done"]:
        # Laying roads: every free tile the pointer crosses (a tap lays one).
        d["done"].add(t)
        if can_place(farm(), *t) and place_road(t) != "built":
            d["mode"] = "stopped"
    elif d["mode"] == "plant" and d["moved"] and t is not None:
        fl = field_at(farm(), *t)
        if fl is not None and fl["crop"] is None:
            if plant_field(fl, d["crop"]) != "planted":
                d["mode"] = "stopped"
    if mouse_check_released("left") or not mouse_check("left"):
        global_vars.drag = None
        if d["moved"]:
            return
        if d["mode"] == "pan":
            tap_tile(d["tile"])
        elif d["mode"] == "plant":
            fl = field_at(farm(), *global_vars.sel)
            if fl is not None:
                plant_field(fl, d["crop"])
        elif d["mode"] == "place":
            place_at(d["tile"])


# ---- the keys on the map

def cursor_step(c, name):
    """Where an arrow moves the keys' cursor from tile c. Up and down go a whole row up or
    down the screen; left and right half a tile across, zigzagging between two rows:
    whole steps across, (1, -1), only ever reached half the tiles (gx + gy kept its
    evenness), the farm stand among them (2026-11-17). At the map's edge it goes along
    the edge, one axis alone."""
    odd = (c[0] + c[1]) % 2
    dx, dy = {"left": (-1, 0) if odd else (0, 1), "right": (0, -1) if odd else (1, 0),
              "up": (-1, -1), "down": (1, 1)}[name]
    for nx, ny in ((c[0] + dx, c[1] + dy), (c[0] + dx, c[1]), (c[0], c[1] + dy)):
        if on_map(nx, ny):
            return (nx, ny)
    return c


def keys_on_map():
    """Arrows move the cursor tile; Space taps it; 1-4 plant the chosen soil; B, O, F
    open the barn, the orders and the shop; Escape lets go of what's chosen."""
    c = global_vars.cursor
    for name in ("left", "right", "up", "down"):
        if act(name):
            c = cursor_step(c, name)
    if c != global_vars.cursor:
        global_vars.cursor = c
        look_at(*c)
    if act("ok"):
        if global_vars.placing:
            place_at(c)
        else:
            fl = field_at(farm(), *c)
            if seed_bar_open() and fl is not None and fl["crop"] is None and tuple(global_vars.sel) == c and global_vars.last_crop:
                plant_field(fl, global_vars.last_crop)
            else:
                tap_tile(c)
    for i, k in enumerate(CROPS):
        if keyboard_check_pressed(str(i + 1)) and seed_bar_open():
            plant_field(field_at(farm(), *global_vars.sel), k)
    if keyboard_check_pressed("b"):
        open_panel("barn")
    if keyboard_check_pressed("o"):
        open_panel("orders")
    if keyboard_check_pressed("f"):
        open_panel("shop")
    if act("back"):
        global_vars.sel = None
        global_vars.placing = False
        global_vars.moving = None


# ---- building: the Build window's choice, then a tap where it goes (the tapped tile
# is a building's top corner)

def place_at(t):
    if global_vars.placing == "field":
        place_field(t)
    elif global_vars.placing == "road":
        if t is not None and can_place(farm(), *t):
            place_road(t)
    elif global_vars.placing == "move":
        place_move(t)
    elif global_vars.placing in HOUSES or global_vars.placing in COMMUNITY:
        place_town(global_vars.placing, t)
    elif global_vars.placing in TREES:
        place_tree(global_vars.placing, t)
    elif global_vars.placing in DECORATIONS:
        place_decor(global_vars.placing, t)
    elif global_vars.placing:
        place_building(global_vars.placing, t)


def place_road(t):
    f = farm()
    res = buy_road(f, *t)
    if res == "built":
        sound_play("plant", volume=0.4)
        keep(f)
    elif res == "coins":
        sound_play("nope", volume=0.5)
        say(f"A piece of road costs {ROAD_COST} coins.", RED)
        global_vars.placing = False
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("Something's already there.", RED)
    return res


def place_town(kind, t):
    f = farm()
    if t is None:
        return
    res, gained = build_town(f, kind, *t)
    if res == "built":
        sound_play("levelup", volume=0.5)
        x, y = building_xy(kind, *t)
        effect("dust", x, y, None, 1.5)
        global_vars.placing = False
        keep(f)
        level_up(gained)
        if kind in HOUSES and len(f["town"]) - 1 not in lived_in(f):
            say("Built, but there's no room in town for its people yet: build a fountain, a park…", GOLD)
        else:
            say(f"Your {town_info(kind)['name'].lower()} is built!", MINT)
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("There isn't room there: it needs 2 × 2 free tiles.", RED)
    else:
        sound_play("nope", volume=0.5)
        global_vars.placing = False


def place_tree(kind, t):
    """A fruit tree where it's tapped; more can follow, as with fields."""
    f = farm()
    if t is None:
        return
    res = buy_tree(f, kind, *t)
    if res == "planted":
        sound_play("plant", volume=0.6)
        keep(f)
        if f["coins"] < tree_cost(f, kind):
            global_vars.placing = False
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("Something's already there.", RED)
    else:
        sound_play("nope", volume=0.5)
        say(f"Another {TREES[kind]['name'].lower()} costs {tree_cost(f, kind)} coins.", RED)
        global_vars.placing = False


def place_decor(kind, t):
    """A decoration where it's tapped; more can follow, as with fruit trees."""
    f = farm()
    if t is None:
        return
    res, gained = buy_decor(f, kind, *t)
    if res == "placed":
        sound_play("plant", volume=0.6)
        x, y = tile_xy(*t)
        effect("sparkle", x, y - 20, None, 0.8)
        level_up(gained)
        keep(f)
        if f["coins"] < decor_cost(f, kind):
            global_vars.placing = False
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("Something's already there.", RED)
    else:
        sound_play("nope", volume=0.5)
        say(f"Another {DECORATIONS[kind]['name'].lower()} costs {decor_cost(f, kind)} coins.", RED)
        global_vars.placing = False


def place_move(t):
    """Moving: the first tap picks up what's there, the next puts it down."""
    f = farm()
    if t is None:
        return
    held = global_vars.moving
    if held is None:
        ref = thing_at(f, *t)
        if ref is None:
            sound_play("nope", volume=0.4)
            say("Tap something you've built or bought to move it.", DIM)
            return
        global_vars.moving = ref
        global_vars.move_from = t
        sound_play("click", volume=0.4)
        return
    # The tapped tile is where it goes, with the same corner held as when it was picked up.
    gx, gy = thing_place(f, held)
    dx, dy = global_vars.move_from[0] - gx, global_vars.move_from[1] - gy
    if move(f, held, t[0] - dx, t[1] - dy) == "moved":
        sound_play("plant", volume=0.5)
        global_vars.moving = None
        keep(f)
    else:
        sound_play("nope", volume=0.5)
        say("There isn't room there.", RED)


def move_spot(t):
    """Where the held thing would go if put down at tile t (its top corner)."""
    gx, gy = thing_place(farm(), global_vars.moving)
    return t[0] - (global_vars.move_from[0] - gx), t[1] - (global_vars.move_from[1] - gy)


def place_field(t):
    f = farm()
    if t is None:
        return
    res = buy_field(f, *t)
    if res == "bought":
        sound_play("coin", volume=0.6)
        keep(f)
        if len(f["fields"]) >= most_fields(f) or f["coins"] < field_cost(f):
            global_vars.placing = False
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("Something's already there.", RED)
    elif res == "coins":
        sound_play("nope", volume=0.5)
        say(f"A field costs {field_cost(f)} coins.", RED)
        global_vars.placing = False
    else:
        sound_play("nope", volume=0.5)
        say(f"That's all the fields for level {f['level']}. More come with each level.", RED)
        global_vars.placing = False


def place_building(kind, t):
    f = farm()
    if t is None:
        return
    res = build(f, kind, *t)
    if res == "built":
        sound_play("levelup", volume=0.5)
        x, y = building_xy(kind, *t)
        effect("dust", x, y, None, 1.5)
        global_vars.placing = False
        keep(f)
        say(f"Your {building_info(kind)['name'].lower()} is built! Tap it to use it.", MINT)
    elif res == "taken":
        sound_play("nope", volume=0.5)
        say("There isn't room there: it needs 2 × 2 free tiles.", RED)
    else:
        sound_play("nope", volume=0.5)
        global_vars.placing = False


# ---- windows: the barn, the orders, the shop

def close_panel():
    for b in instances("Button"):
        if b.in_panel:
            b.destroy()
    global_vars.panel = None
    global_vars.panel_box = None
    global_vars.focus = None


def open_panel(kind, of=None):
    """Opens (or redraws) a window, with its buttons. `of`: which home or factory.
    Redrawn (the clocks), the keys stay on the same button."""
    was = global_vars.focus
    was = (was.act, was.arg) if was is not None and global_vars.panel == kind else None
    close_panel()
    global_vars.sel = None
    global_vars.placing = False
    global_vars.moving = None
    global_vars.panel = kind
    global_vars.panel_of = of
    f = farm()
    if kind == "barn":
        items = barn_items(f)
        cols, rows, w, h, cell = barn_grid(f)
        x1, y1 = VIEW_W / 2 - w / 2, max(HUD_H + 8, VIEW_H / 2 - h / 2)
        global_vars.panel_box = (x1, y1, x1 + w, y1 + h)
        b = make_button(x1 + w - 230, y1 + 84, 210, 42, f"Make it bigger (+{BARN_STEP})", "grow_barn", None, 14, True)
        b.off = not can_grow_barn(f)
        b.hot = not b.off
        for i, k in enumerate(items):
            x, y = barn_slot(i, x1, y1)
            if cols <= 2:
                make_button(x + cell - 196, y, 92, 36, f"Sell 1 (+{item_info(k)['sell']})", "sell", (k, 1), 12, True)
                make_button(x + cell - 98, y, 88, 36, "Sell all", "sell", (k, f["barn"][k]), 12, True)
            elif cols == 6:
                make_button(x + cell - 86, y, 46, 32, f"+{item_info(k)['sell']}", "sell", (k, 1), 11, True)
                make_button(x + cell - 38, y, 34, 32, "All", "sell", (k, f["barn"][k]), 11, True)
            else:
                make_button(x + cell - 106, y, 54, 36, f"+{item_info(k)['sell']}", "sell", (k, 1), 12, True)
                make_button(x + cell - 48, y, 42, 36, "All", "sell", (k, f["barn"][k]), 12, True)
    elif kind == "orders":
        slots = f["orders"]
        rows = (len(slots) + 2) // 3
        x1, y1 = VIEW_W / 2 - 480, HUD_H + 14
        global_vars.panel_box = (x1, y1, x1 + 960, y1 + 70 + rows * 220)
        for i, o in enumerate(slots):
            cx, cy = x1 + 20 + (i % 3) * 312, y1 + 60 + (i // 3) * 220
            if "want" in o:
                b = make_button(cx + 14, cy + 160, 190, 40, "Deliver", "deliver", i, 16, True)
                b.off = not can_deliver(f, o)
                b.hot = not b.off
                make_button(cx + 214, cy + 160, 70, 40, "Skip", "discard", i, 13, True)
    elif kind == "shop":
        tab = global_vars.shop_tab
        rows = shop_rows(f, tab)
        w, cols = shop_layout(len(rows))
        x1, y1 = VIEW_W / 2 - w / 2, HUD_H + 12
        # (Industry's has a line under its rows about the smog.)
        global_vars.panel_box = (x1, y1, x1 + w, y1 + 64 + max(-(-len(rows) // cols), 3) * SHOP_ROW + (28 if tab == "industry" else 0))
        # Five tabs and Move fit the narrowest window (660).
        for j, (t, words) in enumerate(SHOP_TABS):
            b = make_button(x1 + 96 + j * 82, y1 + 10, 78, 36, words, "shop_tab", t, 12, True)
            b.picked = t == tab
        b = make_button(x1 + 512, y1 + 10, 104, 36, "Move", "move", None, 13, True)
        b.icon = "move"
        for i, (k, name, cost, why) in enumerate(rows):
            at = shop_slot(i, len(rows), x1, y1)
            b = make_button(at["button_x"], at["y"], at["button_w"], SHOP_ROW - 8, why or f"{cost} coins", "build", k, 14, True)
            b.off = bool(why) or f["coins"] < cost
            b.hot = not b.off
    elif kind == "house":
        x1, y1 = VIEW_W / 2 - 280, VIEW_H / 2 - 130
        global_vars.panel_box = (x1, y1, x1 + 560, y1 + 260)
        b = make_button(x1 + 30, y1 + 190, 260, 46, f"Collect the rent", "collect_rent", of, 16, True)
        b.off = not rent_ready(f, of)
        b.hot = not b.off
        upgrade_button(f, ("town", of), x1 + 310, y1 + 190, 220, 46)
    elif kind == "visitors":
        n = len(f["visitors"])
        w = 40 + n * 232
        x1, y1 = VIEW_W / 2 - w / 2, HUD_H + 40
        global_vars.panel_box = (x1, y1, x1 + max(w, 420), y1 + 330)
        for i, v in enumerate(f["visitors"]):
            cx = x1 + 20 + i * 232
            if "want" in v:
                b = make_button(cx + 12, y1 + 266, 120, 40, "Give it", "serve", i, 15, True)
                b.off = not can_deliver(f, v)
                b.hot = not b.off
                make_button(cx + 140, y1 + 266, 72, 40, "No", "send_away", i, 13, True)
    elif kind == "home":
        home = f["homes"][of]
        x1, y1 = VIEW_W / 2 - 300, VIEW_H / 2 - 160
        global_vars.panel_box = (x1, y1, x1 + 600, y1 + 320)
        info = home_info(home["kind"])
        words = f"Bait them ({f['barn'].get(info['feed'], 0)} corn)" if home["kind"] == "dock" else f"Feed them ({f['barn'].get(info['feed'], 0)} feed)"
        b = make_button(x1 + 30, y1 + 250, 250, 46, words, "feed", of, 16, True)
        b.off = not any(animal_state(home, i) == "hungry" for i in range(len(home["animals"]))) or not f["barn"].get(info["feed"])
        b.hot = not b.off
        b = make_button(x1 + 310, y1 + 250, 260, 46, f"Collect the {GOODS[info['makes']]['name'].lower()}", "collect_home", of, 16, True)
        b.off = not any(animal_state(home, i) == "ready" for i in range(len(home["animals"])))
        b.hot = not b.off
        if home["kind"] in HOMES:
            upgrade_button(f, ("homes", of), x1 + 330, y1 + 12, 210, 36)
    elif kind == "mill":
        mill = f["mills"][of]
        makes = list(mill_info(mill["kind"])["makes"])
        x1, y1 = VIEW_W / 2 - 360, HUD_H + 12
        global_vars.panel_box = (x1, y1, x1 + 720, y1 + 190 + len(makes) * 70)
        for i, item in enumerate(makes):
            recipe = mill_info(mill["kind"])["makes"][item]
            b = make_button(x1 + 560, y1 + 176 + i * 70, 130, 44, "Dig" if mill["kind"] == "mine" else "Make", "make", (of, item), 16, True)
            b.off = len(mill["queue"]) >= queue_size(mill) or any(f["barn"].get(k, 0) < n for k, n in recipe["needs"].items())
            b.hot = not b.off
        b = make_button(x1 + 540, y1 + 64, 150, 44, "Collect", "collect_mill", of, 16, True)
        b.off = mill_done(mill) == 0
        b.hot = not b.off
        if mill["kind"] in FACTORIES:
            upgrade_button(f, ("mills", of), x1 + 330, y1 + 12, 210, 36)
    elif kind == "upgrade":
        b = f[of[0]][of[1]]
        x1, y1 = VIEW_W / 2 - 320, VIEW_H / 2 - 170
        global_vars.panel_box = (x1, y1, x1 + 640, y1 + 340)
        if lvl(b) < UPGRADE_MOST:
            why = upgrade_why(f, b)
            ub = make_button(x1 + 30, y1 + 274, 280, 46, f"Upgrade to level {lvl(b) + 1}", "upgrade", of, 16, True)
            ub.off = bool(why)
            ub.hot = not ub.off
        if b["kind"] not in COMMUNITY:
            # Back to the building's own window.
            make_button(x1 + 330, y1 + 274, 150, 46, "Back", "upgrade_back", of, 16, True)
    elif kind == "land":
        p = LAND[of]
        x1, y1 = VIEW_W / 2 - 290, VIEW_H / 2 - 150
        global_vars.panel_box = (x1, y1, x1 + 580, y1 + 300)
        why = f"Opens at level {p['level']}" if f["level"] < p["level"] else ""
        b = make_button(x1 + 30, y1 + 230, 300, 46, why or f"Buy it: {p['cost']} coins", "buy_land", of, 16, True)
        b.off = bool(why) or f["coins"] < p["cost"]
        b.hot = not b.off
    elif kind == "train":
        here = train_here(f)
        w = 960 if here else 520
        x1, y1 = VIEW_W / 2 - w / 2, HUD_H + 30
        global_vars.panel_box = (x1, y1, x1 + w, y1 + (370 if here else 220))
        if here:
            for i, wg in enumerate(f["train"]["wagons"]):
                cx = x1 + 20 + i * 312
                if not wg["loaded"]:
                    b = make_button(cx + 14, y1 + 246, 270, 42, "Load it", "load_wagon", i, 16, True)
                    b.off = not can_deliver(f, wg)
                    b.hot = not b.off
            b = make_button(x1 + 20, y1 + 312, 260, 42, "Send it off now", "send_train", None, 15, True)
    elif kind == "awards":
        x1, y1 = VIEW_W / 2 - AWARDS_W / 2, HUD_H + 8
        global_vars.panel_box = (x1, y1, x1 + AWARDS_W, y1 + AWARDS_H)
        e = event_now(f)
        if e is not None:
            b = make_button(x1 + 30, y1 + 254, 260, 40, "Collect the prize", "claim_event", None, 15, True)
            b.off = e["claimed"] >= event_reached(e)
            b.hot = not b.off
        for i, k in enumerate(ACHIEVEMENTS):
            x, y = award_slot(i, x1, y1)
            if award_ready(f, k):
                b = make_button(x + AWARD_W - 92, y + 16, 84, 32, "Collect", "claim_award", k, 13, True)
                b.hot = True
    box = global_vars.panel_box
    make_button(box[2] - 46, box[1] + 8, 38, 34, "X", "close", None, 16, True)
    if was is not None:
        global_vars.focus = next((b for b in instances("Button") if b.in_panel and (b.act, b.arg) == was), None)


def upgrade_button(f, ref, x, y, w, h):
    """A building window's way to its upgrade: its level, and whether one can be afforded."""
    b = f[ref[0]][ref[1]]
    if lvl(b) >= UPGRADE_MOST:
        ub = make_button(x, y, w, h, f"Level {lvl(b)}: the best", "upgrade_open", ref, 13, True)
    else:
        ub = make_button(x, y, w, h, f"Level {lvl(b)}: upgrade", "upgrade_open", ref, 13, True)
        ub.hot = not upgrade_why(f, b)
    ub.icon = "up"
    return ub


def barn_items(f):
    return [k for k in list(CROPS) + list(GOODS) if f["barn"].get(k)]


BARN_TOP = 144             # the barn window: its title, room and kit above its things
BARN_ROW = 44
BARN_ROW_TIGHT = 38        # five columns' rows


def barn_grid(f):
    """The barn window's shape for what's in it: (columns, rows, width, height, column
    width). Up to four columns of eight, so every kind of thing fits on the screen at once
    (two columns of five-plus ran off the bottom once the goods came)."""
    n = len(barn_items(f))
    # Five, on shorter rows, past 32 kinds (2026-11-19: the six new factories' goods ran
    # four columns off the bottom of the screen), and six past 45 (industry's goods, 2026-12-04).
    cols = 1 if n <= 4 else (2 if n <= 12 else (3 if n <= 21 else (4 if n <= 32 else (5 if n <= 45 else 6))))
    rows = max(1, (n + cols - 1) // cols)
    w = 560 if cols == 1 else (960 if cols < 6 else 1000)
    return cols, rows, w, BARN_TOP + rows * barn_row(cols) + 16, (w - 40) / cols


def barn_row(cols):
    return BARN_ROW if cols < 5 else BARN_ROW_TIGHT


def barn_slot(i, x1, y1):
    """Where the barn window's i-th thing goes: down the first column, then the next."""
    cols, rows, w, h, cell = barn_grid(farm())
    return x1 + 20 + (i // rows) * cell, y1 + BARN_TOP + (i % rows) * barn_row(cols)


AWARDS_W, AWARDS_H = 980, 500       # the Awards window: the event and the season on the left,
AWARD_W, AWARD_ROW = 316, 70         # the achievements in two columns of six on the right


def award_slot(i, x1, y1):
    """Where the Awards window's i-th achievement goes: down the first column, then the next."""
    return x1 + 330 + (i // 6) * (AWARD_W + 8), y1 + 56 + (i % 6) * AWARD_ROW


SHOP_TABS = [("farm", "Farm"), ("factories", "Factories"), ("industry", "Industry"), ("houses", "Houses"), ("town", "Town")]


def shop_rows(f, tab="farm"):
    """A tab of the Build window, by the level that opens each: (key, name, cost, why it
    can't be bought now, or ""). Farm: a field, fruit trees and the animal homes.
    Factories. Houses: roads and houses (as many as you like). Town: the community
    buildings. (All the farm's on one tab ran off the bottom of the screen.)"""
    if tab == "houses":
        rows = [("road", "Road", ROAD_COST, f"Level {ROAD_LEVEL}" if f["level"] < ROAD_LEVEL else "")]
        for k, info in HOUSES.items():
            rows.append((k, info["name"], town_cost(f, k), f"Level {info['level']}" if f["level"] < info["level"] else ""))
        return rows
    if tab == "town":
        rows = []
        for k, info in COMMUNITY.items():
            why = "Built" if any(b["kind"] == k for b in f["town"]) else (f"Level {info['level']}" if f["level"] < info["level"] else "")
            rows.append((k, info["name"], info["cost"], why))
        # Decorations, as many as you like.
        for k, info in DECORATIONS.items():
            rows.append((k, info["name"], decor_cost(f, k), f"Level {info['level']}" if f["level"] < info["level"] else ""))
        return rows
    rows = [] if tab in ("factories", "industry") else [("field", "A field", field_cost(f),
             "" if len(f["fields"]) < most_fields(f) else f"{most_fields(f)} at most now")]
    kinds = ([k for k in FACTORIES if k not in INDUSTRY] if tab == "factories" else
             list(INDUSTRY) if tab == "industry" else list(HOMES) + list(TREES))
    for k in sorted(kinds, key=lambda k: building_info(k)["level"]):
        info = building_info(k)
        if k in TREES:
            rows.append((k, info["name"], tree_cost(f, k), f"Level {info['level']}" if f["level"] < info["level"] else ""))
            continue
        why = "Built" if owned(f, k) else (f"Level {info['level']}" if f["level"] < info["level"] else "")
        rows.append((k, info["name"], info["cost"], why))
    return rows


def do_act(what, arg):
    f = getattr(global_vars, "farm", None)       # None on the title: no farm loaded yet
    if what == "play":
        room_goto("Farm")
    elif what == "close":
        close_panel()
    elif what in ("barn", "orders", "shop", "awards"):
        if global_vars.panel == what:
            close_panel()
        else:
            open_panel(what)
    elif what == "sell":
        item, n = arg
        if sell(f, item, n):
            sound_play("coin", volume=0.6)
            keep(f)
        open_panel("barn")
    elif what == "deliver":
        res, gained = deliver(f, arg)
        if res == "delivered":
            sound_play("coin", volume=0.7)
            effect("sparkle", view_x + VIEW_W / 2, view_y + VIEW_H / 2, None, 1.5)
            level_up(gained)
            keep(f)
        open_panel("orders")
    elif what == "discard":
        discard(f, arg)
        keep(f)
        open_panel("orders")
    elif what == "buy_field" or (what == "build" and arg == "field"):
        close_panel()
        global_vars.placing = "field"
        say("Tap an empty spot of grass for the new field.", MINT)
    elif what == "build" and arg == "road":
        close_panel()
        global_vars.placing = "road"
        say(f"Tap or drag across grass to lay road ({ROAD_COST} coins a piece). Done when you're finished.", MINT)
    elif what == "build" and arg in TREES:
        close_panel()
        global_vars.placing = arg
        say(f"Tap grass for the {TREES[arg]['name'].lower()}. Done when you're finished.", MINT)
    elif what == "build" and arg in DECORATIONS:
        close_panel()
        global_vars.placing = arg
        say(f"Tap grass for the {DECORATIONS[arg]['name'].lower()}. Done when you're finished.", MINT)
    elif what == "build":
        close_panel()
        global_vars.placing = arg
        say(f"Tap where the {building_info(arg)['name'].lower()} goes: it needs 2 × 2 free tiles.", MINT)
    elif what == "buy_land":
        res, gained = buy_land(f, arg)
        if res == "bought":
            sound_play("levelup", volume=0.6)
            close_panel()
            p = LAND[arg]
            x, y = tile_xy(*sign_tile(arg))
            effect("confetti", x, y - 40, None, 1.5)
            level_up(gained)
            keep(f)
            say(f"{p['name']} is yours! Clear its trees and rocks to make room.", MINT)
        else:
            sound_play("nope", volume=0.5)
    elif what == "grow_barn":
        res, gained = grow_barn(f)
        if res == "bigger":
            sound_play("levelup", volume=0.6)
            level_up(gained)
            keep(f)
            say(f"The barn holds {barn_space(f)} now!", MINT)
        open_panel("barn")
    elif what == "load_wagon":
        prize = f["train"]["wagons"][arg]["prize"]
        res, gained = load_wagon(f, arg)
        if res == "loaded":
            sound_play("coin", volume=0.7)
            level_up(gained)
            keep(f)
            say(f"Loaded! The train brought you {KIT[prize]['name'].lower()}." + ("  Off it goes!" if not train_here(f) else ""), MINT)
        open_panel("train")
    elif what == "send_train":
        send_train(f)
        sound_play("plant", volume=0.6)
        keep(f)
        open_panel("train")
    elif what == "shop_tab":
        global_vars.shop_tab = arg
        open_panel("shop")
    elif what == "move":
        close_panel()
        global_vars.placing = "move"
        global_vars.moving = None
        say("Tap something you've built to pick it up, then tap where it goes.", MINT)
    elif what == "collect_rent":
        coins, gained = collect_rent(f, arg)
        if coins:
            sound_play("coin", volume=0.7)
            level_up(gained)
            keep(f)
        open_panel("house", arg)
    elif what == "serve":
        res, gained = serve(f, arg)
        if res == "served":
            sound_play("coin", volume=0.7)
            level_up(gained)
            keep(f)
        open_panel("visitors")
    elif what == "send_away":
        send_away(f, arg)
        keep(f)
        open_panel("visitors")
    elif what == "feed":
        if feed_home(f, f["homes"][arg]):
            sound_play("plant", volume=0.5)
            keep(f)
        open_panel("home", arg)
    elif what == "collect_home":
        got, gained = collect_home(f, f["homes"][arg])
        if got:
            sound_play("harvest", volume=0.6)
            level_up(gained)
            keep(f)
        elif barn_free(f) == 0:
            say("The barn is full! Sell something, or fill an order.", RED)
        open_panel("home", arg)
    elif what == "make":
        i, item = arg
        if make_in(f, f["mills"][i], item) == "queued":
            sound_play("plant", volume=0.5)
            keep(f)
        open_panel("mill", i)
    elif what == "collect_mill":
        got, gained = collect_mill(f, f["mills"][arg])
        if got:
            sound_play("harvest", volume=0.6)
            level_up(gained)
            keep(f)
        elif barn_free(f) == 0:
            say("The barn is full! Sell something, or fill an order.", RED)
        open_panel("mill", arg)
    elif what == "claim_award":
        res, gained = claim_award(f, arg)
        if res == "claimed":
            t = award_tier(f, arg)
            sound_play("levelup", volume=0.6)
            effect("confetti", view_x + VIEW_W / 2, view_y + 140, None, 1.5)
            say(f"{ACHIEVEMENTS[arg]['name']}, {t} of 3 stars: +{AWARD_COINS[t - 1]} coins, +{AWARD_XP[t - 1]} XP!", GOLD)
            level_up(gained)
            keep(f)
        open_panel("awards")
    elif what == "claim_event":
        res, prize, gained = claim_event(f)
        if res == "claimed":
            sound_play("levelup", volume=0.6)
            effect("confetti", view_x + VIEW_W / 2, view_y + 140, None, 1.5)
            things = ", ".join(f"{KIT[k]['name'].lower()} × {n}" for k, n in prize["kit"].items())
            say(f"+{prize['coins']} coins, +{prize['xp']} XP and {things}!", GOLD)
            level_up(gained)
            keep(f)
        open_panel("awards")
    elif what == "upgrade_open":
        open_panel("upgrade", arg)
    elif what == "upgrade_back":
        open_panel({"mills": "mill", "homes": "home", "town": "house"}[arg[0]], arg[1])
    elif what == "upgrade":
        b = f[arg[0]][arg[1]]
        res, gained = upgrade(f, arg)
        if res == "upgraded":
            sound_play("levelup", volume=0.6)
            x, y = building_xy(b["kind"], b["gx"], b["gy"])
            effect("confetti", x, y - 60, None, 1.5)
            effect("sparkle", x, y - 30, None, 1.5)
            say(f"Your {building_info(b['kind'])['name'].lower()} is level {lvl(b)}!", GOLD)
            level_up(gained)
            keep(f)
        else:
            sound_play("nope", volume=0.5)
        open_panel("upgrade", arg)
    elif what == "stop_placing":
        global_vars.placing = False
        global_vars.moving = None
    elif what == "title":
        room_goto("Title")
