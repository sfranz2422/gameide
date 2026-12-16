/**
 * Wickjack, blackjack in Gloomwick's dark, played headless in the real Pyodide: totals,
 * every payout, doubling and splitting, the dealer's peek and their 17, a table's toll
 * won and missed, Dread (cards face down), every Warden's curse, saving mid-hand, the
 * board, questions only between hands, and a bot playing whole descents.
 * Runs when the game has been built (python3 showcase/wickjack/build.py).
 */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const BUILT = resolve(__dirname, "../../../showcase/wickjack/out/project.json");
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
type Game = Awaited<ReturnType<typeof start>>;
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
/** Until every card has landed. */
const settle = (g: PythonGame) => {
  for (let i = 0; i < 200 && !py<boolean>(g, "landed()"); i++) step(g);
};
/** Cards as [rank, suit]; ids are suit-major in SUITS order, 2 to Ace. */
const SUITS = ["candles", "bones", "keys", "crows"];
const id = (rank: number, suit = "bones") => SUITS.indexOf(suit) * 13 + rank - 2;
const A = 14, K = 13, Q = 12, J = 11;

/** A new descent at a table (floor, room), with `extra` Python run first. */
async function seat(g: Game, extra = "", floor = 1, roomAt = 0) {
  py(g, `global_vars.run = new_run(7)\nrun = global_vars.run\nrun["floor"] = ${floor}\nrun["room"] = ${roomAt}\n${extra}\nsit(run)\nkeep()`);
  py(g, 'room_goto("Table")');
  step(g, 3);
  expect(room(g)).toBe("Table");
}
/** The next cards out of the shoe, in the order dealt (you, dealer, you, dealer, then hits). */
function rig(g: Game, ranks: (number | [number, string])[]) {
  const ids = ranks.map((r) => (Array.isArray(r) ? id(r[0], r[1]) : id(r)));
  // Each card comes once: a rigged card is taken out of the rest of the shoe.
  py(g, `run = global_vars.run\nwant = ${JSON.stringify(ids)}\nrest = [i for i in range(52) if i not in want]\nrun["pile"] = rest + list(reversed(want))`);
}
const run = <T = never>(g: Game, what: string) => py<T>(g, `global_vars.run${what}`);

describe.runIf(have)("Wickjack", () => {
  it("counts a hand as 21 does: faces 10, an Ace 11 or 1, soft while it's 11", async () => {
    const g = await start();
    await seat(g);
    const t = (...rs: number[]) => py<[number, boolean]>(g, `total(run, ${JSON.stringify(rs.map((r) => id(r)))})`);
    expect(t(K, 5)).toEqual([15, false]);
    expect(t(A, 6)).toEqual([17, true]);
    expect(t(A, 6, 9)).toEqual([16, false]);
    expect(t(A, A, 9)).toEqual([21, true]);
    expect(t(A, K)).toEqual([21, true]);
    expect(t(Q, J, 2)).toEqual([22, false]);
  });

  it("plays a hand by keys: Enter deals the bet, H hits, S stands, and a win pays its bet", async () => {
    const g = await start();
    py(g, 'do_act("new")');
    step(g, 3);
    expect(room(g)).toBe("Pilgrims");
    press(g, "space");                  // the Lamplighter's "Go down" is the first control
    step(g, 3);
    expect(room(g)).toBe("Path");
    press(g, "enter");
    step(g, 2);
    expect(room(g)).toBe("Table");
    rig(g, [10, 9, 2, 7, 5, K]);                         // you 10 2, dealer 9 7, a 5 for you, a King for the dealer
    const purse = run<number>(g, '["purse"]');
    press(g, "enter");
    expect(run(g, '["stage"]')).toBe("play");
    expect(run(g, '["bet"]')).toBe(py(g, 'bets_of(1)[0]'));
    settle(g);
    press(g, "h");
    settle(g);
    expect(py(g, 'known_total(run, run["hands"][0])')).toEqual([17, false]);
    press(g, "s");
    settle(g);
    expect(run(g, '["stage"]')).toBe("settled");
    expect(run(g, '["hands"][0]["end"]')).toBe("won");
    expect(run<number>(g, '["purse"]')).toBe(purse + 2);
    expect(run(g, '["won"]')).toBe(2);
    expect(run(g, '["hands_left"]')).toBe(7);
    press(g, "enter");
    expect(run(g, '["stage"]')).toBe("bet");
  });

  it("pays a blackjack 3 to 2, a push gives the bet back, a bust loses it and adds Dread", async () => {
    const g = await start();
    await seat(g);
    const play = (cards: number[], then: string[] = []) => {
      py(g, 'run["stage"] = "bet"; run["dread"] = 10');
      rig(g, cards);
      const before = run<number>(g, '["purse"]');
      py(g, "deal(run, 10)");
      for (const a of then) py(g, `${a}(run)`);
      return { change: run<number>(g, '["purse"]') - before, end: run<string>(g, '["hands"][0]["end"]'), dread: run<number>(g, '["dread"]') };
    };
    expect(play([A, 9, K, 7])).toEqual({ change: 15, end: "blackjack", dread: 6 });
    expect(play([10, 10, 8, 8], ["stand"])).toEqual({ change: 0, end: "push", dread: 10 });
    expect(play([10, 10, 6, 7, 9], ["hit"])).toEqual({ change: -10, end: "bust", dread: 14 });
    expect(play([10, 9, 7, K], ["stand"])).toEqual({ change: -10, end: "lost", dread: 11 });
  });

  it("the dealer looks for a blackjack at once, draws to 17 and stands on a soft 17", async () => {
    const g = await start();
    await seat(g);
    rig(g, [10, A, 9, K]);
    py(g, "deal(run, 10)");
    expect(run(g, '["stage"]')).toBe("settled");                  // no chance to hit: it's over
    expect(run(g, '["hands"][0]["end"]')).toBe("lost");
    py(g, 'run["stage"] = "bet"');
    rig(g, [10, A, 8, 6]);                                          // dealer A 6: soft 17
    py(g, "deal(run, 10); stand(run)");
    expect(run<number[]>(g, '["dealer"]').length).toBe(2);
    expect(run(g, '["hands"][0]["end"]')).toBe("won");
    py(g, 'run["stage"] = "bet"');
    rig(g, [10, 5, 9, 6, 3, 2, 4]);                                 // dealer 5 6 3 2 = 16, then the 4
    py(g, "deal(run, 10); stand(run)");
    expect(py(g, 'total(run, run["dealer"], False)')).toEqual([20, false]);
  });

  it("doubling doubles the bet for one card; splitting makes two hands; split Aces get one card each", async () => {
    const g = await start();
    await seat(g);
    rig(g, [6, 10, 5, 7, 10]);
    py(g, "deal(run, 10)");
    const before = run<number>(g, '["purse"]');
    expect(py(g, "double(run)")).toBe(true);
    expect(run(g, '["hands"][0]["bet"]')).toBe(20);
    expect(run(g, '["hands"][0]["end"]')).toBe("won");             // 21 against 17
    expect(run<number>(g, '["purse"]') - before).toBe(-10 + 40);
    py(g, 'run["stage"] = "bet"');
    rig(g, [8, 10, [8, "keys"], 7, 3, 10, 10]);
    py(g, "deal(run, 10)");
    expect(py(g, "can_split(run)")).toBe(true);
    py(g, "split(run)");
    expect(py<number[]>(g, '[len(h["cards"]) for h in global_vars.run["hands"]]')).toEqual([2, 2]);
    py(g, "stand(run); stand(run)");                                 // 11 and 18 against 17
    expect(py<string[]>(g, '[h["end"] for h in global_vars.run["hands"]]')).toEqual(["lost", "won"]);
    py(g, 'run["stage"] = "bet"');
    rig(g, [A, 10, [A, "keys"], 7, 9, 5]);
    py(g, "deal(run, 10); split(run)");
    expect(run(g, '["stage"]')).toBe("settled");                     // one card each, no more
    expect(py<string[]>(g, '[h["end"] for h in global_vars.run["hands"]]')).toEqual(["won", "lost"]);
    expect(py(g, 'is_blackjack(run, run["hands"][0])')).toBe(false); // 21 after a split isn't a blackjack
  });

  it("a toll won pays a bonus and eases Dread; on to the next table, and the floor below after the Warden's", async () => {
    const g = await start();
    await seat(g);
    py(g, 'run["won"] = toll(run) - 2; run["dread"] = 30; run["stage"] = "bet"');
    rig(g, [10, 9, 10, 8]);
    py(g, `deal(run, bets_of(1)[0]); stand(run)`);
    expect(py(g, "table_over(run)")).toBe(true);
    const purse = run<number>(g, '["purse"]');
    py(g, "next_hand(run)");
    expect(run(g, '["stage"]')).toBe("shop");
    py(g, "leave_shop(run)");
    expect(run(g, '["stage"]')).toBe("path");
    expect(run(g, '["room"]')).toBe(1);
    expect(run<number>(g, '["purse"]')).toBe(purse + 10);            // the biggest bet, 10
    expect(run(g, '["dread"]')).toBe(30 - 2 * 7);                    // 7 hands to spare
    py(g, 'run["room"] = 2; sit(run); run["won"] = toll(run); run["hands_left"] = 0; run["stage"] = "settled"');
    py(g, "next_hand(run)");
    expect([run(g, '["floor"]'), run(g, '["room"]')]).toEqual([2, 0]);
    step(g);
    expect(g.scores).toContain(2);
  });

  it("a toll missed raises Dread; a Warden's missed takes the toll from your purse; out of gold or Dread full, it's over", async () => {
    const g = await start();
    await seat(g);
    py(g, 'run["won"] = 0; run["hands_left"] = 0; run["stage"] = "settled"; run["dread"] = 5');
    py(g, "next_hand(run)");
    expect([run(g, '["dread"]'), run(g, '["room"]'), run(g, '["cleared"]["made"]')]).toEqual([17, 1, false]);
    py(g, 'run["room"] = 2; sit(run); run["hands_left"] = 0; run["stage"] = "settled"; run["purse"] = 50');
    py(g, "next_hand(run)");
    expect([run(g, '["purse"]'), run(g, '["cleared"]["taken"]')]).toEqual([36, 14]);
    py(g, 'sit(run); run["purse"] = 1; run["stage"] = "settled"; run["hands_left"] = 3');
    py(g, "next_hand(run)");
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "broke"]);
    await seat(g, 'run["dread"] = 98; run["traits"] = ["hopeless"]');     // full Dread with a Scar (phase 3: without, the nerve breaks)
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "dread"]);
    py(g, "go_on()");
    step(g, 3);
    expect(room(g)).toBe("End");
    step(g, 3);
    expect(g.saved()["run"]).toBeUndefined();
  });

  it("Fearful, one of your two cards comes face down; Haunted, the dealer's showing card too; all turn over at the end", async () => {
    const g = await start();
    await seat(g, 'run["dread"] = 55');
    rig(g, [10, 9, 7, 8]);
    py(g, "deal(run, 2)");
    expect(run(g, '["hidden"]')).toEqual([id(7)]);
    expect(py(g, 'known_total(run, run["hands"][0]) is None')).toBe(true);
    py(g, 'stand(run)');
    expect(run(g, '["hidden"]')).toEqual([]);
    py(g, 'run["stage"] = "bet"; run["dread"] = 80');
    rig(g, [10, 9, 7, 8]);
    py(g, "deal(run, 2)");
    expect(run(g, '["hidden"]')).toEqual([id(7), id(9)]);
  });

  it("every Warden's curse does what it says", async () => {
    const g = await start();
    const at = async (w: string) => {
      await seat(g, `run["wardens"] = ["${w}"] + [k for k in run["wardens"] if k != "${w}"]`, 1, 2);
      expect(py(g, "warden(run)")).toBe(w);
    };
    await at("abbess");
    expect(py(g, `total(run, [${id(9, "candles")}, ${id(5)}])`)).toEqual([5, false]);
    expect(py(g, `total(run, [${id(9, "candles")}, ${id(5)}], False)`)).toEqual([14, false]);
    await at("hound");
    rig(g, [10, 10, 8, 8]);
    py(g, "deal(run, 2); stand(run)");
    expect(run(g, '["hands"][0]["end"]')).toBe("lost");
    await at("king");
    rig(g, [K, 9, 7, 8]);
    py(g, "deal(run, 2)");
    expect(run(g, '["hidden"]')).toEqual([id(K)]);
    await at("bell");
    expect(run(g, '["hands_left"]')).toBe(6);
    await at("choir");
    rig(g, [A, 9, K, 7]);
    const before = run<number>(g, '["purse"]');
    py(g, "deal(run, 10)");
    expect(run<number>(g, '["purse"]') - before).toBe(10);
    await at("lantern");
    rig(g, [10, 9, 2, 8, 3]);
    py(g, "deal(run, 2)");
    const d = run<number>(g, '["dread"]');
    py(g, "hit(run)");
    expect(run<number>(g, '["dread"]')).toBe(d + 2);
    await at("mire");
    rig(g, [8, 10, [8, "keys"], 7]);
    py(g, "deal(run, 2)");
    expect([py(g, "can_double(run)"), py(g, "can_split(run)")]).toEqual([false, false]);
  });

  it("keeps the descent after every move: a reload mid-hand has the same cards and the same next card", async () => {
    const g = await start();
    await seat(g);
    rig(g, [10, 9, 2, 8, 5, 6]);
    py(g, "deal(run, 2); keep()");
    step(g);
    const again = await start(g.saved());
    expect(room(again)).toBe("Title");
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Table");
    expect(run(again, '["hands"][0]["cards"]')).toEqual([id(10), id(2)]);
    py(again, "hit(run := global_vars.run)");
    expect(run(again, '["hands"][0]["cards"]')).toEqual([id(10), id(2), id(5)]);
  });

  it("buttons do what the keys do, and grey out what can't be done", async () => {
    const g = await start();
    await seat(g);
    step(g, 2);
    const btn = (act: string) => py<[number, number, boolean]>(g, `next([b.x + 5, b.y + 5, b.off] for b in instances("Button") if b.act == "${act}")`);
    rig(g, [10, 9, 2, 8, 5]);
    const [bx, by] = btn("bet");
    click(g, bx, by);
    settle(g);
    step(g, 2);
    expect(btn("split")[2]).toBe(true);
    expect(btn("double")[2]).toBe(false);
    const [hx, hy] = btn("hit");
    click(g, hx, hy);
    settle(g);
    expect(run<number[]>(g, '["hands"][0]["cards"]').length).toBe(3);
  });

  it("asks a question only between hands: never while a hand is being played", async () => {
    const g = await start();
    await seat(g);
    step(g, 3);
    expect(g.questionOk.at(-1) ?? true).toBe(true);
    rig(g, [10, 9, 2, 8]);
    press(g, "enter");
    step(g, 2);
    expect(g.questionOk.at(-1)).toBe(false);
    settle(g);
    press(g, "s");
    settle(g);
    step(g, 2);
    expect(g.questionOk.at(-1) ?? true).toBe(true);
  });

  it("the Peddler comes after every table: the same wares after a reload, buying, selling, a fresh stock dearer each time", async () => {
    const g = await start();
    await seat(g);
    py(g, 'run["won"] = 0; run["hands_left"] = 0; run["stage"] = "settled"; run["purse"] = 200; next_hand(run); keep()');
    expect(run(g, '["stage"]')).toBe("shop");
    py(g, "go_on()");
    step(g, 3);
    expect(room(g)).toBe("Peddler");
    const wares = run<string[]>(g, '["shop"]["relics"]');
    const again = await start(g.saved());
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Peddler");
    expect(run(again, '["shop"]["relics"]')).toEqual(wares);
    // …and a stock comes from the seed and where you are, not the moment: the same stall stocked again is the same
    expect(py(g, 'stock(run) or run["shop"]["relics"]')).toEqual(wares);
    const price = py<number>(g, 'ware(run, "r0")[2]');
    expect(py(g, 'buy(run, "r0")')).toBe(true);
    expect([run(g, '["purse"]'), run(g, '["relics"]'), py(g, 'run["shop"]["relics"][0] is None')]).toEqual([200 - price, [wares[0]], true]);
    expect(py(g, 'why_not(run, "r0")')).toBe("Sold");
    expect(py(g, "sell(run, 0)")).toBe(true);
    expect(run(g, '["purse"]')).toBe(200 - price + Math.floor(price / 2));
    py(g, 'run["relics"] = ["ledger", "saints_ash", "lucky_coin", "fear_eater"]');
    expect(py(g, 'why_not(run, "r1")')).toBe("No room: sell a relic");
    const first = py<number>(g, "reroll_price(run)");
    py(g, "reroll(run)");
    expect(py<number>(g, "reroll_price(run)")).toBeGreaterThan(first);
    py(g, 'leave_shop(run)');
    expect(run(g, '["stage"]')).toBe("path");
  });

  it("after a Warden's table the camp: rest, a free rite, or gold; then the stairs down", async () => {
    const g = await start();
    await seat(g, "", 1, 2);
    py(g, 'run["won"] = toll(run); run["hands_left"] = 0; run["stage"] = "settled"; next_hand(run); leave_shop(run)');
    expect([run(g, '["stage"]'), run(g, '["floor"]')]).toEqual(["camp", 2]);
    py(g, 'run["dread"] = 40; make_camp(run, "rest")');
    expect([run(g, '["dread"]'), run(g, '["stage"]')]).toEqual([15, "path"]);
    py(g, 'run["stage"] = "camp"; make_camp(run, "study")');
    expect(run(g, '["rites"]')).toEqual([py(g, "camp_rite(run)")]);
    py(g, 'run["stage"] = "camp"; p = run["purse"]; make_camp(run, "scavenge")');
    expect(py<number>(g, 'run["purse"] - p')).toBe(24);                     // two biggest bets on floor 2
    py(g, 'run["stage"] = "shop"; run["shop"] = {"rerolls": 0, "relics": [], "rites": []}; run["after_warden"] = False; run["purse"] = 1');
    py(g, "leave_shop(run)");
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "broke"]);
  });

  it("every relic does what it says", async () => {
    const g = await start();
    const hand = async (relics: string[], cards: (number | [number, string])[], moves: string[] = [], extra = "", bet = 10) => {
      await seat(g, `run["relics"] = ${JSON.stringify(relics)}\n${extra}`);
      rig(g, cards);
      const before = run<number>(g, '["purse"]');
      py(g, `deal(run, ${bet})`);
      for (const m of moves) py(g, `${m}(run)`);
      return { change: run<number>(g, '["purse"]') - before, end: run<string>(g, '["hands"][0]["end"]') };
    };
    expect((await hand(["lucky_coin"], [A, 9, K, 7])).change).toBe(20);
    expect(await hand(["tallow_idol"], [10, 10, 8, 8], ["stand"])).toEqual({ change: 10, end: "won" });
    expect(await hand(["black_mirror"], [10, 10, 6, 8, [6, "keys"]], ["hit"])).toEqual({ change: 10, end: "won" });
    expect((await hand(["death_mask"], [10, 10, 8, 6, 9], ["stand"])).change).toBe(15);
    expect((await hand(["blood_chalice"], [6, 10, 5, 7, 10], ["double"])).change).toBe(40);
    expect(await hand(["grave_spade"], [10, 10, 6, 9], ["give_up"])).toEqual({ change: -5, end: "gave up" });
    expect(await hand(["headsman_hood"], [2, 10, 3, 9, [2, "keys"], [3, "keys"], 4], ["hit", "hit", "hit"])).toEqual({ change: 10, end: "won" });
    await seat(g, 'run["relics"] = ["last_rites"]');
    rig(g, [10, 10, 9, 7]);
    py(g, 'run["hands_left"] = 1; p = run["purse"]; deal(run, 10); stand(run)');
    expect(py(g, 'run["purse"] - p')).toBe(20);                             // the table's last hand pays double
    await hand(["burial_shroud"], [10, 10, 7, 9], ["stand"], 'run["dread"] = 20');
    expect(run(g, '["dread"]')).toBe(23);                                   // the table's 3, nothing for the hand
    await hand(["fear_eater"], [A, 9, K, 7], [], 'run["dread"] = 20');
    expect(run(g, '["dread"]')).toBe(23 - 4 - 6);
    await hand(["crows_eye", "raven_quill"], [10, 9, 7, 8, 5]);
    expect([py(g, 'face_down(run, run["dealer"][1])'), py(g, "sees_next(run)")]).toEqual([false, true]);
    await hand(["bone_lantern"], [10, 9, 7, 8], [], 'run["dread"] = 60');
    expect(run(g, '["hidden"]')).toEqual([]);
    await hand(["twin_candles"], [8, 10, [8, "keys"], 7, [8, "crows"], 2, 3, 4], ["split"]);
    expect(py(g, "can_split(run)")).toBe(true);
    await seat(g, 'run["relics"] = ["severed_hand", "ledger", "saints_ash"]; run["dread"] = 0');
    expect([run(g, '["hands_left"]'), py(g, "bets_for(run)"), run(g, '["dread"]')]).toEqual([10, [2, 5, 10, 15], 0]);
    await seat(g, `run["relics"] = ["myrrh_censer"]; run["wardens"] = ["hound"] + [k for k in run["wardens"] if k != "hound"]`, 1, 2);
    expect([py(g, "warden(run)"), py(g, "curse(run) is None")]).toEqual(["hound", true]);
    await seat(g, 'run["relics"] = ["beggars_cup", "tooth_rosary"]');
    py(g, 'run["won"] = toll(run); run["hands_left"] = 3; run["dread"] = 30; run["stage"] = "settled"; p = run["purse"]; next_hand(run)');
    expect([py<number>(g, 'run["purse"] - p'), run(g, '["dread"]')]).toEqual([15, 30 - 3 * 4]);
  });

  it("every rite does what it says, and only when it can", async () => {
    const g = await start();
    const withRite = async (rite: string, cards: (number | [number, string])[], extra = "") => {
      await seat(g, `run["rites"] = ["${rite}"]\n${extra}`);
      rig(g, cards);
      py(g, "deal(run, 10)");
    };
    await withRite("burning", [10, 9, 6, 8, 9, 5]);
    py(g, "hit(run)");                                                       // 10 6 9: bust…
    expect(run(g, '["stage"]')).toBe("settled");
    await withRite("burning", [10, 9, 6, 8, 4, 5]);
    py(g, "hit(run); use_rite(run, 0)");                                     // 10 6 4, then the 4 burns
    expect([run(g, '["hands"][0]["cards"]'), run(g, '["rites"]')]).toEqual([[id(10), id(6)], []]);
    await withRite("raising", [10, 9, K, 8]);
    py(g, "use_rite(run, 0)");                                               // the King becomes an Ace: 21
    expect([py(g, `card(run, ${id(K)})["rank"]`), run(g, '["stage"]')]).toEqual([A, "settled"]);
    await withRite("waxing", [10, 9, 7, 8], 'run["dread"] = 60');
    expect(py(g, "use_rite(run, 0)")).toBe(true);
    expect(run(g, '["hidden"]')).toEqual([]);
    await withRite("mirroring", [10, 9, 7, 8, 5]);
    py(g, "use_rite(run, 0)");
    expect([py(g, 'face_down(run, run["dealer"][1])'), py(g, "sees_next(run)")]).toEqual([false, true]);
    await withRite("gilding", [10, 9, 9, 7]);
    const p = run<number>(g, '["purse"]');
    py(g, "use_rite(run, 0); stand(run)");
    expect(run<number>(g, '["purse"]') - p).toBe(30);                       // bet back and twice it
    await withRite("blooding", [10, 9, 6, 8, 5]);
    py(g, "use_rite(run, 0)");
    expect(run(g, '["hands"][0]["cards"]')).toEqual([id(10), id(5)]);
    await withRite("candlemass", [10, 9, 7, 8], 'run["dread"] = 30');
    py(g, "use_rite(run, 0)");
    expect(run(g, '["dread"]')).toBe(18);
    await withRite("alms", [10, 9, 7, 8]);
    const q = run<number>(g, '["purse"]');
    py(g, "use_rite(run, 0)");
    expect(run<number>(g, '["purse"]') - q).toBe(10);
    await seat(g, 'run["rites"] = ["gilding"]');
    expect(py(g, 'rite_ok(run, "gilding")')).toBe(false);                   // no hand being played
  });

  it("an old save from before the Peddler is brought up to date", async () => {
    const g = await start();
    await seat(g);
    py(g, 'old = dict(run)\nfor k in ("relics", "rites", "shop", "after_warden", "mirror", "omen", "rotten", "traits", "broke", "breaks", "greater", "won_game", "pilgrim", "earned", "rites_used", "table_blackjacks", "table_losses"): del old[k]\nsave_set("run", old)');
    step(g);
    const again = await start(g.saved());
    expect(py(again, 'global_vars.run["relics"]')).toEqual([]);
    expect(py(again, 'pilgrim(global_vars.run)')).toBe("lamplighter");
    expect(py(again, 'global_vars.run["earned"]')).toEqual([]);
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Table");
  });

  it("an omen hangs on a Hall or Crypt only when you're afraid, decided from the seed, and each does what it says", async () => {
    const g = await start();
    await seat(g);
    py(g, `def omens():
    out = []
    for f in range(1, 9):
        for rm in range(3):
            run["floor"], run["room"], run["dread"] = f, rm, 0
            omen_ahead(run)
            calm = run["omen"]
            run["dread"] = 80
            omen_ahead(run)
            afraid = run["omen"]
            omen_ahead(run)
            out.append([calm, afraid, run["omen"] == afraid, rm])
    return out`);
    const all = py<[string | null, string | null, boolean, number][]>(g, "omens()");
    expect(all.every(([calm]) => calm == null)).toBe(true);    // Python's None arrives as undefined                 // Steady: never
    expect(all.filter(([, , , rm]) => rm === 2).every(([, afraid]) => afraid == null)).toBe(true);   // never a Warden's
    expect(all.filter(([, afraid]) => afraid != null).length).toBeGreaterThan(8);
    expect(all.every(([, , same]) => same)).toBe(true);                     // the seed's, every time
    // what each does
    await seat(g, 'run["omen"] = "draught"');
    expect(run(g, '["hands_left"]')).toBe(6);
    await seat(g, 'run["omen"] = "gutter"');
    expect(py(g, "toll(run)")).toBe(py<number>(g, 'int(round(toll_of(1, "hall") * 1.5))'));
    await seat(g, 'run["omen"] = "rot"');
    expect(run<number[]>(g, '["rotten"]').length).toBe(8);
    expect(py(g, 'all(worth(run, card(run, i)) == 0 for i in run["rotten"])')).toBe(true);
    expect(py(g, 'any(worth(run, card(run, i), mine=False) > 0 for i in run["rotten"])')).toBe(true);   // the dealer's count
    await seat(g, 'run["omen"] = "silence"; run["relics"] = ["lucky_coin", "tallow_idol"]');
    expect([py(g, 'has(run, "lucky_coin")'), py(g, 'has(run, "tallow_idol")')]).toEqual([false, true]);
    await seat(g, 'run["omen"] = "shadows"');
    rig(g, [10, 9, 5, 8, 2]);
    py(g, "deal(run, 10); hit(run)");
    expect([run(g, '["hidden"]'), py(g, 'known_total(run, run["hands"][0]) is None')]).toEqual([[id(2)], true]);
    await seat(g, 'run["omen"] = "rats"');
    rig(g, [10, 10, 7, 9]);
    py(g, 'p = run["purse"]; deal(run, 10); stand(run)');
    expect(py(g, 'run["purse"] - p')).toBe(-15);
    await seat(g, 'run["omen"] = "draught"; run["relics"] = ["myrrh_censer"]');
    expect([run(g, '["hands_left"]'), py(g, "omen_now(run) is None")]).toEqual([8, true]);
  });

  it("full Dread breaks the nerve: a Scar or Resolve, Dread falls back, told before play goes on; full again with a Scar ends it", async () => {
    const g = await start();
    py(g, `def first_breaks():
    out = []
    for b in range(60):
        r = new_run(b)
        r["dread"] = 100
        dread_full(r)
        out.append([r["traits"][0], r["dread"], r["stage"]])
    return out`);
    const breaks = py<[string, number, string][]>(g, "first_breaks()");
    const scars = breaks.filter(([k]) => ["paranoid", "hopeless", "shaking", "haunted"].includes(k));
    expect(scars.length).toBeGreaterThan(30);
    expect(scars.length).toBeLessThan(58);                                   // and now and then Resolve
    expect(breaks.every(([k, d, st]) => st === "path" && d === (scars.some(([s]) => s === k) ? 60 : 40))).toBe(true);
    // at the table: a bust tips Dread over; the hand is shown, then the Broken screen
    await seat(g);
    rig(g, [10, 10, 6, 9, K]);
    py(g, 'run["dread"] = 99; deal(run, 10); hit(run); keep()');
    expect([run(g, '["stage"]'), run<string[]>(g, '["traits"]').length]).toEqual(["settled", 1]);
    const left = run<string>(g, '["broke"]');
    expect(left).toBe(run<string[]>(g, '["traits"]')[0]);
    settle(g);
    py(g, 'do_act("next")');
    step(g, 3);
    expect(room(g)).toBe("Broken");
    const again = await start(g.saved());                                    // a reload still tells it
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Broken");
    py(g, 'do_act("read")');
    step(g, 3);
    expect([room(g), run(g, '["broke"]') ?? null, run(g, '["stage"]')]).toEqual(["Table", null, "settled"]);
    // with a Scar, full Dread again puts the candle out
    py(g, 'run["traits"] = ["shaking"]; run["dread"] = 99; next_hand(run)');
    rig(g, [10, 10, 6, 9, K]);
    py(g, "deal(run, 10); hit(run)");
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "dread"]);
  });

  it("each Scar and Resolve does what it says", async () => {
    const g = await start();
    await seat(g, 'run["traits"] = ["paranoid"]');
    rig(g, [10, 9, 6, 8]);
    py(g, "deal(run, 10)");
    expect(py(g, "can_double(run)")).toBe(false);
    await seat(g, 'run["traits"] = ["hopeless"]');
    expect(run(g, '["hands_left"]')).toBe(7);
    await seat(g, 'run["traits"] = ["steadfast"]');
    expect(run(g, '["hands_left"]')).toBe(9);
    await seat(g, 'run["traits"] = ["shaking"]');
    rig(g, [10, 10, 7, 9]);
    py(g, 'd = run["dread"]; deal(run, 10); stand(run)');
    expect(py(g, 'run["dread"] - d')).toBe(1 + 2);
    await seat(g, 'run["traits"] = ["haunted"]');
    rig(g, [10, 9, 7, 8]);
    py(g, "deal(run, 10)");
    expect(run(g, '["hidden"]')).toEqual([id(7)]);
    await seat(g, 'run["traits"] = ["haunted", "clear"]; run["dread"] = 60');
    rig(g, [10, 9, 7, 8]);
    py(g, "deal(run, 10)");
    expect(run(g, '["hidden"]')).toEqual([]);
    await seat(g, 'run["traits"] = ["fervent"]');
    rig(g, [10, 10, 9, 7]);
    py(g, 'p = run["purse"]; deal(run, 10); stand(run)');
    expect(py(g, 'run["purse"] - p')).toBe(12);
  });

  it("the Lightless One waits on floor 8: beat it and go home a winner, or on into the Deep", async () => {
    const g = await start();
    await seat(g, "", 8, 2);
    expect(py(g, "warden(run)")).toBe("lightless");
    rig(g, [10, 10, 8, 8]);
    py(g, 'd = run["dread"]; deal(run, 10); stand(run)');
    expect([run(g, '["hands"][0]["end"]'), py(g, 'run["dread"] - d')]).toEqual(["lost", 1 + 3]);   // it wins ties; every hand +3
    py(g, 'run["won"] = toll(run); run["hands_left"] = 0; run["stage"] = "settled"; run["dread"] = 0; next_hand(run); keep()');
    expect([run(g, '["stage"]'), run(g, '["won_game"]'), run(g, '["floor"]')]).toEqual(["won", true, 9]);
    py(g, "go_on()");
    step(g, 3);
    expect(room(g)).toBe("End");
    const saved = g.saved();
    py(g, 'do_act("deep")');
    step(g, 3);
    expect([room(g), run(g, '["stage"]')]).toEqual(["Peddler", "shop"]);
    // the other way: home a winner ends the descent, the floor on the board
    const home = await start(saved);
    py(home, 'do_act("continue")');
    step(home, 3);
    expect(room(home)).toBe("End");
    py(home, 'do_act("home")');
    step(home, 3);
    expect([room(home), "run" in home.saved(), home.saved().deepest]).toEqual(["End", false, 9]);
    // the Deep's Wardens are the five Greater ones, each in turn
    expect(py<string[]>(home, '[w for w in (lambda r: [ (r.update(floor=f, room=2), warden(r))[1] for f in range(9, 14)])(new_run(3))]').sort())
      .toEqual(["bride", "saint", "tithe", "twins", "worm"]);
  });

  it("every Greater Warden's curse", async () => {
    const g = await start();
    const at = (w: string, extra = "") => seat(g, `run["greater"] = ["${w}"] + [k for k in run["greater"] if k != "${w}"]\nrun["purse"] = 5000\n${extra}`, 9, 2);
    await at("bride");
    rig(g, [10, 10, 10, 7]);
    py(g, 'p = run["purse"]; deal(run, bets_for(run)[0]); stand(run)');
    expect([run(g, '["hands"][0]["end"]'), py(g, 'run["purse"] - p')]).toEqual(["push", 0]);
    py(g, 'run["hands_left"] = hands_at_table(run) - 2; next_hand(run)');
    rig(g, [10, 10, 10, 7]);
    py(g, "deal(run, bets_for(run)[0]); stand(run)");
    expect(run(g, '["hands"][0]["end"]')).toBe("won");                       // her third hand may win
    await at("tithe");
    rig(g, [10, 10, 9, 9]);
    py(g, 'p = run["purse"]; deal(run, bets_for(run)[0]); stand(run)');
    expect(py(g, 'run["purse"] - p')).toBe(-py<number>(g, 'min_bet(run["floor"])'));
    await at("twins");
    rig(g, [10, 10, 9, 7, 2]);
    py(g, "deal(run, bets_for(run)[0]); stand(run)");
    expect([run<number[]>(g, '["dealer"]').length, run(g, '["hands"][0]["end"]')]).toEqual([3, "push"]);
    await at("worm");
    rig(g, [A, 9, K, 8]);
    py(g, "deal(run, bets_for(run)[0])");
    expect([py(g, 'total(run, run["hands"][0]["cards"])[0]'), py(g, 'is_blackjack(run, run["hands"][0])')]).toEqual([11, false]);
    await at("saint", 'run["relics"] = ["lucky_coin"]');
    expect(py(g, 'has(run, "lucky_coin")')).toBe(false);
    await at("saint", 'run["relics"] = ["lucky_coin", "myrrh_censer"]');
    expect([py(g, 'has(run, "lucky_coin")'), py(g, "curse(run) is None")]).toEqual([true, true]);
  });

  it("awards are earned where they happen, kept across every descent (even one that ends), and told once", async () => {
    const g = await start();
    await seat(g);
    rig(g, [A, 9, K, 7]);                                    // a blackjack
    py(g, "deal(run, 10)");
    expect(run(g, '["earned"]')).toEqual(["blackjack"]);
    expect(run(g, '["table_blackjacks"]')).toBe(1);                         // toward Thrice Blessed
    py(g, "keep()");
    step(g);
    expect(g.saved().awards).toEqual(["blackjack"]);
    expect(py(g, "[t[0] for t in global_vars.toasts]")).toEqual(["blackjack"]);
    py(g, "keep()");                                         // told once, not again
    expect(py(g, "len(global_vars.toasts)")).toBe(1);
    step(g, 220);                                            // the toast shows a few seconds and goes
    expect(py(g, "len(global_vars.toasts)")).toBe(0);
    // a doubled hand won; five cards won; a hand lost is counted for Spotless
    py(g, 'run["won"] = -1000; next_hand(run)');               // the toll out of reach: the table goes on
    rig(g, [6, 9, 5, 7, 10, 8]);
    py(g, "deal(run, 10); double(run)");
    expect(run(g, '["hands"][0]["end"]')).toBe("won");
    py(g, 'run["won"] = -1000; next_hand(run)');
    rig(g, [2, 10, 3, 6, 2, 4, 5, K]);
    py(g, "deal(run, 10); hit(run); hit(run); hit(run); stand(run)");
    expect(run(g, '["hands"][0]["end"]')).toBe("won");
    py(g, 'run["won"] = -1000; next_hand(run)');
    rig(g, [10, 10, 7, 9]);
    py(g, "deal(run, 10); stand(run)");
    expect(run(g, '["table_losses"]')).toBe(1);
    expect(run<string[]>(g, '["earned"]')).toEqual(["blackjack", "double", "charlie"]);
    // a Warden beaten without a hand lost, on the last hand: four at once
    py(g, "keep()");                                         // as every move does
    await seat(g, "", 1, 2);
    py(g, 'run["won"] = toll(run); run["hands_left"] = 0; leave_table(run)');
    expect(run<string[]>(g, '["earned"]')).toEqual(["chamber", "warden", "spotless", "last"]);
    py(g, "keep()");                                         // as every move does
    await seat(g, "", 1, 2);
    py(g, 'run["won"] = toll(run); run["hands_left"] = 3; run["table_losses"] = 1; leave_table(run)');
    expect(run<string[]>(g, '["earned"]')).toEqual(["chamber", "warden"]);
    py(g, "keep()");
    // what you hold, read as the descent is kept
    py(g, `run["earned"] = []; run["floor"] = 5; run["purse"] = MISER; run["relics"] = ["lucky_coin", "ledger", "death_mask", "fear_eater"]
run["rites"] = ["alms"]
for _ in range(RITES_FOR_AWARD):
    run["rites"] = ["alms"]
    use_rite(run, 0)
run["purse"] = MISER                                     # exactly: Alms added gold
keep()`);
    expect(run<string[]>(g, '["earned"]').sort()).toEqual(["floor3", "floor5", "miser", "relics", "rites"]);
    // the nerve breaking, and Resolve
    py(g, `def broke_awards():
    out = set()
    for b in range(40):
        r = new_run(b)
        r["dread"] = 100
        dread_full(r)
        out |= set(r["earned"])
    return sorted(out)`);
    expect(py(g, "broke_awards()")).toEqual(["broken", "resolve"]);
    // a descent that ends still keeps what it earned, and a reload has them all
    py(g, 'earn(run, "thrice"); lose(run, "dread"); keep()');
    step(g);
    expect(g.saved().run).toBeUndefined();
    const again = await start(g.saved());
    expect(py<string[]>(again, 'save_get("awards", [])')).toEqual(expect.arrayContaining(["blackjack", "double", "charlie", "chamber", "warden", "spotless", "last", "thrice"]));
  });

  it("pilgrims: only the Lamplighter until their awards open them; each brings what it says", async () => {
    const g = await start();
    expect(py(g, 'room_name()')).toBe("Title");
    expect(py(g, '[b.act for b in instances("Button")]')).toContain("awards");
    py(g, 'do_act("awards")');
    step(g, 3);
    expect(room(g)).toBe("Awards");
    press(g, "space");
    step(g, 3);
    expect(room(g)).toBe("Title");
    py(g, 'do_act("new")');
    step(g, 3);
    expect(room(g)).toBe("Pilgrims");
    expect(py(g, '[b.off for b in instances("Button") if b.act == "pilgrim"]')).toEqual([false, true, true, true, true, true]);
    py(g, 'do_act("pilgrim", "thief")');                         // locked: nothing happens
    step(g, 3);
    expect([room(g), py(g, "global_vars.run is None")]).toEqual(["Pilgrims", true]);
    const all = await start({ awards: ["floor3", "miser", "broken", "rites", "bottom"] });
    py(all, 'do_act("new")');
    step(all, 3);
    expect(py(all, '[b.off for b in instances("Button") if b.act == "pilgrim"]')).toEqual([false, false, false, false, false, false]);
    py(all, 'do_act("pilgrim", "thief")');
    step(all, 3);
    expect([room(all), py(all, 'pilgrim(global_vars.run)')]).toEqual(["Path", "thief"]);
    // what each brings
    py(g, `def brings(k):
    r = set_out(new_run(5), k)
    shuffle(r)
    sit(r)
    return {"relics": r["relics"], "rites": r["rites"], "traits": r["traits"], "purse": r["purse"], "dread": r["dread"],
            "shoe": len(r["pile"]), "low": sum(1 for i in r["pile"] if card(r, i)["rank"] in (2, 3)),
            "gilding": rite_price(r, "gilding")}`);
    type B = { relics: string[]; rites: string[]; traits: string[]; purse: number; dread: number; shoe: number; low: number; gilding: number };
    const b = (k: string) => py<B>(g, `brings("${k}")`);
    const lamp = b("lamplighter");
    expect(lamp).toMatchObject({ relics: [], rites: [], traits: [], purse: 100, shoe: 52, low: 8 });
    expect(b("gravedigger")).toMatchObject({ relics: ["grave_spade"], purse: 85, shoe: 44, low: 0 });
    expect(b("thief")).toMatchObject({ relics: ["crows_eye"], purse: 75, shoe: 52 });
    const pen = b("penitent");
    expect(pen).toMatchObject({ relics: ["tooth_rosary"], rites: ["candlemass"] });
    expect(pen.dread).toBe(lamp.dread - 2);
    const alc = b("alchemist");
    expect(alc.rites).toEqual(["gilding", "waxing"]);
    expect(alc.gilding).toBeLessThan(lamp.gilding);
    expect(b("heretic")).toMatchObject({ relics: ["blood_chalice", "fear_eater"], traits: ["shaking"] });
  });

  it("a bot playing by the usual chart, buying relics, gets a few floors down, not for ever and not nowhere", async () => {
    const g = await start();
    const floors = py<number[]>(g, BOT + "\n[descent(s) for s in range(40)]");
    floors.sort((a, b) => a - b);
    const median = floors[20]!;
    console.log("wickjack bot floors:", floors.join(" "));
    expect(median).toBeGreaterThanOrEqual(3);
    expect(median).toBeLessThanOrEqual(8);
    expect(floors.at(-1)!).toBeGreaterThanOrEqual(8);   // relics carry the lucky ones deep…
    expect(floors.at(-1)!).toBeLessThanOrEqual(40);      // …but the tolls outgrow them in the end
  }, 120_000);
});

/** A player who knows the usual chart (hard totals, soft totals, pairs) and bets big when
 * the toll is near, played through the rules alone. */
const BOT = `
def up_value():
    r = global_vars.run
    if r["dealer"][0] in r["hidden"]:
        return 10
    return card_value(card(r, r["dealer"][0])["rank"])

def choose(r):
    h = hand_now(r)
    up = up_value()
    if can_split(r):
        rank = card(r, h["cards"][0])["rank"]
        if rank in (14, 8) or (rank == 9 and up not in (7, 10, 11)) or (rank in (2, 3, 6, 7) and up <= 6):
            return "split"
    k = known_total(r, h)
    t, soft = k if k is not None else (14, False)
    if soft:
        if t >= 19:
            return "stand"
        if t == 18:
            return "stand" if up <= 8 else "hit"
        return "double" if (up in (5, 6) and can_double(r)) else "hit"
    if t >= 17:
        return "stand"
    if t >= 13:
        return "stand" if up <= 6 else "hit"
    if t == 12:
        return "stand" if up in (4, 5, 6) else "hit"
    if t in (10, 11) and can_double(r) and up < t:
        return "double"
    return "hit"

def descent(seed):
    r = new_run(seed)
    global_vars.run = r
    guard = 0
    while r["stage"] != "lost" and guard < 3000:
        guard += 1
        if r["broke"]:
            read_break(r)
        elif r["stage"] == "won":
            go_deeper(r)
        elif r["stage"] == "path":
            sit(r)
        elif r["stage"] == "bet":
            bets = [b for b in bets_for(r) if b <= r["purse"]]
            need = toll(r) - r["won"]
            big = [b for b in bets if b >= need]
            deal(r, big[0] if big else bets[-1])
        elif r["stage"] == "play":
            {"hit": hit, "stand": stand, "double": double, "split": split}[choose(r)](r)
        elif r["stage"] == "settled":
            next_hand(r)
        elif r["stage"] == "shop":
            shop(r)
        elif r["stage"] == "camp":
            make_camp(r, "rest" if r["dread"] >= 35 else "scavenge")
        if r["stage"] in ("bet", "play"):
            for i, k in enumerate(r["rites"]):
                if (k == "candlemass" and r["dread"] >= 60) or k == "alms":
                    use_rite(r, i)
                    break
    return r["floor"]

LIKED = ["myrrh_censer", "crows_eye", "severed_hand", "black_mirror", "lucky_coin", "beggars_cup", "saints_ash",
         "tallow_idol", "bone_lantern", "death_mask", "tooth_rosary", "fear_eater", "burial_shroud"]

def shop(r):
    """Buys the relic it likes best that leaves three biggest bets in the purse, and a
    Candlemass when Dread is high."""
    keep_back = 3 * max_bet(r["floor"])
    for slot in ("r0", "r1"):
        w = ware(r, slot)
        if w and w[1] in LIKED and r["purse"] - w[2] >= keep_back and not why_not(r, slot):
            buy(r, slot)
    for slot in ("g0", "g1"):
        w = ware(r, slot)
        if w and w[1] in ("candlemass", "alms") and r["purse"] - w[2] >= keep_back and not why_not(r, slot):
            buy(r, slot)
    leave_shop(r)
`;
