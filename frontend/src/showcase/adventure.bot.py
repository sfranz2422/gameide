# A bot that plays Duskbell through the game's own rules, for adventure.test.ts (it's
# run inside the game, so every name here is the game's). In the story it takes the
# quest's way forward, buying and resting as a careful player would; in a fight it
# plays its class sensibly (heal when low; a fighter or cleric closes in and strikes;
# a wizard or rogue keeps its distance and shoots, a rogue from hiding).
FSTATS = {}

def story_pick(h, opts):
    s = h["scene"]
    keyed = {c["words"]: i for i, c, ok in opts if ok}
    def first(*words):
        for w in words:
            for k, i in keyed.items():
                if k.startswith(w):
                    return i
        return None
    prefs = {
        "start": ["Stop and look"], "road_saw": ["Into"], "road_nothing": ["Into"],
        "inn_arrive": ['"What is'], "inn_bell": ['"Someone'], "inn_ask": ['"Show'],
        "cellar_top": ["Listen"], "cellar_heard": ["Go down"], "cellar": ["Fight"],
        "cellar_won": ["Look closer"], "cellar_clue": ["Go up"], "cellar_fled": ["Back"],
        "inn_slept": ["Downstairs"], "inn_rumours": ["Back"],
        "wenna_bought": ["Back"], "wenna_tended": ["Back"], "wenna_pray": ["Back"], "wenna_bell": ["Back"],
        "widow_read": ["Wait"], "widow_key": ['"I will'], "widow_shut": ["Leave"],
        "fallen": ["Get up"], "road_out": ["Back"],
        "yard_seen": ["Fight"], "yard_fled": ["Catch"], "yard_crept": ["Into"], "yard_won": ["Into"],
        "chapel_nothing": ["Back"], "chapel_journal": ["Back"], "chapel_rope": ["Back"], "chapel_rope_cold": ["Back"],
        "tower_top": ["Climb"], "tower_fall": ["Pick"],
        "crypt_noisy": ["Ready"], "crypt_spotted": ["Fight"], "crypt_slipped": ["On"], "crypt_fled": ["Catch"],
        "crypt_stair_won": ["On"], "crypt_rested": ["Go on"], "ossuary_seen": ["Fight"], "ossuary_ambush": ["Fight"],
"ossuary_won": ["Go down"], "sexton_calm": ["Cut"], "sexton_angry": ["Fight"],
        "sexton_fled": ["Get"], "sexton_won": ["Climb"], "dawn_after": ['"It'], "chapter_end": ["Back"],
        # chapter two
        "forge_bought": ["Back"], "forge_wizard": ["Back"],
        "weir_hook": ['"I\'ll'], "weir_given": ["Go out"], "weir_mill_back": ["Back out"],
        "weir_tracks": ["Creep" if h["cls"] == "rogue" else "Go at"], "weir_lost": ["Fight"], "weir_frogs": ["Fight"],
        "weir_crept": ["On"], "weir_fled": ["Back out"], "weir_frogs_won": ["On"], "weir_woken": ["Stand"],
        "weir_fight": ["Fight"], "weir_island_fled": ["Catch"], "weir_won": ["Carry"], "weir_home": ["Back"],
        "wood_hook": ['"I\'ll'], "wood_wolves": ["Fight"], "wood_driven": ["On"], "wood_fled": ["Back"],
        "wood_wolves_won": ["On"], "wood_burned": ["Fight"], "wood_spider": ["Fight"], "wood_kiln_fled": ["Catch"],
        "wood_spider_won": ["Follow"], "wood_den_fight": ["Fight"], "wood_peace": ["Back"], "wood_home": ["Back"],
    }
    rested = h["hp"] >= h["max_hp"] * 0.9 and sum(h["slots"]) >= sum(slot_list(h))
    if s == "inn":
        if h["hp"] < h["max_hp"] or any(h["slots"][i] < len(h["slots"]) for i in range(0)):
            r = first("Take a room")
            if r is not None and (h["hp"] < h["max_hp"] * 0.9 or sum(h["slots"]) < sum(slot_list(h))):
                return r
        return first('"About', "Talk to Odile", "Ask Odile" if "inn_rumours" not in h["seen"] else "zzz", "Go out")
    if s == "square" and "bell_quiet" in h["flags"]:
        if not rested:
            return first("The Lantern")
        armour = {"rogue": "studded_leather", "fighter": "splint", "cleric": "splint"}.get(h["cls"])
        if armour and armour not in h["gear"] and h["gold"] >= GEAR[armour]["price"]:
            return first("Tolley")
        if h["gold"] >= 18 and h["items"].get("potion", 0) < 3 and "wenna_two" not in h["flags"]:
            set_flag(h, "wenna_two")
            return first("The Dawn House")
        return first("The notice board")
    if s == "forge":
        return first("Buy", "Back")
    if s == "notices":
        return first('"LOST', '"WOLVES', "Read the note")
    if s == "weir_mill":
        return first("Take the Rowan" if h["cls"] == "wizard" else "Take the Weir", "Go out")
    if s == "weir_path":
        if not rested:
            return first("Back to the mill")
        return first("Follow the dry", "Look for")
    if s == "weir_mill_back":
        return first("Back to the village" if not rested else "Back out")
    if s == "weir_island":
        return first("Wake him" if h["scores"]["cha"] >= 12 else "Strike", "Strike")
    if s in ("wood_edge", "wood_folds"):
        if not rested:
            return first("Back to the folds", "Back to the village")
        return first("Read the signs", "On to", "Back into")
    if s == "wood_signs":
        return first("Show them" if h["scores"]["wis"] >= 12 else "Drive them")
    if s == "wood_kilns":
        return first("Burn", "Go in")
    if s == "wood_den":
        return first("Show it" if h["scores"]["wis"] >= 12 else "Fight")
    if s == "square":
        if "met_widow" not in h["flags"] and "heard_bell" in h["flags"]:
            return first("Mother Crane")
        if h["gold"] >= 8 and h["items"].get("holy_water", 0) < 2 and "wenna_visit" not in h["flags"]:
            return first("The Dawn House")
        if h["hp"] < h["max_hp"] * 0.9 or sum(h["slots"]) < sum(slot_list(h)):
            return first("The Lantern")
        return first("Up the hill", "The Lantern")
    if s == "wenna":
        set_flag(h, "wenna_visit")
        if "bell_quiet" in h["flags"]:
            return first("Buy a Potion" if h["gold"] >= 10 and h["items"].get("potion", 0) < 3 else "zz", "Back")
        return first("Pray", "Buy a flask" if h["gold"] >= 18 else "zz", "Buy a Potion" if h["gold"] >= 10 else "zz", "Back")
    if s == "widow":
        return first("Watch" if h["scores"]["wis"] >= 12 else '"I')
    if s == "yard_gate":
        if "yard_past" in h["flags"]:
            return first("Walk")
        if h["cls"] == "rogue":
            return first("Keep low")
        return first("Fight")
    if s == "chapel":
        return first("Search", "Study" if h["cls"] == "wizard" else "zz", "Climb" if h["cls"] == "fighter" else "zz", "Go down", "Back")
    if s == "crypt_door":
        return first("Go down", "Unlock", "Pick", "Force")
    if s == "crypt_quiet":
        return first("Slip" if h["cls"] == "rogue" else "Attack")
    if s in ("crypt_niche", "crypt_niche_back"):
        if h["hp"] < h["max_hp"] * 0.8 and h["hit_dice"] > 0:
            return first("Rest")
        return first("Go on", "Gather")
    if s == "crypt_rested":
        return first("Go on", "Back to the niche")
    if s == "ossuary_door":
        return first("Watch")
    if s == "sexton_hall":
        return first("Speak", "Tell", "Draw")
    for w in prefs.get(s, []):
        r = first(w)
        if r is not None:
            return r
    return opts[0][0]


def bot_turn(b, h):
    """One hero turn, played sensibly for the class: heal when low; a fighter or
    cleric closes in and strikes; a wizard or rogue keeps its distance and shoots
    (a rogue from hiding)."""
    u = hero_unit(b)
    ranged = h["cls"] in ("wizard", "rogue")

    def spots(keep_sight):
        ms = moves_for(b)
        ms[(u["x"], u["y"])] = 0
        fs = foes(b)
        def score(sq):
            d = min(max(abs(sq[0] - f["x"]), abs(sq[1] - f["y"])) for f in fs)
            see = any(sight(b, {"x": sq[0], "y": sq[1]}, f) for f in fs)
            # holding holy water, a rogue stays within a throw of the dead
            far = 4 if h["cls"] == "rogue" and h["items"].get("holy_water") and any(MONSTERS[f["kind"]].get("undead") for f in fs) else 7
            return (0 if (see or not keep_sight) else 1, -min(d, far), ms[sq])
        return min(ms, key=score)

    def step_away(keep_sight):
        if not foes(b) or b["moves"] <= 0:
            return
        sq = spots(keep_sight)
        if sq != (u["x"], u["y"]):
            hero_move(b, h, *sq)

    def heal_if_low():
        if u["hp"] > u["max"] * 0.4:
            return False
        if h["cls"] == "fighter" and has(h, "second_wind") and "second_wind" not in h["used"] and b["bonus"]:
            return hero_do(b, h, "second_wind") is None
        if b["action"] and h["cls"] == "cleric" and slot_for(h, 1):
            return hero_cast(b, h, "cure_wounds") is None
        if (b["action"] or (has(h, "fast_hands") and b["bonus"])) and h["items"].get("potion", 0):
            return hero_item(b, h, "potion") is None
        return False

    def act():
        fs = foes(b)
        near = min(fs, key=lambda f: (dist(u, f), f["hp"]))
        weak = min(fs, key=lambda f: (f["hp"], dist(u, f)))
        if u["cond"].get("webbed") and b["action"]:
            return hero_do(b, h, "break_free") is None
        if not b["action"]:             # the second blow of Extra Attack
            return dist(u, near) <= 1 and hero_attack(b, h, near["id"]) is None
        if h["cls"] == "cleric" and slot_for(h, 3) and not b.get("guardians") and \
                sum(f["hp"] for f in fs) > 25 and dist(u, near) <= 4:
            return hero_cast(b, h, "spirit_guardians") is None
        if h["cls"] == "wizard" and slot_for(h, 3) and len(fs) >= 2:
            # a Fireball on the middle of them, if it would miss the wizard
            for f in fs:
                if dist(u, f) > 4 and sum(1 for g in fs if dist(g, f) <= 4) >= 2 and \
                        hero_cast(b, h, "fireball", at=(f["x"], f["y"])) is None:
                    return True
        if h["cls"] == "cleric" and has(h, "turn_undead") and "turn_undead" not in h["used"] and (
                sum(1 for f in fs if MONSTERS[f["kind"]].get("undead") and dist(u, f) <= TURN_RANGE) >= 2):
            return hero_do(b, h, "turn_undead") is None
        hard = lambda f: f["ac"] >= 17 or MONSTERS[f["kind"]].get("steel")
        if h["items"].get("holy_water", 0) and (h["cls"] != "wizard" or hard(near)):
            t = next((f for f in fs if MONSTERS[f["kind"]].get("undead") and f["hp"] > 8 and dist(u, f) <= 4), None)
            if t and hero_item(b, h, "holy_water", t["id"]) is None:
                return True
        if h["cls"] == "wizard":
            close = [f for f in fs if dist(u, f) <= 2]
            if len(close) >= 2 and slot_for(h, 1) and hero_cast(b, h, "burning_hands", at=(close[0]["x"], close[0]["y"])) is None:
                return True
            for spell, t in (("scorching_ray", weak), ("magic_missile", weak), ("fire_bolt", weak), ("ray_of_frost", weak),
                             ("fire_bolt", near), ("ray_of_frost", near)):
                if spell in ("scorching_ray", "magic_missile") and t["hp"] <= 4:
                    continue
                m = MONSTERS[t["kind"]]
                if SPELLS[spell]["type"] in m.get("resist", []) + m.get("immune", []):
                    continue
                if spell == "scorching_ray" and t["ac"] >= 17:      # three rolls at a high AC: darts never miss
                    continue
                if hero_cast(b, h, spell, t["id"]) is None:
                    return True
            return hero_attack(b, h, near["id"]) is None
        if h["cls"] == "cleric":
            if dist(u, near) > 1:
                if near["hp"] > 12 and slot_for(h, 1) and hero_cast(b, h, "guiding_bolt", near["id"]) is None:
                    return True
                if hero_cast(b, h, "sacred_flame", near["id"]) is None:
                    return True
                return False
        if h["cls"] == "rogue":
            if dist(u, near) <= 1:
                return hero_attack(b, h, near["id"]) is None
            t = weak if can_target(b, h, "shortbow", weak)[0] else near
            return hero_attack(b, h, t["id"], "shortbow") is None
        return hero_attack(b, h, near["id"]) is None

    for _ in range(6):
        if b["done"] or not foes(b):
            return
        if heal_if_low():
            continue
        if not can_strike(b, h):
            break
        if ranged:
            adj = [f for f in foes(b) if dist(u, f) <= 1]
            if adj and h["cls"] == "rogue" and has(h, "cunning_action") and b["bonus"]:
                hero_do(b, h, "disengage")
                step_away(True)
            elif len(adj) == 1 and u["hp"] > u["max"] * 0.5:
                step_away(True)
            if not any(sight(b, u, f) for f in foes(b)) and b["moves"] > 0:
                ms = moves_for(b)
                near = min(foes(b), key=lambda f: dist(u, f))
                seen = [q for q in ms if sight(b, {"x": q[0], "y": q[1]}, near)]
                pool = seen or list(ms)
                if pool:
                    q = min(pool, key=lambda q: (-min(max(abs(q[0] - near["x"]), abs(q[1] - near["y"])), 5) if seen else max(abs(q[0] - near["x"]), abs(q[1] - near["y"])), ms[q]))
                    hero_move(b, h, *q)
            if h["cls"] == "rogue" and not u["cond"].get("hidden") and can_hide(b, h):
                if has(h, "cunning_action") and b["bonus"]:
                    hero_do(b, h, "hide")
            if act():
                continue
            step_away(True)
            if act():
                continue
            break
        else:
            if act():
                continue
            fs = foes(b)
            near = min(fs, key=lambda f: dist(u, f))
            ms = moves_for(b)
            if ms:
                sq = min(ms, key=lambda q: (max(abs(q[0] - near["x"]), abs(q[1] - near["y"])), ms[q]))
                if max(abs(sq[0] - near["x"]), abs(sq[1] - near["y"])) < dist(u, near):
                    hero_move(b, h, *sq)
                    continue
            if h["cls"] == "cleric" and hero_cast(b, h, "sacred_flame", near["id"]) is None:
                continue
            break
    if ranged and not b["done"] and foes(b):
        step_away(True)
        if h["cls"] == "rogue" and not u["cond"].get("hidden") and can_hide(b, h) and b["bonus"] and has(h, "cunning_action"):
            hero_do(b, h, "hide")
    if not b["done"] and b["action"] and h["cls"] == "rogue" and not u["cond"].get("hidden") and can_hide(b, h):
        hero_do(b, h, "hide")


def play_fight(h):
    b = h["battle"]
    for _ in range(80):
        if b["done"]:
            break
        bot_turn(b, h)
        end_turn(b, h)
        b["events"] = []
    if not b["done"]:
        b["done"] = "fled"
    return b["done"]


def play_story(cls, seed, until="chapter_end", h=None):
    """Play from a new hero (or `h`) until the scene `until`: chapter_end is the end of
    chapter one, chapter_two_end of two."""
    h = h or new_hero(cls, NAMES[cls][0], seed)
    out = {"falls": 0, "done": False, "fights": 0}
    for step in range(1200):
        if h["battle"]:
            out["fights"] += 1
            k = h["battle"]["fight"]
            r = play_fight(h)
            FSTATS.setdefault(k, []).append(r)
            if r == "lost":
                out["falls"] += 1
            to, notes = finish_battle(h)
            enter(h, to)
            continue
        if h["scene"] == until:
            out["done"] = True
            break
        opts = choices(h)
        i = story_pick(h, opts)
        if i is None:
            raise Exception(f"bot has no pick at {h['scene']}: {[c['words'] for _, c, _ in opts]}")
        r = choose(h, i)
        if r["kind"] == "no":
            raise Exception(f"{h['scene']}: {r}")
    out["level"] = h["level"]
    out["renown"] = renown()
    out["scene"] = h["scene"]
    out["hero"] = h
    return out
