#!/usr/bin/env python3
"""
Checks Thin Air's lists and prompts, run by the build (which refuses on any problem):
an answer said twice in one list, or one way of saying it that means two answers; a
prompt with too few answers to make tiers mean anything (FEWEST_ANSWERS), or naming a
tag no answer has; and that the days can be dealt. Prints each prompt's answer count
and a few tiers with -v.

    python3 showcase/thinair/check_lists.py [-v]
"""
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent


def load():
    g = {"global_vars": SimpleNamespace(today=None)}
    for f in sorted((HERE / "game").glob("_*.py")):
        exec(compile(f.read_text(), str(f), "exec"), g)
    return g


def problems(g):
    out = []
    for key, lst in g["LISTS"].items():
        seen = {}
        names = set()
        for e in g["entries"](key):
            if e["name"].lower() in names:
                out.append(f"{key}: {e['name']} is in the list twice")
            names.add(e["name"].lower())
            if not e["keys"]:
                out.append(f"{key}: {e['name']!r} has no letters to match")
            for k in e["keys"]:
                if k in seen and seen[k] != e["name"]:
                    out.append(f"{key}: '{k}' could mean {seen[k]} or {e['name']}")
                seen[k] = e["name"]
    tags = {key: set().union(*(e["tags"] for e in g["entries"](key))) for key in g["LISTS"]}
    ids = set()
    for p in g["all_prompts"]():
        if p["id"] in ids:
            out.append(f"{p['id']}: asked twice")
        ids.add(p["id"])
        if p["key"] not in g["LISTS"]:
            out.append(f"{p['id']}: no list called {p['key']}")
            continue
        for word in p["filt"].split():
            for alt in word.split("|"):
                bare = alt.lstrip("!")
                if alt[:1] not in "^~_" and bare not in tags[p["key"]]:
                    out.append(f"{p['id']}: no answer in {p['key']} has the tag {bare}")
        n = len(g["answers"](p))
        if n < g["FEWEST_ANSWERS"]:
            out.append(f"{p['id']} ({p['words']}): only {n} answers")
    days = g["_cycle"](0)
    if len(days) < 15:
        out.append(f"only {len(days)} days before prompts come round again")
    for d in days:
        if len({g['prompt_by_id'](i)['key'] for i in d}) != len(d):
            out.append(f"a day asks two from one list: {d}")
    return out


def main():
    g = load()
    bad = problems(g)
    if "-v" in sys.argv:
        for p in g["all_prompts"]():
            got = g["answers"](p)
            print(f"  {len(got):4d}  {p['words']}")
        print(f"  {len(g['all_prompts']())} prompts, {len(g['_cycle'](0))} days a cycle, "
              f"{sum(len(g['entries'](k)) for k in g['LISTS'])} answers in {len(g['LISTS'])} lists")
    for b in bad:
        print("  " + b)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
