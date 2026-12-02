# object: Hud
# depth: -1000
# One in every level: the level's clock, its music, the banner as it starts, the bar
# along the top, and the end (the clock's ticks left turned into points, then back to
# the map). The room's creation code sets `title`, `time` and `music`.

# === create
self.title = ""
self.time = 300
self.music = "music_meadow"
self.sub = 0                 # steps into the current tick of the clock
self.banner = 150
self.ending = 0              # steps since the goal
self.tallied = False
global_vars.goal_reached = False
global_vars.boss = None
global_vars.boss_beaten = False
global_vars.beat = 0
self.dark = False
global_vars.scroll = 0      # set by the room: how fast the level scrolls by itself
self.cam = None

# === room_start
music_play(self.music, volume=0.6)

# === step
tick()
if self.banner > 0:
    self.banner -= 1
p = player()
if instance_exists("BeatBlock"):
    global_vars.beat += 1
    left = BEAT - global_vars.beat % BEAT
    if left in BEAT_WARN:
        sound_play("tick", volume=0.5)
    elif left == BEAT:
        sound_play("beat", volume=0.5)
if global_vars.scroll and p and not p.dead:
    if self.cam is None:
        self.cam = max(0, p.x - 260)
    if not p.goal and self.banner < 60:
        self.cam = min(room_width - VIEW_W, self.cam + global_vars.scroll)
    camera_set(self.cam, room_height - VIEW_H)
if self.dark:
    lighting(DARKNESS, "#050308")
    if p:
        light(p.x, p.y - 20, GLOW, "#ffe8c0", 1)
if touring() and keyboard_check_pressed("m"):
    room_goto("Map")
    return
if global_vars.goal_reached:
    self.ending += 1
    if self.ending == 1:
        music_play("music_clear", loop=False, volume=0.7)
    if self.ending > 100 and self.time > 0:
        n = min(self.time, 3)
        self.time -= n
        add_points(n * TIME_POINTS)
        if self.ending % 3 == 0:
            sound_play("tick", volume=0.3)
    elif self.ending > 100 and not self.tallied:
        self.tallied = True
        self.left_at = self.ending
        level_won()
    if self.tallied and self.ending - self.left_at > 70:
        room_goto(getattr(global_vars, "next_room", None) or "Map")
    return
if p is None or p.dead:
    return
self.sub += 1
if self.sub >= TIME_UNIT:
    self.sub = 0
    self.time -= 1
    if self.time == 100:
        sound_play("hurry")
    if self.time <= 0:
        self.time = 0
        kill_player(p)

# === draw_gui
g = game()
draw_set_alpha(0.75)
draw_set_color("#10131c")
draw_rect(0, 0, VIEW_W, 28)
draw_set_alpha(1)
draw_set_font("Pixel", 16)
draw_set_color("#ffffff")
draw_text(8, 6, f"RIVET x{max(0, g['lives'])}")
draw_sprite("bolt", 0, 208, 26)
draw_text(228, 6, f"x{g['bolts']:02d}")
draw_text(312, 6, f"{g['score']:07d}")
w, key = node_of_room(room_name())
draw_text(464, 6, f"STAGE {key[2:]}" if key and key[0].isdigit() else (key or "").upper())
draw_set_color("#ffe08a" if self.time > 100 else "#ff6a4a")
draw_text(636, 6, f"T{self.time:03d}")
boss = global_vars.boss
if boss is not None and boss.alive and boss.started:
    draw_set_color("#ffffff")
    draw_text(8, 36, BOSSES[boss.kind]["name"])
    for i in range(boss.hp):
        draw_set_color("#ff5a3a")
        draw_rect(8 + i * 20, 56, 22 + i * 20, 66)
if self.banner > 0:
    a = min(1, self.banner / 30)
    draw_set_alpha(0.7 * a)
    draw_set_color("#10131c")
    draw_rect(0, 172, VIEW_W, 256)
    draw_set_alpha(a)
    draw_set_halign("center")
    draw_set_color("#ffe08a")
    draw_text(VIEW_W / 2, 188, world_data(w)["name"].upper())
    draw_set_color("#ffffff")
    draw_text(VIEW_W / 2, 220, self.title)
    draw_set_halign("left")
    draw_set_alpha(1)
if global_vars.goal_reached and self.ending > 60:
    draw_set_halign("center")
    draw_set_color("#ffe08a")
    draw_text(VIEW_W / 2, 180, "WOUND UP!")
    draw_set_halign("left")
draw_toast()
