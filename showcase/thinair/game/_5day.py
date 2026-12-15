# script: day
# Today's climb: one dict, saved whole after every move (save "day"), so a reload
# carries on where it was. A prompt counts from the moment it's shown: reload while
# one is open and it's over, unanswered, so nobody can peek at a prompt and come back.
#
#   {"day": day number, "ids": [prompt ids], "at": the prompt now (or 7 when done),
#    "open": a prompt is showing, "answers": [{"said", "tier", "points"} per prompt]}


def climb():
    """Today's climb, from global_vars or the save; a fresh one on a new day."""
    c = getattr(global_vars, "climb", None)
    if c is None or c["day"] != today():
        c = save_get(SAVE_DAY, None)
        if c is None or c.get("day") != today():
            c = {"day": today(), "ids": day_prompts(today()), "at": 0, "open": False, "answers": []}
        elif c["open"]:
            close_prompt(c, None, None)       # left mid-prompt: it's over
        global_vars.climb = c
    return c


def keep(c):
    save_set(SAVE_DAY, c)
    days = save_get(SAVE_DAYS, {})
    days[str(c["day"])] = total(c)
    save_set(SAVE_DAYS, days)
    if total(c) > save_get(SAVE_BEST, 0):
        save_set(SAVE_BEST, total(c))
    if total(c) > 0:           # the board is today's (daily: the server keeps only today's scores)
        high_score(total(c))


def total(c):
    return sum(a["points"] for a in c["answers"])


def done(c):
    return c["at"] >= len(c["ids"])


def prompt_now(c):
    return prompt_by_id(c["ids"][c["at"]])


def open_prompt(c):
    """The next prompt is shown: from now it counts."""
    c["open"] = True
    keep(c)


def close_prompt(c, said, tier):
    """The prompt now is over: answered (said, tier) or not (None, None)."""
    c["answers"].append({"said": said, "tier": tier, "points": TIER_POINTS[tier] if tier else 0})
    c["open"] = False
    c["at"] += 1
    keep(c)


def try_answer(c, typed):
    """An answer typed to the prompt now. Returns (verdict, entry, tier); on "ok" the
    prompt is over. Anything else can be tried again while time lasts."""
    p = prompt_now(c)
    verdict, e = judge(p, typed)
    if verdict != "ok":
        return verdict, e, None
    tier = tier_of(p, e)
    close_prompt(c, e["name"], tier)
    return verdict, e, tier


def streak():
    """Days climbed in a row, up to today (or yesterday, if today's isn't started)."""
    days = save_get(SAVE_DAYS, {})
    d = today()
    if str(d) not in days:
        d -= 1
    n = 0
    while str(d) in days:
        n += 1
        d -= 1
    return n


def seconds_to_tomorrow():
    import datetime as _dt
    now = _dt.datetime.now()
    tomorrow = _dt.datetime.combine(now.date() + _dt.timedelta(days=1), _dt.time())
    return int((tomorrow - now).total_seconds())
