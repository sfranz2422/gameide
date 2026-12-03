/**
 * The deck-builder showcase game, Gloomwick, played headless in the real Pyodide:
 * what hand some cards make and what it scores, playing and throwing by clicks and
 * by keys, a chamber won and the path on, a chamber lost, Dread (face-down cards,
 * one fewer held, the candle out), every Warden's curse, saving, the board, questions
 * only between hands, and a bot playing whole descents through the game's own acts.
 * Runs when the game has been built (python3 showcase/gloom/build.py).
 */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const BUILT = resolve(__dirname, "../../../showcase/gloom/out/project.json");
const have = existsSync(BUILT);

async function start(save: Record<string, unknown> = {}) {
  const project = JSON.parse(readFileSync(BUILT, "utf8")) as Project;
  const { def } = buildGame(project, new Map());
  let saved: Record<string, unknown> = save;
  const scores: number[] = [];
  const questionOk: boolean[] = [];
  const { game, error } = await PythonGame.load({ ...def, save } as typeof def, {
    stdout: () => undefined, stderr: () => undefined, warning: () => undefined,
    save: (d) => (saved = d),
    score: (n) => scores.push(n),
    questionOk: (ok) => questionOk.push(ok),
  });
  if (error) throw new Error(`${error.object} ${error.event} line ${error.line}: ${error.message}`);
  step(game, 2);
  return Object.assign(game, { saved: () => saved, scores, project, questionOk });
}
function step(game: PythonGame, n = 1) {
  for (let i = 0; i < n; i++) {
    const e = game.step();
    if (e) throw new Error(`Python error: ${e.object} ${e.event} line ${e.line}: ${e.message}\n${e.traceback}`);
  }
}
const py = <T = never>(g: PythonGame, code: string) => g.evalPython(code) as T;
const room = (g: PythonGame) => py<string>(g, "room_name()");
function press(g: PythonGame, key: string) {
  g.engine.input.keyDown(KEY_CODE.get(key)!);
  step(g);
  g.engine.input.keyUp(KEY_CODE.get(key)!);
  step(g);
}
function click(g: PythonGame, x: number, y: number) {
  g.engine.input.mouseMove(x, y);
  step(g);
  g.engine.input.mouseDown(0);
  step(g);
  g.engine.input.mouseUp(0);
  step(g);
}
/** Cards as [rank, suit]; ids are suit-major in SUITS order, 2 to Ace. */
const SUITS = ["candles", "bones", "keys", "crows"];
const id = (rank: number, suit: string) => SUITS.indexOf(suit) * 13 + rank - 2;
const cards = (...cs: [number, string][]) => `[${cs.map(([r, s]) => id(r, s)).join(", ")}]`;
const classify = (g: PythonGame, ...cs: [number, string][]) =>
  py<string>(g, `classify([card(run, i) for i in ${cards(...cs)}])[0]`);

/** A new descent, straight into its first chamber, with `hand` (ids) in hand. */
async function table(g: PythonGame, hand?: number[], extra = "") {
  py(g, `global_vars.run = new_run(7)\nrun = global_vars.run\n${extra}\nstart_chamber(run)\nkeep()`);
  if (hand) py(g, `run["hand"] = ${JSON.stringify(hand)}\nrun["pile"] = [i for i in run["pile"] if i not in run["hand"]] + [i for i in range(52) if False]\nrun["hidden"] = []\nsort_hand(run)`);
  py(g, 'room_goto("Table")');
  step(g, 3);
  expect(room(g)).toBe("Table");
  settle(g);
}
/** Until the cards have slid into the hand (a click lands on where a card is now). */
function settle(g: PythonGame) {
  for (let i = 0; i < 120 && !py<boolean>(g, 'all(abs(o.x - o.tx) < 1 and o.delay == 0 for o in instances("Card") if o.in_hand)'); i++) step(g);
}
/** Click the cards with these ids in the hand (they must be face up or down, it doesn't matter). */
function pickByClick(g: PythonGame, ids: number[]) {
  for (const i of ids) {
    const [x, y] = py<[number, number]>(g, `[[o.x + 6, o.y + 40] for o in instances("Card") if o.card == ${i} and o.in_hand][0]`);
    click(g, x, y);
  }
}
const button = (g: PythonGame, act: string) =>
  py<[number, number]>(g, `[[b.x + b.wide / 2, b.y + b.high / 2] for b in instances("Button") if b.act == "${act}" and b.shown][0]`);
function waitShow(g: PythonGame) {
  for (let i = 0; i < 600 && py<boolean>(g, "showing()"); i++) step(g);
  step(g, 2);
  settle(g);
}

describe.runIf(have)("Gloomwick", () => {
  it("knows every hand, Aces high and low, and straights and flushes need five cards", async () => {
    const g = await start();
    py(g, "run = new_run(1)");
    expect(classify(g, [14, "crows"])).toBe("high");
    expect(classify(g, [9, "keys"], [9, "bones"], [2, "crows"])).toBe("pair");
    expect(classify(g, [9, "keys"], [9, "bones"], [4, "crows"], [4, "keys"], [13, "candles"])).toBe("two_pair");
    expect(classify(g, [7, "keys"], [7, "bones"], [7, "crows"])).toBe("three");
    expect(classify(g, [5, "keys"], [6, "bones"], [7, "crows"], [8, "keys"], [9, "candles"])).toBe("straight");
    expect(classify(g, [14, "keys"], [2, "bones"], [3, "crows"], [4, "keys"], [5, "candles"])).toBe("straight");
    expect(classify(g, [10, "keys"], [11, "bones"], [12, "crows"], [13, "keys"], [14, "candles"])).toBe("straight");
    expect(classify(g, [13, "keys"], [14, "bones"], [2, "crows"], [3, "keys"], [4, "candles"])).toBe("high");
    expect(classify(g, [2, "keys"], [6, "keys"], [9, "keys"], [11, "keys"], [13, "keys"])).toBe("flush");
    expect(classify(g, [2, "keys"], [6, "keys"], [9, "keys"], [11, "keys"])).toBe("high");
    expect(classify(g, [5, "keys"], [6, "bones"], [7, "crows"], [8, "keys"])).toBe("high");
    expect(classify(g, [3, "keys"], [3, "bones"], [3, "crows"], [8, "keys"], [8, "candles"])).toBe("full_house");
    expect(classify(g, [3, "keys"], [3, "bones"], [3, "crows"], [3, "candles"], [8, "candles"])).toBe("four");
    expect(classify(g, [5, "crows"], [6, "crows"], [7, "crows"], [8, "crows"], [9, "crows"])).toBe("straight_flush");
  });

  it("scores a hand as its Light, plus each scoring card's, times its Flame", async () => {
    const g = await start();
    py(g, "run = new_run(1)\nrun['room'] = 0");
    // a pair of 9s with a King beside it: only the 9s score
    expect(py(g, `r = score_hand(run, ${cards([9, "keys"], [9, "bones"], [13, "crows"])})\n[r["hand"], r["light"], r["flame"], r["total"]]`))
      .toEqual(["pair", 12 + 9 + 9, 2, (12 + 18) * 2]);
    // faces are 10, an Ace 11
    expect(py(g, `r = score_hand(run, ${cards([14, "keys"], [13, "bones"], [12, "crows"], [11, "keys"], [10, "candles"])})\n[r["hand"], r["total"]]`))
      .toEqual(["straight", (34 + 11 + 10 + 10 + 10 + 10) * 4]);
    // the steps are the scoring cards, in the order played: [what, which, Light, Flame, times]
    expect(py(g, `score_hand(run, ${cards([13, "crows"], [9, "keys"], [9, "bones"])})["steps"]`))
      .toEqual([["card", id(9, "keys"), 9, 0, 1], ["card", id(9, "bones"), 9, 0, 1]]);
  });

  it("plays a hand picked by clicking: it scores, is shown, and the hand fills again", async () => {
    const g = await start();
    const hand = [id(9, "keys"), id(9, "bones"), id(2, "crows"), id(4, "candles"), id(6, "keys"), id(11, "bones"), id(13, "crows"), id(3, "keys")];
    await table(g, hand);
    pickByClick(g, [id(9, "keys"), id(9, "bones")]);
    expect(py(g, "sorted(picked())")).toEqual([id(9, "bones"), id(9, "keys")].sort((a, b) => a - b));
    expect(py(g, 'preview()["hand"]')).toBe("pair");
    click(g, ...button(g, "play"));
    expect(py(g, "showing()")).toBe(true);
    expect(py(g, "run_now()['score']")).toBe(60);                 // the rules applied it at once
    expect(py(g, "shown_score()")).toBe(0);                       // the panel counts up to it
    waitShow(g);
    expect(py(g, "shown_score()")).toBe(60);
    expect(py(g, "run_now()['plays']")).toBe(3);
    expect(py(g, "len(run_now()['hand'])")).toBe(8);
    expect(py(g, 'sorted(o.card for o in instances("Card") if o.in_hand) == sorted(run_now()["hand"])')).toBe(true);
    expect((g.saved().run as { score: number }).score).toBe(60);
  });

  it("throws picked cards and draws as many; no more than five, and not without throws left", async () => {
    const g = await start();
    await table(g);
    const hand = py<number[]>(g, "list(run_now()['hand'])");
    pickByClick(g, hand.slice(0, 6));
    expect(py(g, "len(picked())")).toBe(5);                       // a sixth is refused
    press(g, "x");
    expect(py(g, "run_now()['discards']")).toBe(2);
    expect(py(g, "len(run_now()['hand'])")).toBe(8);
    expect(py(g, `[i for i in ${JSON.stringify(hand.slice(0, 5))} if i in run_now()["hand"]]`)).toEqual([]);
    settle(g);
    py(g, "run_now()['discards'] = 0");
    pickByClick(g, [py<number>(g, "run_now()['hand'][0]")]);
    expect(py(g, "len(picked())")).toBe(1);
    press(g, "x");
    expect(py(g, "[len(run_now()['spent']), run_now()['discards']]")).toEqual([5, 0]);
  });

  it("wins a chamber at its target: gold, Dread eased for hands to spare, then the Peddler and on along the path", async () => {
    const g = await start();
    const hand = [id(14, "crows"), id(13, "crows"), id(12, "crows"), id(11, "crows"), id(10, "crows"), id(2, "keys"), id(3, "bones"), id(4, "candles")];
    await table(g, hand, 'run["dread"] = 30');
    pickByClick(g, hand.slice(0, 5));
    click(g, ...button(g, "play"));
    waitShow(g);
    const run = py<{ stage: string; gold: number; dread: number; cleared: { spare: number } }>(g, "run_now()");
    expect(run.stage).toBe("won");
    expect(run.cleared.spare).toBe(3);
    expect(run.gold).toBe(3 + 3);
    expect(run.dread).toBe(30 + 5 - 3 * 3);       // in: +5; three hands to spare: -3 each
    // exactly the target is enough; a point short is not
    expect(py(g, `r = new_run(2)\nstart_chamber(r)\nr["hand"] = ${cards([9, "keys"], [9, "bones"], [2, "crows"])}\nr["score"] = target(r) - 61\nplay(r, r["hand"][:2])\nr["stage"]`)).toBe("table");
    expect(py(g, `r = new_run(2)\nstart_chamber(r)\nr["hand"] = ${cards([9, "keys"], [9, "bones"], [2, "crows"])}\nr["score"] = target(r) - 60\nplay(r, r["hand"][:2])\nr["stage"]`)).toBe("won");
    click(g, ...button(g, "onward"));
    step(g, 2);
    expect(room(g)).toBe("Peddler");
    click(g, ...button(g, "leave"));
    step(g, 2);
    expect(room(g)).toBe("Path");
    expect(py(g, "[run_now()['floor'], chamber(run_now())]")).toEqual([1, "crypt"]);
    click(g, ...button(g, "enter"));
    step(g, 2);
    expect(room(g)).toBe("Table");
    expect(py(g, "[run_now()['score'], run_now()['plays'], len(run_now()['hand'])]")).toEqual([0, 4, 8]);
  });

  it("goes down a floor after the Warden: Dread eases and the board hears the floor", async () => {
    const g = await start();
    expect(g.project.settings.scoreboard).toEqual({ unit: "floor" });
    py(g, "global_vars.run = new_run(3)\nrun = global_vars.run");
    step(g);
    expect(g.scores).toEqual([1]);
    py(g, 'run["room"] = 2\nstart_chamber(run)\nrun["dread"] = 40\nrun["plays"] = 1\nrun["score"] = target(run)\nwin_chamber(run)');
    expect(py(g, "run['dread']")).toBe(40 - 3 - 15);               // a hand to spare, and the Warden beaten
    py(g, "next_chamber(run)");
    step(g);
    expect(py(g, "[run['floor'], run['room'], run['dread']]")).toEqual([2, 0, 22]);
    expect(g.scores).toEqual([1, 2]);
    py(g, "global_vars.run = run\nkeep()");
    step(g);
    expect(g.saved().deepest).toBe(2);
  });

  it("ends the descent when the last hand misses the target, and forgets it", async () => {
    const g = await start();
    await table(g, undefined, "");
    py(g, 'run_now()["plays"] = 1');
    pickByClick(g, [py<number>(g, "run_now()['hand'][-1]")]);
    press(g, "enter");
    waitShow(g);
    expect(room(g)).toBe("End");
    expect(g.saved().run).toBeUndefined();
    expect(py(g, "self_run = [o.run['why'] for o in instances('End')][0]\nself_run")).toBe("target");
    click(g, ...button(g, "new"));
    step(g, 2);
    expect(room(g)).toBe("Pilgrims");
    click(g, ...(py<[number, number]>(g, '[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "pilgrim" and b.arg == "lamplighter"][0]')));
    step(g, 2);
    expect(room(g)).toBe("Path");
    expect(py(g, "[run_now()['floor'], run_now()['dread'], run_now()['stage']]")).toEqual([1, 0, "path"]);
  });

  it("Dread: Fearful turns a card of each draw face down, Haunted two and one fewer held, full with a Scar puts the candle out", async () => {
    const g = await start();
    py(g, 'run = new_run(5)\nrun["dread"] = 50\nstart_chamber(run)');
    expect(py(g, "[len(run['hand']), len(run['hidden'])]")).toEqual([8, 1]);
    py(g, 'run = new_run(5)\nrun["dread"] = 75\nstart_chamber(run)');
    expect(py(g, "[len(run['hand']), len(run['hidden'])]")).toEqual([7, 2]);
    // a face-down card in the picked cards hides what the hand would be
    py(g, 'global_vars.run = run\nglobal_vars.picked = [run["hidden"][0]]');
    expect(py(g, "preview() is None")).toBe(true);
    // the same seed and place, the same cards face down: a reload can't change them
    expect(py(g, 'a = list(run["hidden"])\nrun2 = new_run(5)\nrun2["dread"] = 75\nstart_chamber(run2)\nrun2["hidden"] == a')).toBe(true);
    py(g, 'run["traits"] = ["shaking"]\nadd_dread(run, 20)');
    expect(py(g, "[run['dread'], run['stage'], run['why']]")).toEqual([100, "lost", "dread"]);
  });

  it("every Warden's curse does what it says", async () => {
    const g = await start();
    const warden = (key: string, extra = "") =>
      py(g, `run = new_run(9)\nrun["room"] = 2\nrun["wardens"] = ["${key}"] * 7\n${extra}\nstart_chamber(run)`);
    warden("abbess");
    expect(py(g, `score_hand(run, ${cards([9, "candles"], [9, "bones"])})["light"]`)).toBe(12 + 9);
    warden("mire");
    expect(py(g, `score_hand(run, ${cards([5, "candles"], [5, "bones"])})["light"]`)).toBe(12);
    expect(py(g, `score_hand(run, ${cards([6, "candles"], [6, "bones"])})["light"]`)).toBe(24);
    warden("hound");
    expect(py(g, "len(run['hand'])")).toBe(7);
    warden("bell");
    expect(py(g, "run['plays']")).toBe(3);
    warden("king");
    expect(py(g, "all(i in run['hidden'] for i in run['hand'] if card(run, i)['rank'] in FACES)")).toBe(true);
    expect(py(g, "any(card(run, i)['rank'] in FACES for i in run['hand'])")).toBe(true);
    warden("lantern");
    py(g, "d = run['dread']\nthrow(run, run['hand'][:1])");
    expect(py(g, "run['dread'] - d")).toBe(4);
    warden("choir");
    py(g, `run["hand"] = ${cards([9, "candles"], [9, "bones"], [4, "candles"], [4, "bones"])}\nplay(run, run["hand"][:2])`);
    expect(py(g, `score_hand(run, ${cards([4, "candles"], [4, "bones"])})["total"]`)).toBe(0);
    // a Warden adds more Dread as you face them; the Hall and the Crypt have no curse
    expect(py(g, "run['dread']")).toBe(15);
    py(g, "run = new_run(9)\nstart_chamber(run)");
    expect(py(g, "[curse(run) is None, run['dread']]")).toEqual([true, 5]);
  });

  it("each descent meets every Warden in its own order, the Lightless One on floor 8, then the Greater Wardens", async () => {
    const g = await start();
    const a = py<string[]>(g, "[warden_of(new_run(1), f) for f in range(1, 8)]");
    const b = py<string[]>(g, "[warden_of(new_run(2), f) for f in range(1, 8)]");
    expect(new Set(a).size).toBe(7);
    expect(a).not.toEqual(b);
    expect(py(g, "warden_of(new_run(1), 8)")).toBe("lightless");
    const deep = py<string[]>(g, "[warden_of(new_run(1), f) for f in range(9, 14)]");
    expect(new Set(deep)).toEqual(new Set(["bride", "tithe", "twins", "worm", "saint"]));
    expect(py(g, "warden_of(new_run(1), 14) == warden_of(new_run(1), 9)")).toBe(true);
  });

  it("carries on a saved descent from the title, exactly where it was", async () => {
    const g = await start();
    await table(g);
    pickByClick(g, [py<number>(g, "run_now()['hand'][0]")]);
    press(g, "enter");
    waitShow(g);
    const saved = g.saved();
    const h = py<number[]>(g, "list(run_now()['hand'])");
    const g2 = await start(saved);
    expect(room(g2)).toBe("Title");
    press(g2, "space");                         // Continue is the first button
    step(g2, 2);
    expect(room(g2)).toBe("Table");
    expect(py(g2, "list(run_now()['hand'])")).toEqual(h);
    expect(py(g2, "run_now()['plays']")).toBe(3);
  });

  it("asks questions only between hands, never while one is being scored", async () => {
    const g = await start();
    await table(g);
    expect(g.questionOk.at(-1) ?? true).toBe(true);     // sent only on a change; ready is the default
    pickByClick(g, [py<number>(g, "run_now()['hand'][0]")]);
    g.engine.input.keyDown(KEY_CODE.get("enter")!);
    step(g);
    g.engine.input.keyUp(KEY_CODE.get("enter")!);
    step(g);
    expect(py(g, "showing()")).toBe(true);
    expect(g.questionOk.at(-1)).toBe(false);
    waitShow(g);
    expect(g.questionOk.at(-1)).toBe(true);
  });

  it("plays from the keyboard alone: arrows, Space to pick, Enter to play", async () => {
    const g = await start();
    await table(g);
    press(g, "left");                     // from Play, the keys move onto the cards
    press(g, "space");
    expect(py(g, "len(picked())")).toBe(1);
    press(g, "left");
    press(g, "space");
    expect(py(g, "len(picked())")).toBe(2);
    press(g, "enter");
    expect(py(g, "run_now()['plays']")).toBe(3);
  });

  it("a bot playing its best hand and shopping gets down several floors, through the game's own acts", async () => {
    const g = await start();
    const floors = py<number[]>(g, `
from itertools import combinations
def best(run):
    top = None
    for n in range(1, 6):
        for ids in combinations(run["hand"], n):
            if any(i in run["hidden"] for i in ids) and len(ids) > 1:
                continue
            s = score_hand(run, list(ids))["total"]
            if top is None or s > top[0]:
                top = (s, list(ids))
    return top
def worst(run, n):
    return sorted(run["hand"], key=lambda i: card(run, i)["rank"])[:n]
out = []
for seed in range(1, 9):
    run = new_run(seed)
    global_vars.run = run
    while run["stage"] != "lost" and run["floor"] < 14:
        if run["stage"] == "path":
            do_act("enter")
            continue
        if run["stage"] == "won":
            do_act("onward")
            continue
        if run["stage"] == "shop":
            for slot in ("r0", "r1"):
                if not why_not(run, slot):
                    do_act("buy", slot)
            for slot in ("g0", "g1"):
                w = ware(run, slot)
                if w and w[0] == "tome" and w[1] == most_played(run) and not why_not(run, slot):
                    do_act("buy", slot)
            do_act("leave")
            continue
        if run["stage"] == "camp":
            do_act("camp", "rest" if run["dread"] > 35 else "study")
            continue
        s, ids = best(run)
        if s < target(run) - run["score"] and s * run["plays"] < target(run) - run["score"] and run["discards"] > 0:
            global_vars.picked = worst(run, 3)
            throw_picked()
        else:
            global_vars.picked = ids
            play_picked()
            global_vars.show = None
    out.append(run["floor"])
out`);
    // buying relics and tomes, it usually gets to floor 5-7: deep, not for ever
    const sorted = [...floors].sort((a, b) => a - b);
    expect(sorted[Math.floor(sorted.length / 2)]).toBeGreaterThanOrEqual(4);
    expect(sorted[0]).toBeLessThan(14);                          // 14 is where the test stops it
  }, 180_000);
  it("the Deep gets steeper: past floor 8 each floor grows by more than the last", async () => {
    const g = await start();
    const t = py<number[]>(g, "[target_of(f, 'hall') for f in range(8, 18)]");
    expect(t[1]).toBe(16500);                                    // floor 9 asks what it always did
    const growth = t.slice(1).map((v, i) => v / t[i]!);
    for (let i = 1; i < growth.length; i++) expect(growth[i]).toBeGreaterThan(growth[i - 1]! + 0.3);
    // a near-perfect build scores about 20 million a chamber: floor 17 is past it
    expect(t[9]).toBeGreaterThan(50_000_000);
  });
  // ------------------------------------------------------------------ phase 2

  it("relics: each kind adds what it says, in the order carried", async () => {
    const g = await start();
    const total = (relics: string[], cs: string, extra = "") =>
      py<number>(g, `run = new_run(1)\nstart_chamber(run)\nrun["relics"] = [{"key": k, "n": 0} for k in ${JSON.stringify(relics)}]\n${extra}\nscore_hand(run, ${cs})["total"]`);
    const pair9 = cards([9, "keys"], [9, "bones"]);                  // (12 + 18) × 2 = 60
    expect(total([], pair9)).toBe(60);
    expect(total(["tallow_idol"], pair9)).toBe(30 * 6);
    expect(total(["cracked_skull"], pair9)).toBe(60 * 2);
    expect(total(["jailers_ring"], pair9)).toBe(30 * 5);              // one Key scores
    expect(total(["twin_coffins"], pair9)).toBe(30 * 10);
    expect(total(["twin_coffins"], cards([9, "keys"], [9, "bones"], [9, "crows"], [4, "keys"], [4, "bones"]))).toBe((45 + 27 + 8) * 12);
    expect(total(["three_nails"], pair9)).toBe(60);                   // a pair holds no three
    expect(total(["gilt_mask"], cards([12, "keys"], [12, "bones"]))).toBe((12 + 20 + 50) * 2);
    expect(total(["odd_bones"], pair9)).toBe(30 * 8);
    expect(total(["even_wax"], cards([8, "keys"], [8, "bones"]))).toBe((12 + 16 + 24) * 2);
    expect(total(["blood_chalice"], pair9)).toBe(30 * 3);
    expect(total(["black_mirror"], pair9)).toBe(30 * 6);
    expect(total(["black_mirror"], cards([9, "keys"], [9, "bones"], [2, "crows"], [3, "crows"]))).toBe(60);
    expect(total(["last_rites"], pair9, 'run["plays"] = 1')).toBe(30 * 6);
    expect(total(["last_rites"], pair9)).toBe(60);
    // added, then multiplied, in the order carried
    expect(total(["blood_chalice", "tallow_idol"], pair9)).toBe(30 * 7);
    expect(total(["tallow_idol", "blood_chalice"], pair9)).toBe(30 * 9);
    // within one card, its Flame is added before it's multiplied: a Blooded Crow with the Crow's Eye
    expect(total(["crows_eye"], cards([9, "crows"]), `card(run, ${id(9, "crows")})["mark"] = "blooded"`)).toBe(Math.floor((6 + 9) * (1 + 3) * 1.5));
        // the steps say which relic did what, for the show
    expect(py(g, `run["relics"] = [{"key": "tallow_idol", "n": 0}]\nscore_hand(run, ${pair9})["steps"][-1]`)).toEqual(["relic", "tallow_idol", 0, 4, 1]);
  });

  it("relics: the Hungry Jar grows, and hands, throws, hold, gold and Dread relics change a chamber", async () => {
    const g = await start();
    py(g, `run = new_run(1)\nrun["relics"] = [{"key": "hungry_jar", "n": 0}]\nstart_chamber(run)\nplay(run, run["hand"][:1])\nplay(run, run["hand"][:1])`);
    expect(py(g, 'run["relics"][0]["n"]')).toBe(2);
    py(g, `run = new_run(1)\nrun["relics"] = [{"key": k, "n": 0} for k in ["severed_hand", "grave_spade", "bone_satchel", "saints_ash"]]\nstart_chamber(run)`);
    expect(py(g, '[run["plays"], run["discards"], len(run["hand"]), run["dread"]]')).toEqual([5, 4, 9, 2]);
    // gold: the Beggar's Cup, and 1 for each 5 held (at most 5)
    py(g, `run = new_run(1)\nrun["relics"] = [{"key": "beggars_cup", "n": 0}, {"key": "tooth_rosary", "n": 0}]\nstart_chamber(run)\nrun["gold"] = 13\nrun["dread"] = 50\nrun["score"] = target(run)\nwin_chamber(run)`);
    expect(py(g, 'run["cleared"]')).toEqual({ gold: 3 + 4 + 3 + 2, spare: 4, interest: 2, dread: -6 * 4 });
    py(g, 'run = new_run(1)\nstart_chamber(run)\nrun["gold"] = 90\nrun["score"] = target(run)\nwin_chamber(run)');
    expect(py(g, 'run["cleared"]["interest"]')).toBe(5);
  });

  it("the Peddler: wares from the seed, buying, no room, too dear, a fresh stock, selling, tomes level a hand", async () => {
    const g = await start();
    py(g, 'run = new_run(4)\nstart_chamber(run)\nrun["stage"] = "won"\nopen_shop(run)');
    const stock = py<unknown>(g, 'run["shop"]');
    expect(py(g, 'run2 = new_run(4)\nstart_chamber(run2)\nrun2["stage"] = "won"\nopen_shop(run2)\nrun2["shop"] == run["shop"]')).toBe(true);
    expect(py(g, 'len(run["shop"]["relics"]), len(run["shop"]["goods"])')).toEqual([2, 2]);
    expect(py(g, 'why_not(run, "r0")')).toBe("Not enough gold");
    py(g, 'run["gold"] = 30\nk = run["shop"]["relics"][0]\nbuy(run, "r0")');
    expect(py(g, '[relic_keys(run) == [k], run["gold"] == 30 - RELIC_INFO[k][2], why_not(run, "r0")]')).toEqual([true, true, "Sold"]);
    py(g, 'run["relics"] = [{"key": x, "n": 0} for x in ["tallow_idol", "cracked_skull", "gilt_mask", "odd_bones", "even_wax"]]\nrun["shop"]["relics"][1] = "blood_chalice"');
    expect(py(g, 'why_not(run, "r1")')).toBe("No room: sell a relic");
    py(g, 'g0 = run["gold"]\nsell(run, 0)');
    expect(py(g, '[run["gold"] - g0, len(run["relics"]), why_not(run, "r1")]')).toEqual([2, 4, ""]);
    // a fresh stock costs 2, then 3; it differs, and never offers a relic you carry
    py(g, 'run["gold"] = 10\nreroll(run)\nreroll(run)');
    expect(py(g, '[run["gold"], run["shop"]["rerolls"]]')).toEqual([5, 2]);
    expect(py(g, 'any(k in relic_keys(run) for k in run["shop"]["relics"])')).toBe(false);
    expect(py(g, 'run["shop"] != ' + JSON.stringify(stock).replace(/null/g, "None").replace(/true/g, "True"))).toBe(true);
    // a tome raises its hand a level: Pair 2 is 27 Light and 3 Flame
    py(g, 'run["shop"]["goods"][0] = ["tome", "pair"]\nrun["gold"] = 10\nbuy(run, "g0")');
    expect(py(g, `[level_of(run, "pair"), hand_at(run, "pair")]`)).toEqual([2, [27, 3]]);
    // rites wait in their two slots; a third has no room
    py(g, 'run["rites"] = ["gilding", "waxing"]\nrun["shop"]["goods"][1] = ["rite", "alms"]');
    expect(py(g, 'why_not(run, "g1")')).toBe("No room for another rite");
  });

  it("buys at the Peddler by clicking, then leaves; after a Warden, the camp, then down a floor", async () => {
    const g = await start();
    py(g, 'global_vars.run = new_run(6)\nrun = global_vars.run\nrun["room"] = 2\nstart_chamber(run)\nrun["score"] = target(run)\nwin_chamber(run)\nrun["gold"] = 40\ndo_act("onward")');
    step(g, 3);
    expect(room(g)).toBe("Peddler");
    const k = py<string>(g, 'run_now()["shop"]["relics"][1]');
    click(g, ...button(g, "buy").map((v, i) => (i === 0 ? v : v)) as [number, number]);   // the first Buy is r0
    const [bx, by] = py<[number, number]>(g, '[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "buy" and b.arg == "r1"][0]');
    click(g, bx, by);
    expect(py<string[]>(g, "relic_keys(run_now())")).toContain(k);
    expect(py(g, "len(run_now()['relics'])")).toBe(2);
    expect((g.saved().run as { relics: unknown[] }).relics.length).toBe(2);
    click(g, ...button(g, "leave"));
    step(g, 2);
    expect(room(g)).toBe("Camp");
    expect(py(g, "run_now()['floor']")).toBe(1);
    py(g, 'run_now()["played_kinds"] = {"pair": 3, "flush": 1}\nrun_now()["dread"] = 40');
    const [cx, cy] = py<[number, number]>(g, '[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "camp" and b.arg == "study"][0]');
    click(g, cx, cy);
    step(g, 2);
    expect(room(g)).toBe("Path");
    expect(py(g, '[run_now()["floor"], run_now()["room"], level_of(run_now(), "pair"), run_now()["dread"]]')).toEqual([2, 0, 2, 40]);
    // the other two: rest eases Dread by 25, searching finds 8 gold
    py(g, 'r = new_run(1)\nr["stage"] = "camp"\nr["dread"] = 40\nmake_camp(r, "rest")');
    expect(py(g, 'r["dread"]')).toBe(15);
    py(g, 'r = new_run(1)\nr["stage"] = "camp"\nmake_camp(r, "scavenge")');
    expect(py(g, 'r["gold"]')).toBe(8);
  });

  it("rites: marks, burning, mirroring, raising, Candlemass and Alms, used on picked cards by clicking", async () => {
    const g = await start();
    const hand = [id(9, "keys"), id(9, "bones"), id(2, "crows"), id(4, "candles"), id(6, "keys"), id(11, "bones"), id(13, "crows"), id(3, "keys")];
    await table(g, hand, 'run["rites"] = ["gilding", "burning"]');
    // nothing picked: the rite can't be used
    expect(py(g, '[b.off for b in instances("Button") if b.act == "rite" and b.arg == 0][0]')).toBe(true);
    pickByClick(g, [id(9, "keys")]);
    step(g);
    click(g, ...(py<[number, number]>(g, '[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "rite" and b.arg == 0][0]')));
    expect(py(g, `card(run_now(), ${id(9, "keys")})["mark"]`)).toBe("gilded");
    expect(py(g, 'run_now()["rites"]')).toEqual(["burning"]);
    // a Gilded card adds 20 Light when it scores
    expect(py(g, `score_hand(run_now(), ${cards([9, "keys"], [9, "bones"])})["total"]`)).toBe((30 + 20) * 2);
    // burning: gone from the hand and from every later shuffle
    settle(g);
    pickByClick(g, [id(2, "crows")]);
    step(g);
    click(g, ...(py<[number, number]>(g, '[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "rite" and b.arg == 0][0]')));
    expect(py(g, `[${id(2, "crows")} in run_now()["hand"], len(run_now()["hand"])]`)).toEqual([false, 8]);
    expect(py(g, `r = run_now()\nr["room"] = 1\nstart_chamber(r)\n[${id(2, "crows")} in r["pile"] + r["hand"], len(r["pile"]) + len(r["hand"])]`)).toEqual([false, 51]);
    // the rest, by the rules
    py(g, `r = new_run(3)\nstart_chamber(r)\nr["hand"] = ${cards([5, "keys"], [12, "crows"], [14, "bones"], [7, "candles"])}\nr["rites"] = ["mirroring", "raising", "waxing", "blooding"]`);
    py(g, `use_rite(r, 0, ${cards([5, "keys"], [12, "crows"])})`);
    expect(py(g, `[card(r, ${id(5, "keys")})["rank"], card(r, ${id(5, "keys")})["suit"]]`)).toEqual([12, "crows"]);
    py(g, `use_rite(r, 0, ${cards([14, "bones"], [7, "candles"])})`);
    expect(py(g, `[card(r, ${id(14, "bones")})["rank"], card(r, ${id(7, "candles")})["rank"]]`)).toEqual([14, 8]);
    py(g, `use_rite(r, 0, ${cards([14, "bones"])})\nuse_rite(r, 0, ${cards([7, "candles"])})`);
    expect(py(g, `score_hand(r, ${cards([14, "bones"])})["total"]`)).toBe((6 + 11) * 5);
    expect(py(g, `score_hand(r, ${cards([7, "candles"])})["total"]`)).toBe(Math.floor((6 + 8) * 1.5));
    // two copies of one card make Five of a Kind possible
    expect(py(g, `[r["rites"], classify([card(r, ${id(5, "keys")}), card(r, ${id(12, "crows")})])[0]]`)).toEqual([[], "pair"]);
    py(g, 'r = new_run(3)\nr["stage"] = "shop"\nr["dread"] = 40\nr["gold"] = 9\nr["rites"] = ["candlemass", "alms", "gilding"]\nuse_rite(r, 0, [])\nuse_rite(r, 0, [])');
    expect(py(g, '[r["dread"], r["gold"], r["rites"], use_rite(r, 0, [])]')).toEqual([25, 18, ["gilding"], false]);
  });

  it("shows a relic's part as a hand is scored, and its words on the shelf", async () => {
    const g = await start();
    const hand = [id(9, "keys"), id(9, "bones"), id(2, "crows"), id(4, "candles"), id(6, "keys"), id(11, "bones"), id(13, "crows"), id(3, "keys")];
    await table(g, hand, 'run["relics"] = [{"key": "tallow_idol", "n": 0}]');
    pickByClick(g, [id(9, "keys"), id(9, "bones")]);
    press(g, "enter");
    expect(py(g, '[st[0] for st in global_vars.show["result"]["steps"]]')).toEqual(["card", "card", "relic"]);
    for (let i = 0; i < 60; i++) step(g);
    expect(py(g, "shown_sum()")).toEqual([30, 6]);
    expect(py(g, "step_words(0, 4, 1)")).toBe("+4 Flame");
    expect(py(g, "step_words(20, 0, 1.5)")).toBe("+20  ×1.5");
    waitShow(g);
    expect(py(g, "run_now()['score']")).toBe(180);
    expect(py(g, "relic_under(run_now(), SHELF_X + 10, SHELF_Y + 10)")).toBe("tallow_idol");
  });

  it("carries on a saved descent at the Peddler or the camp", async () => {
    const g = await start();
    py(g, 'global_vars.run = new_run(8)\nrun = global_vars.run\nstart_chamber(run)\nrun["score"] = target(run)\nwin_chamber(run)\nopen_shop(run)\nkeep()');
    step(g);
    const g2 = await start(g.saved());
    press(g2, "space");
    step(g2, 2);
    expect(room(g2)).toBe("Peddler");
    expect(py(g2, 'run_now()["shop"]')).toEqual(py(g, 'run["shop"]'));
    py(g, 'run["room"] = 2\nrun["stage"] = "camp"\nrun["shop"] = None\nkeep()');
    step(g);
    const g3 = await start(g.saved());
    press(g3, "space");
    step(g3, 2);
    expect(room(g3)).toBe("Camp");
  });
  // ------------------------------------------------------------------ phase 3

  it("omens: none while Steady, more as Dread grows, from the seed, shown on the path", async () => {
    const g = await start();
    const count = (dread: number) => py<number>(g, `n = 0
for seed in range(200):
    r = new_run(seed)
    r["dread"] = ${dread}
    n += omen_ahead(r) is not None
n`);
    expect(count(0)).toBe(0);
    const [uneasy, haunted] = [count(30), count(80)];
    expect(uneasy).toBeGreaterThan(40);
    expect(haunted).toBeGreaterThan(uneasy + 40);
    expect(py(g, 'ws = []\nfor seed in range(60):\n    r = new_run(seed)\n    r["dread"] = 80\n    r["room"] = 2\n    ws.append(omen_ahead(r))\nws.count(None)')).toBe(60);    // never on a Warden
    expect(py(g, 'r = new_run(5)\nr["dread"] = 80\n[omen_ahead(r) == omen_ahead(r)]')).toEqual([true]);
    // decided as the path reaches a chamber
    py(g, 'r = new_run(1)\nr["dread"] = 80\nstart_chamber(r)\nr["stage"] = "won"\nr["dread"] = 80\nnext_chamber(r)');
    expect(py(g, 'r["omen"] == omen_ahead(r)')).toBe(true);
  });

  it("omens: each does what it says", async () => {
    const g = await start();
    const enter = (omen: string, extra = "") => py(g, `r = new_run(2)\nr["omen"] = "${omen}"\n${extra}\nstart_chamber(r)`);
    enter("draught");
    expect(py(g, 'r["discards"]')).toBe(2);
    enter("shadows", 'r["dread"] = 40');
    expect(py(g, 'len(r["hidden"])')).toBe(1);
    enter("rats");
    expect(py(g, 'len(r["pile"]) + len(r["hand"])')).toBe(42);
    enter("rot");
    expect(py(g, 'sum(1 for c in r["deck"] if c.get("mark") == "rotten")')).toBe(2);
    // a Rotten card gives no Light and takes a Flame: a pair of 9s, one rotten, is (12 + 9) × 1
    expect(py(g, `for c in r["deck"]: c["mark"] = None\ncard(r, ${id(9, "keys")})["mark"] = "rotten"\nscore_hand(r, ${cards([9, "keys"], [9, "bones"])})["total"]`)).toBe(21);
    enter("silence", 'r["relics"] = [{"key": "tallow_idol", "n": 0}, {"key": "cracked_skull", "n": 0}]');
    expect(py(g, `score_hand(r, ${cards([9, "keys"], [9, "bones"])})["total"]`)).toBe(60 * 2);
    enter("gutter");
    expect(py(g, `score_hand(r, ${cards([9, "keys"], [9, "bones"])})["total"]`)).toBe(30);
    // an omen never follows you into the Warden's chamber
    py(g, 'r = new_run(2)\nr["omen"] = "gutter"\nr["room"] = 2\nstart_chamber(r)');
    expect(py(g, `score_hand(r, ${cards([9, "keys"], [9, "bones"])})["total"]`)).toBe(60);
  });

  it("breaking: full Dread leaves a Scar or Resolve, from the seed; each does what it says", async () => {
    const g = await start();
    const kinds = py<string[]>(g, `out = []
for seed in range(40):
    r = new_run(seed)
    start_chamber(r)
    add_dread(r, 200)
    out.append(r["notice"]["kind"] + ":" + str(r["dread"]))
out`);
    expect(new Set(kinds)).toEqual(new Set(["scar:60", "resolve:40"]));
    expect(kinds.filter((k) => k.startsWith("scar")).length).toBeGreaterThan(20);
    // the same seed breaks the same way
    expect(py(g, 'a = new_run(7)\nstart_chamber(a)\nadd_dread(a, 200)\nb = new_run(7)\nstart_chamber(b)\nadd_dread(b, 200)\na["traits"] == b["traits"]')).toBe(true);
    const with_ = (t: string, code: string) => py(g, `r = new_run(3)\nr["traits"] = ["${t}"]\nr["dread"] = 60\nstart_chamber(r)\n${code}`);
    expect(with_("paranoid", '[len(r["hand"])]')).toEqual([7]);       // 8 held, one fewer
    expect(with_("hopeless", '[r["plays"]]')).toEqual([3]);
    expect(with_("shaking", '[r["discards"]]')).toEqual([2]);
    expect(with_("haunted", '[len(r["hidden"])]')).toEqual([2]);
    expect(with_("steadfast", '[r["plays"]]')).toEqual([5]);
    expect(with_("clear", '[len(r["hidden"])]')).toEqual([0]);
    expect(with_("fervent", `[score_hand(r, ${cards([9, "keys"], [9, "bones"])})["total"]]`)).toEqual([30 * 5]);
  });

  it("a broken nerve is told at the table, and nothing can be played until it's read", async () => {
    const g = await start();
    await table(g, undefined, 'run["dread"] = 99');
    expect(py(g, 'run_now()["notice"] is not None and run_now()["dread"] < 100')).toBe(true);
    const first = py<number>(g, "run_now()['hand'][0]");
    pickByClick(g, [first]);
    expect(py(g, "len(picked())")).toBe(0);
    click(g, ...button(g, "notice_ok"));
    expect(py(g, 'run_now()["notice"] is None')).toBe(true);
    expect((g.saved().run as { notice: unknown }).notice).toBe(null);
    pickByClick(g, [first]);
    expect(py(g, "len(picked())")).toBe(1);
  });

  it("the Greater Wardens' curses and the Lightless One do what they say", async () => {
    const g = await start();
    const w = (key: string, floor: number, extra = "") =>
      py(g, `r = new_run(9)\nr["floor"] = ${floor}\nr["room"] = 2\nr["greater"] = ["${key}"] * 5\n${extra}\nstart_chamber(r)`);
    const pair9 = cards([9, "keys"], [9, "bones"]);
    w("lightless", 8);
    expect(py(g, `score_hand(r, ${pair9})["total"]`)).toBe(30);
    py(g, `r["hand"] = ${pair9} + r["hand"][:3]\nd = r["dread"]\nplay(r, ${pair9})`);
    expect(py(g, 'r["dread"] - d')).toBeGreaterThanOrEqual(3);
    w("bride", 9);
    expect(py(g, `score_hand(r, ${pair9})["why"]`)).toBe("The Bride takes your first hand");
    py(g, 'play(r, r["hand"][:1])');
    expect(py(g, `score_hand(r, ${pair9})["total"]`)).toBe(60);
    w("tithe", 9, 'r["gold"] = 3');
    py(g, 'play(r, r["hand"][:1])');
    expect(py(g, `[r["gold"], score_hand(r, ${pair9})["total"]]`)).toEqual([1, 0]);
    w("twins", 9);
    expect(py(g, `[score_hand(r, ${pair9})["total"], score_hand(r, ${cards([9, "keys"], [9, "bones"], [9, "crows"])})["total"] > 0]`)).toEqual([0, true]);
    w("worm", 9);
    py(g, 'throw(r, r["hand"][:2])');
    expect(py(g, 'sum(1 for i in r["hand"] if card(r, i).get("mark") == "rotten")')).toBe(1);
    w("saint", 9, 'r["relics"] = [{"key": "tallow_idol", "n": 0}, {"key": "severed_hand", "n": 0}]');
    expect(py(g, `[score_hand(r, ${pair9})["total"], r["plays"]]`)).toEqual([60, 4]);
  });

  it("beating the Lightless One wins the descent: home a winner, or on into the Deep", async () => {
    const g = await start();
    const win8 = 'global_vars.run = new_run(4)\nrun = global_vars.run\nrun["floor"] = 8\nrun["room"] = 2\nstart_chamber(run)\nrun["notice"] = None\nrun["score"] = target(run)\nwin_chamber(run)\nkeep()';
    py(g, win8 + '\nroom_goto("Table")');
    step(g, 3);
    expect(py(g, '[run["won_game"], run["cleared"]["bottom"]]')).toEqual([true, true]);
    expect(py(g, '[b.words for b in instances("Button") if b.act == "onward"][0]')).toBe("Into the Deep");
    click(g, ...button(g, "surface"));
    step(g, 2);
    expect(room(g)).toBe("End");
    expect(py(g, '[o.run["why"] for o in instances("End")][0]')).toBe("surface");
    expect(g.saved().run).toBeUndefined();
    expect(g.saved().deepest).toBe(8);
    // or into the Deep: the Peddler, the camp, then floor 9 and a Greater Warden
    py(g, win8 + '\nroom_goto("Table")');
    step(g, 3);
    click(g, ...button(g, "onward"));
    step(g, 2);
    expect(room(g)).toBe("Peddler");
    py(g, 'do_act("leave")');
    step(g, 2);
    py(g, 'do_act("camp", "scavenge")');
    step(g, 2);
    expect(py(g, '[run_now()["floor"], run_now()["won_game"], warden_of(run_now()) in [k for k, _, _ in GREATER]]')).toEqual([9, true, true]);
  });

  it("draws fear: whispers and a trembling hand when Haunted, with no errors", async () => {
    const g = await start();
    await table(g, undefined, 'run["dread"] = 70\nrun["traits"] = ["clear"]');
    py(g, 'run_now()["notice"] = None\nrun_now()["dread"] = 90');
    step(g, 300);
    expect(py(g, "dread_level(run_now())")).toBe(3);
  });

  it("brings a descent saved before phase 3 up to date", async () => {
    const g = await start();
    py(g, 'old = new_run(3)\nfor k in ("omen", "traits", "breaks", "notice", "greater", "here", "won_game"):\n    del old[k]\nsave_set("run", old)');
    expect(py(g, 'r = load_run()\n[r["traits"], r["breaks"], len(r["greater"]), warden_of(r, 9) in [k for k, _, _ in GREATER]]')).toEqual([[], 0, 5, true]);
  });
  // ------------------------------------------------------------------ phase 4

  it("the twelve new relics each add what they say", async () => {
    const g = await start();
    const total = (relics: string[], cs: string, extra = "") =>
      py<number>(g, `run = new_run(1)\nstart_chamber(run)\nrun["relics"] = [{"key": k, "n": 0} for k in ${JSON.stringify(relics)}]\n${extra}\nscore_hand(run, ${cs})["total"]`);
    const pair9 = cards([9, "keys"], [9, "bones"]);                        // (12 + 18) × 2 = 60
    const five = cards([9, "keys"], [9, "bones"], [2, "crows"], [4, "candles"], [6, "keys"]);
    expect(total(["wax_seal"], pair9)).toBe(60);
    expect(total(["wax_seal"], five)).toBe(30 * 8);
    expect(total(["bone_lantern", "tallow_idol"], pair9)).toBe(30 * (2 + 4 + 4));
    expect(total(["gamblers_die"], cards([13, "keys"]))).toBe((6 + 10) * 4);
    expect(total(["gamblers_die"], pair9)).toBe(60);
    expect(total(["ledger"], pair9, 'run["gold"] = 17')).toBe(30 * 5);
    expect(total(["death_mask"], pair9, 'run["pile"] = run["pile"][:10]')).toBe((30 + 20) * 2);
    expect(total(["headsman_hood"], pair9)).toBe(60);
    expect(total(["headsman_hood"], pair9, 'run["room"] = 2')).toBe(30 * 4);
    expect(total(["fear_eater"], pair9, 'run["dread"] = 35')).toBe(30 * 5);
    expect(total(["raven_quill"], cards([14, "keys"], [14, "bones"]))).toBe(Math.floor((12 + 22) * 2 * 1.5 * 1.5));
    expect(total(["raven_quill"], pair9)).toBe(60);
    expect(total(["twin_candles"], cards([9, "keys"], [9, "bones"], [4, "crows"], [4, "keys"]))).toBe((22 + 26) * 17);
    expect(py(g, 'run = new_run(1)\nrun["relics"] = [{"key": "burial_shroud", "n": 0}]\nstart_chamber(run)\nrun["discards"]')).toBe(5);
    // the Censer of Myrrh: omens have no power
    expect(py(g, 'run = new_run(1)\nrun["omen"] = "draught"\nrun["relics"] = [{"key": "myrrh_censer", "n": 0}]\nstart_chamber(run)\n[run["discards"], omen_now(run) is None]')).toEqual([3, true]);
    // the Lucky Coin: a gold a hand
    expect(py(g, 'run = new_run(1)\nrun["relics"] = [{"key": "lucky_coin", "n": 0}]\nstart_chamber(run)\nplay(run, run["hand"][:1])\nrun["gold"]')).toBe(1);
  });

  it("pilgrims: each brings what it says, and only the Lamplighter is open at first", async () => {
    const g = await start();
    expect(py(g, '[pilgrim_open(k, []) for k, *_ in PILGRIMS]')).toEqual([true, false, false, false, false, false]);
    expect(py(g, 'all(pilgrim_open(k, [a for _, _, _, a in PILGRIMS if a]) for k, *_ in PILGRIMS)')).toBe(true);
    const r = (k: string, code: string) => py(g, `r = new_run(3, "${k}")\n${code}`);
    expect(r("lamplighter", '[len(r["deck"]), r["gold"], r["relics"], r["pilgrim"]]')).toEqual([52, 0, [], "lamplighter"]);
    expect(r("gravedigger", 'start_chamber(r)\n[len(r["pile"]) + len(r["hand"]), any(card(r, i)["rank"] in FACES for i in r["pile"] + r["hand"]), relic_keys(r)]')).toEqual([40, false, ["grave_spade"]]);
    expect(r("thief", '[len(r["deck"]), r["gold"], relic_keys(r), sum(1 for c in r["deck"] if c["suit"] == "crows")]')).toEqual([56, 12, ["crows_eye"], 17]);
    expect(r("penitent", 'start_chamber(r)\n[relic_keys(r), r["rites"], r["dread"]]')).toEqual([["tooth_rosary"], ["candlemass"], 3]);
    expect(r("alchemist", '[r["rites"], sum(1 for c in r["deck"] if c.get("mark") == "gilded")]')).toEqual([["gilding", "waxing"], 4]);
    expect(r("heretic", 'start_chamber(r)\n[relic_keys(r), r["traits"], len(r["hand"])]')).toEqual([["blood_chalice", "fear_eater"], ["paranoid"], 7]);
  });

  it("chooses a pilgrim on its screen; a locked one can't be chosen", async () => {
    const g = await start({ awards: ["floor3"] });
    press(g, "space");                     // New descent (no descent saved)
    step(g, 2);
    expect(room(g)).toBe("Pilgrims");
    const at = (k: string) => py<[number, number]>(g, `[[b.x + 20, b.y + 10] for b in instances("Button") if b.act == "pilgrim" and b.arg == "${k}"][0]`);
    click(g, ...at("thief"));
    expect(room(g)).toBe("Pilgrims");
    py(g, 'do_act("pilgrim", "thief")');            // even asked for directly, past the button
    step(g, 2);
    expect(room(g)).toBe("Pilgrims");
    click(g, ...at("gravedigger"));
    step(g, 2);
    expect(room(g)).toBe("Path");
    expect(py(g, 'run_now()["pilgrim"]')).toBe("gravedigger");
  });

  it("awards: earned where they happen, kept across descents, told once", async () => {
    const g = await start();
    py(g, 'global_vars.run = new_run(5)\nrun = global_vars.run\nstart_chamber(run)\nrun["score"] = target(run)\nwin_chamber(run)\nkeep()');
    step(g);
    expect(g.saved().awards).toEqual(["chamber"]);
    expect(py(g, "[t[0] for t in global_vars.toasts]")).toEqual(["chamber"]);
    // the same award again isn't told again
    py(g, 'global_vars.toasts = []\nglobal_vars.run = new_run(6)\nrun = global_vars.run\nstart_chamber(run)\nrun["score"] = target(run)\nwin_chamber(run)\nkeep()');
    expect(py(g, "global_vars.toasts")).toEqual([]);
    // where each happens
    const earned = (code: string) => py<string[]>(g, `run = new_run(7)\nstart_chamber(run)\n${code}\ncheck_held(run)\nrun["earned"]`);
    expect(earned('run["hand"] = ' + cards([2, "keys"], [6, "keys"], [9, "keys"], [11, "keys"], [13, "keys"]) + '\nplay(run, list(run["hand"]))')).toContain("flush");
    expect(earned('run["relics"] = [{"key": "blood_chalice", "n": 0}] * 4\nrun["levels"]["pair"] = 12\nrun["hand"] = ' + cards([14, "keys"], [14, "bones"]) + '\nplay(run, list(run["hand"]))')).toContain("big");
    expect(earned('run["room"] = 2\nstart_chamber(run)\nrun["score"] = target(run)\nwin_chamber(run)')).toEqual(expect.arrayContaining(["chamber", "warden"]));
    expect(earned('run["floor"] = 2\nrun["room"] = 2\nrun["stage"] = "won"\nnext_chamber(run)')).toContain("floor3");
    expect(earned('add_dread(run, 200)')).toContain("broken");
    expect(earned('run["gold"] = 40')).toContain("miser");
    expect(earned('run["rites"] = ["candlemass"] * 2\nrun["rites_used"] = 3\nuse_rite(run, 0, [])\nuse_rite(run, 0, [])')).toContain("rites");
    expect(earned('run["shop"] = {"rerolls": 0, "relics": ["tallow_idol"], "goods": [["tome", "pair"]]}\nrun["stage"] = "shop"\nrun["gold"] = 99\nrun["levels"]["pair"] = 4\nbuy(run, "g0")')).toContain("level5");
  });

  it("shows the awards and their pilgrims, and a toast on any screen, with no errors", async () => {
    const g = await start({ awards: ["chamber", "floor3"] });
    py(g, 'room_goto("Awards")');
    step(g, 3);
    expect(room(g)).toBe("Awards");
    click(g, ...button(g, "title"));
    step(g, 2);
    expect(room(g)).toBe("Title");
    await table(g);
    py(g, 'global_vars.toasts = [["flush", 200]]');
    step(g, 60);
    expect(py(g, "global_vars.toasts[0][1]")).toBe(140);
  });
});
