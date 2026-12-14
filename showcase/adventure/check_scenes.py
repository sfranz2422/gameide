#!/usr/bin/env python3
"""
Reads Duskbell's scenes (scenes/*.txt) into the SCENES the game plays, and checks
them: the build refuses a story with a way it can't go on.

    python3 showcase/adventure/check_scenes.py      # prints what's wrong, if anything

HOW A SCENE IS WRITTEN

    === chapel_door                       a scene's key (letters, digits, _)
    pic: chapel_night                     the picture beside it (art/scene_<pic>.png)
    once: xp 25, set saw_chapel           effects the first time it's entered
    do: heal 1d4                          effects every time
    end                                   the story's last page (no choices)
    The chapel door hangs open.           words; a blank line starts a new paragraph
    ? journal: You remember the page.     a line shown only while a flag is set
    ? !journal: The page means nothing.   ...or only while it isn't
    * Go in :: go chapel                  a choice: its words, then :: and its parts
    // a comment

A choice's parts, split by ';':
    if a, !b                 only while flag a is set and b isn't
    class rogue, wizard      only for these classes
    has holy_water           only while carrying one
    wears !splint            only while not wearing it (`wears splint`: only while wearing it)
    gold 10                  costs this much (shown greyed when short; pay with `do gold -10`)
    once                     gone once taken (a failed check comes back after a long rest)
    do <effects>             effects on choosing it
and exactly one of:
    go <scene>
    check <ability> [skill] <DC> <pass scene> <fail scene>     (+ a part `adv <flag>`: advantage while set)
    fight <fight> <win scene> <lose scene>                     (falling goes to `fallen`; fleeing to lose)

Effects, split by ',': set F, unset F, gold N / gold -N / gold half, xp N,
item K [N], gear K (put it on: one of each kind is worn), hurt DICE, heal DICE / heal all, rest long / rest short, deed KEY N,
finish KEY N (a quest: KEY's renown, and more the first time as each class).

THE CHECKS (each refuses the build): every scene named exists; every scene can be
reached from `start`; every scene but an `end` has at least one choice with no
condition at all; from anywhere a hero can get to, an ending can still be reached with
every roll failed and without any class, thing, gold or one-time choice (`stuck`: a page
with a button on it can still be part of a circle with no way out); every flag tested is set somewhere (a
misspelt flag would silently never be true); skills belong to their ability; fights,
items and classes exist.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
exec((HERE / "game" / "_1fights.py").read_text(), GAME)


class Bad(Exception):
    pass


def effects(text, where):
    out = []
    for part in [p.strip() for p in text.split(",") if p.strip()]:
        w = part.split()
        v = w[0]
        if v in ("set", "unset") and len(w) == 2:
            out.append([v, w[1]])
        elif v == "gold" and len(w) == 2:
            out.append(["gold", "half" if w[1] == "half" else int(w[1])])
        elif v == "xp" and len(w) == 2:
            out.append(["xp", int(w[1])])
        elif v == "item" and len(w) in (2, 3):
            if w[1] not in GAME["ITEMS"]:
                raise Bad(f"{where}: no item called {w[1]}")
            out.append(["item", w[1], int(w[2]) if len(w) == 3 else 1])
        elif v == "gear" and len(w) == 2:
            if w[1] not in GAME["GEAR"]:
                raise Bad(f"{where}: no gear called {w[1]}")
            out.append(["gear", w[1]])
        elif v in ("hurt", "heal") and len(w) == 2:
            out.append([v, w[1]])
        elif v == "rest" and len(w) == 2 and w[1] in ("long", "short"):
            out.append(["rest", w[1]])
        elif v in ("deed", "finish") and len(w) == 3:
            out.append([v, w[1], int(w[2])])
        else:
            raise Bad(f"{where}: can't read the effect {part!r}")
    return out


def choice(text, where):
    m = re.match(r"\*\s*(.+?)\s*::\s*(.+)$", text)
    if not m:
        raise Bad(f"{where}: a choice is '* words :: parts'")
    c = {"words": m.group(1)}
    leads = 0
    for part in [p.strip() for p in m.group(2).split(";") if p.strip()]:
        w = part.split()
        v = w[0]
        if v == "if":
            c["if"] = [f.strip() for f in part[2:].split(",")]
        elif v == "class":
            c["class"] = [k.strip() for k in part[5:].split(",")]
            for k in c["class"]:
                if k not in GAME["CLASSES"]:
                    raise Bad(f"{where}: no class called {k}")
        elif v == "has":
            c["has"] = [k.strip() for k in part[3:].split(",")]
        elif v == "wears" and len(w) == 2:
            if w[1].lstrip("!") not in GAME["GEAR"]:
                raise Bad(f"{where}: no gear called {w[1].lstrip('!')}")
            c["wears"] = w[1]
        elif v == "gold":
            c["gold"] = int(w[1])
        elif v == "once":
            c["once"] = True
        elif v == "do":
            c["do"] = effects(part[2:], where)
        elif v == "adv":
            c["adv"] = w[1]
        elif v == "go" and len(w) == 2:
            c["go"] = w[1]
            leads += 1
        elif v == "check" and len(w) in (5, 6):
            ab = w[1]
            skill = w[2] if len(w) == 6 else None
            if ab not in GAME["ABILITIES"]:
                raise Bad(f"{where}: no ability called {ab}")
            if skill and GAME["SKILLS"].get(skill) != ab:
                raise Bad(f"{where}: {skill} isn't a {ab} skill" if skill in GAME["SKILLS"] else f"{where}: no skill {skill}")
            c["check"] = {"ability": ab, "skill": skill, "dc": int(w[-3]), "pass": w[-2], "fail": w[-1]}
            leads += 1
        elif v == "fight" and len(w) == 4:
            if w[1] not in GAME["FIGHTS"]:
                raise Bad(f"{where}: no fight called {w[1]}")
            c["fight"] = {"key": w[1], "win": w[2], "lose": w[3]}
            leads += 1
        else:
            raise Bad(f"{where}: can't read {part!r}")
    if leads != 1:
        raise Bad(f"{where}: a choice leads exactly one way (go, check or fight)")
    if "adv" in c:
        if "check" not in c:
            raise Bad(f"{where}: adv only goes with a check")
        c["check"]["adv"] = c.pop("adv")
    return c


def read(files=None):
    scenes = {}
    for f in files or sorted((HERE / "scenes").glob("*.txt")):
        cur = None
        para = []

        def end_para():
            if para and cur is not None:
                cur["text"].append([None, " ".join(para)])
            para.clear()

        for n, line in enumerate(f.read_text().splitlines(), 1):
            where = f"{f.name} line {n}"
            s = line.strip()
            if s.startswith("//"):
                continue
            if s.startswith("==="):
                end_para()
                key = s[3:].strip()
                if not re.fullmatch(r"[a-z0-9_]+", key):
                    raise Bad(f"{where}: a scene's key is lower case letters, digits and _")
                if key in scenes:
                    raise Bad(f"{where}: two scenes called {key}")
                cur = scenes[key] = {"pic": None, "once": [], "do": [], "text": [], "choices": [], "end": False,
                                     "where": where}
                continue
            if cur is None:
                if s:
                    raise Bad(f"{where}: words before the first === scene")
                continue
            if not s:
                end_para()
            elif s.startswith("pic:"):
                cur["pic"] = s[4:].strip()
            elif s.startswith("once:"):
                cur["once"] += effects(s[5:], where)
            elif s.startswith("do:"):
                cur["do"] += effects(s[3:], where)
            elif s == "end":
                cur["end"] = True
            elif s.startswith("?"):
                end_para()
                m = re.match(r"\?\s*(!?[a-z0-9_]+)\s*:\s*(.+)$", s)
                if not m:
                    raise Bad(f"{where}: '? flag: words'")
                cur["text"].append([m.group(1), m.group(2)])
            elif s.startswith("*"):
                end_para()
                cur["choices"].append(choice(s, where))
            else:
                para.append(s)
        end_para()
    return scenes


def leads(c):
    if "go" in c:
        return [c["go"]]
    if "check" in c:
        return [c["check"]["pass"], c["check"]["fail"]]
    return [c["fight"]["win"], c["fight"]["lose"], "fallen"]


def problems(scenes):
    bad = []
    for need in ("start", "fallen"):
        if need not in scenes:
            bad.append(f"there's no `{need}` scene")
    set_flags, tested = set(), {}
    for k, s in scenes.items():
        for e in s["once"] + s["do"] + [e for c in s["choices"] for e in c.get("do", [])]:
            if e[0] == "set":
                set_flags.add(e[1])
        for need, _ in s["text"]:
            if need:
                tested.setdefault(need.lstrip("!"), s["where"])
        for c in s["choices"]:
            for f in c.get("if", []):
                tested.setdefault(f.lstrip("!"), s["where"])
            if c.get("check", {}).get("adv"):
                tested.setdefault(c["check"]["adv"], s["where"])
            for to in leads(c):
                if to not in scenes:
                    bad.append(f"{s['where']}: no scene called {to}")
        if s["end"] and s["choices"]:
            bad.append(f"{s['where']}: an end scene has no choices")
        if not s["end"]:
            if not any(not (c.get("if") or c.get("class") or c.get("has") or c.get("gold") or c.get("once"))
                       for c in s["choices"]):
                bad.append(f"{s['where']}: {k} has no choice open to everyone, so someone could be stuck there")
    for f, where in sorted(tested.items()):
        if f not in set_flags:
            bad.append(f"{where}: the flag {f} is never set anywhere (misspelt?)")
    seen, todo = set(), ["start"]
    while todo:
        k = todo.pop()
        if k in seen or k not in scenes:
            continue
        seen.add(k)
        for c in scenes[k]["choices"]:
            todo += leads(c)
    for k, s in scenes.items():
        if k not in seen:
            bad.append(f"{s['where']}: nothing leads to {k}")
    return bad or stuck(scenes)       # (walked only once every scene named is there)


def is_ending(s):
    return s["end"] or any(e[0] == "deed" and e[1].startswith("ending:") for e in s["once"])


def stuck(scenes):
    """
    Walks every state a hero can be in (the scene, and the flags that choices ask about),
    then works back from the endings. A state no ending can be reached from is a circle:
    students went round one (2026-12-14: ask about the bell, then for a bed, and nobody
    ever mentioned the cellar again, so the hill never opened). Getting out may never
    depend on a lucky roll, a class, a thing, gold or a one-time choice; a fight counts
    as won, since it can be fought again. Gives back one line for each such scene.
    """
    asked = {f.lstrip("!") for s in scenes.values() for c in s["choices"] for f in c.get("if", [])}

    def after(flags, effects):
        new = {e[1] for e in effects if e[0] == "set"} & asked
        gone = {e[1] for e in effects if e[0] == "unset"}
        return flags if new <= flags and not gone & flags else frozenset((flags | new) - gone)

    def enter(flags, key):
        return key, after(flags, scenes[key]["once"] + scenes[key]["do"])

    first = enter(frozenset(), "start")
    came, back, todo, good = {first: None}, {}, [first], []
    while todo:
        state = todo.pop()
        key, flags = state
        if is_ending(scenes[key]):
            good.append(state)
            continue
        for c in scenes[key]["choices"]:
            if any((f[1:] in flags) if f[0] == "!" else (f not in flags) for f in c.get("if", [])):
                continue
            then = after(flags, c.get("do", []))
            sure = not any(c.get(k) for k in ("class", "has", "gold", "once", "wears"))
            counts = c.get("go") or c.get("check", {}).get("fail") or c.get("fight", {}).get("win")
            for to in leads(c):
                n = enter(then, to)
                if n not in came:
                    came[n] = state
                    todo.append(n)
                if sure and to == counts:
                    back.setdefault(n, []).append(state)
    fine = set(good)
    while good:
        for b in back.get(good.pop(), ()):
            if b not in fine:
                fine.add(b)
                good.append(b)
    out = {}
    for state in came:
        if state not in fine and state[0] not in out:
            path, at = [], state
            while at:
                path.append(at[0])
                at = came[at]
            out[state[0]] = path[::-1]
    if not out:
        return []
    short = min(out.values(), key=len)
    return [f"a hero can be stuck for good, with no way on to an ending, in: {', '.join(sorted(out))} "
            f"(one way there: {' > '.join(short)})"]


def compiled(scenes):
    """The SCENES script the game reads."""
    clean = {k: {x: v for x, v in s.items() if x != "where"} for k, s in scenes.items()}
    return ("# script: scenes\n# MADE BY THE BUILD from scenes/*.txt (check_scenes.py): change those, not this.\n"
            f"SCENES = {clean!r}\n")


def main():
    try:
        scenes = read()
    except Bad as e:
        return [str(e)]
    return problems(scenes)


if __name__ == "__main__":
    bad = main()
    print("\n".join(bad) if bad else f"{len(read())} scenes, all fine")
    sys.exit(1 if bad else 0)
