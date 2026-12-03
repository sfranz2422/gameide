# object: Goal
# sprite: goal_posts
# depth: 8
# The end of a level: two posts and a wind-up key sliding up and down between them.
# Grab the key and it's worth more the higher it was (the very top: a life); walk
# under it and it's worth the least. Either way the level is won.

# === create
self.image_speed = 0
self.done = False
self.top = self.y - 160
self.key_y = self.y - 80
self.key_dir = -1

# === step
if not self.done:
    self.key_y += self.key_dir * 2.4
    if self.key_y < self.top + 12 or self.key_y > self.y - 20:
        self.key_dir = -self.key_dir
p = player()
if not self.done and p and not p.dead and p.x >= self.x - 8:
    self.done = True
    grabbed = p.y - body_h(p.power, p.crouch) <= self.key_y + 8
    if grabbed:
        share = (self.y - self.key_y) / (self.y - self.top)
        i = min(len(GOAL_POINTS), int(share * (len(GOAL_POINTS) + 1)))
        if i >= len(GOAL_POINTS):
            add_life(self.x, self.key_y)
            earn("key")
        else:
            add_points(GOAL_POINTS[i], self.x, self.key_y)
        self.flying = -8
        sound_play("goal")
    else:
        add_points(GOAL_POINTS[0], self.x, self.y - 80)
        self.flying = None
        sound_play("goal")
    p.goal = True
    p.hurt = 0
    global_vars.goal_reached = True
    music_stop()
if self.done and getattr(self, "flying", None) is not None:
    self.key_y += self.flying
    self.flying += 0.4

# === draw
draw_self()
if not (self.done and getattr(self, "flying", None) is None):
    draw_sprite("goal_key", (clock() // 6) % 4, self.x + 30, self.key_y)      # between the posts
