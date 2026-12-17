# script: awards
# The awards (AWARDS in the rules) are read from a case as it's solved, never counted along the
# way: what the case's dict says it did (its seen marks, knots untied, wrongs, retries) is the
# whole of it, so a case saved halfway and finished later earns the same. Kept across games in
# the save "awards" by finish_case.


def awards_for(cs, solved):
    """The award keys this solved case earns; `solved` is every case solved, this one included."""
    c = case_of(cs)
    seen = set(cs["seen"])
    out = []
    if cs["case"] in [a[0] for a in AWARDS]:
        out.append(cs["case"])                      # each case has an award of its own name
    if cs["wrongs"] == 0:
        out.append("spotless")
    looks = [f"look:{pk}:{n}" for pk, p in c["places"].items() for n in range(len(p["looks"]))]
    if looks and all(m in seen for m in looks):
        out.append("eye")
    knotted = [(f"talk:{pk}:{n}", t["knots"]) for pk, p in c["places"].items()
               for n, t in enumerate(p["talks"]) if t.get("knots")]
    if knotted and all(cs["untied"].get(m, 0) >= k for m, k in knotted):
        out.append("ear")
    if c.get("deductions") and all(made for n, d, made in deductions(cs)):
        out.append("links")
    pressed = [s[1] for beats in c["labels"].values() for b in beats if b[0] == "testimony" for s in b[3]]
    if pressed and all(f"press:{p}" in seen for p in pressed):
        out.append("press")
    if cs.get("retries", 0) > 0:
        out.append("comeback")
    if all(e in cs["evidence"] for e in c["evidence"]):
        out.append("record")
    if all(k in solved for k in CASE_ORDER):
        out.append("all")
    return out


def awards_kept():
    return [k for k in save_get("awards", []) if any(a[0] == k for a in AWARDS)]


def keep_awards(cs, solved):
    """Every award this case earns that isn't kept yet: kept, and each told once. The new keys."""
    kept = awards_kept()
    new = [k for k in awards_for(cs, solved) if k not in kept]
    if new:
        save_set("awards", kept + new)
        for k in new:
            toast(f"Award: {award_named(k)}!", 260)
    return new


def award_named(key):
    return next(a[1] for a in AWARDS if a[0] == key)
