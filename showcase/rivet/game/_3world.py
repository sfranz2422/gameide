# script: world
# What happens when things meet in a level: Rivet bumping a block, stomping an
# enemy, getting hurt, powering up, dying. Every object calls these, so one rule
# is written once (a spark, a shell and a bumped block all knock an enemy out
# through knock_out).
import math


# ---------------------------------------------------------------- Rivet

def rivet_sprite(p, anim):
    form = ["small", "big", "spark", "prop"][p.power]
    if anim == "crouch" and p.power == SMALL:
        anim = "idle"
    return f"rivet_{form}_{anim}"


def hurt_player(p):
    """Touched by something that hurts: a power is lost (to small), or Rivet is out."""
    if p is None or p.dead or p.hurt > 0 or p.goal:
        return
    global_vars.unhurt = False
    if p.power > SMALL:
        p.power = SMALL
        p.crouch = False
        p.hurt = HURT_TIME
        game()["power"] = SMALL
        sound_play("shrink")
        p.flash("white", 10)
    else:
        kill_player(p)


def kill_player(p, fell=False):
    if p.dead:
        return
    p.dead = 1
    p.fell = fell
    p.vx = 0
    p.vy = -10.4
    p.power = SMALL
    game()["power"] = SMALL
    set_anim(p, "rivet_small_dead", 0)
    music_stop()
    sound_play("die")


def power_up(p, kind, x, y):
    """Rivet picks up an item: a gear (bigger), a spark plug (sparks) or a battery (a life)."""
    if kind == "battery":
        add_life(x, y - 32)
        return
    add_points(POWER_POINTS, x, y - 32)
    new = POWER_OF[kind]
    if new != p.power and (kind != "gear" or p.power == SMALL):
        p.power = new
        game()["power"] = new
        sound_play("powerup")
        p.flash("yellow", 12)
        effect("sparkle", p.x, p.y - 24)
    else:
        sound_play("bolt", volume=0.6)


# ---------------------------------------------------------------- blocks

def bump_block(b, p):
    """Rivet's head hits a block from below."""
    # Spent is spent, a brick that held bolts too: leaving Bricks out of this let one pay
    # a bolt on every bump for ever (the teacher found several, 2026-12-03).
    if b.used:
        sound_play("bump", volume=0.6)
        return
    b.bump = 8
    # Anything standing on it is knocked out (or, a bolt, collected).
    for e in instances("Enemy"):
        if e.alive and abs(e.x - b.x) < 28 and abs(e.y - (b.y - 32)) < 12:
            knock_out(e, b.x)
            score_chain(e, 2, e.x, e.y - 32)
    for c in instances("Bolt"):
        if abs(c.x - b.x) < 20 and abs(c.y - (b.y - 32)) < 20:
            add_bolt()
            c.destroy()
    if b.object_name == "Brick" and b.holds is None:
        if p.power > SMALL:
            break_brick(b)
        else:
            sound_play("bump", volume=0.6)
        return
    give_from(b, p)


def give_from(b, p):
    what = b.holds
    if what == "trick":
        e = instance_create(b.x, b.y - 40, "Bat")
        e.awake, e.hang = True, False
        sound_play("trick")
        spend(b)
        return
    if what == "bolts":
        b.left -= 1
        pop_bolt(b.x, b.y - 32)
        if b.left <= 0:
            spend(b)
        return
    if what in ("power", "life", "prop"):
        kind = "battery" if what == "life" else ("gear" if p.power == SMALL else "prop" if what == "prop" else "spark")
        it = instance_create(b.x, b.y - 16, "Item")
        it.kind = kind
        sound_play("sprout")
    else:
        pop_bolt(b.x, b.y - 32)
    spend(b)


def spend(b):
    b.used = True
    b.visible = True
    b.solid = True


def pop_bolt(x, y):
    instance_create(x, y, "BoltPop")
    add_bolt()


def break_brick(b):
    sound_play("break")
    add_points(BRICK_POINTS)
    particles(b.x, b.y - 16, count=10, color=["#b5652b", "#7a3a14", "#e8a060"], speed=3, size=4, life=40,
              gravity=0.3, direction=90, spread=140)
    b.destroy()


# ---------------------------------------------------------------- enemies

def enemy_h(e):
    """How tall an enemy's box is now: a shellbot in its shell is shorter."""
    if e.object_name == "Shellbot" and e.state != "walk":
        return SHELL_H
    return ENEMY_H[e.object_name]


def enemy_top(e):
    return e.y - enemy_h(e)


def knock_out(e, from_x):
    """A spark, a shell or a bumped block: the enemy flips and falls off the screen."""
    if not e.alive:
        return
    e.alive = False
    e.state = "out"
    e.vy = -7
    e.vx = sign(e.x - from_x) * 2.4 or 2.4
    e.image_yscale = -1
    e.depth = -50
    sound_play("kick", volume=0.7)


def stomp(e, p):
    """Rivet lands on an enemy. True if it was stomped (Rivet bounces)."""
    name = e.object_name
    if name in ("Spikeball", "Fish", "Metronome") or (name == "Dancer" and e.vx) or name == "Ghost":
        return False
    if name == "Shellbot":
        if e.state == "walk":
            e.state = "shell"
            e.vx = 0
            e.wake = SHELL_WAKE
        elif e.state == "spin":
            e.state = "shell"
            e.vx = 0
            e.wake = SHELL_WAKE
        else:                       # a still shell stomped: it's kicked away
            kick_shell(e, p.x)
        sound_play("stomp")
        return True
    if name == "Gremlin":
        boss_hit(e)
        sound_play("stomp")
        return True
    if name == "Pumpkin" and not e.small:
        for way in (-1, 1):                 # it splits in two
            s = instance_create(e.x + way * 14, e.y, "Pumpkin")
            s.small, s.awake, s.vx, s.vy = True, True, way * PUMPKIN_SPEED, -5
            s.image_xscale = s.image_yscale = 0.6
        e.alive = False
        sound_play("stomp")
        e.destroy()
        return True
    if name == "Loader" and not e.dented:
        e.dented, e.vx = True, -e.vx * 1.6  # the first only dents it, and makes it cross
        sound_play("stomp")
        return True
    e.alive = False
    e.state = "squashed"
    e.squash = SQUASH_TIME
    e.vx = 0
    e.image_yscale = 0.4          # flattened
    e.image_speed = 0
    sound_play("stomp")
    return True


def kick_shell(e, from_x):
    e.state = "spin"
    e.vx = SHELL_SPEED * (1 if e.x >= from_x else -1)
    e.chain = 0
    e.kicked_by = 12              # Rivet isn't hurt by a shell he's just kicked
    sound_play("kick")


def boss_hit(e):
    if e.hurt > 0 or not e.alive:
        return
    e.hp -= 1
    e.hurt = BOSS_HURT
    if BOSSES[e.kind].get("then") and e.hp <= BOSSES[e.kind]["hp"] // 2 and e.hp > 0:
        e.kind = BOSSES[e.kind]["then"]     # the Baron overwinds
        e.image_blend = BOSSES[e.kind]["colour"]
        camera_shake(6, 40)
        sound_play("bossdown")
    e.flash("white", 12)
    camera_shake(3, 10)
    if e.hp <= 0:
        e.alive = False
        e.state = "out"
        e.vy = -8
        e.image_yscale = -1
        e.depth = -50
        add_points(5000, e.x, e.y - 60)
        music_stop()
        sound_play("bossdown")
        global_vars.boss_beaten = True
        if getattr(global_vars, "unhurt", False):
            earn("unhurt")
        m = instance_create(e.home_x, e.home_y - 240, "Mainspring")


def enemy_touch(e, p):
    """Rivet and an enemy overlap: a stomp from above, a kick for a still shell,
    otherwise Rivet is hurt."""
    if not e.alive or p.dead:
        return
    falling_onto = p.vy > 0 and (p.y - p.vy) <= enemy_top(e) + 10
    if falling_onto and stomp(e, p):
        if e.object_name != "Gremlin" or e.alive:
            score_chain(e, p.chain, e.x, enemy_top(e))
        p.chain += 1
        if p.chain >= CHAIN_AWARD:
            earn("chain")
        p.vy = -(STOMP_BOUNCE_HELD if jump_held() else STOMP_BOUNCE)
        p.y = min(p.y, enemy_top(e))
        return
    if e.object_name == "Shellbot" and e.state == "shell":
        kick_shell(e, p.x)
        add_points(100, e.x, e.y - 40)
        return
    if e.object_name == "Shellbot" and e.state == "spin" and e.kicked_by > 0:
        return
    if p.hurt <= 0:
        hurt_player(p)


def awake_near(e):
    """Enemies start moving only as they come near the screen, so they're where the
    level put them when Rivet arrives."""
    if not e.awake and on_screen(e.x, WAKE_DISTANCE):
        e.awake = True
    return e.awake


def walker_move(e, turn_at_ledges=False):
    """Walk, fall, turn at walls (and at drops for the careful ones)."""
    if turn_at_ledges and not_ground_ahead(e):
        e.vx = -e.vx
    if e.vx != 0 and e.move_and_collide(e.vx, 0):
        e.vx = -e.vx
    e.vy = min(e.vy + GRAVITY, MAX_FALL)
    if e.move_and_collide(0, e.vy):
        e.vy = 0
    if e.vx:
        e.image_xscale = -1 if e.vx > 0 else 1


def not_ground_ahead(e):
    ahead = e.x + sign(e.vx) * 16
    return e.vy == 0 and e.place_free(ahead, e.y + 4)


def fall_away(e):
    """Knocked out: up, then off the bottom of the screen, through everything."""
    e.vy += 0.5
    e.x += e.vx
    e.y += e.vy
    if e.y > room_height + 128:
        e.destroy()


# ---------------------------------------------------------------- leaving a level

def lose_life():
    """After dying: a life less, back to the map (or, with none left, the game's over:
    the score starts again, the worlds cleared stay cleared)."""
    g = game()
    if not touring():
        g["lives"] -= 1
    g["power"] = SMALL
    if g["lives"] < 0:
        g["best"] = max(g["best"], g["score"])    # the board keeps the score this game reached
        g["lives"] = START_LIVES
        g["score"] = 0
        g["bolts"] = 0
        g["checkpoints"] = {}
        global_vars.game_over = True
    keep()
    room_goto("Map")


def level_won():
    """The level's goal reached (or its boss's mainspring taken): the node is cleared."""
    g = game()
    w, key = node_of_room(room_name())
    if w is not None:
        mark = f"{w}:{key}"
        if mark not in g["cleared"]:
            g["cleared"].append(mark)
        g["node"] = key
        earn("first")
        towers = sum(c.endswith(":clock") for c in g["cleared"])
        if towers:
            earn("world")
        if towers >= 4:
            earn("half")
    g["checkpoints"].pop(room_name(), None)
    global_vars.just_cleared = key
    global_vars.next_room = "Map"
    if w is not None and node(key, w)[3] == "clock":
        # A world's clock tower: on to the next world (or, past the last built, the ending).
        if w < LAST_WORLD_BUILT:
            g["world"] = w + 1
            g["node"] = "start"
        else:
            global_vars.next_room = "Ending"
            earn("won")
    keep()


def block_frame(b):
    if b.used:
        return 4
    if b.object_name == "Brick":
        return 5
    t = clock() // 8
    return t % 4 if t % 16 < 4 else 0


def enemy_common(e):
    """The start of every enemy's step. True when nothing more should happen this step
    (knocked out and falling, squashed, asleep off-screen, or fallen out of the level)."""
    if e.state == "out":
        fall_away(e)
        return True
    if e.state == "squashed":
        e.squash -= 1
        if e.squash <= 0:
            e.destroy()
        return True
    if not awake_near(e):
        return True
    if e.y > room_height + 64:
        e.destroy()
        return True
    return False


def map_node_frame(key, kind):
    """Frames of "map_nodes": 0 start, 1 level, 2 level cleared, 3 tower, 4 tower cleared,
    5 clock tower, 6 clock tower cleared."""
    done = is_cleared(key)
    if kind == "start":
        return 0
    if kind == "tower":
        return 4 if done else 3
    if kind == "clock":
        return 6 if done else 5
    return 2 if done else 1


def rush(e, p, info):
    """A boss's dash: crouching a moment (shaking), then rushing at Rivet. True while it's at it."""
    if not info["dash"]:
        return False
    e.rush = getattr(e, "rush", 160) - 1
    if e.rush <= 0:
        e.rush = 200
    if 40 < e.rush <= 70:                # the warning
        e.vx = 0
        e.x += 1 if e.rush % 2 else -1
        e.rush_way = sign(p.x - e.x) or 1
        return True
    if e.rush <= 40:
        e.vx = getattr(e, "rush_way", 1) * info["dash"]
        return True
    return False


def use_item(i):
    """Using the i-th part carried, on the map: a power for the next level, or a life."""
    g = game()
    if not 0 <= i < len(g["items"]):
        return False
    kind = g["items"].pop(i)
    if kind == "battery":
        add_life()
    else:
        g["power"] = POWER_OF[kind]
        sound_play("powerup")
    keep()
    return True


def take_part(i):
    """Picking the i-th covered part in this world's workshop: kept, and the workshop's done."""
    g = game()
    mark = f"{g['world']}:shop"
    if mark in g["cleared"] or len(g["items"]) >= ITEMS_MOST:
        return None
    kind = WORKSHOPS[g["world"]][i]
    g["items"].append(kind)
    if sum(f"{w}:shop" in g["cleared"] or w == g["world"] for w in WORKSHOPS) >= len(WORKSHOPS):
        earn("shops")
    g["cleared"].append(mark)
    keep()
    return kind


def draw_part(kind, x, y):
    """A part's picture, standing on (x, y)."""
    if kind == "prop":
        draw_sprite("item_prop", 0, x, y)
    else:
        draw_sprite("items", ["gear", "spark", "battery"].index(kind), x, y)


# ---------------------------------------------------------------- phase 3

def beat_now():
    """Which colour of beat block is solid now (1 or 2), by the level's own clock."""
    return 1 + (getattr(global_vars, "beat", 0) // BEAT) % 2


def carry(o, dx, dy, wide, high):
    """Moves a solid platform, taking Rivet with it if he's standing on it."""
    p = player()
    riding = p and not p.dead and abs(p.x - o.x) < wide / 2 + 8 and abs(p.y - (o.y - high)) < 4 and p.vy >= 0
    if riding and dy < 0:
        p.move_and_collide(0, dy)      # up: he goes first, or it would run into him
    o.x += dx
    o.y += dy
    if riding:
        p.move_and_collide(dx, dy if dy > 0 else 0)
    return bool(riding)


def blow(p):
    """Wind on Rivet: a gust pushes him in the air, an updraught lifts him."""
    for w in instances("Wind"):
        if not w.left <= p.x <= w.right:
            continue
        if w.fy:
            most = LIFT_TOP * (1.5 if p.power == PROP else 1)
            p.vy = max(p.vy - LIFT_PUSH - GRAVITY, -most) if p.vy > -most else p.vy
        elif not p.on_ground and abs(p.vx + w.fx * WIND_PUSH) < max(WIND_TOP, abs(p.vx)):
            p.vx += w.fx * WIND_PUSH


def land_on(p, fell):
    """Rivet coming down on a chime or a string bounces. True if he did."""
    b = p.instance_place(p.x, p.y + 2, "Chime")
    if b:
        p.vy = -min(CHIME_MOST, max(CHIME_LEAST, fell * CHIME_GIVES))
        b.ring = 14
        sound_play("chime", volume=0.6)
        return True
    if tile_at(p.x, p.y + 4, "Strings") is not None and fell > 3 and jump_held():
        p.vy = -STRING_GIVES
        sound_play("boing", volume=0.4)
        return True
    return False
