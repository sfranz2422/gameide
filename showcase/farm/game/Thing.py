# object: Thing
# A building or a fruit tree on the map: a picture standing on its tile (or, for a
# building, the middle of its footprint), drawn in front of what's behind it: its depth
# is minus how far down the screen it stands. (Wild trees and rocks are Props.)

# === create
self.kind = ""
self.gx = 0
self.gy = 0
self.of = None          # something built: ("homes", 0) and so on; where it is is the farm's

# === step
if self.of is not None:
    # Read from the farm each step, so a moved building moves (and stands at its new depth).
    b = farm()[self.of[0]][self.of[1]]
    self.gx, self.gy = b["gx"], b["gy"]
self.depth = -(building_xy(self.kind, self.gx, self.gy)[1] if self.kind in FOOTPRINT else tile_xy(self.gx, self.gy)[1])
# A factory at work smokes from its chimney (the teacher's ask: you see it's busy);
# industry's smoke is darker and bigger (it's what makes the smog).
if self.kind in FACTORIES and self.of is not None and global_vars.t % SMOKE_EVERY == (self.gx * 3 + self.gy) % SMOKE_EVERY:
    if working(mill_of(farm(), self.gx, self.gy)):
        x, y = building_xy(self.kind, self.gx, self.gy)
        dx, dy = SMOKE_AT.get(self.kind, (0, -100))
        if self.kind in INDUSTRY:
            effect("smoke", x + dx, y + dy, DARK_SMOKE, DARK_SMOKE_SIZE)
        else:
            effect("smoke", x + dx, y + dy, None, SMOKE_SIZE)

# === draw
pic_x, pic_y = building_xy(self.kind, self.gx, self.gy) if self.kind in FOOTPRINT else tile_xy(self.gx, self.gy)
held = global_vars.moving is not None and tuple(global_vars.moving) == self.of
f = farm()
# A fruit tree is drawn with its fruit on (frame 1) once it's ready to pick.
frame = 1 if self.kind in TREES and self.of is not None and fruit_ready(f["trees"][self.of[1]]) else 0
draw_sprite_ext(self.kind, frame, pic_x, pic_y, 1, 1, 0, "white", 0.35 if held else 1)
# An animal home: its animals in the yard, and what's ready over it. A factory: what's
# finished over it, or a little clock while it's making something. The fishing dock and
# the mine: the same, with no animals.
if self.kind == "station":
    if train_here(f) and any(not w["loaded"] and can_deliver(f, w) for w in f["train"]["wagons"]):
        bubble_y = pic_y - 120 + math.sin(global_vars.t * 0.08) * 4
        diamond(pic_x, bubble_y, "#fff4dc", 0.95, 0.5)
        icon("train", pic_x, bubble_y, 34)
elif self.kind == "dock":
    home = home_of(f, self.gx, self.gy)
    if home is not None and any(animal_state(home, i) == "ready" for i in range(len(home["animals"]))):
        bubble_y = pic_y - 100 + math.sin(global_vars.t * 0.08) * 4
        diamond(pic_x, bubble_y, "#fff4dc", 0.95, 0.5)
        icon("fish", pic_x, bubble_y, 34)
elif self.kind in HOMES:
    home = home_of(f, self.gx, self.gy)
    if home is not None:
        info = HOMES[self.kind]
        ready_ = False
        n = len(home["animals"])
        for i in range(n):
            st = animal_state(home, i)
            ready_ = ready_ or st == "ready"
            wander = math.sin(global_vars.t * 0.02 + i * 2.1) * 10 if st == "hungry" else 0
            # Three across the yard as before; an upgraded home's more squeeze in.
            ax = pic_x - 40 + i * (34 if n <= 3 else 102 / (n - 1)) + wander
            ay = pic_y + 6 + (i % 2) * 14
            pose = {"hungry": "walk" if (global_vars.t // 20 + i) % 2 else "stand", "eating": "eat", "ready": "ready"}[st]
            draw_sprite_ext(f"animal_{info['animal']}_{pose}", 0, ax, ay, -1 if wander < 0 else 1, 1, 0, "white", 1)
        if ready_:
            bubble_y = pic_y - 110 + math.sin(global_vars.t * 0.08) * 4
            diamond(pic_x, bubble_y, "#fff4dc", 0.95, 0.5)
            icon(info["makes"], pic_x, bubble_y, 34)
elif self.kind in HOUSES and self.of is not None:
    i = self.of[1]
    bubble_y = pic_y - 120 + math.sin(global_vars.t * 0.08) * 4
    if rent_ready(f, i):
        diamond(pic_x, bubble_y, "#fff4dc", 0.95, 0.5)
        icon("rent", pic_x, bubble_y, 34)
    elif i not in lived_in(f):
        # Empty: no room in town for its people yet.
        icon("people", pic_x, bubble_y, 30, 0.45 + 0.25 * math.sin(global_vars.t * 0.06))
elif self.kind in FACTORIES or self.kind == "mine":
    mill = mill_of(f, self.gx, self.gy)
    if mill is not None and mill["queue"]:
        bubble_y = pic_y - 110 + math.sin(global_vars.t * 0.08) * 4
        if mill_done(mill):
            diamond(pic_x, bubble_y, "#fff4dc", 0.95, 0.5)
            icon(mill["queue"][0]["item"], pic_x, bubble_y, 34)
        elif global_vars.t % 40 < 30:
            icon("clock", pic_x, bubble_y, 26, 0.9)
# An upgraded building: a gold star for each level past the first, along its front.
if self.of is not None and self.of[0] in ("homes", "mills", "town"):
    up = lvl(f[self.of[0]][self.of[1]]) - 1
    for j in range(up):
        icon("star", pic_x + (j - (up - 1) / 2) * 20, pic_y + 34, 20, 0.95)
