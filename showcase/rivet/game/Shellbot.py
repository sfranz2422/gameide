# object: Shellbot
# parent: Enemy
# sprite: shellbot_walk
# depth: 0
# A dome-backed robot. Stomped, it pulls into its shell; touch the still shell and it's
# kicked, spinning along and knocking out whatever it meets (bumping blocks it hits). A
# shell left alone wakes up. A careful one (amber, `careful`) turns back at ledges.

# === create
super().on_create()
self.careful = False
self.wake = 0
self.kicked_by = 0
self.chain = 0

# === step
if enemy_common(self):
    return
if self.kicked_by > 0:
    self.kicked_by -= 1
if self.state == "walk":
    set_anim(self, "shellbot_red_walk" if self.careful else "shellbot_walk", 0.12)
    walker_move(self, turn_at_ledges=self.careful)
elif self.state == "shell":
    set_anim(self, "shellbot_red_shell" if self.careful else "shellbot_shell", 0)
    self.image_index = 1 if self.wake < 90 and (self.wake // 6) % 2 else 0
    self.wake -= 1
    self.vy = min(self.vy + GRAVITY, MAX_FALL)
    if self.move_and_collide(0, self.vy):
        self.vy = 0
    if self.wake <= 0:
        self.state = "walk"
        self.vx = -ENEMY_SPEED
else:   # spinning
    set_anim(self, "shellbot_red_shell" if self.careful else "shellbot_shell", 0.4)
    hit = self.move_and_collide(self.vx, 0)
    if hit:
        for b in hit:
            if not isinstance(b, str) and b.object_name in ("Crate", "Brick", "Hidden") and on_screen(b.x):
                if b.object_name == "Brick" and b.holds is None:
                    break_brick(b)
                elif not b.used:
                    b.bump = 8
                    give_from(b, player() or self)
                break
        self.vx = -self.vx
        sound_play("bump", volume=0.4)
    self.vy = min(self.vy + GRAVITY, MAX_FALL)
    if self.move_and_collide(0, self.vy):
        self.vy = 0
    for e in instances("Enemy"):
        if e is not self and e.alive and abs(e.x - self.x) < 28 and abs(e.y - self.y) < 28:
            if e.object_name == "Gremlin":
                continue
            knock_out(e, self.x)
            score_chain(e, min(self.chain + 2, 9), e.x, e.y - 32)
            self.chain += 1
            if self.chain >= SHELL_AWARD:
                earn("shell")
    if not on_screen(self.x, 240):
        self.destroy()
