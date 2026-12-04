# script: words
# Reading the lists, judging an answer, its tier, and the day's prompts. Pure rules:
# nothing here draws, so the tests (and the party rooms) use the same judge.
#
# A prompt's filter picks part of its list. Words separated by spaces must ALL hold;
# within one word, "|" means any of them:
#   af       the answer has tag af            af|as   tag af or tag as
#   !lock    it doesn't have tag lock         _       its name is more than one word
#   ^b       its name starts with B           ~z      its name has a Z in it
import datetime
import random
import unicodedata

_parsed = {}
_answers = {}
_prompts = None
_days = {}


def norm(words):
    """What's compared: lower case, no accents, "&" as "and", no leading "the", letters
    and digits only. "The Bahamas", "bahamas" and "Bahamas!" are the same answer."""
    s = unicodedata.normalize("NFKD", str(words).lower())    # "ú" → "u" and an accent, which goes below
    s = s.replace("&", " and ").replace("+", " plus ").replace("#", " sharp ").strip()
    if s.startswith("the "):
        s = s[4:]
    return "".join(c for c in s if c.isalnum() and c.isascii())


def entries(key):
    """A list's answers, most familiar first: each {"name", "keys" (normalised ways to
    say it), "tags", "rank"}."""
    if key in _parsed:
        return _parsed[key]
    out = []
    for chunk in LISTS[key]["text"].replace("\n", ",").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        ways, _, tags = chunk.partition(":")
        names = [w.strip() for w in ways.split("|") if w.strip()]
        keys = []
        for n in names:
            k = norm(n)
            if k and k not in keys:
                keys.append(k)
        out.append({"name": names[0], "keys": keys, "tags": set(tags.split()), "rank": len(out)})
    _parsed[key] = out
    return out


def _holds(e, word):
    for alt in word.split("|"):
        if alt == "_":
            if " " in e["name"].strip() or "-" in e["name"]:
                return True
        elif alt.startswith("^"):
            if norm(e["name"]).startswith(alt[1:]):
                return True
        elif alt.startswith("~"):
            if alt[1:] in norm(e["name"]):
                return True
        elif alt.startswith("!"):
            if alt[1:] not in e["tags"]:
                return True
        elif alt in e["tags"]:
            return True
    return False


def answers(p):
    """Every right answer to a prompt, most familiar first."""
    pid = p["id"]
    if pid not in _answers:
        words = p["filt"].split()
        _answers[pid] = [e for e in entries(p["key"]) if all(_holds(e, w) for w in words)]
    return _answers[pid]


def tier_at(i, n):
    """The tier of the i-th most familiar of n answers (TIER_SHARES, most familiar first)."""
    cum = 0.0
    for key, _, _, share in TIERS:
        cum += share
        if i < round(cum * n):
            return key
    return TIERS[-1][0]


def tier_of(p, e):
    got = answers(p)
    return tier_at(got.index(e), len(got))


def edits(a, b, most):
    """How many letters must change to turn a into b (a letter wrong, missing, extra, or
    two side by side swapped), or most + 1 once it's clearly more than most."""
    if abs(len(a) - len(b)) > most:
        return most + 1
    prev2 = None
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if prev2 is not None and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > most:
            return most + 1
        prev2, prev = prev, cur
    return prev[-1]


def forgiven(n):
    """How many edits a word of n letters may be off by."""
    most = 0
    for at, k in FORGIVE:
        if n >= at:
            most = k
    return most


def _ways(t):
    """What was typed, and it without a plural ending: "apples" finds "apple"."""
    out = [t]
    if t.endswith("ies") and len(t) > 4:
        out.append(t[:-3] + "y")
    if t.endswith("es") and len(t) > 3:
        out.append(t[:-2])
    if t.endswith("s") and len(t) > 3:
        out.append(t[:-1])
    return out


def judge(p, typed, said=()):
    """What an answer to prompt p is worth. Returns (verdict, entry): "ok" (right),
    "off" (in the list but not this prompt's part: Austria for Oceania), "said" (right,
    but already said: a party room), "unknown" (not on our list), or "empty"."""
    t = norm(typed)
    if not t:
        return "empty", None
    base = entries(p["key"])
    ways = _ways(t)
    found = None
    for e in base:
        if any(w in e["keys"] for w in ways):
            found = e
            break
    if found is None:
        # a little spelling forgiven, but only toward this prompt's own answers
        best, best_d = None, None
        for e in answers(p):
            for k in e["keys"]:
                most = forgiven(len(k))
                if most == 0:
                    continue
                d = edits(t, k, most)
                if d <= most and (best_d is None or d < best_d):
                    best, best_d = e, d
        found = best
        if found is None:
            return "unknown", None
    if found not in answers(p):
        return "off", found
    if found["name"] in said:
        return "said", found
    return "ok", found


# ---------------------------------------------------------------- prompts and days

def all_prompts():
    """Every prompt: the written ones, then "starts with" ones for LETTERS' lists, for
    each letter with at least LETTER_FEWEST answers. Each is {"id", "key", "filt", "words"}."""
    global _prompts
    if _prompts is not None:
        return _prompts
    out = []
    for key, filt, words in PROMPTS:
        out.append({"id": f"{key}|{filt}", "key": key, "filt": filt, "words": words})
    for key in LETTERS:
        for letter in "abcdefghijklmnopqrstuvwxyz":
            p = {"id": f"{key}|^{letter}", "key": key, "filt": f"^{letter}",
                 "words": f"Name {LISTS[key]['one']} that starts with {letter.upper()}"}
            if not any(q["id"] == p["id"] for q in out) and len(answers(p)) >= LETTER_FEWEST:
                out.append(p)
    _prompts = out
    return out


def prompt_by_id(pid):
    return next(p for p in all_prompts() if p["id"] == pid)


def today():
    """Today, as a day number. The tests set global_vars.today."""
    d = getattr(global_vars, "today", None)
    return d if d is not None else datetime.date.today().toordinal()


def _cycle(n):
    """Cycle n's days: every prompt once, shuffled from the cycle's own seed, then dealt
    into days of PROMPTS_A_DAY with no list twice in a day and at most LETTERS_A_DAY "starts with"."""
    if n in _days:
        return _days[n]
    pool = list(all_prompts())
    random.Random(f"thinair:{n}").shuffle(pool)
    days = []
    while len(pool) >= PROMPTS_A_DAY:
        day, lists, letters = [], set(), 0
        for p in list(pool):
            starts = p["filt"].startswith("^") and p["id"].split("|")[0] in LETTERS
            if p["key"] in lists or (starts and letters >= LETTERS_A_DAY):
                continue
            day.append(p)
            lists.add(p["key"])
            letters += 1 if starts else 0
            pool.remove(p)
            if len(day) == PROMPTS_A_DAY:
                break
        if len(day) < PROMPTS_A_DAY:
            break                  # what's left can't make a day: it waits for the next cycle
        days.append([p["id"] for p in day])
    _days[n] = days
    return days


def day_prompts(day):
    """The PROMPTS_A_DAY prompt ids for a day: the same for everyone, never two from one
    list. Days go through every prompt before any comes again."""
    per = len(_cycle(0))
    n, k = divmod(day, per)
    days = _cycle(n)
    return days[k % len(days)]


def examples(p, many=3):
    """The most familiar answers and the rarest: shown after a prompt."""
    got = answers(p)
    return [e["name"] for e in got[:many]], [e["name"] for e in got[-many:]]
