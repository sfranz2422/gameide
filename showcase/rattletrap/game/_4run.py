# script: run
# One try at a level: laying the road, how it ends, and the stars.
#
# Three stars a level: Bandit crosses the line; nothing fell off; the level's own goal.
# A star is kept once it's won, in any run, so you can go back for the ones you missed.
# The school's board is every star added up.

PIT_WAIT, DONE_WAIT = 30, 45      # steps before the window, so you see it happen


def lay_road():
    """The level's road: the ground physics feels, and the pictures drawn over it."""
    road = global_vars.road = make_road(level()["road"])
    for line in road["lines"]:
        physics_ground(line, ROAD_GRIP)
        for (x1, y1), (x2, y2) in zip(line, line[1:]):
            if x2 <= x1:
                continue                          # a wall: the dirt's own edge shows it
            d = instance_create(x1, max(y1, y2) + 6, "Dirt")
            d.image_index = int(x1 // STEP) % DIRT_FRAMES
            # Their frames are pieces of one picture. Left to animate, the whole ground slid along.
            d.image_speed = 0
            c = instance_create(x1, y1, "Crust")
            c.image_angle = point_direction(x1, y1, x2, y2)
            c.image_xscale = (point_distance(x1, y1, x2, y2) + 1) / STEP
            c.image_index = int(x1 // STEP) % CRUST_FRAMES
            c.image_speed = 0
    for b in road["bridges"]:
        build_bridge(b)
    for kind, x, y, k in road["things"]:
        o = instance_create(x, y, kind)
        o.y = y - (k + 0.5) * o.tall
    instance_create(road["finish"], ground_at(road["finish"]), "Flag")


def build_bridge(b):
    """Planks hinged end to end across a pit, the first and last to the road itself."""
    before = None
    for k in range(b["planks"]):
        p = instance_create(b["x"] + (k + 0.5) * PLANK, b["y"] + 5, "Plank")
        physics_join(p, before, "hinge", b["x"] + k * PLANK, b["y"] + 5, b["strength"])
        before = p
    physics_join(before, None, "hinge", b["x"] + b["planks"] * PLANK, b["y"] + 5, b["strength"])


def ground_at(x):
    """How high the road is there (its y), or None over a pit."""
    for line in global_vars.road["lines"]:
        if line[0][0] <= x <= line[-1][0]:
            for (x1, y1), (x2, y2) in zip(line, line[1:]):
                if x1 <= x <= x2 and x2 > x1:
                    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return None


# ---------------------------------------------------------------- how it ends

def run_seconds():
    return global_vars.steps / 60


def goal_met(i, seconds, cost):
    kind, most = LEVELS[i]["goal"]
    return (seconds if kind == "time" else cost) <= most


def goal_words(i):
    kind, most = LEVELS[i]["goal"]
    return f"Finish in {most} seconds" if kind == "time" else f"Spend ${most} or less"


def stars_of(i):
    """The stars won on level i so far: [finished, nothing fell off, its goal]."""
    return list(save_get(f"stars_{i}", [0, 0, 0]))


def all_stars():
    return sum(sum(stars_of(i)) for i in range(len(LEVELS)))


def open_level(i):
    """Is level i open? Each opens when the one before is finished."""
    return i == 0 or stars_of(i - 1)[0] == 1


def finish_run():
    """Bandit is over the line: this run's stars, and any new ones kept."""
    i = global_vars.level
    won = [1, 1 if global_vars.lost == 0 else 0, 1 if goal_met(i, run_seconds(), spent(plan())) else 0]
    had = stars_of(i)
    best = [max(a, b) for a, b in zip(won, had)]
    global_vars.won, global_vars.new_stars = won, sum(best) - sum(had)
    if best != had:
        save_set(f"stars_{i}", best)
        high_score(all_stars())
    global_vars.mode = "done"
    global_vars.wait = DONE_WAIT
    effect("confetti", global_vars.driver.x, global_vars.driver.y - 60)
    sound_play("win", volume=0.8)


def lose_run(why):
    global_vars.mode = "lost"
    global_vars.why = why
    global_vars.wait = PIT_WAIT
    sound_play("lose", volume=0.7)
