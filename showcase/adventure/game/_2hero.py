# script: hero
# The hero, as one dict (`hero()`), saved whole after every move (`keep`): who they
# are, their scores, hit points, spell slots, gold, things, where they are in the
# story, what has happened (flags), and a fight in progress.
#
# DICE COME FROM THE SEED AND A COUNT, never the clock: each die is the hero's seed
# and how many dice they have rolled so far, so a reload rolls the same number again.
# Nobody can reload until a check passes.
import random


def die(h, sides):
    """One die: the next number from this hero's seed."""
    h["rolls"] += 1
    return random.Random(h["seed"] * 1000003 + h["rolls"] * 7919 + sides).randint(1, sides)


def parse_dice(text):
    """'2d6+3' → (2, 6, 3); 'fixed 38' → (0, 0, 38); '1d4' → (1, 4, 0)."""
    text = str(text).replace(" ", "")
    if text.startswith("fixed"):
        return 0, 0, int(text[5:])
    plus = 0
    if "+" in text:
        text, p = text.split("+")
        plus = int(p)
    elif "-" in text:
        text, p = text.split("-")
        plus = -int(p)
    n, s = text.split("d")
    return int(n or 1), int(s), plus


def roll(h, text, extra=0, double=False):
    """Roll dice like '2d6+3' (+ extra). With `double` (a critical hit) the dice are
    rolled twice over, the number added once. Answers (total, [each die])."""
    n, s, plus = parse_dice(text)
    if double:
        n *= 2
    dice = [die(h, s) for _ in range(n)]
    return max(0, sum(dice) + plus + extra), dice


def d20(h, adv=0):
    """A d20, with advantage (adv > 0: the higher of two) or disadvantage (< 0: the
    lower). Answers (the die that counts, [both dice])."""
    a = die(h, 20)
    if adv == 0:
        return a, [a]
    b = die(h, 20)
    return (max(a, b) if adv > 0 else min(a, b)), [a, b]


# ---- a new hero

def rolled_scores(h):
    """Six scores, each 4d6 with the lowest die dropped (the SRD's way to roll)."""
    out = []
    for _ in range(6):
        dice = sorted(die(h, 6) for _ in range(ROLLED_DICE))
        out.append(sum(dice[1:]))
    return sorted(out, reverse=True)


def place_scores(cls, scores):
    """Scores, biggest first, given to the class's abilities in its order."""
    order = CLASSES[cls]["order"]
    best = sorted(scores, reverse=True)
    return {a: best[i] for i, a in enumerate(order)}


def new_hero(cls, name, seed, scores=None):
    h = {"cls": cls, "name": name, "seed": seed, "rolls": 0, "level": 1, "xp": 0,
         "scores": place_scores(cls, scores or STANDARD_SET), "gold": 5,
         "items": {"potion": 2}, "flags": [], "seen": [], "scene": "start", "battle": None,
         "used": [], "hit_dice": 1, "log": [], "deeds_here": [], "gear": [], "v": 1}
    h["max_hp"] = max_hp(h)
    h["hp"] = h["max_hp"]
    h["slots"] = slot_list(h)
    return h


def mod(h, ability):
    return modifier(h["scores"][ability])


def prof(h):
    return PROFICIENCY[h["level"] - 1]


def max_hp(h):
    c = CLASSES[h["cls"]]
    con = mod(h, "con")
    first = c["hit"] * SOLO_FIRST_HP + con      # a hero alone: see SOLO_FIRST_HP
    each = c["hit"] // 2 + 1 + con          # the SRD's fixed hit points a level
    return max(1, first + max(1, each) * (h["level"] - 1))


def gear(h):
    """What the hero wears and carries that counts: [GEAR entries]."""
    return [GEAR[k] for k in h.get("gear", [])]


def gear_bonus(h, what):
    return sum(g.get(what, 0) for g in gear(h))


def wear(h, key):
    """Put on a piece of gear: one of each slot, so a new suit of armour replaces the old."""
    g = h.setdefault("gear", [])
    for k in list(g):
        if GEAR[k]["slot"] == GEAR[key]["slot"]:
            g.remove(k)
    g.append(key)
    for u in ([hero_unit(h["battle"])] if h.get("battle") else []):
        u["ac"] = armor_class(h)


def armor_class(h):
    a = CLASSES[h["cls"]]["armor"]
    for g in gear(h):
        if g["slot"] == "armour":
            a = g
    return a["base"] + min(a["dex"], mod(h, "dex")) + gear_bonus(h, "ac")


def slot_list(h):
    return list(SLOTS.get(h["cls"], [[]] * LEVEL_MOST)[h["level"] - 1])


def spell_mod(h):
    return mod(h, "int" if h["cls"] == "wizard" else "wis")


def spell_dc(h):
    return 8 + prof(h) + spell_mod(h) + gear_bonus(h, "spell")


def spell_attack(h):
    return prof(h) + spell_mod(h) + gear_bonus(h, "spell")


def has(h, feature):
    return any(feature in fs for lv, fs in FEATURES[h["cls"]].items() if lv <= h["level"])


def known_spells(h):
    """The class's spells whose slot level this hero can cast (cantrips always)."""
    top = len(slot_list(h))
    return [k for k, s in SPELLS.items() if s["class"] == h["cls"] and s["slot"] <= top]


# ---- checks: a d20 + the ability's modifier (+ proficiency if trained) against a DC.
# `skill` is a skill's name, None for a plain ability check, or "save" for a saving throw.

def skill_bonus(h, ability, skill=None):
    b = mod(h, ability)
    c = CLASSES[h["cls"]]
    if skill == "save":
        if ability in c["saves"]:
            b += prof(h)        # a saving throw the class is trained in
        b += gear_bonus(h, "saves")
    elif skill and skill in c["skills"]:
        b += prof(h) * (2 if skill in c.get("expert", []) else 1)
    return b


def check(h, ability, skill, dc, adv=0):
    """Make an ability check. Answers what the screen shows: the die, both dice when
    there were two, the bonus, the total, the DC, and whether it passed. A natural 20
    or 1 on a check is just a number (in the SRD only attacks treat them specially)."""
    n, dice = d20(h, adv)
    bonus = skill_bonus(h, ability, skill)
    total = n + bonus
    return {"die": n, "dice": dice, "bonus": bonus, "total": total, "dc": dc, "ok": total >= dc,
            "ability": ability, "skill": skill}


# ---- hit points, levels, rests

def hurt(h, n):
    h["hp"] = max(0, h["hp"] - n)


def heal(h, n):
    h["hp"] = min(h["max_hp"], h["hp"] + n)


def level_for(xp):
    lv = 1
    for i, need in enumerate(XP_AT):
        if xp >= need:
            lv = i + 1
    return min(lv, LEVEL_MOST)


def gain_xp(h, n):
    """XP, and a level when it reaches the next. Answers the levels gained."""
    h["xp"] += n
    up = []
    while h["level"] < level_for(h["xp"]):
        h["level"] += 1
        if has(h, "asi") and h["level"] == min(lv for lv, fs in FEATURES[h["cls"]].items() if "asi" in fs):
            best = CLASSES[h["cls"]]["order"][0]
            h["scores"][best] = min(20, h["scores"][best] + ASI_GAIN)
        old = h["max_hp"]
        h["max_hp"] = max_hp(h)
        h["hp"] += h["max_hp"] - old
        h["hit_dice"] += 1
        h["slots"] = slot_list(h)       # a new level comes with its slots full
        up.append(h["level"])
    return up


def long_rest(h):
    h["hp"] = h["max_hp"]
    h["slots"] = slot_list(h)
    h["used"] = []
    h["hit_dice"] = h["level"]


def short_rest(h):
    """Spend hit dice (each the class's die + Constitution) until whole or none left;
    a fighter's Second Wind and Action Surge come back, and a wizard's Arcane Recovery
    brings back one spent slot once a day. Answers what was healed."""
    healed = 0
    while h["hp"] < h["max_hp"] and h["hit_dice"] > 0:
        h["hit_dice"] -= 1
        n, _ = roll(h, f"1d{CLASSES[h['cls']]['hit']}", mod(h, "con"))
        n = max(1, n)
        heal(h, n)
        healed += n
    for f in ("second_wind", "action_surge"):
        if f in h["used"]:
            h["used"].remove(f)
    if has(h, "arcane_recovery") and "arcane_recovery" not in h["used"]:
        full = slot_list(h)
        for i in range(len(full)):
            if h["slots"][i] < full[i]:
                h["slots"][i] += 1
                h["used"].append("arcane_recovery")
                break
    return healed


# ---- things, flags, deeds

def give(h, item, n=1):
    h["items"][item] = h["items"].get(item, 0) + n
    if h["items"][item] <= 0:
        del h["items"][item]


def flag(h, name):
    return name in h["flags"]


def set_flag(h, name):
    if name not in h["flags"]:
        h["flags"].append(name)


def deeds():
    """Every deed any hero of this player has done: {key: renown}. Kept across heroes."""
    return save_get("deeds", {})


def renown():
    return sum(deeds().values())


def deed(h, key, points):
    """A deed pays its renown once, ever. Answers the renown it paid (0 if done before).
    An award it completes goes in the hero's `news`, for the screen to tell."""
    done = deeds()
    if key in done:
        return 0
    before = earned(done)
    done[key] = points
    save_set("deeds", done)
    if key not in h["deeds_here"]:
        h["deeds_here"].append(key)
    high_score(renown())
    for a in AWARDS:
        if a["key"] in earned(done) and a["key"] not in before:
            h.setdefault("news", []).append(f"Award: {a['name']}!")
    return points


def has_award(a, done):
    if "all" in a and not all(k in done for k in a["all"]):
        return False
    if "prefix" in a and sum(1 for k in done if k.startswith(a["prefix"][0])) < a["prefix"][1]:
        return False
    if "renown" in a and sum(done.values()) < a["renown"]:
        return False
    return True


def earned(done=None):
    """The awards earned: worked out from the deeds every time, never kept, so they can't
    disagree with them."""
    done = deeds() if done is None else done
    return [a["key"] for a in AWARDS if has_award(a, done)]


def news(h):
    """What the hero has to be told (awards), once."""
    n = h.get("news", [])
    h["news"] = []
    return n


def say(h, words):
    """A line in the hero's journal (the last few show under the story)."""
    h["log"].append(words)
    del h["log"][:-8]
