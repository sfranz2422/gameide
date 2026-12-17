# script: unlimited
# Unlimited mode: random prompts, one after another, judged as the daily climb's are, for
# as long as your balloons last (a miss pops one). A run isn't saved: leave it and it's
# over, kept only as your best and on the Unlimited board.
import random

_used = []


def new_run():
    return {"points": 0, "lives": UNLIMITED_LIVES, "n": 0, "p": None, "answers": 0}


def run_now():
    r = getattr(global_vars, "run", None)
    if r is None:
        r = global_vars.run = new_run()
    return r


def next_prompt(r):
    """A random prompt not yet asked in this run (once all have been, they all come again)."""
    pool = [p for p in all_prompts() if p["id"] not in _used]
    if not pool:
        _used.clear()
        pool = list(all_prompts())
    p = random.choice(pool)
    _used.append(p["id"])
    r["p"] = p["id"]
    r["n"] += 1
    return p


def unlimited_height(r):
    return r["points"] / UNLIMITED_SCALE


def told_board(r):
    """The run's points, as they grow: the board keeps each player's best run today (it's daily too)."""
    if r["points"] > 0:
        high_score(r["points"], UNLIMITED_BOARD)
    if r["points"] > save_get(SAVE_UNLIMITED_BEST, 0):
        save_set(SAVE_UNLIMITED_BEST, r["points"])


def unlimited_ask(d):
    r = run_now()
    next_prompt(r)
    d.state = "ask"
    d.typed, d.say, d.shake = "", "", 0
    d.left = SECONDS * STEPS
    d.result = None
    show_keyboard(True)
    for b in instances("Button"):
        if b.act in ("start", "next", "again"):
            b.shown = False
    sound_play("deal", volume=0.5)


def unlimited_step(d):
    r = run_now()
    keys = typed_keys()
    if d.state != "ask":
        question_ok(True)
        if "enter" in keys or "space" in keys:
            do_act("again" if d.state == "over" else ("next" if d.state == "show" else "start"))
        return
    question_ok(False)                       # never mid-prompt
    light_keys(keys)
    d.typed, entered = apply_keys(d.typed, keys)
    if keys:
        sound_play("type", volume=0.25)
    p = prompt_by_id(r["p"])
    if entered and d.typed.strip():
        verdict, e = judge(p, d.typed)
        if verdict == "ok":
            tier = tier_of(p, e)
            r["points"] += TIER_POINTS[tier]
            r["answers"] += 1
            told_board(r)
            unlimited_done(d, p, e, tier)
            return
        d.shake = 18
        sound_play("nope", volume=0.5)
        d.say = f"{e['name']} doesn't fit this one. Try another!" if verdict == "off" else f"\"{d.typed.strip()}\" isn't on our list. Try another!"
        d.typed = ""
    d.shake = max(0, d.shake - 1)
    d.left -= 1
    if d.left > 0 and d.left % STEPS == 0 and d.left <= LAST_SECONDS * STEPS:
        sound_play("tick", volume=0.5)
    if d.left <= 0:
        r["lives"] -= 1
        unlimited_done(d, p, None, None)


def unlimited_done(d, p, e, tier):
    """A prompt over: what it was worth; out of balloons, the run is over."""
    r = run_now()
    common, rare = examples(p)
    d.result = {"words": p["words"], "said": e["name"] if e else None, "tier": tier,
                "points": TIER_POINTS[tier] if tier else 0, "common": common, "rare": rare, "count": len(answers(p)),
                "balloons": None if tier else r["lives"]}
    global_vars.height = unlimited_height(r)
    show_keyboard(False)
    if r["lives"] <= 0:
        d.state = "over"
        told_board(r)
        sound_play("summit" if r["points"] else "timeup", volume=0.5)
    else:
        d.state = "show"
        sound_play("tier" + str([k for k, _, _, _ in TIERS].index(tier)) if tier else "pop", volume=0.6)
    for b in instances("Button"):
        if b.act == "next":
            b.shown = d.state == "show"
        if b.act == "again":
            b.shown = d.state == "over"


def unlimited_again(d):
    global_vars.run = new_run()
    global_vars.height = 0
    unlimited_ask(d)


# ---------------------------------------------------------------- drawing

def draw_balloons(x, y, n, most, r=11):
    """Balloons left of most: coloured, and popped ones as grey rings."""
    colours = ["#ff6a9a", "#ffcf3a", "#4ab0ff", "#7ad07a", "#c08aff"]
    for i in range(most):
        cx = x + i * (r * 2 + 6)
        if i < n:
            draw_set_color(colours[i % len(colours)])
            draw_ellipse(cx - r, y - r * 1.2, cx + r, y + r * 1.2)
            draw_set_color("#ffffff")
            draw_set_alpha(0.5)
            draw_circle(cx - r * 0.35, y - r * 0.5, r * 0.3)
            draw_set_alpha(1)
        else:
            draw_set_color("#9aa3b2")
            draw_circle(cx, y, r * 0.6, True)


def draw_unlimited_score(r):
    card(24, 24, 300, 168, CARD, 0.9)
    text(44, 34, "UNLIMITED", SOFT, 15, "left", None, HEAD)
    head(44, 54, f"{nice(r['points'])} points", INK, 34)
    text(44, 98, zone_of(unlimited_height(r))[1], SOFT, 18)
    draw_balloons(56, 140, r["lives"], UNLIMITED_LIVES)
    best = save_get(SAVE_UNLIMITED_BEST, 0)
    if best:
        text(280, 132, f"Best {nice(best)}", SOFT, 16, "right", None, HEAD)


def draw_unlimited_ask(d, r):
    p = prompt_by_id(r["p"])
    card(RX1, CARD_Y1, RX2, CARD_Y2)
    text(RX1 + 28, CARD_Y1 + 16, f"PROMPT {r['n']}", SOFT, 16, "left", None, HEAD)
    prompt_words(RX1 + 28, CARD_Y1 + 42, p["words"], RX2 - RX1 - 56)
    share = max(0, d.left) / (SECONDS * STEPS)
    late = d.left <= LAST_SECONDS * STEPS
    rounded(RX1 + 28, CARD_Y2 - 30, RX2 - 28, CARD_Y2 - 16, 7, "#e3e6ee")
    rounded(RX1 + 28, CARD_Y2 - 30, RX1 + 28 + (RX2 - RX1 - 56) * share, CARD_Y2 - 16, 7, BERRY if late else SKY)
    text(RX2 - 28, CARD_Y1 + 14, f"{(d.left + STEPS - 1) // STEPS}s", BERRY if late else SOFT, 20, "right", None, HEAD)
    dx = math.sin(d.shake * 1.3) * d.shake * 0.6
    card(RX1 + dx, BOX_Y1, RX2 + dx, BOX_Y2)
    shown = d.typed.upper()
    head(RX1 + 30 + dx, BOX_Y1 + 13, shown if shown else "Type your answer…", INK if shown else "#aab2c2", 32)
    if shown and (global_vars.t // 30) % 2 == 0:
        draw_set_font(HEAD, 32)
        cx = RX1 + 32 + dx + string_width(shown)
        draw_set_color(INK)
        draw_rect(cx, BOX_Y1 + 16, cx + 3, BOX_Y2 - 16)
    if d.say:
        shadow_text((RX1 + RX2) / 2, SAY_Y, d.say, "#ffffff", 20, "center", BODY)


def draw_unlimited_ready():
    card(RX1, CARD_Y1, RX2, 420)
    mid = (RX1 + RX2) / 2
    head(mid, CARD_Y1 + 30, "Unlimited", INK, 46, "center")
    lines = ["Prompt after prompt, for as long as you last.",
             f"Run out of time and a balloon pops: you have {UNLIMITED_LIVES}.",
             "A wrong answer costs nothing: try again while the clock runs.",
             "Your best run today goes on the Unlimited board."]
    for i, line in enumerate(lines):
        text(mid, CARD_Y1 + 104 + i * 32, line, INK, 21, "center")


def draw_unlimited_over(r):
    card(RX1, CARD_Y1, RX2, 600)
    mid = (RX1 + RX2) / 2
    head(mid, CARD_Y1 + 40, "Out of balloons!", BERRY, 46, "center")
    head(mid, CARD_Y1 + 120, f"{nice(r['points'])} points", INK, 54, "center")
    text(mid, CARD_Y1 + 196, f"{r['answers']} answers, up to {zone_of(unlimited_height(r))[1]}", SOFT, 22, "center")
    best = save_get(SAVE_UNLIMITED_BEST, 0)
    words = "A new best!" if r["points"] and r["points"] >= best else f"Your best: {nice(best)} points"
    head(mid, CARD_Y1 + 250, words, "#c79a00", 26, "center")
