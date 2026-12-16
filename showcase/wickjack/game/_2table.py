# script: table
# The whole of Wickjack's rules. A descent is one dict, `run`, saved whole after every
# move, so a reload finds the hand exactly where it was: the shoe's order is in it, so
# no reload can deal a better card. Every shuffle comes from the descent's seed and
# where you are, never the clock.
#
# A run's stage is "path" (between tables), "bet", "play" (your hands), "settled" (the
# hand is over and shown), or "lost". The screens call these functions and draw `run`.
import random


def new_run(seed):
    deck = []
    for s in SUITS:
        for r in RANKS:
            deck.append({"id": len(deck), "rank": r, "suit": s})
    order = [k for k, _, _ in WARDENS]
    random.Random(f"wickjack:{seed}:wardens").shuffle(order)
    greater = [k for k, _, _ in GREATER]
    random.Random(f"wickjack:{seed}:greater").shuffle(greater)
    run = {
        "seed": seed, "floor": 1, "room": 0, "deck": deck, "wardens": order,
        "stage": "path", "purse": START_PURSE, "dread": 0,
        "pile": [], "shuffles": 0,
        "hands": [], "at": 0, "dealer": [], "hidden": [], "hole": True,
        "won": 0, "hands_left": 0, "bet": 0, "said": [], "why": "", "last": None,
        "hands_played": 0, "blackjacks": 0, "best_purse": START_PURSE,
        # phase 2: what you carry, the stall, whether the camp comes next, a Mirroring this hand
        "relics": [], "rites": [], "shop": None, "after_warden": False, "mirror": False,
        # phase 3: the omen ahead, its rotten cards, scars and resolve, the Deep's Wardens
        "omen": None, "rotten": [], "traits": [], "broke": None, "breaks": 0,
        "greater": greater, "won_game": False,
        # phase 4: who went down, awards earned on this descent, counts some awards need
        "pilgrim": "lamplighter", "earned": [], "rites_used": 0, "table_blackjacks": 0, "table_losses": 0,
    }
    reached(run)
    return run


def reached(run):
    """The board is the deepest floor reached: told as each floor is entered."""
    high_score(run["floor"])


# ---- where you are

def card(run, i):
    return run["deck"][i]


def chamber(run):
    return CHAMBERS[run["room"]]


def warden(run):
    """The Warden at this table, or None."""
    if chamber(run) != "warden":
        return None
    if run["floor"] == LAST_FLOOR:
        return "lightless"
    if run["floor"] > LAST_FLOOR:
        return run["greater"][(run["floor"] - LAST_FLOOR - 1) % len(run["greater"])]
    order = run["wardens"]
    return order[(run["floor"] - 1) % len(order)]


def curse(run):
    """The Warden's curse at this table, unless the Censer of Myrrh wards it off."""
    if has(run, "myrrh_censer"):
        return None
    return warden(run)


def toll(run):
    t = toll_of(run["floor"], chamber(run))
    return int(round(t * GUTTER_TOLL)) if omen_now(run) == "gutter" else t


def hands_at_table(run):
    n = HANDS - (BELL_FEWER if curse(run) == "bell" else 0) + (SEVERED_HANDS if has(run, "severed_hand") else 0)
    n -= DRAUGHT_FEWER if omen_now(run) == "draught" else 0
    n += (1 if trait(run, "steadfast") else 0) - (1 if trait(run, "hopeless") else 0)
    return max(1, n)


def tithe(run):
    """The Tithe Collector's price on every hand."""
    return min_bet(run["floor"]) if curse(run) == "tithe" else 0


def bets_for(run):
    """The bets offered at this table: the floor's, and the Ledger's bigger one."""
    out = list(bets_of(run["floor"]))
    if has(run, "ledger"):
        out.append(int(round(max_bet(run["floor"]) * LEDGER_BET)))
    return out


def dread_level(run):
    """0 Steady, 1 Uneasy, 2 Fearful, 3 Haunted."""
    n = 0
    for i, (at, _, _) in enumerate(DREAD_LEVELS):
        if run["dread"] >= at:
            n = i
    return n


def add_dread(run, n):
    run["dread"] = max(0, min(DREAD_MOST, run["dread"] + n))


# ---- the shoe

def shuffle(run):
    """All 52 back in the shoe, shuffled from the seed and how many shuffles came before."""
    pile = [c["id"] for c in run["deck"] if not c.get("gone")]     # the Gravedigger buries some
    random.Random(f"wickjack:{run['seed']}:{run['shuffles']}").shuffle(pile)
    run["shuffles"] += 1
    run["pile"] = pile


def draw(run):
    if not run["pile"]:
        shuffle(run)
    return run["pile"].pop()


# ---- totals

def worth(run, c, mine=True):
    """What a card counts, before Aces come down to 1. The Ashen Abbess's curse is on
    your cards only."""
    if mine and curse(run) == "abbess" and c["suit"] == "candles":
        return 0
    if mine and c["id"] in run["rotten"] and omen_now(run) == "rot":
        return 0
    if mine and c["rank"] == 14 and curse(run) == "worm":
        return 1
    return card_value(c["rank"])


def total(run, ids, mine=True):
    """(total, soft): soft when an Ace is still counting 11."""
    t, aces = 0, 0
    for i in ids:
        c = card(run, i)
        v = worth(run, c, mine)
        t += v
        if v == 11:
            aces += 1
    while t > 21 and aces:
        t -= 10
        aces -= 1
    if mine and t == 22 and has(run, "black_mirror"):
        return 21, aces > 0
    return t, aces > 0


def is_blackjack(run, hand, mine=True):
    """An Ace and a ten-card as your first two (not after a split)."""
    ids = hand["cards"] if mine else hand
    if len(ids) != 2 or (mine and hand.get("split")):
        return False
    return total(run, ids, mine)[0] == 21


def hand_now(run):
    if run["stage"] != "play" or run["at"] >= len(run["hands"]):
        return None
    return run["hands"][run["at"]]


def known_total(run, hand):
    """What you can see of a hand: its total, or None while a card of it is face down."""
    if any(i in run["hidden"] for i in hand["cards"]):
        return None
    return total(run, hand["cards"])


# ---- a table

def sit(run):
    """Into the table ahead: Dread rises, the shoe is shuffled, the hands are counted."""
    run["stage"] = "bet"
    run["won"] = 0
    run["hands_left"] = hands_at_table(run)
    run["hands"], run["dealer"], run["hidden"], run["said"] = [], [], [], []
    run["last"] = None
    run["table_blackjacks"], run["table_losses"] = 0, 0       # for the awards
    calm = (ASH_CALM if has(run, "saints_ash") else 0) + (PENITENT_CALM if pilgrim(run) == "penitent" else 0)
    add_dread(run, DREAD_CHAMBER + (DREAD_WARDEN if warden(run) else 0) - calm)
    shuffle(run)
    run["rotten"] = []
    if omen_now(run) == "rot":
        rot_shoe(run)
    dread_full(run)


def can_bet(run, amount):
    return (run["stage"] == "bet" and amount in bets_for(run) and amount + tithe(run) <= run["purse"])


def deal(run, amount):
    """A bet placed and the cards dealt: you, the dealer, you, the dealer (the second face
    down). Fearful, one of your two comes face down; Haunted, the dealer's showing one too."""
    if not can_bet(run, amount):
        return False
    if len(run["pile"]) < RESHUFFLE:
        shuffle(run)
    run["bet"] = amount
    run["purse"] -= amount + tithe(run)
    run["hands"] = [{"cards": [], "bet": amount, "done": False, "doubled": False, "split": False, "end": ""}]
    run["dealer"], run["hidden"], run["said"] = [], [], []
    run["at"] = 0
    run["hole"] = True
    run["mirror"] = False
    you = run["hands"][0]["cards"]
    you.append(draw(run))
    run["dealer"].append(draw(run))
    you.append(draw(run))
    run["dealer"].append(draw(run))
    for i in you:
        hide_if_cursed(run, i)
    lvl = dread_level(run)
    fearful = lvl >= 2 and not has(run, "bone_lantern")
    if (fearful or trait(run, "haunted")) and not trait(run, "clear"):
        run["hidden"].append(you[1] if you[1] not in run["hidden"] else you[0])
    if lvl >= 3:
        run["hidden"].append(run["dealer"][0])
    run["stage"] = "play"
    # Blackjacks: the dealer looks under their card at once, as at any table.
    if is_blackjack(run, run["dealer"], mine=False) or is_blackjack(run, run["hands"][0]):
        run["hands"][0]["done"] = True
        finish(run, dealer_plays=False)
    return True


def hide_if_cursed(run, i):
    if curse(run) == "king" and card(run, i)["rank"] in FACES and i not in run["hidden"]:
        run["hidden"].append(i)


def your_draw(run, hand):
    i = draw(run)
    hand["cards"].append(i)
    hide_if_cursed(run, i)
    if omen_now(run) == "shadows" and len(hand["cards"]) > 2 and not trait(run, "clear") and i not in run["hidden"]:
        run["hidden"].append(i)
    if curse(run) == "lantern":
        add_dread(run, LANTERN_DREAD)
    return i


def can_hit(run):
    h = hand_now(run)
    return h is not None and not h["done"]


def can_double(run):
    h = hand_now(run)
    return (h is not None and not h["done"] and len(h["cards"]) == 2 and run["purse"] >= h["bet"]
            and curse(run) != "mire" and not trait(run, "paranoid"))


def can_split(run):
    h = hand_now(run)
    most = TWIN_SPLITS if has(run, "twin_candles") else SPLIT_MOST
    if h is None or h["done"] or len(h["cards"]) != 2 or len(run["hands"]) >= most:
        return False
    a, b = (card(run, i)["rank"] for i in h["cards"])
    return a == b and run["purse"] >= h["bet"] and curse(run) != "mire"


def hit(run):
    if not can_hit(run):
        return False
    h = hand_now(run)
    your_draw(run, h)
    t, _ = total(run, h["cards"])
    charlie = has(run, "headsman_hood") and len(h["cards"]) >= CHARLIE
    if t >= 21 or charlie:   # over (whether you can see it or not), 21, or the Hood's five: nothing more to ask
        h["done"] = True
        move_on(run)
    return True


def stand(run):
    if not can_hit(run):
        return False
    hand_now(run)["done"] = True
    move_on(run)
    return True


def double(run):
    if not can_double(run):
        return False
    h = hand_now(run)
    run["purse"] -= h["bet"]
    h["bet"] *= 2
    h["doubled"] = True
    your_draw(run, h)
    h["done"] = True
    move_on(run)
    return True


def split(run):
    """A pair made into two hands, each with a bet the same as the first. Split Aces get
    one card each and no more."""
    if not can_split(run):
        return False
    h = hand_now(run)
    run["purse"] -= h["bet"]
    second = {"cards": [h["cards"].pop()], "bet": h["bet"], "done": False, "doubled": False, "split": True, "end": ""}
    h["split"] = True
    run["hands"].insert(run["at"] + 1, second)
    aces = card(run, h["cards"][0])["rank"] == 14
    for one in (h, second):
        your_draw(run, one)
        if aces or total(run, one["cards"])[0] == 21:
            one["done"] = True
    move_on(run)
    return True


def can_give_up(run):
    """The Gravedigger's Spade: a hand of two cards may be given up for half its bet."""
    h = hand_now(run)
    return has(run, "grave_spade") and h is not None and not h["done"] and len(h["cards"]) == 2


def give_up(run):
    if not can_give_up(run):
        return False
    h = hand_now(run)
    h["done"] = True
    h["gave_up"] = True
    move_on(run)
    return True


def move_on(run):
    """On to the next hand not finished; none left, the dealer plays."""
    while run["at"] < len(run["hands"]) and run["hands"][run["at"]]["done"]:
        run["at"] += 1
    if run["at"] >= len(run["hands"]):
        finish(run)


def finish(run, dealer_plays=True):
    """The dealer turns their card and draws to 17 (unless every hand of yours is bust),
    every card is shown, and each hand is paid."""
    run["hole"] = False
    run["hidden"] = []
    alive = any(total(run, h["cards"])[0] <= 21 and not h.get("gave_up") for h in run["hands"])
    if dealer_plays and alive:
        stands = DEALER_STANDS + (1 if curse(run) == "twins" else 0)
        while total(run, run["dealer"], mine=False)[0] < stands:
            run["dealer"].append(draw(run))
    settle(run)


def settle(run):
    d, _ = total(run, run["dealer"], mine=False)
    d_bj = is_blackjack(run, run["dealer"], mine=False)
    before = run["purse"] + sum(h["bet"] for h in run["hands"])
    lost_dread = 0 if has(run, "burial_shroud") else DREAD_LOST
    lost_dread += SHAKING if trait(run, "shaking") else 0
    ties_lose = curse(run) in ("hound", "lightless")
    # The Hollow Bride: the table's first hands can't win (a win comes back as a push)
    widowed = curse(run) == "bride" and hands_at_table(run) - run["hands_left"] < BRIDE_HANDS
    for h in run["hands"]:
        t, _ = total(run, h["cards"])
        bet = h["bet"]
        if h.get("gave_up"):
            h["end"] = "gave up"
            run["purse"] += bet // 2
            add_dread(run, lost_dread)
        elif t > 21:
            h["end"] = "bust"
            add_dread(run, DREAD_BUST + (SHAKING if trait(run, "shaking") else 0))
            gnawed(run, bet)
        elif widowed and (is_blackjack(run, h) and not d_bj or t <= 21 and (d > 21 or t > d)):
            h["end"] = "push"
            run["purse"] += bet
        elif is_blackjack(run, h) and not d_bj:
            h["end"] = "blackjack"
            pays = bet if curse(run) == "choir" else (2 * bet if has(run, "lucky_coin") else int(round(bet * BLACKJACK_PAYS)))
            run["purse"] += bet + int(pays * win_times(run, h, d))
            run["blackjacks"] += 1
            add_dread(run, DREAD_BLACKJACK - (FEAR_EATER if has(run, "fear_eater") else 0))
        elif d_bj and not is_blackjack(run, h):
            h["end"] = "lost"
            add_dread(run, lost_dread)
            gnawed(run, bet)
        elif has(run, "headsman_hood") and len(h["cards"]) >= CHARLIE:
            h["end"] = "won"
            run["purse"] += bet + int(bet * win_times(run, h, d))
        elif t == d and ties_lose:       # the Hound and the Lightless One win ties, whatever you carry
            h["end"] = "lost"
            add_dread(run, lost_dread)
            gnawed(run, bet)
        elif t == d and not has(run, "tallow_idol"):
            h["end"] = "push"
            run["purse"] += bet
        elif d > 21 or t >= d:          # t == d here only with the Tallow Idol: a tie pays as a win
            h["end"] = "won"
            pays = 2 * bet if (h["doubled"] and has(run, "blood_chalice")) else bet
            run["purse"] += bet + int(pays * win_times(run, h, d))
        else:
            h["end"] = "lost"
            add_dread(run, lost_dread)
            gnawed(run, bet)
    if curse(run) == "lightless":
        add_dread(run, LIGHTLESS_DREAD)
    change = run["purse"] - before - tithe(run)
    run["won"] += change
    run["last"] = change
    run["hands_left"] -= 1
    run["hands_played"] += 1
    run["best_purse"] = max(run["best_purse"], run["purse"])
    run["stage"] = "settled"
    earn_hand(run)
    dread_full(run)


def gnawed(run, bet):
    """Rats: a hand lost costs half its bet again (what the purse has)."""
    if omen_now(run) == "rats":
        run["purse"] -= min(run["purse"], bet // 2)


def win_times(run, h, d):
    """How many times over a win pays: the Death Mask on a dealer's bust adds half again (the
    dealer busts in about one hand in four: doubling them was worth a quarter of every bet);
    a Gilded hand and Last Rites on a table's last hand each double it."""
    k = 1
    if d > 21 and has(run, "death_mask"):
        k *= 1.5
    if h.get("gilded"):
        k *= 2
    if run["hands_left"] == 1 and has(run, "last_rites"):
        k *= 2
    if trait(run, "fervent"):
        k *= FERVENT
    return k


def table_over(run):
    """After a hand is settled: is this table done? (the toll won, or no hands left)"""
    return run["won"] >= toll(run) or run["hands_left"] <= 0


def next_hand(run):
    """On from a settled hand: another hand, or the table's end."""
    if run["stage"] != "settled":
        return False
    run["hands"], run["dealer"], run["hidden"] = [], [], []
    if table_over(run):
        leave_table(run)
    else:
        run["stage"] = "bet"
        if run["purse"] < min_bet(run["floor"]):
            lose(run, "broke")
    return True


def leave_table(run):
    """The table's end: the toll won (a bonus, Dread eases) or missed (Dread rises; a
    Warden takes their toll from your purse). Then on to the next table."""
    ch = chamber(run)
    made = run["won"] >= toll(run)
    run["said"] = []
    if made:
        bonus = int(round(max_bet(run["floor"]) * (BONUS[ch] + (CUP_BONUS if has(run, "beggars_cup") else 0))))
        run["purse"] += bonus
        add_dread(run, (DREAD_SPARE - (ROSARY_SPARE if has(run, "tooth_rosary") else 0)) * run["hands_left"])
        if ch == "warden":
            add_dread(run, DREAD_WARDEN_BEATEN)
        earn_toll(run, ch)
        run["cleared"] = {"made": True, "chamber": ch, "bonus": bonus, "won": run["won"], "taken": 0}
    else:
        add_dread(run, DREAD_MISSED[ch])
        taken = min(run["purse"], toll(run)) if ch == "warden" else 0
        run["purse"] -= taken
        run["cleared"] = {"made": False, "chamber": ch, "bonus": 0, "won": run["won"], "taken": taken}
    beat_lightless = made and warden(run) == "lightless" and not run["won_game"]
    run["omen"], run["rotten"] = None, []
    if dread_full(run):
        return
    run["after_warden"] = ch == "warden"
    if run["room"] == len(CHAMBERS) - 1:
        run["room"] = 0
        run["floor"] += 1
        reached(run)
    else:
        run["room"] += 1
    if beat_lightless:      # the bottom of the dark: home a winner, or on into the Deep
        earn(run, "bottom")
        run["won_game"] = True
        run["stage"] = "won"
        return
    open_shop(run)          # the Peddler after every table; a light purse is judged as you leave


def lose(run, why):
    run["stage"] = "lost"
    run["why"] = why


def bring_up_to_date(run):
    """A save from an older Wickjack gets the fields it lacks."""
    for k, v in (("relics", []), ("rites", []), ("shop", None), ("after_warden", False), ("mirror", False),
                 ("omen", None), ("rotten", []), ("traits", []), ("broke", None), ("breaks", 0), ("won_game", False),
                 ("pilgrim", "lamplighter"), ("earned", []), ("rites_used", 0), ("table_blackjacks", 0),
                 ("table_losses", 0)):
        run.setdefault(k, v)
    if "greater" not in run:
        greater = [k for k, _, _ in GREATER]
        random.Random(f"wickjack:{run['seed']}:greater").shuffle(greater)
        run["greater"] = greater
    return run
