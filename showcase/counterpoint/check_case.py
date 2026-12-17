#!/usr/bin/env python3
"""
Reads Counterpoint's cases (cases/*.txt) into the CASES the game plays, and checks
them: the build refuses a case that can't be solved.

    python3 showcase/counterpoint/check_case.py      # prints what's wrong, if anything

HOW A CASE IS WRITTEN (a file is blocks, each starting with a === line; // is a comment)

    === case lens                        the case's key, then its settings:
    title: The Merrow Light
    start: intro                         the label played first
    court: court_open                    the label the trial starts at
    ready: report, map, ...              the evidence needed before the trial
    ready_label: all_found               played as the last of it is found; it ends in > court
    seats: vance witness                 (optional) where someone stands in court in this case,
                                         if not their usual seat (a prosecutor who's charged)

    === evidence
    @map Museum map | map                a key, its name, its icon (ICONS in the rules)
    The front desk faces...              what the Court Record says about it

    === deductions                       pairs of evidence that mean something together:
    clock + slides -> deduce_slides      combined in the Court Record, the label plays
                                         (it usually > gets what was worked out)

    === place lobby                      somewhere to investigate
    name: Museum lobby
    pic: lobby                           its picture (place_<pic>)
    who: dunn                            who's there (shown), if anyone
    look 70 120 280 330 | The noticeboard -> look_notices     a spot to examine (x1 y1 x2 y2)
    talk The key -> dunn_key | if heard_dunn                  a topic (shown only once the flag is set)
    go gallery, curator                  where you can go from here

    === label intro                      beats, played in order:
    juno think: Words.                   someone says something (a mood is optional)
    ~: Words.                            nobody says it
    > bg office                          the picture behind (place_<pic>), outside a place
    > get map                            the evidence goes in the Court Record (shown)
    > set flag                           remember something
    > goto label                         carry on from another label
    > place lobby                        end here and investigate at a place
    > court                              the trial begins (at the case's court label)
    > shout vance objection              a shout fills the screen (objection)
    > gavel                              the judge's gavel
    > checkpoint                         losing all patience comes back to here
    > testimony Title | witness [| wrong label]
    - Statement | press label            what pressing it says (played, then back)
    - Statement | press label | object ev1, ev2 -> label     the right evidence for it
    > present Prompt | ok ev1, ev2 -> label [| wrong label]
    > knot Prompt | ok ev1, ev2 -> label [| wrong label]
                                         investigating: a witness won't go on until shown
                                         the evidence (a talk's knots; a wrong one ends the
                                         talk, and the next time it carries on from here)
    > point Prompt | ev | x1 y1 x2 y2 -> label [| wrong label]
                                         in court: the photo `ev` big, the proof in it where
                                         the rectangle is (ev's icon is a photo_ one)
    > choose Prompt [| wrong label]
    - Answer -> label                    the right answer
    - Answer -> x                        a wrong one (it costs patience)
    > verdict                            NOT GUILTY across the screen
    > solved                             the case is solved: the end of it

Labels a beat CALLS (looks, talks, presses, the ready label) come back where they were
called from when they end. Labels JUMPED to (goto, an objection's, an answer's, the
court's) must not simply end during the trial.

THE CHECKS (each refuses the build): everything named exists (labels, places,
evidence, people and their moods, icons); every label and place can be reached; a
place's spots lie on the screen; nothing follows a beat that waits for an answer;
the investigation gathers every piece of `ready` evidence (every look and talk tried
until nothing new comes: flags are only ever set, so that's everything there is);
every look and talk can be reached; and the trial, played with the right answers,
reaches `> solved` with only evidence it can have, every testimony having a right
statement and every question a right answer.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = {}
exec((HERE / "game" / "_1rules.py").read_text(), GAME)
PEOPLE, ICONS = GAME["PEOPLE"], GAME["ICONS"]
VIEW_W, VIEW_H, LOOK_BOTTOM = GAME["VIEW_W"], GAME["VIEW_H"], GAME["LOOK_BOTTOM"]
SHOUTS = ["objection"]
KEY = r"[a-z0-9_]+"
WAITS = ("testimony", "present", "choose", "knot", "point")       # nothing may follow these in a label
ENDS = ("goto", "place", "court", "solved") + WAITS


class Bad(Exception):
    pass


def keys(text):
    return [k.strip() for k in text.split(",") if k.strip()]


def check_key(k, where, what="a key"):
    if not re.fullmatch(KEY, k):
        raise Bad(f"{where}: {what} is lower case letters, digits and _ ({k!r})")
    return k


def beat_line(s, where):
    """One '> ...' line as a beat."""
    w = s[1:].strip().split(None, 1)
    if not w:
        raise Bad(f"{where}: an empty > line")
    v, rest = w[0], (w[1] if len(w) > 1 else "")
    parts = [p.strip() for p in rest.split("|")]
    if v in ("bg", "get", "set", "goto", "place") and rest and len(rest.split()) == 1:
        return [v, check_key(rest.strip(), where)]
    if v in ("court", "gavel", "checkpoint", "verdict", "solved") and not rest:
        return [v]
    if v == "shout" and len(rest.split()) == 2:
        who, word = rest.split()
        return ["shout", who, word]
    if v == "testimony" and len(parts) in (2, 3):
        wrong = None
        if len(parts) == 3:
            m = re.fullmatch(r"wrong\s+(" + KEY + ")", parts[2])
            if not m:
                raise Bad(f"{where}: a testimony's third part is 'wrong label'")
            wrong = m.group(1)
        return ["testimony", parts[0], parts[1], [], wrong]
    if v == "present" and len(parts) in (2, 3):
        m = re.fullmatch(r"ok\s+(.+?)\s*->\s*(" + KEY + ")", parts[1])
        if not m:
            raise Bad(f"{where}: a present is '> present Prompt | ok ev, ev -> label'")
        wrong = None
        if len(parts) == 3:
            mw = re.fullmatch(r"wrong\s+(" + KEY + ")", parts[2])
            if not mw:
                raise Bad(f"{where}: a present's third part is 'wrong label'")
            wrong = mw.group(1)
        return ["present", parts[0], keys(m.group(1)), m.group(2), wrong]
    if v == "knot" and len(parts) in (2, 3):
        m = re.fullmatch(r"ok\s+(.+?)\s*->\s*(" + KEY + ")", parts[1])
        if not m:
            raise Bad(f"{where}: a knot is '> knot Prompt | ok ev, ev -> label'")
        wrong = None
        if len(parts) == 3:
            mw = re.fullmatch(r"wrong\s+(" + KEY + ")", parts[2])
            if not mw:
                raise Bad(f"{where}: a knot's third part is 'wrong label'")
            wrong = mw.group(1)
        return ["knot", parts[0], keys(m.group(1)), m.group(2), wrong]
    if v == "point" and len(parts) in (3, 4):
        ev = check_key(parts[1], where)
        m = re.fullmatch(r"(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*->\s*(" + KEY + ")", parts[2])
        if not m:
            raise Bad(f"{where}: a point is '> point Prompt | ev | x1 y1 x2 y2 -> label'")
        x1, y1, x2, y2 = (int(g) for g in m.groups()[:4])
        if not (0 <= x1 < x2 <= VIEW_W and 0 <= y1 < y2 <= LOOK_BOTTOM):
            raise Bad(f"{where}: the proof must lie on the photo above the words' strip (y {LOOK_BOTTOM})")
        wrong = None
        if len(parts) == 4:
            mw = re.fullmatch(r"wrong\s+(" + KEY + ")", parts[3])
            if not mw:
                raise Bad(f"{where}: a point's fourth part is 'wrong label'")
            wrong = mw.group(1)
        return ["point", parts[0], ev, [x1, y1, x2, y2], m.group(5), wrong]
    if v == "choose" and len(parts) in (1, 2):
        wrong = None
        if len(parts) == 2:
            mw = re.fullmatch(r"wrong\s+(" + KEY + ")", parts[1])
            if not mw:
                raise Bad(f"{where}: a choose's second part is 'wrong label'")
            wrong = mw.group(1)
        return ["choose", parts[0], [], wrong]
    raise Bad(f"{where}: can't read {s!r}")


def say_line(s, where):
    m = re.match(r"(~|[a-z]+)(?:\s+([a-z]+))?\s*:\s*(.+)$", s)
    if not m:
        return None
    who, mood, words = m.group(1), m.group(2), m.group(3)
    if who != "~" and who not in PEOPLE:
        raise Bad(f"{where}: nobody called {who}")
    if who == "~" and mood:
        raise Bad(f"{where}: nobody (~) has no mood")
    if mood and mood not in PEOPLE[who]["moods"]:
        raise Bad(f"{where}: {who} has no {mood} face ({', '.join(PEOPLE[who]['moods'])})")
    return ["say", who, mood or (PEOPLE[who]["moods"][0] if who != "~" else None), words]


def read_file(f):
    case = None
    cur = None          # (kind, thing)
    ev_open = None
    for n, line in enumerate(f.read_text().splitlines(), 1):
        where = f"{f.name} line {n}"
        s = line.strip()
        if s.startswith("//"):
            continue
        if s.startswith("==="):
            ev_open = None
            w = s[3:].split()
            if not w:
                raise Bad(f"{where}: === needs what it starts")
            if w[0] == "case" and len(w) == 2 and case is None:
                case = {"key": check_key(w[1], where), "title": None, "start": None, "court": None, "ready": [],
                        "ready_label": None, "seats": {}, "evidence": {}, "places": {}, "labels": {}, "deductions": [],
                        "file": f.name}
                cur = ("case", case)
            elif case is None:
                raise Bad(f"{where}: a file starts with === case")
            elif w[0] == "evidence" and len(w) == 1:
                cur = ("evidence", None)
            elif w[0] == "deductions" and len(w) == 1:
                cur = ("deductions", None)
            elif w[0] == "place" and len(w) == 2:
                k = check_key(w[1], where)
                if k in case["places"]:
                    raise Bad(f"{where}: two places called {k}")
                p = case["places"][k] = {"name": None, "pic": None, "who": None, "looks": [], "talks": [], "go": [],
                                         "where": where}
                cur = ("place", p)
            elif w[0] == "label" and len(w) == 2:
                k = check_key(w[1], where)
                if k in case["labels"]:
                    raise Bad(f"{where}: two labels called {k}")
                case["labels"][k] = []
                cur = ("label", k)
            else:
                raise Bad(f"{where}: can't read {s!r}")
            continue
        if cur is None:
            if s:
                raise Bad(f"{where}: words before the first ===")
            continue
        kind, thing = cur
        if not s:
            ev_open = None
            continue
        if kind == "case":
            m = re.match(r"(title|start|court|ready|ready_label|seats):\s*(.+)$", s)
            if not m:
                raise Bad(f"{where}: can't read {s!r}")
            k, v = m.groups()
            if k == "seats":
                for pair in v.split(","):
                    ws = pair.split()
                    if len(ws) != 2 or ws[0] not in PEOPLE or ws[1] not in GAME["SEATS"]:
                        raise Bad(f"{where}: seats are 'person seat, …' (a seat is one of {', '.join(GAME['SEATS'])}): {pair.strip()!r}")
                    thing["seats"][ws[0]] = ws[1]
                continue
            thing[k] = keys(v) if k == "ready" else (v if k == "title" else check_key(v, where))
        elif kind == "evidence":
            if s.startswith("@"):
                m = re.match(r"@(" + KEY + r")\s+(.+?)\s*\|\s*([a-z_]+)$", s)
                if not m:
                    raise Bad(f"{where}: evidence is '@key Name | icon'")
                k, name, icon = m.groups()
                if icon not in ICONS:
                    raise Bad(f"{where}: no icon called {icon} ({', '.join(ICONS)})")
                if k in case["evidence"]:
                    raise Bad(f"{where}: two pieces of evidence called {k}")
                ev_open = case["evidence"][k] = {"name": name, "icon": icon, "words": ""}
            elif ev_open is not None:
                ev_open["words"] = (ev_open["words"] + " " + s).strip()
            else:
                raise Bad(f"{where}: words before any @evidence")
        elif kind == "deductions":
            m = re.fullmatch(r"(" + KEY + r")\s*\+\s*(" + KEY + r")\s*->\s*(" + KEY + r")", s)
            if not m:
                raise Bad(f"{where}: a deduction is 'ev + ev -> label'")
            case["deductions"].append({"a": m.group(1), "b": m.group(2), "label": m.group(3), "where": where})
        elif kind == "place":
            p = thing
            m = re.match(r"(name|pic|who):\s*(.+)$", s)
            if m:
                k, v = m.groups()
                p[k] = v if k == "name" else check_key(v, where)
                if k == "who" and v not in PEOPLE:
                    raise Bad(f"{where}: nobody called {v}")
                continue
            m = re.match(r"look\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*\|\s*(.+?)\s*->\s*(" + KEY + r")$", s)
            if m:
                x1, y1, x2, y2 = (int(v) for v in m.groups()[:4])
                if not (0 <= x1 < x2 <= VIEW_W and 0 <= y1 < y2 <= LOOK_BOTTOM):
                    raise Bad(f"{where}: a spot must lie on the screen ({VIEW_W} x {VIEW_H}) above the words' strip "
                              f"(y {LOOK_BOTTOM}), left to right, top to bottom")
                p["looks"].append({"rect": [x1, y1, x2, y2], "name": m.group(5), "label": m.group(6)})
                continue
            m = re.match(r"talk\s+(.+?)\s*->\s*(" + KEY + r")(?:\s*\|\s*if\s+(" + KEY + r"))?$", s)
            if m:
                p["talks"].append({"topic": m.group(1), "label": m.group(2), "if": m.group(3)})
                continue
            m = re.match(r"go\s+(.+)$", s)
            if m:
                p["go"] += [check_key(k, where) for k in keys(m.group(1))]
                continue
            raise Bad(f"{where}: can't read {s!r}")
        elif kind == "label":
            beats = case["labels"][thing]
            if s.startswith("- "):
                last = beats[-1] if beats else None
                body = s[2:].strip()
                if last and last[0] == "testimony":
                    parts = [x.strip() for x in body.split("|")]
                    if len(parts) not in (2, 3) or not parts[1].startswith("press "):
                        raise Bad(f"{where}: a statement is '- words | press label [| object ev -> label]'")
                    press = check_key(parts[1][6:].strip(), where)
                    obj, to = [], None
                    if len(parts) == 3:
                        m = re.fullmatch(r"object\s+(.+?)\s*->\s*(" + KEY + ")", parts[2])
                        if not m:
                            raise Bad(f"{where}: a statement's third part is 'object ev, ev -> label'")
                        obj, to = keys(m.group(1)), m.group(2)
                    last[3].append([parts[0], press, obj, to])
                elif last and last[0] == "choose":
                    m = re.match(r"(.+?)\s*->\s*(" + KEY + r")$", body)
                    if not m:
                        raise Bad(f"{where}: an answer is '- words -> label' (or -> x for a wrong one)")
                    last[2].append([m.group(1), None if m.group(2) == "x" else m.group(2)])
                else:
                    raise Bad(f"{where}: a '- ' line belongs under > testimony or > choose")
            elif s.startswith(">"):
                beats.append(beat_line(s, where) + [where])
            else:
                b = say_line(s, where)
                if b is None:
                    raise Bad(f"{where}: can't read {s!r} (a line is 'who mood: words', '~: words' or '> ...')")
                beats.append(b + [where])
    if case is None:
        raise Bad(f"{f.name}: no === case")
    return case


def read(files=None):
    cases = {}
    for f in files or sorted((HERE / "cases").glob("*.txt")):
        c = read_file(f)
        if c["key"] in cases:
            raise Bad(f"{f.name}: two cases called {c['key']}")
        cases[c["key"]] = c
    return cases


# ---------------------------------------------------------------- the checks

def targets(b):
    """The labels a beat leads to: (label, called?)."""
    v = b[0]
    if v == "goto":
        return [(b[1], False)]
    if v == "testimony":
        out = [(s[1], True) for s in b[3]] + [(s[3], False) for s in b[3] if s[3]]
        return out + ([(b[4], True)] if b[4] else [])
    if v in ("present", "knot"):
        return [(b[3], False)] + ([(b[4], True)] if b[4] else [])
    if v == "point":
        return [(b[4], False)] + ([(b[5], True)] if b[5] else [])
    if v == "choose":
        return [(a[1], False) for a in b[2] if a[1]] + ([(b[3], True)] if b[3] else [])
    return []


def check_case(c):
    where = c["file"]
    L, P, E = c["labels"], c["places"], c["evidence"]
    for k in ("title", "start", "court"):
        if not c[k]:
            raise Bad(f"{where}: the case needs '{k}:'")
    for k in [c["start"], c["court"]] + ([c["ready_label"]] if c["ready_label"] else []):
        if k not in L:
            raise Bad(f"{where}: no label called {k}")
    for e in c["ready"]:
        if e not in E:
            raise Bad(f"{where}: ready names {e}, which isn't evidence")
    # everything a beat names exists; nothing follows a beat that waits for an answer
    for name, beats in L.items():
        if not beats:
            raise Bad(f"{where}: label {name} is empty")
        for i, b in enumerate(beats):
            at = b[-1]
            v = b[0]
            if v in ENDS and i != len(beats) - 1:
                raise Bad(f"{at}: nothing can follow > {v} (it never comes back here)")
            for t, _ in targets(b):
                if t not in L:
                    raise Bad(f"{at}: no label called {t}")
            if v == "get" and b[1] not in E:
                raise Bad(f"{at}: no evidence called {b[1]}")
            if v == "place" and b[1] not in P:
                raise Bad(f"{at}: no place called {b[1]}")
            if v == "shout":
                if b[1] not in PEOPLE or b[2] not in SHOUTS:
                    raise Bad(f"{at}: a shout is '> shout who {'/'.join(SHOUTS)}'")
            if v == "testimony":
                if b[2] not in PEOPLE:
                    raise Bad(f"{at}: nobody called {b[2]}")
                if len(b[3]) < 2:
                    raise Bad(f"{at}: a testimony needs statements ('- ' lines under it)")
                if not any(s[2] for s in b[3]):
                    raise Bad(f"{at}: no statement in this testimony can be objected to")
                for s in b[3]:
                    for e in s[2]:
                        if e not in E:
                            raise Bad(f"{at}: no evidence called {e}")
            if v in ("present", "knot"):
                for e in b[2]:
                    if e not in E:
                        raise Bad(f"{at}: no evidence called {e}")
            if v == "point":
                if b[2] not in E:
                    raise Bad(f"{at}: no evidence called {b[2]}")
                if not E[b[2]]["icon"].startswith("photo_"):
                    raise Bad(f"{at}: {b[2]} isn't a photo (its icon must be a photo_ one) to point at")
            if v == "choose":
                if len(b[2]) < 2 or not any(a[1] for a in b[2]):
                    raise Bad(f"{at}: a choose needs answers, one of them right")
    for k, p in P.items():
        for g in p["go"]:
            if g not in P:
                raise Bad(f"{p['where']}: no place called {g}")
        for x in p["looks"] + p["talks"]:
            if x["label"] not in L:
                raise Bad(f"{p['where']}: no label called {x['label']}")
        if not p["name"] or not p["pic"]:
            raise Bad(f"{p['where']}: a place needs name: and pic:")
    pairs = set()
    for d in c["deductions"]:
        for e in (d["a"], d["b"]):
            if e not in E:
                raise Bad(f"{d['where']}: no evidence called {e}")
        if d["a"] == d["b"] or frozenset((d["a"], d["b"])) in pairs:
            raise Bad(f"{d['where']}: a deduction is two different pieces of evidence, each pair once")
        pairs.add(frozenset((d["a"], d["b"])))
        if d["label"] not in L:
            raise Bad(f"{d['where']}: no label called {d['label']}")

    blocked = []        # knots met without their evidence yet: tried again as more is found

    def run(label, ev, flags, seen, places, court_ok):
        """Play a label in the investigation (and what it goes on to), gathering."""
        todo = [label]
        while todo:
            lab = todo.pop()
            if lab in seen:
                continue
            seen.add(lab)
            for b in L[lab]:
                v = b[0]
                if v == "knot":
                    if b[4]:
                        seen.add(b[4])          # its reply, played when the knot holds
                    if any(e in ev for e in b[2]):
                        todo.append(b[3])
                    else:
                        blocked.append(b)
                elif v == "get":
                    ev.add(b[1])
                elif v == "set":
                    flags.add(b[1])
                elif v == "goto":
                    todo.append(b[1])
                elif v == "place":
                    places.add(b[1])
                elif v == "court":
                    if not court_ok:
                        raise Bad(f"{b[-1]}: only the ready label (and what it goes on to) may start the trial")
                elif v in ("testimony", "present", "choose", "point", "checkpoint", "verdict", "solved"):
                    raise Bad(f"{b[-1]}: > {v} belongs in the trial, not the investigation")

    # the investigation: everything tried until nothing new comes
    ev, flags, seen, places = set(), set(), set(), set()
    run(c["start"], ev, flags, seen, places, False)
    if not places:
        raise Bad(f"{where}: the start label never goes to a > place")
    tried = set()
    while True:
        before = (len(ev), len(flags), len(places), len(tried))
        for k in list(places):
            places.update(P[k]["go"])
            for x in P[k]["looks"] + P[k]["talks"]:
                if x.get("if") and x["if"] not in flags:
                    continue
                tried.add(id(x))
                run(x["label"], ev, flags, seen, places, False)
        for n, d in enumerate(c["deductions"]):
            if d["a"] in ev and d["b"] in ev:
                tried.add(("deduction", n))
                run(d["label"], ev, flags, seen, places, False)
        for b in list(blocked):
            if any(e in ev for e in b[2]):
                blocked.remove(b)
                run(b[3], ev, flags, seen, places, False)
        if before == (len(ev), len(flags), len(places), len(tried)) and not any(
                any(e in ev for e in b[2]) for b in blocked):
            break
    # a knot still tied is the likelier mistake than the evidence it would have given: said first
    if blocked:
        raise Bad(f"{blocked[0][-1]}: this knot wants {', '.join(blocked[0][2])}, which the investigation never finds")
    for e in c["ready"]:
        if e not in ev:
            raise Bad(f"{where}: the investigation never finds {e}, which the trial is waiting for")
    for k, p in P.items():
        if k not in places:
            raise Bad(f"{p['where']}: nothing ever goes to {k}")
        for x in p["talks"]:
            if id(x) not in tried:
                raise Bad(f"{p['where']}: the talk '{x['topic']}' needs {x['if']}, which is never set")
    for n, d in enumerate(c["deductions"]):
        if ("deduction", n) not in tried:
            raise Bad(f"{d['where']}: the investigation never finds both {d['a']} and {d['b']}")
    if c["ready_label"]:
        run(c["ready_label"], ev, flags, seen, places, True)
        if not any(b[0] == "court" for b in L[c["ready_label"]]):
            raise Bad(f"{where}: the ready label must end in > court")

    # the trial, played with the right answers: it must reach > solved
    have = set(c["ready"]) | ev
    label, i, steps, court_seen = c["court"], 0, 0, set()
    stack = []
    solved = False
    called = set()
    while steps < 20000 and not solved:
        steps += 1
        court_seen.add(label)
        if i >= len(L[label]):
            if not stack:
                raise Bad(f"{where}: the trial runs off the end of {label} (it needs a goto, a question or > solved)")
            label, i = stack.pop()
            continue
        b = L[label][i]
        v = b[0]
        if v in ("place", "court"):
            raise Bad(f"{b[-1]}: > {v} during the trial")
        if v == "get":
            have.add(b[1])
        if v == "solved":
            solved = True
            break
        if v == "goto":
            label, i = b[1], 0
        elif v == "testimony":
            for s in b[3]:
                for e in s[2]:
                    if e not in have:
                        raise Bad(f"{b[-1]}: '{s[0]}' wants {e}, which you can't have by then")
            right = next(s for s in b[3] if s[2])
            label, i = right[3], 0
        elif v == "present":
            if not any(e in have for e in b[2]):
                raise Bad(f"{b[-1]}: none of {', '.join(b[2])} can be had by then")
            label, i = b[3], 0
        elif v == "point":
            if b[2] not in have:
                raise Bad(f"{b[-1]}: the court is shown {b[2]}, which you can't have by then")
            label, i = b[4], 0
        elif v == "knot":
            raise Bad(f"{b[-1]}: > knot belongs in the investigation (a witness at a place), not the trial")
        elif v == "choose":
            label, i = next(a[1] for a in b[2] if a[1]), 0
        else:
            i += 1
    if not solved:
        raise Bad(f"{where}: the trial never reaches > solved")
    # every label reached somewhere: the investigation's, the trial's right path, or
    # pressed, wrong or a wrong answer's reply off the trial's beats
    for lab in list(court_seen):
        for b in L[lab]:
            for t, call in targets(b):
                if call:
                    called.add(t)
                    court_seen.add(t)
    for name, beats in L.items():
        if name not in seen and name not in court_seen:
            raise Bad(f"{where}: nothing ever plays label {name}")
    # labels called come back, so may simply end; jumped-to ones in the trial may not
    for name in court_seen - called:
        if L[name][-1][0] not in ENDS:
            raise Bad(f"{L[name][-1][-1]}: label {name} just ends in the middle of the trial")
    for name in called:
        for b in L[name]:
            if b[0] in ENDS:
                raise Bad(f"{b[-1]}: {name} is pressed or played as a reply, so it must come back: no > {b[0]} in it")
    return True


def knots_in(L, label, seen=None):
    """How many knots a talk passes through, following each knot's way on (and gotos)."""
    seen = seen if seen is not None else set()
    if label in seen:
        return 0
    seen.add(label)
    for b in L[label]:
        if b[0] == "knot":
            return 1 + knots_in(L, b[3], seen)
        if b[0] == "goto":
            return knots_in(L, b[1], seen)
    return 0


def compiled(cases):
    """The CASES script the game reads (beats lose where they were written)."""
    out = {}
    for k, c in cases.items():
        out[k] = {
            "key": k, "title": c["title"], "start": c["start"], "court": c["court"], "ready": c["ready"],
            "ready_label": c["ready_label"], "seats": c["seats"], "evidence": c["evidence"],
            "deductions": [{x: v for x, v in d.items() if x != "where"} for d in c["deductions"]],
            "places": {pk: {x: (v if x != "talks" else [dict(t, knots=knots_in(c["labels"], t["label"])) for t in v])
                            for x, v in p.items() if x != "where"} for pk, p in c["places"].items()},
            "labels": {lk: [b[:-1] for b in beats] for lk, beats in c["labels"].items()},
        }
    return "# script: cases\n# Made by the build from cases/*.txt (check_case.py says how they're written).\nCASES = " + repr(out) + "\n"


def main(files=None):
    try:
        cases = read(files)
        for c in cases.values():
            check_case(c)
        for k in GAME["CASE_ORDER"] if files is None else []:      # given files: only those are checked
            if k not in cases:
                raise Bad(f"CASE_ORDER names {k}, which no file in cases/ is")
    except Bad as e:
        return [str(e)]
    return []


if __name__ == "__main__":
    bad = main()
    print("\n".join(bad) if bad else "Every case can be solved.")
    sys.exit(1 if bad else 0)
