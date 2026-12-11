# script: fight
# The battle as it's shown. The rules have already happened (battle script); this
# plays their events back one at a time: tokens walking square by square, a d20 for
# each attack and save, damage numbers, the fallen fading. Where a token is drawn and
# the hit points shown are this script's own (global_vars.fx), caught up event by
# event, so the screen never shows the end of a turn before its start.
import math

TIMES = {"turn": 12, "attack": 40, "damage": 24, "down": 30, "heal": 24, "say": 46, "spell": 26,
         "call": 22, "save": 36, "check": 46, "toll": 34}
STEP_EACH = 7           # steps a token takes to cross a square
FAST = 4                # holding Space or the mouse button plays events this many times faster


def fx():
    return global_vars.fx


def fx_reset(b):
    """At the battle's start (or on coming back to it): what's shown is where everything
    was before the events not yet seen, which are then played."""
    pos = {u["id"]: [u["x"], u["y"]] for u in b["units"]}
    hp = {u["id"]: u["hp"] for u in b["units"]}
    hidden = set()
    for e in reversed(b["events"]):
        k = e[0]
        if k == "move":
            pos[e[1]] = list(e[2][0])
        elif k == "damage":
            hp[e[1]] += e[2]
        elif k == "heal":
            hp[e[1]] -= e[2]
        elif k == "call":
            hidden.add(e[1])
    for i in hp:
        hp[i] = max(0, hp[i])
    for e in b["events"]:
        if e[0] == "down" and hp[e[1]] <= 0:
            hp[e[1]] = 1                 # still standing until it's shown falling
    global_vars.fx = {"queue": list(b["events"]), "cur": None, "pos": pos, "hp": hp, "hidden": hidden,
                      "fade": {}, "pops": [], "log": [], "whose": None}
    for u in b["units"]:
        if u["hp"] <= 0 and not any(e[0] == "down" and e[1] == u["id"] for e in b["events"]):
            fx()["fade"][u["id"]] = 0.0
    b["events"] = []


def queue_events(b):
    fx()["queue"] += b["events"]
    b["events"] = []


def showing():
    f = getattr(global_vars, "fx", None)
    return bool(f and (f["queue"] or f["cur"]))


def log_line(words):
    fx()["log"].append(words)
    del fx()["log"][:-3]


def unit_label(b, i):
    u = unit(b, i)
    return hero()["name"] if u["side"] == 0 else MONSTERS[u["kind"]]["name"]


def fx_step(b):
    """One step of playback."""
    f = fx()
    speed = FAST if (mouse_check("left") or keyboard_check("space") or keyboard_check("enter")) else 1
    for _ in range(speed):
        if f["cur"] is None:
            if not f["queue"]:
                break
            e = f["queue"].pop(0)
            dur = TIMES.get(e[0], 20) if e[0] != "move" else STEP_EACH * (len(e[2]) - 1)
            f["cur"] = {"e": e, "t": 0, "dur": max(1, dur)}
            start_event(b, e)
        c = f["cur"]
        c["t"] += 1
        e = c["e"]
        if e[0] == "move":
            path = e[2]
            k = min(len(path) - 1.0, c["t"] / STEP_EACH)
            i = int(k)
            j = min(i + 1, len(path) - 1)
            r = k - i
            f["pos"][e[1]] = [path[i][0] + (path[j][0] - path[i][0]) * r, path[i][1] + (path[j][1] - path[i][1]) * r]
            if c["t"] % STEP_EACH == 1:
                sound_play("step", volume=0.25)
        if c["t"] >= c["dur"]:
            end_event(b, e)
            f["cur"] = None
    for p in f["pops"]:
        p[3] -= 1
    f["pops"] = [p for p in f["pops"] if p[3] > 0]
    for i in list(f["fade"]):
        if 0 < f["fade"][i] < 1:
            f["fade"][i] = max(0.0, f["fade"][i] - 1 / 30)


def pop(x, y, words, colour, life=60):
    fx()["pops"].append([x, y, words, life, colour, life])


def start_event(b, e):
    f = fx()
    k = e[0]
    if k == "turn":
        f["whose"] = e[1]
    elif k == "attack":
        sound_play("swing", volume=0.5)
    elif k == "damage":
        x, y = f["pos"][e[1]]
        note = {"resists": " (resists)", "vulnerable": " (vulnerable!)", "immune": " (immune)"}.get(e[4], "")
        pop(x, y, f"-{e[2]}{note}", BAD if unit(b, e[1])["side"] == 0 else "#ffd27a")
        f["hp"][e[1]] = max(0, f["hp"][e[1]] - e[2])
        f["flash"] = [e[1], 14]
        sound_play("hit", volume=0.6)
    elif k == "heal":
        x, y = f["pos"][e[1]]
        pop(x, y, f"+{e[2]}", GOOD)
        f["hp"][e[1]] = min(unit(b, e[1])["max"], f["hp"][e[1]] + e[2])
        sound_play("heal", volume=0.5)
        log_line(f"{unit_label(b, e[1])} {'heal' if unit(b, e[1])['side'] == 0 else 'heals'} {e[2]}.")
    elif k == "down":
        f["fade"][e[1]] = 0.999
        f["hp"][e[1]] = 0
        sound_play("down", volume=0.6)
        log_line(f"{unit_label(b, e[1])} {'fall' if unit(b, e[1])['side'] == 0 else 'falls'}!")
    elif k == "say":
        log_line(e[1])
    elif k == "spell":
        sound_play("spell", volume=0.5)
        if e[2] in SPELLS:
            log_line(f"{SPELLS[e[2]]['name']}!")
        elif e[2] == "turn_undead":
            log_line("You raise your holy symbol!")
    elif k == "call":
        f["hidden"].discard(e[1])
        sound_play("rise", volume=0.5)
    elif k in ("save", "check"):
        sound_play("dice", volume=0.4)
    elif k == "toll":
        f["ring"] = [e[1], e[2], 34]        # a ring of sound going out from him
        sound_play("toll", volume=0.7)


def end_event(b, e):
    f = fx()
    k = e[0]
    if k == "move":
        f["pos"][e[1]] = list(e[2][-1])
    elif k == "attack":
        who, tgt, name, dice, die, bonus, ac, hit, crit = e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[8], e[9]
        words = f"{unit_label(b, who)}: {name}, {die}{bonus:+d} = {die + bonus} vs AC {ac}: "
        words += "CRITICAL HIT!" if crit else ("hit." if hit else ("a natural 1, miss." if die == 1 else "miss."))
        log_line(words)
        if not hit:
            x, y = f["pos"][tgt]
            pop(x, y, "miss", DIM, 40)
    elif k == "save":
        log_line(f"{unit_label(b, e[1])} saves ({ABILITY_NAMES[e[6]]}): {e[2]}{e[3]:+d} = {e[2] + e[3]} vs DC {e[4]}: "
                 + ("saved." if e[5] else "failed."))
    elif k == "check":
        ok, no = ("hidden!", "seen.") if e[1] == "Stealth" else ("free!", "still held.")
        log_line(f"{e[1]}: {e[3]}{e[4]:+d} = {e[3] + e[4]} vs DC {e[5]}: " + (ok if e[6] else no))


# ---- where things are on the screen

def origin(b):
    ox = GRID_X + (GRID_W - b["w"]) * SQUARE / 2
    oy = GRID_Y + (GRID_H - b["h"]) * SQUARE / 2
    return ox, oy


def square_at(b, mx, my):
    ox, oy = origin(b)
    x, y = int(math.floor((mx - ox) / SQUARE)), int(math.floor((my - oy) / SQUARE))
    if 0 <= x < b["w"] and 0 <= y < b["h"] and mx >= ox and my >= oy:
        return x, y
    return None


def screen_of(b, x, y):
    ox, oy = origin(b)
    return ox + x * SQUARE, oy + y * SQUARE


# ---- drawing it

def draw_grid(b, t):
    f = FIGHTS[b["fight"]]
    ox, oy = origin(b)
    floor, wall = f"floor_{f['floor']}", f"wall_{f['wall']}"
    for y in range(b["h"]):
        for x in range(b["w"]):
            ch = b["cells"][y][x]
            px, py = ox + x * SQUARE, oy + y * SQUARE
            n = (x * 7 + y * 13 + (x * y) % 5) % 4
            if ch == "#":
                draw_sprite(wall, n, px, py)
            else:
                draw_sprite(floor, n, px, py)
                if ch == "~":
                    draw_sprite("rough", n % 2, px, py)
                elif ch == "x":
                    draw_sprite("way_out", 0, px, py)
    draw_set_alpha(0.12)
    draw_set_color("#000000")
    for x in range(b["w"] + 1):
        draw_line(ox + x * SQUARE, oy, ox + x * SQUARE, oy + b["h"] * SQUARE)
    for y in range(b["h"] + 1):
        draw_line(ox, oy + y * SQUARE, ox + b["w"] * SQUARE, oy + y * SQUARE)
    draw_set_alpha(1)


def draw_dark(b):
    """The dark: squares far from the hero's light are dimmer."""
    hx, hy = fx()["pos"][hero_unit(b)["id"]]
    ox, oy = origin(b)
    for y in range(b["h"]):
        for x in range(b["w"]):
            d = math.hypot(x - hx, y - hy)
            a = max(0.0, min(0.55, (d - 3) * 0.08))
            if a > 0:
                draw_set_alpha(a)
                draw_set_color("#05030a")
                draw_rect(ox + x * SQUARE, oy + y * SQUARE, ox + (x + 1) * SQUARE, oy + (y + 1) * SQUARE)
    draw_set_alpha(1)


def tint_square(b, x, y, colour, alpha):
    px, py = screen_of(b, x, y)
    draw_set_alpha(alpha)
    draw_set_color(colour)
    draw_rect(px + 2, py + 2, px + SQUARE - 2, py + SQUARE - 2)
    draw_set_alpha(1)


def draw_units(b, t, targets):
    f = fx()
    flash = f.get("flash")
    for u in sorted(b["units"], key=lambda u: f["pos"][u["id"]][1]):
        i = u["id"]
        if i in f["hidden"]:
            continue
        a = 1.0
        if i in f["fade"]:
            a = f["fade"][i]
            if a <= 0:
                continue
        x, y = f["pos"][i]
        px, py = screen_of(b, x, y)
        kind = hero()["cls"] if u["side"] == 0 else u["kind"]
        ring = None
        if i in targets:
            ring = RED
        if u["side"] == 0 and u["cond"].get("hidden") and not showing():
            a = min(a, 0.55)
        bob = math.sin(t * 0.08 + i) * 1.5 if u["side"] == 1 and a == 1.0 else 0
        draw_set_alpha(0.4 * a)
        draw_set_color("#000000")
        draw_ellipse(px + 6, py + SQUARE - 12, px + SQUARE - 6, py + SQUARE - 2)
        draw_set_alpha(1)
        token(kind, px + 2, py + 2 + bob, SQUARE - 4, a, ring)
        if flash and flash[0] == i and flash[1] > 0:
            draw_set_alpha(flash[1] / 20)
            draw_set_color("#ffffff")
            draw_circle(px + SQUARE / 2, py + SQUARE / 2 + bob, SQUARE / 2 - 2)
            draw_set_alpha(1)
        if a == 1.0 and (u["side"] == 1 or f["hp"][i] < u["max"]):
            frac = f["hp"][i] / u["max"]
            bar(px + 6, py + SQUARE - 7, SQUARE - 12, 5, frac, hp_colour(frac))
        if not showing():
            label = "turned" if u["cond"].get("turned") else ("prone" if u["cond"].get("prone") else (
                "webbed" if u["cond"].get("webbed") else ""))
            if label:
                text(px + SQUARE / 2, py - 8, label, GHOST, 12, "center")
    if flash:
        flash[1] -= 1
    ring = f.get("ring")
    if ring and ring[2] > 0:
        cx, cy = screen_of(b, *f["pos"][ring[0]])
        grow = 1 - ring[2] / 34
        for k in range(3):
            r = (0.3 + grow * (ring[1] + 0.5) + k * 0.25) * SQUARE
            draw_set_alpha(max(0, ring[2] / 34 - k * 0.2) * 0.7)
            draw_set_color("#e8d8a0")
            draw_circle(cx + SQUARE / 2, cy + SQUARE / 2, r, True)
        draw_set_alpha(1)
        ring[2] -= 1


def draw_pops(b):
    for x, y, words, left, colour, life in fx()["pops"]:
        px, py = screen_of(b, x, y)
        rise = (life - left) * 0.6
        draw_set_alpha(min(1, left / 15))
        text(px + SQUARE / 2, py - 6 - rise, words, colour, 20, "center", None, TITLE_FONT)
        draw_set_alpha(1)


def draw_dice(b):
    """The attack or save being rolled, as a die by the one rolling it."""
    c = fx()["cur"]
    if c is None or c["e"][0] not in ("attack", "save", "check"):
        return
    e, t = c["e"], c["t"]
    f = fx()
    if e[0] == "attack":
        who, die, dice = e[1], e[5], e[4]
    elif e[0] == "save":
        who, die, dice = e[1], e[2], [e[2]]
    else:
        who, die, dice = hero_unit(b)["id"], e[3], e[2]
    x, y = f["pos"][who]
    px, py = screen_of(b, x, y)
    px, py = px + SQUARE / 2, py - 34
    landed = t > 16
    for k, n in enumerate(dice):
        shown = n if landed else (t * 7 + k * 5) % 20 + 1
        dx = (k - (len(dice) - 1) / 2) * 50
        faded = landed and len(dice) > 1 and n != die
        colour = GOLD if (landed and n == 20) else (BAD if (landed and n == 1) else INK)
        draw_d20(px + dx, py, 46, shown, colour, 0.4 if faded else 1.0, 0 if landed else t * 23)


def draw_log(b):
    lines = fx()["log"]
    y = GRID_Y + GRID_H * SQUARE + 4
    for k, line in enumerate(lines[-2:]):
        text(GRID_X + 12, y + k * 21, line, INK if k == len(lines[-2:]) - 1 else DIM, 16)


# ---- the hero's buttons

def battle_buttons(b, h):
    """[(words, act, arg, why not or "")] for the hero's turn, in order (the number keys
    press them in this order)."""
    out = []
    u = hero_unit(b)
    act_why = "" if b["action"] else "You've used your action this turn."
    strike_why = "" if can_strike(b, h) else act_why
    if u["cond"].get("webbed"):
        out.append(("Break free", "battle_do", "break_free", act_why))
    for w in CLASSES[h["cls"]]["weapons"]:
        out.append((WEAPONS[w]["name"] + (" (again)" if b.get("extra") and not b["action"] else ""), "mode", ("weapon", w), strike_why))
    for k in known_spells(h):
        s = SPELLS[k]
        why = act_why or ("" if slot_for(h, s["slot"]) is not None else "No spell slots left: rest to get them back.")
        if k == "cure_wounds":
            out.append((s["name"], "cure", None, why))
        elif s["kind"] == "aura":
            out.append((s["name"], "cast_self", k, why or ("Already about you." if b.get("guardians") else "")))
        else:
            out.append((s["name"], "mode", ("spell", k), why))
    bonus_items = has(h, "fast_hands") and b["bonus"]
    item_why = "" if (b["action"] or bonus_items) else act_why
    if h["items"].get("potion"):
        out.append((f"Potion ({h['items']['potion']})", "potion", None, item_why))
    if h["items"].get("holy_water"):
        out.append((f"Holy Water ({h['items']['holy_water']})", "mode", ("item", "holy_water"), item_why))
    if has(h, "second_wind"):
        out.append(("Second Wind", "battle_do", "second_wind",
                    "Spent until you rest." if "second_wind" in h["used"] else ("" if b["bonus"] else "You've used your bonus action.")))
    if has(h, "action_surge"):
        out.append(("Action Surge", "battle_do", "action_surge",
                    "Spent until you rest." if "action_surge" in h["used"] else ("Use your action first." if b["action"] else "")))
    if has(h, "turn_undead"):
        out.append(("Turn Undead", "battle_do", "turn_undead", "Spent until you rest." if "turn_undead" in h["used"] else act_why))
    cunning = has(h, "cunning_action") and b["bonus"]
    if h["cls"] == "rogue":
        out.append(("Hide", "battle_do", "hide", "" if (b["action"] or cunning) else act_why))
    out.append(("Dash", "battle_do", "dash", "" if (b["action"] or cunning) else act_why))
    if h["cls"] == "rogue":
        out.append(("Disengage", "battle_do", "disengage", "" if (b["action"] or cunning) else act_why))
    out.append(("Dodge", "battle_do", "dodge", act_why))
    if cell(b, u["x"], u["y"]) == "x":
        out.append(("Flee!", "battle_do", "flee", ""))
    out.append(("End turn", "end_turn", None, ""))
    return out


def current_mode(b, h):
    m = getattr(global_vars, "mode", None)
    return m or ("weapon", None)


def targets_for(b, h, mode):
    """The foes the current mode could hit now."""
    if not heros_turn(b) or showing():
        return set()
    out = set()
    u = hero_unit(b)
    for f in foes(b):
        if mode[0] == "weapon":
            ok = can_strike(b, h) and can_target(b, h, mode[1] or best_weapon(b, h, f), f)[0]
        elif mode[0] == "spell":
            s = SPELLS[mode[1]]
            ok = b["action"] and not s.get("cone") and not s.get("burst") and dist(u, f) <= s["range"] and sight(b, u, f)
        else:
            it = ITEMS[mode[1]]
            ok = dist(u, f) <= it["range"] and sight(b, u, f) and MONSTERS[f["kind"]].get("undead")
        if ok:
            out.add(f["id"])
    return out


def click_square(b, h, x, y):
    """What a click on a square does in the current mode: strike or cast at a foe there,
    aim a cone at it, or walk to it."""
    mode = current_mode(b, h)
    f = unit_at(b, x, y)
    if mode[0] == "spell" and (SPELLS[mode[1]].get("cone") or SPELLS[mode[1]].get("burst")):
        why = battle_act(lambda bb: hero_cast(bb, h, mode[1], at=(x, y)))
    elif f is not None and f["side"] == 1:
        if mode[0] == "weapon":
            why = battle_act(lambda bb: hero_attack(bb, h, f["id"], mode[1]))
        elif mode[0] == "spell":
            why = battle_act(lambda bb: hero_cast(bb, h, mode[1], f["id"]))
        else:
            why = battle_act(lambda bb: hero_item(bb, h, mode[1], f["id"]))
    elif f is None:
        why = battle_act(lambda bb: hero_move(bb, h, x, y))
        return
    else:
        return
    if why is None:
        global_vars.mode = None


def hint(b, h):
    if b["done"]:
        return ""
    if not heros_turn(b):
        return "They are moving..."
    mode = current_mode(b, h)
    if mode[0] == "spell":
        s = SPELLS[mode[1]]
        aim = "click a square to aim the cone at." if s.get("cone") else (
            "click where it bursts (the lit squares burn)." if s.get("burst") else "click a foe.")
        return f"{s['name']}: {aim} {s['words']}"
    if mode[0] == "item":
        return "Holy Water: click one of the restless within 4 squares."
    return "Your turn. Click a lit square to move, a foe to strike. Keys: arrows + Space, 1-9 for actions, E ends the turn."
