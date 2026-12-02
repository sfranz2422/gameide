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
dx, dy = dir_pressed()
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
    if is_cleared(self.node):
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
here = NODE_TITLES.get(self.node, "")
if here:
    tag = " (CLEAR)" if is_cleared(self.node) else ""
    draw_text(12, VIEW_H - 24, f"{self.node.upper() if self.node[0].isdigit() else ''} {here}{tag}".strip())
draw_set_halign("right")
draw_text(VIEW_W - 12, VIEW_H - 50, f"RIVET x{g['lives']}")
draw_text(VIEW_W - 12, VIEW_H - 24, f"{g['score']:07d}")
draw_set_halign("left")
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
