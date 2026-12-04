# script: climb
# The climb screen's own work (the Climb object calls these): a prompt asked, typing,
# an answer judged, the result shown, and on to the next. The panels are on the right
# (RX1 to RX2); Pip climbs on the left.

RX1, RX2 = 560, 1250
CARD_Y1, CARD_Y2 = 24, 186          # the prompt
BOX_Y1, BOX_Y2 = 204, 272           # what's typed
SAY_Y = 284                         # a word about the last try
KEYS_Y = 334                        # the on-screen keyboard's top row
KEY_W, KEY_H, KEY_GAP = 60, 56, 7
ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
LAST_SECONDS = 5                    # the clock ticks for these


def make_keyboard():
    """The on-screen keyboard: three rows of letters, then space, delete and enter."""
    mid = (RX1 + RX2) / 2
    for r, row in enumerate(ROWS):
        w = len(row) * (KEY_W + KEY_GAP) - KEY_GAP
        for i, ch in enumerate(row):
            k = make_button(mid - w / 2 + i * (KEY_W + KEY_GAP), KEYS_Y + r * (KEY_H + KEY_GAP),
                            KEY_W, KEY_H, ch.upper(), "key", ch, 24, CARD)
            k.key = True
    y = KEYS_Y + 3 * (KEY_H + KEY_GAP)
    for x, w, words, k, colour in ((mid - 330, 160, "Delete", "backspace", "#ffb0a0"),
                                   (mid - 160, 320, "Space", "space", CARD),
                                   (mid + 170, 160, "Enter", "enter", GRASS)):
        b = make_button(x, y, w, KEY_H, words, "key", k, 22, colour)
        b.key = True


def show_keyboard(shown):
    for b in instances("Button"):
        if getattr(b, "key", False):
            b.shown = shown


def light_keys(keys):
    """A key typed on a real keyboard presses its on-screen twin too."""
    for b in instances("Button"):
        if getattr(b, "key", False) and b.arg in keys:
            b.down_at = global_vars.t


def climb_ask(d):
    """Shows the next prompt: from now it counts (open_prompt saves that)."""
    c = climb()
    if done(c):
        room_goto("End")
        return
    open_prompt(c)
    d.state = "ask"
    d.typed = ""
    d.say, d.say_colour, d.shake = "", SOFT, 0
    d.left = SECONDS * STEPS
    d.result = None
    show_keyboard(True)
    for b in instances("Button"):
        if b.act in ("start", "next"):
            b.shown = False
    sound_play("deal", volume=0.5)


def climb_step(d):
    c = climb()
    if d.state != "ask":
        question_ok(True)
        keys = typed_keys()
        if "enter" in keys or "space" in keys:
            do_act("next" if d.state == "show" else "start")
        return
    question_ok(False)                       # never mid-prompt: a question waits for the result
    keys = typed_keys()
    light_keys(keys)
    d.typed, entered = apply_keys(d.typed, keys)
    if keys:
        sound_play("type", volume=0.25)
    if entered and d.typed.strip():
        verdict, e, tier = try_answer(c, d.typed)
        if verdict == "ok":
            finish(d, d.typed, e, tier)
            return
        d.shake = 18
        sound_play("nope", volume=0.5)
        if verdict == "off":
            d.say = f"{e['name']} doesn't fit this one. Try another!"
        else:
            d.say = f"\"{d.typed.strip()}\" isn't on our list. Try another!"
        d.say_colour = BERRY
        d.typed = ""
    d.shake = max(0, d.shake - 1)
    d.left -= 1
    if d.left > 0 and d.left % STEPS == 0 and d.left <= LAST_SECONDS * STEPS:
        sound_play("tick", volume=0.5)
    if d.left <= 0:
        close_prompt(c, None, None)
        finish(d, "", None, None)


def finish(d, typed, e, tier):
    """The prompt is over (answered, or time ran out): show what it was worth."""
    c = climb()
    p = prompt_by_id(c["ids"][c["at"] - 1])
    common, rare = examples(p)
    d.result = {"words": p["words"], "said": e["name"] if e else None, "tier": tier,
                "points": TIER_POINTS[tier] if tier else 0, "common": common, "rare": rare,
                "count": len(answers(p))}
    d.state = "show"
    global_vars.height = total(c)
    show_keyboard(False)
    for b in instances("Button"):
        if b.act == "next":
            b.words = "See your climb" if done(c) else "Next prompt"
            b.shown = True
    if tier:
        sound_play("tier" + str([k for k, _, _, _ in TIERS].index(tier)), volume=0.6)
    else:
        sound_play("timeup", volume=0.5)


def climb_next(d):
    c = climb()
    if done(c):
        room_goto("End")
    else:
        climb_ask(d)


def draw_progress(c, x, y):
    """The day so far: a dot for each prompt, in its tier's colour once answered."""
    for i in range(PROMPTS_A_DAY):
        cx = x + i * 30
        if i < len(c["answers"]):
            a = c["answers"][i]
            draw_set_color(TIER_COLOURS[a["tier"]] if a["tier"] else "#c9ced8")
            draw_circle(cx, y, 11)
        else:
            draw_set_color("#ffffff")
            draw_circle(cx, y, 11, True)
            if i == c["at"] and not done(c):
                draw_circle(cx, y, 5)


def draw_score(c):
    """Top left: the points so far and where Pip has got to."""
    card(24, 24, 300, 140, CARD, 0.9)
    text(44, 34, "TODAY'S CLIMB", SOFT, 15, "left", None, HEAD)
    head(44, 54, f"{nice(total(c))} points", INK, 34)
    text(44, 98, zone_of(total(c))[1], SOFT, 18)
    draw_progress(c, 200 - 15 * PROMPTS_A_DAY + 50, 160)


def draw_ask(d, c):
    p = prompt_now(c)
    card(RX1, CARD_Y1, RX2, CARD_Y2)
    text(RX1 + 28, CARD_Y1 + 16, f"PROMPT {c['at'] + 1} OF {PROMPTS_A_DAY}", SOFT, 16, "left", None, HEAD)
    prompt_words(RX1 + 28, CARD_Y1 + 42, p["words"], RX2 - RX1 - 56)
    # the clock: a bar that empties, red at the end
    share = max(0, d.left) / (SECONDS * STEPS)
    rounded(RX1 + 28, CARD_Y2 - 30, RX2 - 28, CARD_Y2 - 16, 7, "#e3e6ee")
    late = d.left <= LAST_SECONDS * STEPS
    rounded(RX1 + 28, CARD_Y2 - 30, RX1 + 28 + (RX2 - RX1 - 56) * share, CARD_Y2 - 16, 7, BERRY if late else SKY)
    text(RX2 - 28, CARD_Y1 + 14, f"{(d.left + STEPS - 1) // STEPS}s", BERRY if late else SOFT, 20, "right", None, HEAD)
    # the answer box, shaking after a miss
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


def draw_result(d):
    r = d.result
    card(RX1, CARD_Y1, RX2, 600)
    text(RX1 + 28, CARD_Y1 + 16, r["words"].upper(), SOFT, 16, "left", RX2 - RX1 - 56, HEAD)
    mid = (RX1 + RX2) / 2
    if r["tier"]:
        head(mid, CARD_Y1 + 70, r["said"], INK, 46, "center")
        tier_badge(mid, CARD_Y1 + 140, r["tier"], 26)
        head(mid, CARD_Y1 + 196, f"+{r['points']} points", TIER_COLOURS[r["tier"]] if r["tier"] != "worn" else SOFT, 30, "center")
    else:
        head(mid, CARD_Y1 + 80, "Time's up!", BERRY, 46, "center")
        left = r.get("balloons")
        words = ("No answer this time: Pip waits for the next one." if left is None
                 else f"Pop! A balloon's gone: {left} left." if left else "Pop! That was your last balloon.")
        text(mid, CARD_Y1 + 150, words, SOFT, 20, "center")
    y = CARD_Y1 + 262
    text(RX1 + 40, y, "Most people say", SOFT, 18, "left", None, HEAD)
    text(RX1 + 40, y + 26, ", ".join(r["common"]), INK, 22, "left", RX2 - RX1 - 80)
    text(RX1 + 40, y + 84, "Thin Air answers", "#c79a00", 18, "left", None, HEAD)
    text(RX1 + 40, y + 110, ", ".join(r["rare"]), INK, 22, "left", RX2 - RX1 - 80)
    text(mid, y + 168, f"Our list has {r['count']} answers to this one.", SOFT, 16, "center")


def draw_ready(c):
    card(RX1, CARD_Y1, RX2, 520)
    mid = (RX1 + RX2) / 2
    head(mid, CARD_Y1 + 30, "Today's climb", INK, 46, "center")
    lines = [f"{PROMPTS_A_DAY} prompts, the same for everyone today.",
             f"You have {SECONDS} seconds for each. Any right answer counts,",
             "but the rarer it is, the higher Pip climbs:"]
    for i, line in enumerate(lines):
        text(mid, CARD_Y1 + 104 + i * 30, line, INK, 21, "center")
    x = RX1 + 40
    for k, name, pts, _ in TIERS:
        tier_badge(x, CARD_Y1 + 214, k, 18, "left")
        draw_set_font(HEAD, 18)
        w = string_width(name) + 18
        text(x + w / 2, CARD_Y1 + 250, f"{pts}", SOFT, 18, "center", None, HEAD)
        x += w + 12
    text(mid, CARD_Y1 + 300, "A wrong answer costs nothing: try again while the clock runs.", SOFT, 18, "center")
    text(mid, CARD_Y1 + 328, "Leave a prompt open and it's gone, so finish what you start!", SOFT, 18, "center")
