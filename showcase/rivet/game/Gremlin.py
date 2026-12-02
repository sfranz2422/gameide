# object: Gremlin
# parent: Enemy
# sprite: gremlin
# depth: -2
# A boss: one of Baron Rustbolt's gremlins, guarding a mainspring. It stalks Rivet,
# jumps, and (the clock tower's) throws nuts. Stomps and sparks wear it down; it flashes
# a while after each. `kind` is set by the level: "tower" or "clock" (BOSSES).

# === create
super().on_create()
self.kind = "tower"
self.hp = 3
self.hurt = 0
self.home_x, self.home_y = self.x, self.y
self.hall = (self.x - 700, self.x + 280)      # where its hall is, for those that vanish
self.timer = 60
self.started = False
self.image_speed = 0.15

# === step
if self.state == "out":
    fall_away(self)
    return
info = BOSSES[self.kind]
if not self.started:
    self.hp = info["hp"]
    self.image_blend = info["colour"]
    if not on_screen(self.x, -80):
        return
    self.started = True
    global_vars.unhurt = True
    if self.kind == "baron":
        self.sprite = "baron"
    global_vars.boss = self
    music_play("music_boss")
if self.hurt > 0:
    self.hurt -= 1
    self.image_alpha = 0.4 if self.hurt % 8 < 4 else 1
else:
    self.image_alpha = 1
p = player()
# the ones that vanish: gone in smoke, and back on Rivet's other side
if info.get("vanish"):
    self.gone = getattr(self, "gone", info["vanish"]) - 1
    if self.gone <= 0 and p:
        effect("smoke", self.x, self.y - 30)
        x = min(self.hall[1], max(self.hall[0], p.x + (200 if self.x < p.x else -200)))
        if self.place_free(x, self.y - 4):
            self.x = x
        effect("smoke", self.x, self.y - 30)
        self.vx = 0
        self.gone = info["vanish"]
on_ground = not self.place_free(self.x, self.y + 1)
self.timer -= 1
if on_ground and self.vy >= 0:
    if p and not rush(self, p, info):
        self.vx = approach(self.vx, info["speed"] * sign(p.x - self.x), 0.1)
    if self.timer <= 0:
        self.vy = -info["jump"]
        self.timer = 70 + (self.hp * 13) % 40
        if info["throws"] and p:
            for k in range(info["throws"]):
                n = instance_create(self.x, self.y - 48, "Nut")
                n.vx = sign(p.x - self.x) * (4.4 - 1.4 * k)
                n.vy = -6 - k
    if self.hurt > BOSS_HURT - 20 and p:
        self.vx = -sign(p.x - self.x) * 4.0       # backs off after a hit
if self.move_and_collide(self.vx, 0):
    self.vx = -self.vx
self.vy = min(self.vy + GRAVITY * 0.7, MAX_FALL)
landed = self.vy > 4
if self.move_and_collide(0, self.vy):
    if landed:
        camera_shake(2, 8)
    self.vy = 0
if p:
    self.image_xscale = -1 if p.x > self.x else 1
