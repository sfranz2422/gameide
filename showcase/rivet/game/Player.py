# object: Player
# sprite: rivet_small_idle
# depth: -10
# Rivet. Running has momentum (a skid to turn round, a slide on ice), a jump goes
# higher the longer Jump is held and the faster he runs, and his head bumps blocks.
# The power he has (small, geared, spark) is the sprite's form: each form's sprites
# carry its own collision box, so changing form changes his size.

# === create
g = game()
self.power = g["power"]
cp = g["checkpoints"].get(room_name())
if cp:
    self.x, self.y = cp[0], cp[1]
self.vx = 0
self.vy = 0
self.facing = 1
self.on_ground = True
self.on_ice = False
self.on_honey = False
self.in_water = False
self.coyote = 0
self.buffer = 0
self.crouch = False
self.hurt = 0            # steps of flashing after shrinking: nothing hurts
self.dead = 0            # steps since dying (0: alive)
self.fell = False
self.chain = 0           # enemies stomped without landing: each is worth more
self.goal = False        # touched the goal: walking off to the right on his own
self.throwing = 0
self.sprite = rivet_sprite(self, "idle")
camera_follow(self, 0.18)

# === step
# A Python check question waits for a fair moment: standing on the ground, alive,
# not finishing the level.
question_ok(self.on_ground and not self.dead and not self.goal and self.vy == 0)

# ---- out: a hop up, then down through everything; then back to the map
if self.dead:
    self.dead += 1
    if self.dead > 30 and not self.fell:
        self.vy = min(self.vy + 0.44, 10)
        self.y += self.vy
    if self.dead >= DEATH_WAIT:
        lose_life()
    return

if self.hurt > 0:
    self.hurt -= 1
    self.image_alpha = 0.3 if self.hurt % 6 < 3 else 1
else:
    self.image_alpha = 1

move = 0 if self.goal else input_x()
running = run_held() and not self.goal
if self.goal:
    move = 1 if self.on_ground else 0
    running = False

# ---- crouching: a big Rivet ducks (and slides on) under low gaps
want_crouch = self.on_ground and input_down() and self.power > SMALL and not self.goal
if want_crouch:
    self.crouch = True
elif self.crouch and not self.place_free(self.x, self.y - (BIG_H - CROUCH_H)):
    pass                                 # no room to stand up yet: the crouch box tests the space above
else:
    self.crouch = False
if self.crouch and self.on_ground:
    move = 0

# ---- running: speeding up, skidding round, sliding on ice
acc = ICE_ACCEL if self.on_ice else ACCEL
fric = ICE_FRICTION if self.on_ice else FRICTION
skid = ICE_SKID if self.on_ice else SKID
top = RUN_MAX if running else WALK_MAX
self.in_water = tile_at(self.x, self.y - 14, "Water") is not None
if self.in_water:
    top = SWIM_MAX
elif self.on_honey and self.on_ground:
    top = top * HONEY_WALK
self.skidding = False
if move != 0:
    if self.vx * move < 0:
        if self.on_ground:
            self.vx += move * skid
            self.skidding = True
        else:
            self.vx += move * AIR_TURN
    elif abs(self.vx) < top:
        self.vx = move * min(abs(self.vx) + acc, top)
    elif self.on_ground:
        self.vx = move * max(abs(self.vx) - fric, top)    # let go of Run: back down to walking pace
    self.facing = move
elif self.on_ground:
    self.vx = approach(self.vx, 0, fric)
if self.goal:
    self.vx = min(self.vx, WALK_MAX)

# ---- jumping
if jump_pressed() and not self.goal:
    self.buffer = JUMP_BUFFER
elif self.buffer > 0:
    self.buffer -= 1
if self.in_water:
    # a stroke for each press; near the top it's a jump, out of the water
    if self.buffer > 0:
        out = tile_at(self.x, self.y - 46, "Water") is None
        self.vy = -JUMP_SPEED if out else -SWIM_STROKE
        self.buffer = 0
        self.on_ground = False
        sound_play("swim", volume=0.4)
elif self.buffer > 0 and (self.on_ground or self.coyote > 0):
    self.vy = -(JUMP_SPEED + JUMP_RUN_BONUS * abs(self.vx)) * (HONEY_JUMP if self.on_honey else 1)
    self.buffer = 0
    self.coyote = 0
    self.on_ground = False
    sound_play("jump", volume=0.5)
held = jump_held() and not self.goal
if self.in_water:
    self.vy = min(self.vy + SWIM_GRAVITY, SWIM_SINK)
else:
    self.vy = min(self.vy + (GRAVITY_HOLD if (self.vy < 0 and held) else GRAVITY), MAX_FALL)
    if self.power == PROP and held and self.vy > PROP_FALL:
        self.vy = PROP_FALL                 # the propeller: down slowly

# ---- sparks
if self.power == SPARKED and run_pressed() and not self.crouch and instance_number("Spark") < SPARKS_AT_ONCE:
    s = instance_create(self.x + self.facing * 16, self.y - 32, "Spark")
    s.vx = self.facing * SPARK_SPEED
    self.throwing = 10
    sound_play("spark", volume=0.6)
if self.throwing > 0:
    self.throwing -= 1

# ---- the body changes size with power and crouching: the sprite carries the box
anim = "idle"
if self.crouch:
    anim = "crouch"
elif not self.on_ground:
    anim = "jump"
elif self.skidding:
    anim = "skid"
elif abs(self.vx) > 0.2:
    anim = "walk"
if self.throwing and self.power == SPARKED and anim != "crouch":
    anim = "throw"
set_anim(self, rivet_sprite(self, anim), 0.25 + abs(self.vx) * 0.06 if anim == "walk" else 1)
self.image_xscale = self.facing
height = body_h(self.power, self.crouch)

# ---- moving: across first...
if self.vx != 0 and self.move_and_collide(self.vx, 0):
    self.vx = 0
if self.x < 16:
    self.x = 16
    self.vx = max(self.vx, 0)

# ---- ...then up or down. A hidden block shows itself to a head coming from below.
if self.vy < 0:
    for h in instances("Hidden"):
        if not h.used and abs(h.x - self.x) < 16 + (BIG_W if self.power else SMALL_W) / 2 - 4 \
                and h.y <= self.y - height + 0.5 and self.y - height + self.vy < h.y:
            earn("hidden")
            spend(h)
            give_from(h, self)
            h.bump = 8
            self.y = h.y + height
            self.vy = 2
            break
    # a jump that clips a block's corner slides past it rather than stopping dead
    if self.vy < 0 and not self.place_free(self.x, self.y + self.vy):
        for d in range(1, NUDGE + 1):
            if self.place_free(self.x + d, self.y + self.vy) and self.place_free(self.x + d, self.y):
                self.x += d
                break
            if self.place_free(self.x - d, self.y + self.vy) and self.place_free(self.x - d, self.y):
                self.x -= d
                break
blow(self)
was_rising = self.vy < 0
fell = self.vy
hit = self.move_and_collide(0, self.vy)
if hit:
    if was_rising:
        blocks = [b for b in hit if not isinstance(b, str) and b.object_name in ("Crate", "Brick", "Hidden")]
        if blocks:
            b = min(blocks, key=lambda b: abs(b.x - self.x))
            bump_block(b, self)
        else:
            sound_play("bump", volume=0.4)
        self.vy = 2
    else:
        self.vy = 0
self.on_ground = self.vy >= 0 and not self.place_free(self.x, self.y + 1)
# Landing is standing after falling, not bumping: a step can end a fraction of a pixel above
# a chime, with nothing bumped.
if self.on_ground and fell > 0 and land_on(self, fell):
    self.on_ground = False
    self.coyote = 0
if self.on_ground:
    self.coyote = COYOTE
    self.chain = 0
    self.on_ice = tile_at(self.x, self.y + 4, "Ice") is not None
    self.on_honey = tile_at(self.x, self.y + 4, "Honey") is not None
    belt = tile_at(self.x, self.y + 4, "Belt")
    if belt is not None:
        self.move_and_collide(BELT_SPEED if belt == BELT_RIGHT else -BELT_SPEED, 0)
    if self.vy > 0:
        self.vy = 0
elif self.coyote > 0:
    self.coyote -= 1

# ---- enemies: a stomp from above, or a hurt
for e in instances("Enemy"):
    if e.alive and overlaps(self, height, (BIG_W if self.power else SMALL_W), e, enemy_h(e), ENEMY_W.get(e.object_name, 24)):
        enemy_touch(e, self)
        if self.dead:
            return

# ---- a level that scrolls by itself pushes him along, and squeezes him against a wall
if getattr(global_vars, "scroll", 0) and not self.goal and self.x < view_x + 20:
    self.x = view_x + 20
    if not self.place_free(self.x, self.y):
        kill_player(self)

# ---- hazards: lava, and falling off the bottom
if tile_at(self.x, self.y - 8, "Lava") is not None:
    kill_player(self)
if self.y > room_height + 48:
    kill_player(self, fell=True)
