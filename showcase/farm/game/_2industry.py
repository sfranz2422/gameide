# script: industry
# Industry, smog, decorations and upgrades (the teacher's ask, 2026-12-04). Like the farm
# script, nothing here draws: the objects call these, so a tap, the keys and the tests'
# bots all play by the same rules.
#
# In the farm dict:
#   decor     [{"kind", "gx", "gy"}]              decorations, a tile each
#   a factory, an animal home or a town building may have "lvl" (1 when it hasn't:
#   every building from before upgrades is level 1, with nothing to bring up to date)


# ---- upgrades: ("mills" | "homes" | "town", index) names a building

def lvl(b):
    return b.get("lvl", 1)


def upgradable(b):
    """Factories, animal homes, houses and the town's buildings; never the dock or the
    mine, which came with their land."""
    k = b["kind"]
    return k in FACTORIES or k in HOMES or k in HOUSES or k in COMMUNITY


def base_cost(kind):
    """What a kind of building cost to build first (a house: the first of its kind)."""
    return (FACTORIES.get(kind) or HOMES.get(kind) or HOUSES.get(kind) or COMMUNITY[kind])["cost"]


def upgrade_coins(b):
    return round(base_cost(b["kind"]) * UPGRADE_COINS[lvl(b) - 1])


def upgrade_needs(b):
    """The materials the next level takes: {thing: n}."""
    return dict(UPGRADE_NEEDS[lvl(b) - 1])


def stock(f, k):
    """How many of something: tools and materials are in the kit, everything else in the barn."""
    return f["kit"].get(k, 0) if k in KIT else f["barn"].get(k, 0)


def take(f, k, n):
    store = f["kit"] if k in KIT else f["barn"]
    store[k] -= n
    if not store[k] and store is f["barn"]:
        del store[k]


def upgrade_why(f, b):
    """Why a building can't go up a level now ('most', 'coins', 'short'), or ''."""
    if not upgradable(b) or lvl(b) >= UPGRADE_MOST:
        return "most"
    if f["coins"] < upgrade_coins(b):
        return "coins"
    if any(stock(f, k) < n for k, n in upgrade_needs(b).items()):
        return "short"
    return ""


def upgrade(f, ref):
    """Up a level: 'upgraded' and the levels its XP brought, or why not (upgrade_why)."""
    b = f[ref[0]][ref[1]]
    why = upgrade_why(f, b)
    if why:
        return why, []
    f["coins"] -= upgrade_coins(b)
    for k, n in upgrade_needs(b).items():
        take(f, k, n)
    xp = UPGRADE_XP[lvl(b) - 1]
    b["lvl"] = lvl(b) + 1
    if b["kind"] in HOMES:
        b["animals"].append(None)               # one more animal, hungry
    tally(f, "upgrades")
    return "upgraded", add_xp(f, xp)


def upgrade_words(b):
    """What the next level does, in words."""
    k = b["kind"]
    if k in FACTORIES:
        return (f"Works {round((1 - FACTORY_FASTER) * 100)}% faster, holds one more in its queue, "
                f"and makes {round(FACTORY_CLEANER * 100)}% less smog.")
    if k in HOMES:
        return f"Room for one more {HOMES[k]['animal']}."
    if k in HOUSES:
        return f"{round(UPGRADE_RENT * 100)}% more rent: {rent_of(b, 1)} coins instead of {rent_of(b)}."
    return f"Room in town for {room_of(b, 1) - room_of(b)} more people."


# ---- what a level does

def queue_size(m):
    """How many a factory holds in its queue: one more each level."""
    return FACTORY_QUEUE + lvl(m) - 1


def make_time(m, recipe):
    """How long a factory takes to make something, faster each level (whole seconds)."""
    return round(recipe["time"] * FACTORY_FASTER ** (lvl(m) - 1))


def rent_of(b, more=0):
    """A house's rent at its level (or `more` levels up), before any smog."""
    return round(HOUSES[b["kind"]]["rent"] * (1 + UPGRADE_RENT * (lvl(b) - 1 + more)))


def room_of(b, more=0):
    """The room a town building makes at its level (or `more` levels up)."""
    return round(COMMUNITY[b["kind"]]["room"] * (1 + UPGRADE_ROOM * (lvl(b) - 1 + more)))


# ---- smog

def smog_made(f):
    """What every factory at work puts in the air (less for an upgraded one)."""
    return sum(SMOG.get(m["kind"], SMOG_DEFAULT) * (1 - FACTORY_CLEANER * (lvl(m) - 1))
               for m in f["mills"] if m["kind"] in FACTORIES and working(m))


def clean_air(f):
    """What trees, parks and decorations take back out of it."""
    return (CLEAN_TREE * len(f["trees"])
            + sum(CLEAN_AIR.get(b["kind"], 0) for b in f["town"])
            + sum(DECORATIONS[d["kind"]]["clean"] for d in f["decor"]))


def smog_now(f):
    """How thick the smog is: 0 (clear) to 1."""
    return max(0.0, min(1.0, (smog_made(f) - clean_air(f)) / SMOG_FULL))


def smog_words(f):
    s = smog_now(f)
    return "clean" if s <= 0 else ("a little hazy" if s < 0.3 else ("smoggy" if s < 0.7 else "thick with smog"))


def smog_rent_cut(f):
    """The share thick smog takes off rent (0 to SMOG_RENT)."""
    return SMOG_RENT * smog_now(f)


# ---- decorations

def decor_cost(f, kind):
    return DECORATIONS[kind]["cost"] + DECORATIONS[kind]["step"] * sum(1 for d in f["decor"] if d["kind"] == kind)


def buy_decor(f, kind, gx, gy):
    """'placed' and the levels its XP brought, or why not: 'level', 'coins', 'taken'."""
    info = DECORATIONS[kind]
    if f["level"] < info["level"]:
        return "level", []
    if f["coins"] < decor_cost(f, kind):
        return "coins", []
    if not can_place(f, gx, gy):
        return "taken", []
    f["coins"] -= decor_cost(f, kind)
    f["decor"].append({"kind": kind, "gx": gx, "gy": gy})
    return "placed", add_xp(f, info["xp"])


def decor_at(f, gx, gy):
    return next((i for i, d in enumerate(f["decor"]) if (d["gx"], d["gy"]) == (gx, gy)), None)
