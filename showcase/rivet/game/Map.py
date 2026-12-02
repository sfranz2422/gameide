# object: Map
# depth: 0
# The world map: Rivet walks from node to node along the paths (past a node only once
# it's cleared) and enters a level with Jump or Enter. Cleared levels can't be played
# again; their node shows a gear. The whole map is the screen.

# === create
g = game()
self.node = g["node"]
self.px, self.py = map_xy(self.node)
self.target = None
self.bag, self.pick = False, 0
self.wait = 20
self.over = 120 if getattr(global_vars, "game_over", False) else 0
global_vars.game_over = False
self.cleared_now = getattr(global_vars, "just_cleared", None)
global_vars.just_cleared = None
self.flash = 60 if self.cleared_now else 0
music_play("music_map", volume=0.5)

# === step
tick()
question_ok(self.target is None)
if self.over > 0:
    self.over -= 1
    if confirm_pressed() and self.over < 90:
        self.over = 0
    return
if self.flash > 0:
    self.flash -= 1
if self.wait > 0:
    self.wait -= 1
    return
g = game()
if self.target is not None:
    tx, ty = map_xy(self.target)
    self.px = approach(self.px, tx, 4)
    self.py = approach(self.py, ty, 4)
    if (self.px, self.py) == (tx, ty):
        self.node = self.target
        g["node"] = self.node
        self.target = None
        keep()
    return
if tour_typed():
    set_tour(not touring())
    sound_play("oneup" if touring() else "shrink")
    room_restart()
    return
if touring():
    for w in range(1, LAST_WORLD_BUILT + 1):
        if keyboard_check_pressed(str(w)):
            g["world"], g["node"] = w, "start"
            room_restart()
            return
dx, dy = dir_pressed()
# the parts carried: Run opens them; left and right choose, Jump uses one
if self.bag:
    n = len(g["items"])
    if dx and n:
        self.pick = (self.pick + dx) % n
        sound_play("tick", volume=0.4)
    elif run_pressed() or not n:       # (X is Run as well as a yes: here it closes)
        self.bag = False
    elif confirm_pressed():
        use_item(self.pick)
        self.pick = 0
        self.bag = False
    return
if run_pressed():
    if g["items"]:
        self.bag, self.pick = True, 0
        sound_play("tick", volume=0.4)
    return
if dx or dy:
    to = step_towards(self.node, dx, dy)
    if to is not None and can_walk(self.node, to):
        self.target = to
        sound_play("tick", volume=0.4)
    elif to is not None:
        sound_play("bump", volume=0.4)
    return
if confirm_pressed():
    key, _, _, kind, rm = node(self.node)
    if kind == "start" or rm is None:
        return
    if is_cleared(self.node) and not touring():
        sound_play("bump", volume=0.4)
        return
    sound_play("enter")
    room_goto(rm)

# === draw
w = game()["world"]
draw_sprite(f"map_w{w}", 0, 0, 0)
for key, c, r, kind, rm in world_data()["nodes"]:
    x, y = map_xy(key)
    frame = map_node_frame(key, kind)
    if kind == "shop":
        draw_sprite("map_shop", 1 if is_cleared(key) else 0, x, y)
        continue
    draw_sprite("map_nodes", frame, x, y)
    if kind == "level" and not is_cleared(key):
        draw_set_font("Pixel", 16)
        draw_set_halign("center")
        draw_set_color("#3a2410")
        draw_text(x, y - 8, key.split("-")[1])
        draw_set_halign("left")
bob = 1 if (clock() // 15) % 2 else 0
draw_sprite("rivet_map", (clock() // 15) % 2, self.px, self.py + 8 - 2 * bob)

# === draw_gui
g = game()
draw_set_alpha(0.8)
draw_set_color("#10131c")
draw_rect(0, VIEW_H - 60, VIEW_W, VIEW_H)
draw_set_alpha(1)
draw_set_font("Pixel", 16)
draw_set_color("#ffe08a")
draw_text(12, VIEW_H - 50, f"WORLD {g['world']}  {world_data()['name'].upper()}")
draw_set_color("#ffffff")
here = NODE_TITLES.get(f"{g['world']}:{self.node}", "Workshop" if self.node == 'shop' else "")
if here:
    tag = " (CLEAR)" if is_cleared(self.node) else ""
    draw_text(12, VIEW_H - 24, f"{self.node.upper() if self.node[0].isdigit() else ''} {here}{tag}".strip())
draw_set_halign("right")
draw_text(VIEW_W - 12, VIEW_H - 50, f"RIVET x{g['lives']}")
draw_text(VIEW_W - 12, VIEW_H - 24, f"{g['score']:07d}")
draw_set_halign("left")
if touring():
    draw_set_alpha(0.7)
    draw_set_color("#10131c")
    draw_rect(0, 0, 500, 28)
    draw_set_alpha(1)
    draw_set_color("#7ff3ff")
    draw_text(8, 6, f"TOUR: 1-{LAST_WORLD_BUILT} WORLD, M LEAVES A LEVEL")
if g["items"]:
    draw_set_alpha(0.7)
    draw_set_color("#10131c")
    draw_rect(VIEW_W - 244, 4, VIEW_W - 8, 72)
    draw_set_alpha(1)
for i, kind in enumerate(g["items"]):
    x, y = VIEW_W - 222 + i * 36, 44
    if self.bag and i == self.pick:
        draw_set_color("#ffe08a")
        draw_rect(x - 17, y - 34, x + 17, y + 2)
    draw_part(kind, x, y)
if self.bag:
    draw_set_color("#ffe08a")
    draw_set_halign("center")
    draw_text(VIEW_W / 2, VIEW_H - 92, f"USE {ITEM_NAMES[g['items'][self.pick]].upper()}?  JUMP: YES  RUN: NO" if self.pick < len(g["items"]) else "")
    draw_set_halign("left")
elif g["items"]:
    draw_set_color("#c0c8d8")
    draw_text(VIEW_W - 236, 52, "RUN: PARTS")
if self.over > 0:
    draw_set_alpha(0.85)
    draw_set_color("#000000")
    draw_rect(0, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)
    draw_set_halign("center")
    draw_set_color("#ff6a4a")
    draw_text(VIEW_W / 2, 180, "GAME OVER")
    draw_set_color("#ffffff")
    draw_text(VIEW_W / 2, 220, "Your cleared levels are kept.")
    draw_text(VIEW_W / 2, 248, "The score starts again.")
    draw_set_halign("left")
draw_toast()
