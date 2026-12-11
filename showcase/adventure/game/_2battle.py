# script: battle
# A fight on the grid, as pure rules: no drawing. A battle is one dict, `b`, kept in
# the hero (`h["battle"]`) and saved after every move, so a reload finds the fight
# exactly where it was (and, the dice being the seed's, rolls nothing differently).
#
# The rules apply each move at once and write what happened into b["events"]; the
# Battle screen only shows those events one by one. Events:
#   ["turn", who]   ["move", who, [[x, y] from, [x, y], ...]]   ["say", words]
#   ["attack", who, target, name, dice, die, bonus, ac, hit, crit, adv]
#   ["damage", who, n, type, "resists"|"vulnerable"|"immune"|""]   ["down", who]
#   ["heal", who, n]   ["spell", who, key, x, y]   ["call", who]
#   ["save", who, die, bonus, dc, ok, ability]   ["check", skill, dice, die, bonus, dc, ok] A monster's whole turn is decided
# the moment the hero's ends.
#
# Squares are 5 feet; distance counts a diagonal as one square (the SRD's rule).
# The map's letters: '#' wall, '~' difficult ground (2 squares to enter), 'x' a way
# out (stand on it to flee), '.' floor, '@' where the hero starts, and the fight's
# own letters for its foes.
import math

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def new_battle(h, key):
    f = FIGHTS[key]
    rows = f["map"]
    b = {"fight": key, "w": len(rows[0]), "h": len(rows), "units": [], "order": [], "turn": 0, "round": 1,
         "moves": 0, "action": True, "bonus": True, "events": [], "done": None, "xp": 0, "sneak": False,
         "surged": False, "called": [], "cells": []}
    for y, row in enumerate(rows):
        line = ""
        for x, ch in enumerate(row):
            if ch == "@":
                add_unit(b, h, "hero", x, y)
                line += "."
            elif ch == "c":
                b.setdefault("rise", []).append((x, y))
                line += "."
            elif ch in f["foes"]:
                add_unit(b, h, f["foes"][ch], x, y)
                line += "."
            else:
                line += ch
        b["cells"].append(line)
    # initiative: d20 + Dexterity each; the hero wins ties
    for u in b["units"]:
        n, _ = d20(h)
        u["init"] = n + (mod(h, "dex") if u["side"] == 0 else MONSTERS[u["kind"]]["dex"]) + (0.5 if u["side"] == 0 else 0)
    b["order"] = [u["id"] for u in sorted(b["units"], key=lambda u: -u["init"])]
    b["events"].append(["say", f"Initiative: {', '.join(unit_name(b, i) for i in b['order'])}."])
    b["turn"] = -1          # end_turn moves on to the first in the order, and on past any monsters to the hero
    end_turn(b, h)
    return b


def add_unit(b, h, kind, x, y):
    if kind == "hero":
        u = {"kind": "hero", "side": 0, "hp": h["hp"], "max": h["max_hp"], "ac": armor_class(h), "speed": SPEED}
    else:
        m = MONSTERS[kind]
        hp, _ = roll(h, m["hp"])
        u = {"kind": kind, "side": 1, "hp": max(1, hp), "max": max(1, hp), "ac": m["ac"], "speed": m["speed"]}
    u.update({"id": len(b["units"]), "x": x, "y": y, "cond": {}, "reaction": True, "init": 0})
    b["units"].append(u)
    return u


# ---- looking things up

def unit(b, i):
    return b["units"][i]


def hero_unit(b):
    return next(u for u in b["units"] if u["side"] == 0)


def foes(b):
    return [u for u in b["units"] if u["side"] == 1 and u["hp"] > 0]


def unit_name(b, i):
    u = unit(b, i)
    if u["side"] == 0:
        return "You"
    return MONSTERS[u["kind"]]["name"]


def unit_at(b, x, y):
    for u in b["units"]:
        if u["hp"] > 0 and u["x"] == x and u["y"] == y:
            return u
    return None


def cell(b, x, y):
    if x < 0 or y < 0 or x >= b["w"] or y >= b["h"]:
        return "#"
    return b["cells"][y][x]


def dist(a, c):
    return max(abs(a["x"] - c["x"]), abs(a["y"] - c["y"]))


def whose_turn(b):
    return unit(b, b["order"][b["turn"]])


def heros_turn(b):
    return b["done"] is None and whose_turn(b)["side"] == 0


def sight(b, a, c):
    """Can a see c? A line from the middle of one square to the other, through no wall."""
    x0, y0, x1, y1 = a["x"] + 0.5, a["y"] + 0.5, c["x"] + 0.5, c["y"] + 0.5
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 6) + 1
    for k in range(1, n):
        t = k / n
        cx, cy = int(math.floor(x0 + (x1 - x0) * t)), int(math.floor(y0 + (y1 - y0) * t))
        if (cx, cy) in ((a["x"], a["y"]), (c["x"], c["y"])):
            continue
        if cell(b, cx, cy) == "#":
            return False
    return True


def paths(b, u, limit=99):
    """Every square u can walk to within `limit` squares of movement: {(x, y): (cost,
    previous square)}. Diagonals can't cut a wall's corner; difficult ground costs 2
    to enter; a foe's square can't be walked through (an ally's can, but not stopped on)."""
    start = (u["x"], u["y"])
    best = {start: (0, None)}
    todo = [(0, start)]
    while todo:
        todo.sort()
        c, (x, y) = todo.pop(0)
        if c > best[(x, y)][0]:
            continue
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if cell(b, nx, ny) == "#":
                continue
            if dx and dy and (cell(b, x + dx, y) == "#" or cell(b, x, y + dy) == "#"):
                continue
            other = unit_at(b, nx, ny)
            if other is not None and other["side"] != u["side"]:
                continue
            nc = c + (2 if cell(b, nx, ny) == "~" and not glides(u) else 1)
            if nc > limit:
                continue
            if (nx, ny) not in best or nc < best[(nx, ny)][0]:
                best[(nx, ny)] = (nc, (x, y))
                todo.append((nc, (nx, ny)))
    return best


def glides(u):
    """Flying, swimming or crawling things aren't slowed by rough ground."""
    return MONSTERS.get(u.get("kind"), {}).get("glides", False)


def route(best, to):
    """The squares walked to reach `to`, not counting where it started."""
    out = []
    while best[to][1] is not None:
        out.append(to)
        to = best[to][1]
    return out[::-1]


def can_stop(b, u, x, y):
    other = unit_at(b, x, y)
    return other is None or other is u


def moves_for(b):
    """Where the hero can move this turn: {(x, y): cost}."""
    u = hero_unit(b)
    return {k: v[0] for k, v in paths(b, u, b["moves"]).items() if k != (u["x"], u["y"]) and can_stop(b, u, *k)}


# ---- turns

def begin_turn(b, h):
    u = whose_turn(b)
    b["events"].append(["turn", u["id"]])
    u["reaction"] = True
    if u["side"] == 0:
        b["moves"], b["action"], b["bonus"], b["sneak"], b["extra"] = u["speed"], True, True, False, 0
        u["cond"].pop("dodging", None)
        u["cond"].pop("disengaged", None)
        if u["cond"].pop("prone", None):
            b["moves"] = max(0, b["moves"] - u["speed"] // 2)        # standing up takes half your move
            b["events"].append(["say", "You get back on your feet."])
        if u["cond"].get("webbed"):
            b["moves"] = 0
        if b.get("guardians"):
            b["guardians"] -= 1
            if b["guardians"] <= 0:
                b["events"].append(["say", "The spirit guardians fade."])
    else:
        foe_turn(b, h, u)


def end_turn(b, h):
    """The hero's turn is over: every monster after them acts, until it's theirs again."""
    if b["done"] is not None:
        return
    while b["done"] is None:
        b["turn"] += 1
        if b["turn"] >= len(b["order"]):
            b["turn"] = 0
            b["round"] += 1
        u = whose_turn(b)
        if u["hp"] <= 0:
            continue
        begin_turn(b, h)
        if u["side"] == 0:
            break
    sync_hero(b, h)


def sync_hero(b, h):
    h["hp"] = hero_unit(b)["hp"]


# ---- hitting

def damage(b, h, target, n, kind, crit=False, magic=False):
    """Damage after the target's resistances (half) and vulnerabilities (double). A
    creature with `steel` shrugs off half of ordinary weapons, but not magic ones."""
    note = ""
    if target["side"] == 1:
        m = MONSTERS[target["kind"]]
        if kind in m.get("immune", []):
            n, note = 0, "immune"
        elif kind in m.get("vulnerable", []):
            n, note = n * 2, "vulnerable"
        elif kind in m.get("resist", []) or (m.get("steel") and kind in PHYSICAL and not magic):
            n, note = n // 2, "resists"
    target["hp"] -= n
    b["events"].append(["damage", target["id"], n, kind, note])
    if target["side"] == 1:
        target["cond"].pop("turned", None)       # hurting a turned foe breaks the turning
    if target["hp"] <= 0:
        m = MONSTERS.get(target["kind"], {})
        if m.get("fortitude") and kind != "radiant" and not crit:
            # Undead Fortitude: a Constitution save, DC 5 + the damage, to stay up at 1
            die_n, _ = d20(h)
            if die_n + 3 >= 5 + n:
                target["hp"] = 1
                b["events"].append(["say", f"The {m['name']} lurches up again! (Undead Fortitude: {die_n} + 3 against {5 + n})"])
                return
        target["hp"] = 0
        b["events"].append(["down", target["id"]])
        if target["side"] == 1:
            b["xp"] += m["xp"]
            # the dead it called were held up by it: they fall with it
            for o in foes(b):
                if o.get("caller") == target["id"]:
                    o["hp"] = 0
                    b["events"].append(["down", o["id"]])
                    b["xp"] += MONSTERS[o["kind"]]["xp"]
            if not foes(b):
                b["done"] = "won"
        else:
            b["done"] = "lost"
    elif target["side"] == 1:
        call_help(b, h, target)


def call_help(b, h, u):
    m = MONSTERS[u["kind"]]
    c = m.get("calls")
    if FIGHTS[b["fight"]].get("calm"):
        return
    if c and u["id"] not in b["called"] and u["hp"] <= u["max"] * c["at"]:
        b["called"].append(u["id"])
        n = 0
        # they rise where the map says (its 'c' squares: the bone niches), else beside it
        spots = b.get("rise") or [(u["x"] + dx, u["y"] + dy) for dx, dy in DIRS]
        for x, y in spots:
            if n < c["n"] and cell(b, x, y) in ".~" and unit_at(b, x, y) is None:
                new = add_unit(b, h, c["kind"], x, y)
                new["caller"] = u["id"]
                b["order"].insert(b["turn"] + 1, new["id"])     # they act right after it
                b["events"].append(["call", new["id"]])
                n += 1
        b["events"].append(["say", f"{m['name']} calls the restless to it!"])


def attack_roll(b, h, who, target, bonus, adv, dice, kind, name, extra=0, sneak=0, magic=False):
    """One attack: a d20 + bonus against AC. A 20 always hits and doubles the dice; a 1
    always misses. Answers whether it hit."""
    if target["cond"].get("dodging"):
        adv -= 1
    if target["side"] == 0 and target["cond"].get("hidden"):
        adv -= 1
    if target["cond"].get("prone"):
        adv += 1 if dist(who, target) <= 1 else -1      # easy to strike close, hard to shoot
    if target["cond"].get("webbed"):
        adv += 1
    if who["cond"].get("webbed"):
        adv -= 1
    adv = max(-1, min(1, adv))
    n, ds = d20(h, adv)
    crit_at = 19 if who["side"] == 0 and h["cls"] == "fighter" and has(h, "improved_critical") else 20
    crit = n >= crit_at
    total = n + bonus
    hit = crit or (n != 1 and total >= target["ac"])
    b["events"].append(["attack", who["id"], target["id"], name, ds, n, bonus, target["ac"], hit, crit, adv])
    if hit:
        dmg, _ = roll(h, dice, extra, crit)
        if sneak:
            s, _ = roll(h, f"{sneak}d6", 0, crit)
            dmg += s
            b["events"].append(["say", f"Sneak Attack! +{s}"])
        if target["side"] == 0 and has(h, "uncanny_dodge") and target["reaction"]:
            target["reaction"] = False
            dmg //= 2
            b["events"].append(["say", "Uncanny Dodge: you take half."])
        damage(b, h, target, dmg, kind, crit, magic)
    return hit


# ---- what the hero can do

def weapon_bonus(h, w):
    return prof(h) + mod(h, WEAPONS[w]["ability"]) + gear_bonus(h, "hit")


def magic_weapons(h):
    return any(g.get("magic") for g in gear(h))


def can_strike(b, h):
    """The Attack action, or the second blow of Extra Attack."""
    return b["action"] or b.get("extra", 0) > 0


def weapon_reach(w):
    return WEAPONS[w].get("reach", 1) if "range" not in WEAPONS[w] else 1


def can_target(b, h, w, target):
    """Can this weapon reach this foe now? Answers (ok, disadvantage, why not)."""
    u = hero_unit(b)
    wd = WEAPONS[w]
    d = dist(u, target)
    if "range" not in wd:
        return d <= wd.get("reach", 1), 0, "Too far: walk up to it first."
    if d > wd["long"] or not sight(b, u, target):
        return False, 0, "You can't see it from here." if d <= wd["long"] else "Out of range."
    dis = d > wd["range"] or any(dist(u, f) <= 1 for f in foes(b))
    return True, dis, ""


def best_weapon(b, h, target):
    for w in CLASSES[h["cls"]]["weapons"]:
        ok, _, _ = can_target(b, h, w, target)
        if ok and ("range" not in WEAPONS[w] or dist(hero_unit(b), target) > 1):
            return w
    for w in CLASSES[h["cls"]]["weapons"]:
        if can_target(b, h, w, target)[0]:
            return w
    return CLASSES[h["cls"]]["weapons"][0]


def hero_attack(b, h, target_id, w=None):
    if not heros_turn(b) or not can_strike(b, h):
        return "You've used your action this turn."
    t = unit(b, target_id)
    if t["side"] != 1 or t["hp"] <= 0:
        return "Pick a foe."
    w = w or best_weapon(b, h, t)
    ok, dis, why = can_target(b, h, w, t)
    if not ok:
        return why
    u = hero_unit(b)
    adv = (1 if u["cond"].get("hidden") else 0) - (1 if dis else 0)
    u["cond"].pop("hidden", None)
    sneak = 0
    if h["cls"] == "rogue" and adv > 0 and not b["sneak"]:
        sneak = SNEAK_DICE[h["level"] - 1]
        b["sneak"] = True
    if b["action"]:
        b["action"] = False
        b["extra"] = 1 if has(h, "extra_attack") else 0     # Extra Attack: one more blow this action
    else:
        b["extra"] -= 1
    wd = WEAPONS[w]
    attack_roll(b, h, u, t, weapon_bonus(h, w), adv, wd["dice"], wd["type"], wd["name"],
                mod(h, wd["ability"]) + gear_bonus(h, "dmg"), sneak, magic_weapons(h))
    sync_hero(b, h)
    return None


def slot_for(h, level):
    """The lowest spell slot at least this level that's left (0 for a cantrip), or None."""
    if level == 0:
        return 0
    for i in range(level - 1, len(h["slots"])):
        if h["slots"][i] > 0:
            return i + 1
    return None


def cone(b, u, tx, ty, length):
    """Squares in a cone from u toward (tx, ty): within `length`, and within about 27°
    of the line (a cone as wide as it is long)."""
    ax, ay = tx - u["x"], ty - u["y"]
    if ax == 0 and ay == 0:
        return []
    out = []
    for f in foes(b):
        fx, fy = f["x"] - u["x"], f["y"] - u["y"]
        if max(abs(fx), abs(fy)) > length or (fx == 0 and fy == 0):
            continue
        cos = (ax * fx + ay * fy) / (math.hypot(ax, ay) * math.hypot(fx, fy))
        if cos >= 0.85 and sight(b, u, f):
            out.append(f)
    return out


def spell_dice(h, s):
    """A cantrip's dice grow at 5th level (the SRD's second die)."""
    return s.get("dice5", s["dice"]) if h["level"] >= 5 else s["dice"]


def burst(b, at, r):
    """Everyone within r squares of a point who could see it (walls shelter)."""
    p = {"x": at[0], "y": at[1]}
    return [u for u in b["units"] if u["hp"] > 0 and dist(u, p) <= r and sight(b, p, u)]


def hero_cast(b, h, key, target_id=None, at=None):
    """Cast a spell: at a foe (`target_id`), toward a square (`at`: Burning Hands' cone,
    where a Fireball bursts), or on yourself (healing, Spirit Guardians)."""
    s = SPELLS[key]
    if not heros_turn(b) or not b["action"]:
        return "You've used your action this turn."
    if key not in known_spells(h):
        return "You don't know that spell yet."
    lv = slot_for(h, s["slot"])
    if lv is None:
        return "No spell slots left for that: rest to get them back."
    u = hero_unit(b)
    if s["kind"] == "heal":
        b["action"] = False
        n, _ = roll(h, s["dice"], spell_mod(h) + ((LIFE_BONUS + lv) if has(h, "life_domain") else 0))
        spend(h, lv)
        u["hp"] = min(u["max"], u["hp"] + n)
        b["events"].append(["spell", u["id"], key, u["x"], u["y"]])
        b["events"].append(["heal", u["id"], n])
        sync_hero(b, h)
        return None
    if s["kind"] == "aura":
        b["action"] = False
        spend(h, lv)
        b["guardians"] = s["rounds"]
        b["events"].append(["spell", u["id"], key, u["x"], u["y"]])
        b["events"].append(["say", "Spirits of light circle you."])
        sync_hero(b, h)
        return None
    if s.get("burst"):
        if at is None:
            return "Pick a square for it to burst on."
        p = {"x": at[0], "y": at[1]}
        if dist(u, p) > s["range"] or not sight(b, u, p) or cell(b, at[0], at[1]) == "#":
            return "You can't send it there."
        b["action"] = False
        spend(h, lv)
        u["cond"].pop("hidden", None)
        b["events"].append(["spell", u["id"], key, at[0], at[1]])
        dmg, _ = roll(h, s["dice"])
        for t in burst(b, at, s["burst"]):
            if t["side"] == 0:
                saved = hero_save(b, h, s["save"], spell_dc(h))
            else:
                saved = foe_save(b, h, t, s["save"], spell_dc(h))
            damage(b, h, t, dmg // 2 if saved else dmg, s["type"])
            if b["done"]:
                break
        sync_hero(b, h)
        return None
    if s.get("cone"):
        if at is None:
            return "Pick a square to aim at."
        hit = cone(b, u, at[0], at[1], s["cone"])
        b["action"] = False
        spend(h, lv)
        u["cond"].pop("hidden", None)
        b["events"].append(["spell", u["id"], key, at[0], at[1]])
        dmg, _ = roll(h, s["dice"])
        for f in hit:
            saved = foe_save(b, h, f, s["save"], spell_dc(h))
            damage(b, h, f, dmg // 2 if saved else dmg, s["type"])
        if not hit:
            b["events"].append(["say", "The flames catch nothing."])
        sync_hero(b, h)
        return None
    t = unit(b, target_id) if target_id is not None else None
    if t is None or t["side"] != 1 or t["hp"] <= 0:
        return "Pick a foe."
    if dist(u, t) > s["range"] or not sight(b, u, t):
        return "Out of reach of the spell." if dist(u, t) > s["range"] else "You can't see it from here."
    b["action"] = False
    spend(h, lv)
    u["cond"].pop("hidden", None)
    b["events"].append(["spell", u["id"], key, t["x"], t["y"]])
    dice = spell_dice(h, s)
    if s["kind"] == "auto":
        for _ in range(s.get("darts", 1)):
            if t["hp"] > 0:
                n, _ = roll(h, dice)
                damage(b, h, t, n, s["type"])
    elif s["kind"] == "save":
        if not foe_save(b, h, t, s["save"], spell_dc(h)):
            n, _ = roll(h, dice)
            damage(b, h, t, n, s["type"])
        elif s.get("half"):
            n, _ = roll(h, dice)
            damage(b, h, t, n // 2, s["type"])
    else:
        near = any(dist(u, f) <= 1 for f in foes(b)) and s["range"] > 1
        extra = spell_mod(h) if key == "spiritual_weapon" else 0
        for _ in range(s.get("rays", 1)):
            if t["hp"] > 0 and attack_roll(b, h, u, t, spell_attack(h), -1 if near else 0, dice, s["type"],
                                           s["name"], extra) and s.get("slow"):
                t["cond"]["slowed"] = 1
    sync_hero(b, h)
    return None


def spend(h, lv):
    if lv > 0:
        h["slots"][lv - 1] -= 1


def foe_save(b, h, f, ability, dc):
    n, _ = d20(h)
    bonus = MONSTERS[f["kind"]]["saves"].get(ability, 0)
    ok = n + bonus >= dc
    b["events"].append(["save", f["id"], n, bonus, dc, ok, ability])
    return ok


def hero_item(b, h, item, target_id=None):
    if not heros_turn(b):
        return "Wait for your turn."
    if h["items"].get(item, 0) <= 0:
        return "You have none left."
    bonus_ok = has(h, "fast_hands") and b["bonus"]
    if not b["action"] and not bonus_ok:
        return "You've used your action this turn."
    u = hero_unit(b)
    it = ITEMS[item]
    if item == "potion":
        n, _ = roll(h, it["dice"])
        u["hp"] = min(u["max"], u["hp"] + n)
        b["events"].append(["heal", u["id"], n])
    else:
        t = unit(b, target_id) if target_id is not None else None
        if t is None or t["side"] != 1 or t["hp"] <= 0:
            return "Pick a foe to throw it at."
        if dist(u, t) > it["range"] or not sight(b, u, t):
            return "Too far to throw."
        if not MONSTERS[t["kind"]].get("undead"):
            return "Holy water only harms the restless."
        near = any(dist(u, f) <= 1 for f in foes(b)) and dist(u, t) > 1
        u["cond"].pop("hidden", None)
        attack_roll(b, h, u, t, mod(h, "dex"), -1 if near else 0, it["dice"], it["type"], it["name"])
    give(h, item, -1)
    if b["action"]:
        b["action"] = False
    else:
        b["bonus"] = False
    sync_hero(b, h)
    return None


def hero_move(b, h, x, y):
    """Walk to a square. Leaving a foe's reach lets it strike (an opportunity attack),
    unless you Disengaged. Answers why not, or None."""
    if not heros_turn(b):
        return "Wait for your turn."
    u = hero_unit(b)
    if u["cond"].get("webbed"):
        return "You're stuck fast in the web: break free first."
    best = paths(b, u, b["moves"])
    if (x, y) not in best or (x, y) == (u["x"], u["y"]) or not can_stop(b, u, x, y):
        return "You can't get there this turn."
    walk = route(best, (x, y))
    b["moves"] -= best[(x, y)][0]
    done = [[u["x"], u["y"]]]           # a move event's squares start where it was
    for sx, sy in walk:
        for f in foes(b):
            before = max(abs(f["x"] - u["x"]), abs(f["y"] - u["y"]))
            after = max(abs(f["x"] - sx), abs(f["y"] - sy))
            if before <= reach_of(f) < after and f["reaction"] and not u["cond"].get("disengaged") \
                    and not f["cond"].get("turned"):
                if len(done) > 1:
                    b["events"].append(["move", u["id"], done])
                done = [[u["x"], u["y"]]]
                f["reaction"] = False
                b["events"].append(["say", "It strikes as you pull away!"])
                foe_attack(b, h, f, u)
                if b["done"]:
                    sync_hero(b, h)
                    return None
        u["x"], u["y"] = sx, sy
        done.append([sx, sy])
    if len(done) > 1:
        b["events"].append(["move", u["id"], done])
    sync_hero(b, h)
    return None


def can_hide(b, h):
    return not any(dist(hero_unit(b), f) <= 1 for f in foes(b))


def hero_do(b, h, what):
    """The other things a turn can hold: dodge, dash, second wind, action surge,
    disengage, hide, turn undead, flee."""
    if not heros_turn(b):
        return "Wait for your turn."
    u = hero_unit(b)
    cunning = has(h, "cunning_action") and b["bonus"]
    if what == "dodge":
        if not b["action"]:
            return "You've used your action this turn."
        b["action"] = False
        u["cond"]["dodging"] = True
        b["events"].append(["say", "You dodge: attacks on you have disadvantage until your turn."])
    elif what in ("dash", "disengage", "hide"):
        use = "action" if b["action"] and not cunning else ("bonus" if cunning else None)
        if use is None:
            return "You've used your action this turn."
        if what == "hide":
            if not can_hide(b, h):
                return "You can't hide with a foe right beside you."
            # against the sharpest foe's passive Perception
            r = check(h, "dex", "stealth", max([MONSTERS[f["kind"]]["passive"] for f in foes(b)] or [10]))
            b["events"].append(["check", "Stealth", r["dice"], r["die"], r["bonus"], r["dc"], r["ok"]])
            if r["ok"]:
                u["cond"]["hidden"] = True
        elif what == "dash":
            b["moves"] += u["speed"]
            b["events"].append(["say", "You dash."])
        else:
            u["cond"]["disengaged"] = True
            b["events"].append(["say", "You disengage: no foe can strike as you move away."])
        b[use] = False
    elif what == "second_wind":
        if not has(h, "second_wind") or "second_wind" in h["used"] or not b["bonus"]:
            return "Your second wind is spent until you rest." if "second_wind" in h["used"] else "Not now."
        n, _ = roll(h, "1d10", h["level"])
        u["hp"] = min(u["max"], u["hp"] + n)
        h["used"].append("second_wind")
        b["bonus"] = False
        b["events"].append(["heal", u["id"], n])
    elif what == "action_surge":
        if not has(h, "action_surge") or "action_surge" in h["used"] or b["action"]:
            return "Use your action first." if b["action"] else "Your surge is spent until you rest."
        h["used"].append("action_surge")
        b["action"] = True
        b["events"].append(["say", "Action Surge! Another action."])
    elif what == "turn_undead":
        if not has(h, "turn_undead") or "turn_undead" in h["used"] or not b["action"]:
            return "Not now." if b["action"] else "You've used your action this turn."
        h["used"].append("turn_undead")
        b["action"] = False
        b["events"].append(["spell", u["id"], "turn_undead", u["x"], u["y"]])
        for f in foes(b):
            if MONSTERS[f["kind"]].get("undead") and dist(u, f) <= TURN_RANGE:
                if not foe_save(b, h, f, "wis", spell_dc(h)):
                    if has(h, "destroy_undead") and MONSTERS[f["kind"]].get("cr", 9) <= DESTROY_CR:
                        b["events"].append(["say", f"The {MONSTERS[f['kind']]['name']} is destroyed by the light!"])
                        damage(b, h, f, f["hp"], "radiant")
                        continue
                    f["cond"]["turned"] = TURN_ROUNDS
                    b["events"].append(["say", f"The {MONSTERS[f['kind']]['name']} is turned!"])
    elif what == "break_free":
        dc = u["cond"].get("webbed")
        if not dc:
            return "Nothing holds you."
        if not b["action"]:
            return "You've used your action this turn."
        b["action"] = False
        r = check(h, "str", "athletics", dc)
        b["events"].append(["check", "Athletics", r["dice"], r["die"], r["bonus"], r["dc"], r["ok"]])
        if r["ok"]:
            u["cond"].pop("webbed")
            b["events"].append(["say", "You tear free of the web."])
    elif what == "flee":
        if cell(b, u["x"], u["y"]) != "x":
            return "Get to a way out first."
        b["done"] = "fled"
        b["events"].append(["say", "You run!"])
    else:
        return "Not now."
    sync_hero(b, h)
    return None


# ---- the monsters' turns

def reach_of(f):
    """How far a monster's melee reaches (0 for a shooter: no opportunity attacks with a bow)."""
    r = MONSTERS[f["kind"]]["attacks"][0][4]
    return r if r <= 2 else 0


def hero_save(b, h, ability, dc):
    u = hero_unit(b)
    n, _ = d20(h)
    bonus = skill_bonus(h, ability, "save")
    ok = n + bonus >= dc
    b["events"].append(["save", u["id"], n, bonus, dc, ok, ability])
    return ok


def foe_attack(b, h, f, target):
    m = MONSTERS[f["kind"]]
    a = m["attacks"][0]
    adv = 0
    if m.get("pack") and any(o is not f and o["kind"] == f["kind"] and dist(o, target) <= 1 for o in foes(b)):
        adv = 1             # Pack Tactics: a friend beside the hero
    if a[4] > 2 and dist(f, target) <= 1:
        adv -= 1            # shooting at someone right beside you
    if a[4] > 2 and dist(f, target) > a[4]:
        adv -= 1
    hit = attack_roll(b, h, f, target, a[1], adv, a[2], a[3], a[0])
    more = a[5] if len(a) > 5 else {}
    if hit and target["hp"] > 0 and b["done"] is None:
        if "poison" in more:
            dice, dc = more["poison"]
            n, _ = roll(h, dice)
            damage(b, h, target, n // 2 if hero_save(b, h, "con", dc) else n, "poison")
        if "knock" in more and target["hp"] > 0 and not target["cond"].get("prone") \
                and not hero_save(b, h, "str", more["knock"]):
            target["cond"]["prone"] = True
            b["events"].append(["say", "You're knocked to the ground!"])


def foe_turn(b, h, f):
    """A monster's whole turn: move, then strike if it can."""
    m = MONSTERS[f["kind"]]
    u = hero_unit(b)
    speed = f["speed"] - (2 if f["cond"].pop("slowed", 0) else 0)
    reach = m["attacks"][0][4]
    if b.get("guardians") and dist(f, u) <= SPELLS["spirit_guardians"]["aura"]:
        s = SPELLS["spirit_guardians"]
        n, _ = roll(h, s["dice"])
        damage(b, h, f, n // 2 if foe_save(b, h, f, s["save"], spell_dc(h)) else n, s["type"])
        if f["hp"] <= 0 or b["done"]:
            return
        speed //= 2
    toll = m.get("toll")
    if toll:
        # the founder's bell: a burst about him, not an attack, so a save and not AC
        if not f["cond"].get("toll_ready", True) and die(h, 6) >= toll["ready_on"]:
            f["cond"]["toll_ready"] = True
        if f["cond"].get("toll_ready", True) and dist(f, u) <= toll["r"]:
            f["cond"]["toll_ready"] = False
            b["events"].append(["say", f"{m['name']} strikes the bell he carries! (Constitution save, DC {toll['dc']})"])
            b["events"].append(["toll", f["id"], toll["r"]])
            n, _ = roll(h, toll["dice"])
            damage(b, h, u, n // 2 if hero_save(b, h, "con", toll["dc"]) else n, toll["type"])
            return
    web = m.get("web")
    if web and not f["cond"].get("web_ready", True):
        if die(h, 6) >= web["ready_on"]:
            f["cond"]["web_ready"] = True
    if web and f["cond"].get("web_ready", True) and not u["cond"].get("webbed") and dist(f, u) <= web["range"] \
            and sight(b, f, u) and not f["cond"].get("turned"):
        f["cond"]["web_ready"] = False
        if attack_roll(b, h, f, u, web["hit"], 0, "0d4", "bludgeoning", "Web"):
            u["cond"]["webbed"] = web["dc"]
            b["events"].append(["say", "The web holds you fast! (Strength (Athletics) to break free)"])
        return
    if f["cond"].get("turned"):
        f["cond"]["turned"] -= 1
        if f["cond"]["turned"] <= 0:
            f["cond"].pop("turned")
        go_to(b, h, f, far_square(b, f, u, speed))
        return
    if reach > 2:       # a shooter: step away if the hero is close, then shoot
        if dist(f, u) <= 1 or not sight(b, f, u):
            go_to(b, h, f, shooting_square(b, f, u, speed, reach))
        if b["done"] is None and sight(b, f, u) and dist(f, u) <= reach * 4:
            foe_attacks(b, h, f, u)
        return
    if dist(f, u) > reach:
        go_to(b, h, f, near_square(b, f, u, speed, reach))
    if b["done"] is None and f["hp"] > 0 and dist(f, u) <= reach:
        if u["cond"].get("hidden") and dist(f, u) <= 1:
            u["cond"].pop("hidden")          # walked right up to you: it's found you
            b["events"].append(["say", "It has found you!"])
        foe_attacks(b, h, f, u)


def foe_attacks(b, h, f, u):
    """Its attacks this turn: `multi` of them (the armour's two slams), until you're down."""
    for _ in range(MONSTERS[f["kind"]].get("multi", 1)):
        if b["done"] is not None or u["hp"] <= 0 or f["hp"] <= 0:
            return
        foe_attack(b, h, f, u)


def go_to(b, h, f, square):
    if square is None or square == (f["x"], f["y"]):
        return
    best = paths(b, f)
    walk = route(best, square)
    u = hero_unit(b)
    done = [[f["x"], f["y"]]]
    for sx, sy in walk:
        before, after = dist(f, u), max(abs(u["x"] - sx), abs(u["y"] - sy))
        if before <= 1 and after > 1 and u["reaction"] and u["hp"] > 0:
            # the hero's opportunity attack, with a melee weapon
            if len(done) > 1:
                b["events"].append(["move", f["id"], done])
            done = [[f["x"], f["y"]]]
            u["reaction"] = False
            w = next((w for w in CLASSES[h["cls"]]["weapons"] if "range" not in WEAPONS[w]),
                     CLASSES[h["cls"]]["weapons"][0])
            wd = WEAPONS[w]
            b["events"].append(["say", "You strike as it pulls away!"])
            attack_roll(b, h, u, f, weapon_bonus(h, w), 0, wd["dice"], wd["type"], wd["name"], mod(h, wd["ability"]))
            if f["hp"] <= 0:
                return
        f["x"], f["y"] = sx, sy
        done.append([sx, sy])
    if len(done) > 1:
        b["events"].append(["move", f["id"], done])


def reachable(b, f, speed):
    best = paths(b, f)
    return {k: v for k, v in best.items() if v[0] <= speed and can_stop(b, f, *k)}, best


def near_square(b, f, u, speed, reach):
    """Toward the hero: the free square within its reach that's cheapest to get to, and
    as far along the way to it as this turn's speed allows."""
    best = paths(b, f)
    goals = [k for k in best if max(abs(k[0] - u["x"]), abs(k[1] - u["y"])) <= reach and can_stop(b, f, *k)
             and (reach <= 1 or sight(b, {"x": k[0], "y": k[1]}, u))]
    if not goals:
        return None
    goal = min(goals, key=lambda k: (best[k][0], k[1], k[0]))
    walk = route(best, goal)
    stop = (f["x"], f["y"])
    for sq in walk:
        if best[sq][0] > speed:
            break
        if can_stop(b, f, *sq):
            stop = sq
    return stop


def far_square(b, f, u, speed):
    ok, _ = reachable(b, f, speed)
    return max(ok, key=lambda k: (max(abs(k[0] - u["x"]), abs(k[1] - u["y"])), -ok[k][0], -k[1], -k[0]))


def shooting_square(b, f, u, speed, reach):
    ok, _ = reachable(b, f, speed)
    good = [k for k in ok if 2 <= max(abs(k[0] - u["x"]), abs(k[1] - u["y"])) <= reach
            and sight(b, {"x": k[0], "y": k[1]}, u)]
    if not good:
        # nowhere to shoot from this turn: go round toward somewhere it can (backing off
        # instead left an archer behind a pillar for ever, and the fight could never end)
        return near_square(b, f, u, speed, reach) if dist(f, u) > 1 else far_square(b, f, u, speed)
    return min(good, key=lambda k: (ok[k][0], -max(abs(k[0] - u["x"]), abs(k[1] - u["y"])), k[1], k[0]))


# ---- after

def finish_battle(h):
    """Apply a finished battle to the hero once: XP, gold, deeds. Answers the scene to
    go to and the notes to show. A fall wakes in the temple (the `fallen` scene)."""
    b = h["battle"]
    f = FIGHTS[b["fight"]]
    notes = []
    h["hp"] = max(0, hero_unit(b)["hp"])
    if b["done"] == "won":
        notes.append(f"+{b['xp']} XP")
        for lv in gain_xp(h, b["xp"]):
            notes.append(f"Level {lv}!")
        if f.get("gold"):
            h["gold"] += f["gold"]
            notes.append(f"+{f['gold']} gold")
        for kind in sorted({u["kind"] for u in b["units"] if u["side"] == 1}):
            p = deed(h, f"foe:{kind}", FOE_RENOWN)
            if p:
                notes.append(f"First {MONSTERS[kind]['name']} beaten: +{p} renown")
        if f.get("deed"):
            p = deed(h, f["deed"][0], f["deed"][1])
            if p:
                notes.append(f"+{p} renown")
        to = b["win"]
    elif b["done"] == "fled":
        to = b["lose"]
    else:
        to = "fallen"
    h["battle"] = None
    return to, notes
