# script: car
# The car. While it's being built it's a plan: {(c, r): [kind, turn]}, c across from
# the left and r down from the top. drive_off() makes the plan real: each part gets
# physics, and is joined to the parts beside it. After that the joints hold until
# something pulls harder than they can take, and what's still joined to Bandit is the car.
#
# turn is how many quarter turns anticlockwise: 0 points right, 1 up, 2 left, 3 down.
import math

NEXT_TO = ((0, -1), (-1, 0), (1, 0), (0, 1))     # above, left, right, below


def plan():
    return global_vars.plan


def level():
    return LEVELS[global_vars.level]


def spent(p):
    return sum(PARTS[kind]["price"] for kind, _ in p.values())


def in_grid(c, r):
    across, up = level()["grid"]
    return 0 <= c < across and 0 <= r < up


def cell_xy(c, r):
    """The middle of a cell, in the room. The bottom row stands on the road."""
    return START_X + (c + 0.5) * CELL, GROUND_Y - (level()["grid"][1] - r - 0.5) * CELL


def cell_at(x, y):
    """The cell there, or None outside the grid."""
    c, r = int((x - START_X) // CELL), int((y - (GROUND_Y - level()["grid"][1] * CELL)) // CELL)
    return (c, r) if in_grid(c, r) else None


# ---------------------------------------------------------------- building it

def place(cell, kind, turn=0):
    """Puts a part in a cell. Gives back what's wrong, or "" when it's done."""
    p = plan()
    if cell is None or not in_grid(*cell):
        return "That's outside the grid."
    if kind not in level()["parts"]:
        return f"No {PARTS[kind]['name'].lower()} in this shop."
    new = dict(p)
    new.pop(cell, None)
    if kind == "driver":         # there's one Bandit: he moves
        new = {k: v for k, v in new.items() if v[0] != "driver"}
    new[cell] = [kind, turn if PARTS[kind].get("turns") else 0]
    if spent(new) > level()["money"]:
        return f"Not enough money for that: it's ${PARTS[kind]['price']}."
    p.clear()
    p.update(new)
    return ""


def take(cell):
    return plan().pop(cell, None) is not None


def turn_part(cell):
    part = plan().get(cell)
    if part and PARTS[part[0]].get("turns"):
        part[1] = (part[1] + 1) % 4
        return True
    return False


def solid_part(p, cell):
    """Can something be fixed to this cell? Not to a wheel (it turns), or what goes on top."""
    return cell in p and p[cell][0] not in WHEELS and p[cell][0] not in ON_TOP


def links(p):
    """
    How a plan's parts are joined: [(cell, cell, kind of joint), ...]. Parts side by
    side are welded. A wheel hangs from one part (above it if there is one), so it's
    free to turn, and gives up and down if that's a spring. A balloon is tied to one
    (below it if there is one), and an umbrella is fixed to one the same way.
    """
    out = []
    for (c, r), (kind, _) in sorted(p.items()):
        if kind in WHEELS or kind in ON_TOP:
            order = NEXT_TO if kind in WHEELS else ((0, 1), (-1, 0), (1, 0), (0, -1))
            for dc, dr in order:
                if solid_part(p, (c + dc, r + dr)):
                    by = p[(c + dc, r + dr)][0]
                    out.append(((c, r), (c + dc, r + dr), "rope" if kind == "balloon" else "weld" if kind == "umbrella" else "shock" if by == "spring" else "hinge"))
                    break
        else:
            for dc, dr in ((1, 0), (0, 1)):
                if solid_part(p, (c + dc, r + dr)):
                    out.append(((c, r), (c + dc, r + dr), "weld"))
    return out


def joined_to(start, pairs):
    """Everything joined to start, through any number of others."""
    got, look = {start}, [start]
    near = {}
    for a, b in pairs:
        near.setdefault(a, []).append(b)
        near.setdefault(b, []).append(a)
    while look:
        for n in near.get(look.pop(), ()):
            if n not in got:
                got.add(n)
                look.append(n)
    return got


def driver_cell(p):
    return next((cell for cell, (kind, _) in p.items() if kind == "driver"), None)


def loose_parts(p):
    """The cells of parts that nothing joins to Bandit: they'd be left behind."""
    d = driver_cell(p)
    if d is None:
        return []
    held = joined_to(d, [(a, b) for a, b, _ in links(p)])
    return [cell for cell in p if cell not in held]


def not_ready(p):
    """Why this plan can't drive yet, or ""."""
    if driver_cell(p) is None:
        return "Bandit needs to be in the car."
    if loose_parts(p):
        return "Some parts aren't joined to Bandit (the red ones)."
    return ""


def advice(p):
    """
    What will stop a car that's allowed to go from getting anywhere, or "". The first
    classes to play put Bandit on the ground with a wheel beside him, pressed Go!, and sat
    there with nothing to say why.
    """
    wheels = [cell for cell, (kind, _) in p.items() if kind in WHEELS]
    low = max((r for (_, r), (kind, _) in p.items() if kind not in ON_TOP), default=0)
    if not wheels:
        return "It has no wheels, so it won't roll."
    if any(r == low and p[(c, r)][0] not in WHEELS and p[(c, r)][0] not in ON_TOP for c, r in p):
        return "It drags on the ground. Only wheels go in its lowest row."
    if len({c for c, r in wheels if r == low}) < 2:
        return "It tips over. It needs two wheels, spread apart."
    engines = [k for k in ("motor", "fan", "rocket") if k in level()["parts"]]
    if engines and not any(kind in engines for kind, _ in p.values()):
        return f"Nothing pushes it. Add a {PARTS[engines[0]]['name'].lower()}."
    if any(piece[0] == "water" for piece in level()["road"]):
        kinds = [kind for kind, _ in p.values()]
        if sum(FLOAT[k] - PARTS[k]["weight"] * 0.3 for k in kinds) < 0.2 and "drum" in level()["parts"]:
            return "It'll sink in the water. Add a float drum."
        # Held up in one place and heavy in another, it tips Bandit in.
        heavy = sum(PARTS[k]["weight"] for k in kinds)
        lift = sum(FLOAT[k] for k in kinds)
        middle = sum(c * PARTS[k]["weight"] for (c, _), (k, _) in p.items()) / heavy
        held = sum(c * FLOAT[k] for (c, _), (k, _) in p.items()) / lift
        deep = max(piece[2] for piece in level()["road"] if piece[0] == "water")
        if abs(middle - held) > 0.68 and deep > 2 and "drum" in level()["parts"]:
            return "It'll tip over in the water. Put a drum at each end."
        if not any(k in kinds for k in ("paddle", "fan", "rocket")):
            push = next((k for k in ("paddle", "fan") if k in level()["parts"]), None)
            if push:
                return f"Nothing pushes it along in water. Add a {PARTS[push]['name'].lower()}."
    return ""


def next_to_show():
    """On a level that shows you how, the next part to put in: (c, r, kind). None when
    it's all there, when you've made a car of your own that'll go, or once it's been won."""
    if stars_of(global_vars.level)[0] or (not not_ready(plan()) and not advice(plan())):
        return None
    return next((s for s in level().get("show", []) if plan().get((s[0], s[1]), [None])[0] != s[2]), None)


def save_plan():
    save_set(f"car_{global_vars.level}", [[c, r, kind, turn] for (c, r), (kind, turn) in sorted(plan().items())])


def load_plan(i):
    """The car last built for level i. A part the shop or grid no longer has is left out."""
    global_vars.plan = {}
    for c, r, kind, turn in save_get(f"car_{i}", []):
        if kind in PARTS:
            place((c, r), kind, turn)


# ---------------------------------------------------------------- on the road

def start_part(o):
    """From the workshop to the road: a part physics moves from now on."""
    o.physics = True
    o.weight = PARTS[o.kind]["weight"]
    o.friction = PARTS[o.kind].get("grip", PART_GRIP)
    o.bounce = 0.05
    o.going = True


def fell_off(o):
    """A part that's off the car: it rolls on by itself, with nobody to work it."""
    o.on = o.running = False
    effect("dust", o.x, o.y)


def turn_wheel(w, pull):
    """
    Turns a wheel as a motor does: pull is how hard its rim pushes on the road. What
    that does to its spin depends on its weight and size, as it would for a real one.
    The faster it's turning the less a motor can add, down to nothing at TOP_SPIN.
    """
    if pull == 0:
        w.spin = approach(w.spin, 0, BRAKE)
        return
    way = -sign(pull)            # spin counts anticlockwise, so forward is below 0
    room = clamp(1 - w.spin * way / TOP_SPIN, 0, 1)
    w.spin += way * math.degrees(2 * abs(pull) * room / (w.weight * w.radius))


def show_plan():
    """The plan as parts standing in the grid, without physics yet."""
    for o in instances("Part"):
        o.destroy()
    global_vars.cells = {}
    for cell, (kind, turn) in plan().items():
        x, y = cell_xy(*cell)
        o = instance_create(x, y, PARTS[kind]["object"])
        o.image_angle = turn * 90
        global_vars.cells[cell] = o


def drive_off():
    """Makes the plan real: physics on, everything joined."""
    cells = global_vars.cells
    for o in cells.values():
        start_part(o)
        o.wet = 0
    global_vars.joints = {}
    joins = links(plan())
    sprung = 1 + SPRUNG * min(2, sum(kind == "shock" for _, _, kind in joins))
    for a, b, kind in joins:
        one, two = cells[a], cells[b]
        strength = (one.strength + two.strength) / 2 * sprung
        if kind == "weld":
            j = physics_join(one, two, "weld", (one.x + two.x) / 2, (one.y + two.y) / 2, strength)
        elif kind in ("hinge", "shock"):
            j = physics_join(one, two, kind, one.x, one.y, strength)
            if kind == "shock":
                two.wheel = one
        else:
            j = physics_join(one, two, "rope", strength=strength)
            one.tied = two
        global_vars.joints[j] = (one, two)
    for o in cells.values():
        o.hspeed = PUSH_OFF          # the crew gives every car a shove to start it
    global_vars.lost = global_vars.under = 0
    global_vars.driver = next(o for o in cells.values() if o.kind == "driver")


def check_joints():
    """After a step: what broke, and what that left behind. Gives back how many parts fell off."""
    snapped = [global_vars.joints.pop(j) for j in physics_broken() if j in global_vars.joints]
    if not snapped:
        return 0
    for one, two in snapped:
        x, y = (one.x + two.x) / 2, (one.y + two.y) / 2
        particles(x, y, 8, "#ffd27a", 3.5, 3, 22, 0.15)
        for o in (one, two):
            if o.kind == "balloon":
                o.tied = None
    sound_play("snap", volume=0.8)
    had = len(working("motor"))
    n = count_lost()
    if had and not working("motor") and global_vars.mode == "run":
        tell("The motor broke off!")
    return n


def count_lost():
    """Marks the parts Bandit is no longer joined to, and gives back how many are new."""
    held = joined_to(global_vars.driver, global_vars.joints.values())
    n = 0
    for o in instances("Part"):
        if o.on_car and o not in held:
            o.on_car = False
            fell_off(o)
            n += 1
    if global_vars.mode == "run":        # what falls off past the line, or down the pit, is only a show
        global_vars.lost += n
    return n


def working(kind):
    """The parts of this kind still on the car."""
    return [o for o in instances(PARTS[kind]["object"]) if o.on_car]


def drive(gas):
    """gas: 1 forward, -1 back, 0 off. The motors share their pull between the wheels."""
    wheels = [w for kind in WHEELS for w in working(kind)]
    pull = gas * sum(m.force for m in working("motor"))
    for m in working("motor"):
        m.running = gas != 0
    for w in wheels:
        turn_wheel(w, pull / len(wheels))
        if w.kind == "paddle" and w.wet and pull:
            # In water a paddle wheel pushes with what's under, less the faster it's going.
            w.push(pull / len(wheels) * min(1, w.wet * 2) * clamp(1 - w.hspeed * sign(pull) / PADDLE_TOP, 0, 1), 0)


def lean():
    """
    In the air, Bandit leans to bring the car down on its wheels. Without it, a car that
    drove off an edge went on turning the way its front wheel dropped, and landed on its
    nose from anything higher than a meter or two, however well it was built. The whole
    car is turned as one, so leaning never pulls on a joint.
    """
    car = [o for o in instances("Part") if o.on_car and o.kind != "balloon"]
    d = global_vars.driver
    tilt = (d.image_angle + 180) % 360 - 180
    if abs(tilt) > 100:
        return
    # From the moment its front is over the edge: waiting for the back wheels to leave the
    # ground too was too late, with the car already pitching over.
    front = max((o for o in car if o.kind in WHEELS), key=lambda o: o.x * sign(d.hspeed or 1), default=d)
    if height_at(front.x) - front.y < 30 or not (abs(d.hspeed) > 2 or all(height_at(o.x) - o.y > 26 for o in car)):
        return
    heavy = sum(o.weight for o in car)
    cx = sum(o.x * o.weight for o in car) / heavy
    cy = sum(o.y * o.weight for o in car) / heavy
    turn = -d.spin * LEAN_STEADY - tilt * LEAN * 0.25
    by = math.radians(turn)
    for o in car:
        o.spin += turn
        o.hspeed += (o.y - cy) * by
        o.vspeed -= (o.x - cx) * by


def fire_rocket():
    """Sets off the next rocket that's full."""
    for o in working("rocket"):
        if not o.lit and o.fuel > 0:
            o.lit = True
            sound_play("whoosh", volume=0.7)
            return True
    return False


def fans_on():
    return any(o.on for o in working("fan"))


def switch_fans():
    on = not fans_on()
    for o in working("fan"):
        o.on = on
    sound_play("click", volume=0.5)


def let_go_balloon():
    """Lets one balloon go, on purpose: it doesn't count as falling off."""
    for o in working("balloon"):
        j = next((j for j, pair in global_vars.joints.items() if o in pair), None)
        if j is not None:
            physics_unjoin(j)
            del global_vars.joints[j]
            o.tied = None
            o.on_car = False
            sound_play("pop", volume=0.5)
            return True
    return False
