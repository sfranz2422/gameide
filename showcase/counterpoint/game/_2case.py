# script: case
# The rules of a case: where you are in its script, what you've found, and what each
# thing you do leads to. A case in play is one dict, `cs`, saved whole after every
# change (acts.keep), so a reload carries on from the very line you were reading.
#
# A case's script is BEATS in LABELS (cases/*.txt, made into CASES by the build). The
# rules stop at a beat that needs you (a line to read, a shout, a question) and run the
# rest straight through (a picture changing, a flag set, a goto). What happens because
# of an answer is put in `inline`: beats played before the script carries on (a shout,
# the judge's reply, the patience it costs), so a reload mid-reply carries on too.
#
#   cs["label"], cs["i"]   the beat being played (label None: investigating freely)
#   cs["stack"]            where a pressed statement, a look or a talk goes back to
#   cs["at"]               the statement of a testimony being looked at

DEFAULT_WRONG = [
    ["say", "vance", "smug", "And what, exactly, is that supposed to prove?"],
    ["say", "judge", "stern", "I don't see what that has to do with the testimony, Ms. Reyes."],
]
DEFAULT_WRONG_ANSWER = [
    ["say", "judge", "stern", "That doesn't follow at all, Ms. Reyes. Think it through."],
]
NOTHING_THERE = [["say", "juno", "think", "Nothing special there."]]
LOST = [
    ["gavel"],
    ["say", "judge", "stern", "That's enough, Ms. Reyes. The court has no patience left for guesses."],
    ["say", "judge", "stern", "I find the defendant GUILTY."],
    ["say", "~", None, "But a story has two endings. Go back to where the trial was last safe, and find the true one."],
    ["retry"],
]
WAITING = ("say", "get", "shout", "gavel", "verdict", "testimony", "present", "choose")


def case_of(cs):
    return CASES[cs["case"]]


def new_case(key):
    c = CASES[key]
    cs = {"case": key, "mode": "investigate", "place": None, "bg": None,
          "label": c["start"], "i": 0, "stack": [], "inline": [],
          "flags": [], "evidence": [], "seen": [], "patience": PATIENCE,
          "check": None, "at": 0, "ready_done": False, "witness": None,
          "speaker": None, "faces": {}, "solved": False, "wrongs": 0}
    settle(cs)
    return cs


def beat(cs):
    """The beat being played now, or None while investigating freely."""
    if cs["inline"]:
        return cs["inline"][0]
    lab = cs["label"]
    if lab is None:
        return None
    beats = case_of(cs)["labels"][lab]
    return beats[cs["i"]] if cs["i"] < len(beats) else None


def free(cs):
    return beat(cs) is None and not cs["solved"]


def _consume(cs):
    if cs["inline"]:
        cs["inline"].pop(0)
    else:
        cs["i"] += 1


def _end_label(cs):
    """A label has run out: back where it was called from, or free to investigate."""
    if cs["stack"]:
        cs["label"], cs["i"] = cs["stack"].pop()
        return
    cs["label"], cs["i"] = None, 0
    c = case_of(cs)
    # the last piece of evidence found: the ready label plays, and it goes to court
    if cs["mode"] == "investigate" and c["ready_label"] and not cs["ready_done"] and \
            all(e in cs["evidence"] for e in c["ready"]):
        cs["ready_done"] = True
        cs["label"], cs["i"] = c["ready_label"], 0


def settle(cs):
    """Run every beat that doesn't need the player, stopping at one that does."""
    for _ in range(10000):
        b = beat(cs)
        if b is None:
            if cs["label"] is not None:
                _end_label(cs)
                continue
            return
        v = b[0]
        if v in WAITING:
            _arrive(cs, b)
            return
        _consume(cs)
        if v == "bg":
            cs["bg"] = b[1]
        elif v == "set":
            if b[1] not in cs["flags"]:
                cs["flags"].append(b[1])
        elif v == "goto":
            cs["inline"] = []
            cs["label"], cs["i"] = b[1], 0
        elif v == "place":
            cs["inline"], cs["stack"] = [], []
            cs["place"], cs["bg"] = b[1], None
            cs["label"], cs["i"] = None, 0
        elif v == "court":
            cs["inline"], cs["stack"] = [], []
            cs["mode"], cs["place"], cs["bg"] = "court", None, None
            cs["speaker"], cs["witness"] = None, None
            cs["label"], cs["i"] = case_of(cs)["court"], 0
        elif v == "checkpoint":
            cs["check"] = [cs["label"], cs["i"], list(cs["evidence"]), list(cs["flags"])]
        elif v == "penalty":
            cs["patience"] -= 1
            cs["wrongs"] += 1
            if cs["patience"] <= 0:
                cs["inline"] = [list(x) for x in LOST]
        elif v == "retry":
            label, i, ev, flags = cs["check"]
            cs["label"], cs["i"], cs["evidence"], cs["flags"] = label, i, list(ev), list(flags)
            cs["inline"], cs["stack"], cs["at"] = [], [], 0
            cs["patience"] = PATIENCE
        elif v == "solved":
            cs["solved"] = True
            cs["label"], cs["i"], cs["inline"], cs["stack"] = None, 0, [], []
            return


def _arrive(cs, b):
    """Landing on a beat that waits: what it changes as it shows."""
    v = b[0]
    if v == "say" and b[1] != NARRATOR:
        cs["speaker"] = b[1]
        cs["faces"][b[1]] = b[2]
        if cs["mode"] == "court" and PEOPLE[b[1]]["seat"] == "witness":
            cs["witness"] = b[1]
    elif v == "get":
        if b[1] not in cs["evidence"]:
            cs["evidence"].append(b[1])
    elif v == "testimony":
        cs["witness"] = cs["speaker"] = b[2]


def next_beat(cs):
    """The player has read this line (or seen this shout): on with the script."""
    b = beat(cs)
    if b is None or b[0] in ("testimony", "present", "choose"):
        return False
    _consume(cs)
    settle(cs)
    return True


# ---- the trial: testimony, presenting, answering

def testimony(cs):
    b = beat(cs)
    return b if b is not None and b[0] == "testimony" else None


def statement(cs):
    t = testimony(cs)
    return t[3][cs["at"] % len(t[3])] if t else None


def step_statement(cs, d):
    t = testimony(cs)
    if t:
        cs["at"] = (cs["at"] + d) % len(t[3])


def press_statement(cs):
    t = testimony(cs)
    if not t:
        return False
    cs["stack"].append([cs["label"], cs["i"]])
    cs["label"], cs["i"] = statement(cs)[1], 0
    settle(cs)
    return True


def _wrong(cs, label, default, shout):
    """A wrong objection or answer: a shout, the reply, and a little of the judge's patience."""
    reply = [list(x) for x in case_of(cs)["labels"][label]] if label else [list(x) for x in default]
    cs["inline"] = ([["shout", "juno", "objection"]] if shout else []) + reply + [["penalty"]]
    settle(cs)


def can_present(cs):
    b = beat(cs)
    return b is not None and b[0] in ("testimony", "present")


def present(cs, ev):
    """Present a piece of evidence: at a statement (an objection) or when asked for one.
    Answers True when it was the right one."""
    b = beat(cs)
    if b is None or ev not in cs["evidence"]:
        return None
    if b[0] == "testimony":
        s = statement(cs)
        if ev in s[2]:
            cs["inline"] = [["shout", "juno", "objection"], ["goto", s[3]]]
            cs["at"] = 0
            settle(cs)
            return True
        _wrong(cs, b[4], DEFAULT_WRONG, True)
        return False
    if b[0] == "present":
        if ev in b[2]:
            cs["inline"] = [["shout", "juno", "objection"], ["goto", b[3]]]
            settle(cs)
            return True
        _wrong(cs, b[4], DEFAULT_WRONG_ANSWER, True)
        return False
    return None


def answers(cs):
    b = beat(cs)
    return [a[0] for a in b[2]] if b is not None and b[0] == "choose" else []


def answer(cs, n):
    b = beat(cs)
    if b is None or b[0] != "choose" or not 0 <= n < len(b[2]):
        return None
    to = b[2][n][1]
    if to:
        cs["label"], cs["i"] = to, 0
        settle(cs)
        return True
    _wrong(cs, b[3], DEFAULT_WRONG_ANSWER, False)
    return False


# ---- investigating

def place(cs):
    return case_of(cs)["places"].get(cs["place"]) if cs["place"] else None


def talks(cs):
    """The topics there are to talk about here now: (index, topic, talked about yet)."""
    p = place(cs)
    if not p:
        return []
    return [(n, t["topic"], f"talk:{cs['place']}:{n}" in cs["seen"]) for n, t in enumerate(p["talks"])
            if not t["if"] or t["if"] in cs["flags"]]


def looks(cs):
    p = place(cs)
    return [(n, x, f"look:{cs['place']}:{n}" in cs["seen"]) for n, x in enumerate(p["looks"])] if p else []


def _call(cs, label, mark):
    if mark not in cs["seen"]:
        cs["seen"].append(mark)
    cs["label"], cs["i"], cs["stack"] = label, 0, []
    settle(cs)


def talk(cs, n):
    if not free(cs) or n not in [t[0] for t in talks(cs)]:
        return False
    _call(cs, place(cs)["talks"][n]["label"], f"talk:{cs['place']}:{n}")
    return True


def look(cs, n):
    if not free(cs) or not place(cs) or not 0 <= n < len(place(cs)["looks"]):
        return False
    _call(cs, place(cs)["looks"][n]["label"], f"look:{cs['place']}:{n}")
    return True


def spot_at(cs, x, y):
    for n, s, _ in looks(cs):
        x1, y1, x2, y2 = s["rect"]
        if x1 <= x <= x2 and y1 <= y <= y2:
            return n
    return None


def look_at(cs, x, y):
    """Examine a point of the picture: a spot there is looked at, or there's nothing."""
    if not free(cs):
        return False
    n = spot_at(cs, x, y)
    if n is not None:
        return look(cs, n)
    cs["inline"] = [list(x) for x in NOTHING_THERE]
    settle(cs)
    return True


def move(cs, to):
    p = place(cs)
    if not free(cs) or not p or to not in p["go"]:
        return False
    cs["place"], cs["bg"] = to, None
    return True


def found(cs):
    """How much of what the trial needs has been found: (found, of)."""
    r = case_of(cs)["ready"]
    return len([e for e in r if e in cs["evidence"]]), len(r)


# ---- who is shown

def face(cs, who):
    """The mood this person was last seen in (their usual one at first)."""
    return cs["faces"].get(who) or PEOPLE[who]["moods"][0]


def shown_person(cs, last=None):
    """Who stands in the picture: in court, whoever's speaking at their seat (or the
    witness while nobody's named). Investigating: whoever's speaking (Teo too), but when
    Juno or the narrator speaks, whoever she was looking at (`last`) stays, and Juno herself
    when there's nobody else; with nothing being said, whoever is at the place."""
    if cs["mode"] == "court":
        return cs["speaker"]
    b = beat(cs)
    p = place(cs)
    here = p["who"] if p else None
    if b is not None:
        if b[0] == "say" and b[1] not in UNSEEN and b[1] != NARRATOR:
            return b[1]
        if last is not None:
            return last
        # Juno with nobody else here (the opening, alone in the office): show her, not an empty room
        if b[0] == "say" and b[1] in UNSEEN and here is None:
            return b[1]
    return here


def seat_now(cs):
    """The part of the courtroom shown: the seat of whoever is speaking."""
    who = cs["speaker"]
    return PEOPLE[who]["seat"] if who else "judge"
