# script: dueling
# A duel in a room: what each game sends and reads. Each game sends only its OWN moves (and
# its clock, and whether it yielded, ran out of time or wants another game); the duel script
# turns both lists into the one game, so a move the rules don't allow is never played however
# it was sent. The clocks are each player's own word, as a high score is: a changed game could
# lie about its time, which touches no grade. The duel is kept (save "duel") under its room's
# code, so a reload carries on from the very move.

STEP_SECONDS = 1 / FPS


def in_room():
    return net_room() is not None


def duel_now():
    return getattr(global_vars, "duel", None)


def duel_new():
    """The duel in this room: the one saved for it if there is one, else a new one."""
    room = net_room()
    kept = save_get("duel", None)
    if kept and kept.get("room") == room and kept.get("me") == net_me().number:
        return kept
    return {"room": room, "me": net_me().number, "them": None, "name": "", "game": 0, "moves": [],
            "left": DUEL_CLOCK, "yielded": False, "flag": False, "again": 0, "claimed": False,
            "missing": 0.0, "theirs": None}


def keep_duel(d):
    save_set("duel", d)


def opponent():
    ps = net_players()
    return ps[0] if ps else None


def colour(d):
    """1 if you play White in this game, -1 Black: the lower number is White in the first game,
    then the colours swap every game. None until an opponent has been seen."""
    if d["them"] is None:
        return None
    first = 1 if d["me"] < d["them"] else -1
    return first if d["game"] % 2 == 0 else -first


def duel_seed(d):
    lo, hi = sorted((d["me"], d["them"] or 0))
    return f"candlemate:duel:{d['room']}:{lo}:{hi}:{d['game']}"


def their_moves(d):
    t = d["theirs"]
    return list(t["moves"]) if t and t.get("game") == d["game"] else []


def duel_game(d):
    """This game, as the duel script works it out from both players' moves."""
    c = colour(d) or 1
    mine, theirs = d["moves"], their_moves(d)
    white, black = (mine, theirs) if c == 1 else (theirs, mine)
    return replay(white, black, duel_seed(d))


def duel_result(d):
    """(how it ends for you: "won", "lost" or "drawn", why), or None while it goes on."""
    g = duel_game(d)
    c = colour(d) or 1
    t = d["theirs"] if d["theirs"] and d["theirs"].get("game") == d["game"] else {}
    if g["end"]:
        side, why = g["end"]
        return ("drawn" if side == 0 else ("won" if side == c else "lost"), why)
    if d["yielded"]:
        return ("lost", "you yielded")
    if t.get("yielded"):
        return ("won", "your opponent yielded")
    if d["flag"]:
        return ("lost", "your time ran out")
    if t.get("flag"):
        return ("won", "their time ran out")
    if d["claimed"]:
        return ("won", "your opponent left")
    return None


def my_turn(d):
    g = duel_game(d)
    return colour(d) is not None and duel_result(d) is None and g["pos"]["turn"] == colour(d)


def my_moves(d):
    if not my_turn(d):
        return []
    return duel_moves(duel_game(d), duel_seed(d))


def duel_move(d, name):
    """Your move by name (e2e4): refused (False) if you may not make it now."""
    if not any(move_name(m) == name for m in my_moves(d)):
        return False
    d["moves"].append(name)
    keep_duel(d)
    return True


def duel_yield(d):
    if duel_result(d) is not None or colour(d) is None:
        return False
    d["yielded"] = True
    keep_duel(d)
    return True


def can_claim(d):
    return duel_result(d) is None and colour(d) is not None and d["missing"] >= DUEL_GONE


def duel_claim(d):
    if not can_claim(d):
        return False
    d["claimed"] = True
    keep_duel(d)
    return True


def want_again(d):
    if duel_result(d) is None:
        return False
    d["again"] = d["game"] + 1
    keep_duel(d)
    return True


def next_game(d):
    d["game"] += 1
    d["moves"], d["left"] = [], DUEL_CLOCK
    d["yielded"] = d["flag"] = d["claimed"] = False
    d["theirs"] = None
    keep_duel(d)


def duel_tick(d, here=None):
    """Once a step: read your opponent, run your clock, start the next game when you both
    want it, and send what's yours. `here` is the opponent (net_players' first) or None."""
    if here is not None:
        if d["them"] is None:
            d["them"], d["name"] = here.number, here.name
            keep_duel(d)
        if here.number == d["them"]:
            d["missing"] = 0.0
            g = here.get("game")
            if isinstance(g, int) and isinstance(here.get("moves"), list):
                d["theirs"] = {"game": g, "moves": [str(m) for m in here.get("moves")][:600],
                               "left": float(here.get("left") or 0), "yielded": bool(here.get("yielded")),
                               "flag": bool(here.get("flag")), "again": here.get("again")}
    elif d["them"] is not None:
        d["missing"] += STEP_SECONDS
    t = d["theirs"]
    # both want the next game: they asked for it, or they've already begun it (then their
    # state is the new game's, and this one's result can't be read from it any more)
    if d["again"] == d["game"] + 1 and t and (t.get("again") == d["game"] + 1 or t.get("game", -1) > d["game"]):
        next_game(d)
    if here is not None and my_turn(d):
        d["left"] = max(0.0, d["left"] - STEP_SECONDS)
        if d["left"] <= 0:
            d["flag"] = True
            keep_duel(d)
        elif int(d["left"]) % 5 == 0 and int(d["left"] + STEP_SECONDS) != int(d["left"]):
            keep_duel(d)            # the clock, now and then: a reload loses at most a few seconds
    net_send({"game": d["game"], "moves": d["moves"], "left": round(d["left"], 1), "yielded": d["yielded"],
              "flag": d["flag"], "again": d["again"]})


def their_left(d):
    t = d["theirs"]
    return t["left"] if t and t.get("game") == d["game"] else DUEL_CLOCK


def clock_words(seconds):
    s = max(0, int(seconds + 0.999))
    return f"{s // 60}:{s % 60:02d}"
