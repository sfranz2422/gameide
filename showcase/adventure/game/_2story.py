# script: story
# The story: SCENES (made by the build from scenes/*.txt, which says how they're
# written) and what choosing does. Each scene has words, a picture, effects when it's
# entered, and choices; a choice may need a flag, a class, a thing or some gold, and
# leads somewhere: another scene, a check (a d20 roll that goes one way on a pass and
# another on a fail), or a fight. Nothing ends the story but the end: a failed check
# and a lost fight both go on somewhere.
#
# The rules apply a choice at once (the dice are rolled, the scene changes, the hero
# is saved); the Story screen then shows the roll before the new page.


def here(h):
    return SCENES[h["scene"]]


def words(h, scene=None):
    """The scene's paragraphs that apply now (some depend on flags), with the hero's
    name and class put in."""
    s = SCENES[scene or h["scene"]]
    out = []
    for need, text in s["text"]:
        if need is None or flag_test(h, need):
            out.append(text.replace("{name}", h["name"]).replace("{class}", CLASSES[h["cls"]]["name"]))
    return out


def flag_test(h, need):
    """'flag' is set, '!flag' isn't."""
    return (need[1:] not in h["flags"]) if need.startswith("!") else (need in h["flags"])


def took_key(h, i):
    return f"took:{h['scene']}:{i}"


def shown(h, c, i):
    """Is this choice offered now? (Gold is offered, but greyed out, when short.)"""
    if any(not flag_test(h, f) for f in c.get("if", [])):
        return False
    if c.get("class") and h["cls"] not in c["class"]:
        return False
    if any(h["items"].get(it, 0) <= 0 for it in c.get("has", [])):
        return False
    if c.get("wears") and (c["wears"].lstrip("!") in h.get("gear", [])) == c["wears"].startswith("!"):
        return False
    if c.get("once") and took_key(h, i) in h["flags"]:
        return False
    return True


def try_again(h):
    """
    After a long rest, the one-time checks this hero failed are offered again: failing
    them all used to leave pages with nothing to do (the tower never could be climbed).
    A failed one is one whose pass scene was never seen, so older saves get theirs back.
    """
    for flag in [f for f in h["flags"] if f.startswith("took:")]:
        _, scene, i = flag.split(":")
        cs = SCENES[scene]["choices"] if scene in SCENES else []
        c = cs[int(i)] if int(i) < len(cs) else {}
        if c.get("check") and c["check"]["pass"] not in h["seen"]:
            h["flags"].remove(flag)


def choices(h):
    """[(index, choice, can afford)] for the choices on offer."""
    s = here(h)
    return [(i, c, h["gold"] >= c.get("gold", 0)) for i, c in enumerate(s["choices"]) if shown(h, c, i)]


def choice_words(h, c):
    """What a choice's button says: its words, plus the check it rolls ("Dex (Stealth)
    DC 13"), what it costs, and a class's own way in."""
    w = c["words"]
    tags = []
    if c.get("class"):
        tags.append(" / ".join(CLASSES[k]["name"] for k in c["class"]))
    if c.get("check"):
        ch = c["check"]
        a = ch["ability"].capitalize()
        tags.append(f"{a} ({skill_name(ch['skill'])}) DC {ch['dc']}" if ch.get("skill") else f"{a} DC {ch['dc']}")
    if c.get("gold"):
        tags.append(f"{c['gold']} gold")
    return w + ("   [" + ", ".join(tags) + "]" if tags else "")


def apply(h, effects):
    """Apply effects, answering the notes the screen shows ("+5 gold", "Level 2!")."""
    notes = []
    for e in effects:
        verb = e[0]
        if verb == "set":
            set_flag(h, e[1])
        elif verb == "unset":
            if e[1] in h["flags"]:
                h["flags"].remove(e[1])
        elif verb == "gold":
            if e[1] == "half":
                lost = h["gold"] // 2
                h["gold"] -= lost
                if lost:
                    notes.append(f"-{lost} gold")
            else:
                h["gold"] = max(0, h["gold"] + e[1])
                notes.append(f"{e[1]:+d} gold")
        elif verb == "xp":
            notes.append(f"+{e[1]} XP")
            for lv in gain_xp(h, e[1]):
                notes.append(f"Level {lv}!")
        elif verb == "item":
            give(h, e[1], e[2])
            notes.append(f"{'+' if e[2] > 0 else ''}{e[2]} {ITEMS[e[1]]['name']}")
        elif verb == "hurt":
            n, _ = roll(h, e[1])
            n = min(n, h["hp"] - 1)         # a story's hurt never drops you: only fights do
            if n > 0:
                hurt(h, n)
                notes.append(f"-{n} HP")
        elif verb == "heal":
            before = h["hp"]
            if e[1] == "all":
                h["hp"] = h["max_hp"]
            else:
                n, _ = roll(h, e[1])
                heal(h, n)
            if h["hp"] > before:
                notes.append(f"+{h['hp'] - before} HP")
        elif verb == "rest":
            if e[1] == "long":
                long_rest(h)
                try_again(h)
                notes.append("Rested: hit points, spells and powers back")
            else:
                n = short_rest(h)
                notes.append(f"A short rest: +{n} HP" if n else "A short rest")
        elif verb == "gear":
            wear(h, e[1])
            notes.append(GEAR[e[1]]["name"] + "!")
        elif verb == "deed":
            p = deed(h, e[1], e[2])
            if p:
                notes.append(f"+{p} renown")
        elif verb == "finish":
            # a quest done: its renown, and more the first time it's done as this class
            p = deed(h, e[1], e[2]) + deed(h, f"{e[1]}:{h['cls']}", CLASS_FINISH)
            if p:
                notes.append(f"+{p} renown")
    return notes


def enter(h, key):
    """Go to a scene: its `once` effects the first time, its `do` effects every time."""
    h["scene"] = key
    s = SCENES[key]
    notes = []
    if key not in h["seen"]:
        h["seen"].append(key)
        notes += apply(h, s["once"])
    notes += apply(h, s["do"])
    return notes


def choose(h, i):
    """Take choice i. Answers what happened, for the screen to show:
    {"kind": "go"|"check"|"fight"|"no", "notes": [...], "check": the roll}."""
    s = here(h)
    if i < 0 or i >= len(s["choices"]) or not shown(h, s["choices"][i], i):
        return {"kind": "no", "notes": [], "why": "That isn't a choice here."}
    c = s["choices"][i]
    if h["gold"] < c.get("gold", 0):
        return {"kind": "no", "notes": [], "why": f"That needs {c['gold']} gold."}
    if c.get("once"):
        set_flag(h, took_key(h, i))
    notes = apply(h, c.get("do", []))
    if c.get("check"):
        ch = c["check"]
        adv = 1 if ch.get("adv") and flag_test(h, ch["adv"]) else 0
        r = check(h, ch["ability"], ch.get("skill"), ch["dc"], adv)
        notes += enter(h, ch["pass"] if r["ok"] else ch["fail"])
        if c.get("once") and not r["ok"]:
            notes.append("You can try that again after a night's rest")
        return {"kind": "check", "notes": notes, "check": r}
    if c.get("fight"):
        fg = c["fight"]
        h["battle"] = new_battle(h, fg["key"])
        h["battle"]["win"], h["battle"]["lose"] = fg["win"], fg["lose"]
        return {"kind": "fight", "notes": notes}
    notes += enter(h, c["go"])
    return {"kind": "go", "notes": notes}
