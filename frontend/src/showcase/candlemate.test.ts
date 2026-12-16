/**
 * Candlemate, chess in Gloomwick's dark, played headless in the real Pyodide: every legal
 * move (perft against the known counts), castling, en passant and promotion, every way a game
 * ends, moving by click, drag and keys, the dark thinking a little each step, Dread, the fog,
 * the piece that won't obey, every Warden's curse, saving mid-match, questions only on your
 * move, and the descent from door to door.
 * Runs when the game has been built (python3 showcase/candlemate/build.py).
 */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const BUILT = resolve(__dirname, "../../../showcase/candlemate/out/project.json");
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
const run = <T = never>(g: Game, what: string) => py<T>(g, `global_vars.run${what}`);
function press(g: PythonGame, key: string) {
  g.engine.input.keyDown(KEY_CODE.get(key)!);
  step(g);
  g.engine.input.keyUp(KEY_CODE.get(key)!);
  step(g);
}
/** The middle of a square on the screen, by its name (e2). */
function at(name: string): [number, number] {
  const f = "abcdefgh".indexOf(name[0]!);
  const r = Number(name[1]) - 1;
  return [262 + f * 64 + 32, 32 + (7 - r) * 64 + 32];
}
function click(g: PythonGame, name: string) {
  const [x, y] = at(name);
  g.engine.input.mouseMove(x, y);
  step(g);
  g.engine.input.mouseDown(0);
  step(g);
  g.engine.input.mouseUp(0);
  step(g);
}
function drag(g: PythonGame, from: string, to: string) {
  const [x1, y1] = at(from);
  const [x2, y2] = at(to);
  g.engine.input.mouseMove(x1, y1);
  step(g);
  g.engine.input.mouseDown(0);
  step(g);
  g.engine.input.mouseMove(x2, y2);
  step(g);
  g.engine.input.mouseUp(0);
  step(g);
}
/** Steps until it's your move again (the dark has thought and moved), or the match is over. */
function awaitDark(g: Game, most = 3000) {
  let n = 0;
  while (n < most && run(g, '["stage"]') === "play" && !py<boolean>(g, "yours(global_vars.run)")) {
    step(g);
    n++;
  }
  step(g, 20);           // the pieces slide home
  return n;
}
/** A new descent at a match (floor, room), with `extra` Python run first, then `after` once seated. */
async function seat(g: Game, extra = "", floor = 1, roomAt = 0, after = "") {
  py(g, `global_vars.run = new_run(7)\nrun = global_vars.run\nrun["floor"] = ${floor}\nrun["room"] = ${roomAt}\n${extra}\nsit(run)\n${after}\nkeep()`);
  py(g, 'room_goto("Board")');
  step(g, 3);
  expect(room(g)).toBe("Board");
}
/** Set the match's position (FEN), as if it had just begun there. */
function setFen(g: Game, fen: string) {
  py(g, `run = global_vars.run\nrun["fen"] = ${JSON.stringify(fen)}\nrun["keys"] = [key_of(position(run))]\nrun["last"] = None\nsync_pieces(True)`);
}
const names = (g: Game, fen: string) =>
  py<string[]>(g, `sorted(move_name(m) for m in legal_moves(from_fen(${JSON.stringify(fen)})))`);

describe.runIf(have)("Candlemate", () => {
  it("knows every legal move: perft from six positions matches the known counts", async () => {
    const g = await start();
    const cases: [string, number[]][] = [
      ["rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", [20, 400, 8902]],
      ["r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", [48, 2039]],
      ["8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", [14, 191, 2812]],
      ["r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", [6, 264]],
      ["rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", [44, 1486]],
      ["r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10", [46, 2079]],
    ];
    for (const [fen, want] of cases) {
      const got = py<number[]>(g, `[perft(from_fen(${JSON.stringify(fen)}), d) for d in range(1, ${want.length + 1})]`);
      expect(got, fen).toEqual(want);
      expect(py(g, `to_fen(from_fen(${JSON.stringify(fen)}))`)).toBe(fen);
    }
  }, 120_000);

  it("castling, en passant and promotion work, and moves are written as a player writes them", async () => {
    const g = await start();
    // castling both ways; not through an attacked square; the rook comes round
    expect(names(g, "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")).toEqual(expect.arrayContaining(["e1g1", "e1c1"]));
    const through = names(g, "r3k2r/8/8/8/8/8/5r2/R3K2R w KQkq - 0 1");
    expect(through).not.toContain("e1g1");
    expect(through).toContain("e1c1");
    expect(py(g, 'p = from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")\nm = move_named(p, "e1g1")\n[san(p, m), to_fen(make(p, m))]'))
      .toEqual(["O-O", "r3k2r/8/8/8/8/8/8/R4RK1 b kq - 1 1"]);
    // en passant takes the pawn beside, not the one on the square
    expect(py(g, 'p = from_fen("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")\nm = move_named(p, "e5d6")\n[san(p, m), to_fen(make(p, m))]'))
      .toEqual(["exd6", "4k3/8/3P4/8/8/8/8/4K3 b - - 0 1"]);
    // promotion: four choices; a check is marked
    expect(names(g, "4k3/P7/8/8/8/8/8/4K3 w - - 0 1").filter((n) => n.startsWith("a7a8"))).toEqual(["a7a8b", "a7a8n", "a7a8q", "a7a8r"]);
    expect(py(g, 'p = from_fen("4k3/P7/8/8/8/8/8/4K3 w - - 0 1")\nsan(p, move_named(p, "a7a8q"))')).toBe("a8=Q+");
    // two knights able to reach one square say which; mate is marked
    expect(py(g, 'p = from_fen("4k3/8/8/8/8/8/8/1N2KN2 w - - 0 1")\nsan(p, move_named(p, "b1d2"))')).toBe("Nbd2");
    expect(py(g, 'p = from_fen("6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1")\nsan(p, move_named(p, "d1d8"))')).toBe("Rd8#");
    // a rook taken on its corner takes that side's castling with it
    expect(py(g, 'p = from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")\nmake(p, move_named(p, "a1a8"))["castle"]')).toBe("Kk");
  });

  it("every way a game ends: checkmate, stalemate, fifty moves, repetition, too little to mate", async () => {
    const g = await start();
    await seat(g);
    py(g, 'for n in ("f2f3", "e7e5", "g2g4", "d8h4"):\n    play(run, move_named(position(run), n))');
    expect([run(g, '["stage"]'), run(g, '["result"]'), run(g, '["why"]')]).toEqual(["over", "lost", "checkmate"]);
    const end = (fen: string, keys = "[]") => py<[number, string] | undefined>(g, `outcome(from_fen(${JSON.stringify(fen)}), ${keys})`) ?? null;
    expect(end("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")).toEqual([0, "stalemate"]);
    expect(end("4k3/8/8/8/8/8/4P3/4K3 w - - 100 80")).toEqual([0, "fifty moves"]);
    expect(end("8/8/8/4k3/8/8/8/3NK3 w - - 0 1")).toEqual([0, "too little left to mate"]);
    expect(end("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1")).toBeNull();
    const k = py<string>(g, 'key_of(from_fen("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1"))');
    expect(end("4k3/8/8/8/8/8/4P3/4K3 w - - 9 9", JSON.stringify([k, "x", k, "y", k]))).toEqual([0, "repetition"]);
  });

  it("you move by clicking, dragging or the keys; the dark answers a while later, never all at once", async () => {
    const g = await start();
    await seat(g);
    click(g, "e2");
    expect(py(g, "global_vars.sel")).toBe(py(g, 'square_named("e2")'));
    click(g, "e4");
    expect(run(g, '["moves"]')).toEqual(["e4"]);
    step(g);
    expect(py(g, "yours(global_vars.run)")).toBe(false);         // not answered at once
    const steps = awaitDark(g);
    expect(steps).toBeGreaterThanOrEqual(py<number>(g, "THINK_LEAST") - 3);   // counted from a step or two after
    expect(run<string[]>(g, '["moves"]').length).toBe(2);
    drag(g, "g1", "f3");
    expect(run<string[]>(g, '["moves"]')[2]).toBe("Nf3");
    awaitDark(g);
    // the keys: the box starts on e2; left to d2, Space, up twice, Space
    press(g, "left");
    press(g, "space");
    press(g, "up");
    press(g, "up");
    press(g, "space");
    expect(run<string[]>(g, '["moves"]')[4]).toBe("d4");
    // a move that isn't legal does nothing
    awaitDark(g);
    const before = run<string[]>(g, '["moves"]').length;
    click(g, "a2");
    click(g, "a5");
    expect(run<string[]>(g, '["moves"]').length).toBe(before);
    // a deep think (floor 6 looks three moves ahead) is spread over many steps, never one
    await seat(g, "", 6, 2);
    click(g, "e2");
    click(g, "e4");
    step(g);
    expect(py(g, 'instances("Board")[0].thought is not None')).toBe(true);
    awaitDark(g);
    expect(run<string[]>(g, '["moves"]').length).toBe(2);
  }, 60_000);

  it("a pawn reaching the far side asks what it becomes", async () => {
    const g = await start();
    await seat(g);
    setFen(g, "7k/P7/8/8/8/8/8/4K3 w - - 0 1");
    step(g, 3);
    click(g, "a7");
    click(g, "a8");
    expect(py(g, "global_vars.pending")).toBe("a7a8");
    expect(py<number[]>(g, '[b.piece for b in instances("Button") if b.act == "promote"]')).toEqual([5, 4, 3, 2]);
    py(g, 'do_act("promote", KNIGHT)');
    expect(py(g, 'position(global_vars.run)["b"][square_named("a8")]')).toBe(2);
    expect(run<string[]>(g, '["moves"]')).toEqual(["a8=N"]);
  });

  it("Dread: your pieces taken raise it, theirs taken ease it, a check raises it, and each result moves it", async () => {
    const g = await start();
    await seat(g);
    expect(run(g, '["dread"]')).toBe(3);                                       // the Hall sat down to
    setFen(g, "4k3/8/8/3q4/8/8/3R4/4K3 w - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d2d5"))');   // you take their queen
    expect(run(g, '["dread"]')).toBe(16);
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5d2"))');   // they take your rook
    expect(run(g, '["dread"]')).toBe(24);
    setFen(g, "4k3/8/8/3q4/8/8/8/4K3 b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5e5"))');   // check
    expect(run(g, '["dread"]')).toBe(22);
    for (const [r, d] of [["won", -5], ["drawn", 15], ["lost", 35]] as const) {
      await seat(g, "", 1, 0, 'run["dread"] = 40');
      py(g, `finish_match(run, "${r}", "x")`);
      expect(run(g, '["dread"]')).toBe(40 + d);
    }
    await seat(g, "", 1, 2, 'run["dread"] = 40');                               // a Warden beaten
    py(g, 'finish_match(run, "won", "checkmate")');
    expect(run(g, '["dread"]')).toBe(40 - 5 - 15);
    // full Dread ends the descent at once, even mid-match
    await seat(g, "", 1, 0, 'run["dread"] = 99');
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'play(run, move_named(position(run), "d5d2"))');
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "dread"]);
  });

  it("Fearful, a fog hides the dark's pieces your own can't see; its last move and a check always show", async () => {
    const g = await start();
    await seat(g, "", 1, 0, 'run["dread"] = 30');
    expect(py(g, "fogged(run)")).toBe(false);                                   // Uneasy: no fog yet
    py(g, 'run["dread"] = 60');
    expect(py(g, "fogged(run)")).toBe(true);
    const see = (n: string) => py<boolean>(g, `can_see(global_vars.run, square_named("${n}"))`);
    expect([see("e2"), see("e4"), see("a8"), see("e7")]).toEqual([true, true, false, false]);
    py(g, 'play(run, move_named(position(run), "e2e4"))\nplay(run, move_named(position(run), "b8c6"))');
    expect(see("c6")).toBe(true);                                               // the dark's last move
    setFen(g, "b3k3/8/8/8/8/8/8/7K w - - 0 1");
    expect(see("a8")).toBe(true);                                               // checking your King from afar
    // a piece in the fog isn't drawn, and can't be told from the moves list
    py(g, 'setattr(global_vars, "drawn", [])');
    expect(py(g, "fogged(global_vars.run)")).toBe(true);
  });

  it("Haunted, one piece of yours (never the King) won't obey each move; the same one after a reload", async () => {
    const g = await start();
    await seat(g, "", 1, 0, 'run["dread"] = 80');
    const u = py<number>(g, "unruly(run)");
    expect(u).not.toBeNull();
    expect(py(g, `abs(position(run)["b"][${u}])`)).not.toBe(6);
    expect(py(g, `any(m[0] == ${u} for m in your_moves(run))`)).toBe(false);
    expect(py(g, `any(m[0] == ${u} for m in legal_moves(position(run)))`)).toBe(true);
    py(g, "keep()");
    step(g);
    const again = await start(g.saved());
    expect(py(again, "load_run() and unruly(global_vars.run)")).toBe(u);
    // pressing it says so
    const name = py<string>(g, `name_of(${u})`);
    click(g, name);
    expect(run(g, '["said"]')).toEqual(["It won't obey you."]);
    // a King with no moves of its own and one piece that can move: that piece obeys
    setFen(g, "7k/8/8/8/8/p7/P7/KN6 w - - 0 1");
    expect(py(g, "unruly(run)") ?? null).toBeNull();
  });

  it("every Warden's curse does what it says", async () => {
    const g = await start();
    const warden = (k: string, after = "") => seat(g, `run["wardens"] = ["${k}"] * 7`, 1, 2, after);
    const sq = (n: string) => py<number>(g, `position(global_vars.run)["b"][square_named("${n}")]`);
    await warden("abbess");
    expect([sq("c1"), sq("f1")]).toEqual([0, 0]);
    await warden("hound");
    expect([sq("a7"), sq("h7"), sq("b7")]).toEqual([-2, -2, -1]);
    await warden("king");
    expect(py(g, 'position(run)["castle"]')).toBe("kq");
    setFen(g, "r3k2r/8/8/8/8/8/8/R3K2R w kq - 0 1");
    expect(py<string[]>(g, "[move_name(m) for m in your_moves(run)]")).not.toContain("e1g1");
    expect(py(g, "mind_of(run)")).toEqual([3, 160]);
    await warden("choir");
    setFen(g, "7k/P7/8/8/8/8/8/4K3 w - - 0 1");
    expect(py<string[]>(g, '[move_name(m) for m in your_moves(run) if m[0] == square_named("a7")]')).toEqual(["a7a8n"]);
    await warden("mire");
    expect(py<string[]>(g, "[move_name(m) for m in your_moves(run)]")).not.toContain("e2e4");
    expect(py<string[]>(g, "[move_name(m) for m in your_moves(run)]")).toContain("e2e3");
    await warden("lantern");
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5d2"))');
    expect(run(g, '["dread"]')).toBe(27);
    await warden("bell");
    py(g, `run["dread"] = 20
for f in "abcdefgh":                           # eight moves of yours, none repeating
    play(run, move_named(position(run), f + "2" + f + "3"))
    if f != "h":
        play(run, move_named(position(run), f + "7" + f + "6"))`);
    expect([run(g, '["dread"]'), run(g, '["said"]')]).toEqual([24, ["The bell tolls."]]);
  });

  it("keeps the match after every move: a reload has the same position, and the dark thinks the same thought", async () => {
    const g = await start();
    await seat(g, "", 2, 1);
    click(g, "e2");
    click(g, "e4");
    step(g);
    const again = await start(g.saved());
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Board");
    expect(run(again, '["fen"]')).toBe(run(g, '["fen"]'));
    awaitDark(g);
    awaitDark(again);
    expect(run(again, '["moves"]')).toEqual(run(g, '["moves"]'));
    // the noisiest dark, asked the same thought five times, thinks it five times
    await seat(g);
    py(g, 'play(run, move_named(position(run), "e2e4"))');
    const thoughts = py<string[]>(g, "[move_name(think_all(dark_thought(run))) for _ in range(5)]");
    expect(new Set(thoughts).size).toBe(1);
  }, 60_000);

  it("asks a question only on your move with the board still: never while the dark thinks or a piece is in hand", async () => {
    const g = await start();
    await seat(g, "", 6, 0);
    step(g, 20);
    g.questionOk.length = 0;
    click(g, "e2");
    click(g, "e4");
    step(g, 19);                                // the board still (the slide eases in), the dark still thinking (24 at least)
    expect(py(g, "still() and not yours(global_vars.run)")).toBe(true);
    expect(g.questionOk.at(-1)).toBe(false);
    awaitDark(g);
    expect(g.questionOk.at(-1)).toBe(true);
    const [x, y] = at("d2");
    g.engine.input.mouseMove(x, y);
    step(g);
    g.engine.input.mouseDown(0);
    step(g, 2);
    expect(g.questionOk.at(-1)).toBe(false);                                    // a piece in hand
    g.engine.input.mouseUp(0);
  });

  it("the dark yields a game it can't save; you can yield too", async () => {
    const g = await start();
    await seat(g);
    setFen(g, "4k3/8/8/8/8/8/PPPPPPPP/RNBQKBNR b KQ - 0 30");
    py(g, 'run["moves"] = ["x"] * 41');
    step(g, 3);
    expect([run(g, '["stage"]'), run(g, '["result"]'), run(g, '["why"]')]).toEqual(["over", "won", "the dark yields"]);
    await seat(g);
    py(g, 'do_act("yield")');
    expect([run(g, '["stage"]'), run(g, '["result"]')]).toEqual(["over", "lost"]);
  });

  it("from door to door: a match done goes on to the next; after the Warden's, the floor below; Dread full ends it", async () => {
    const g = await start();
    py(g, 'do_act("new")');
    step(g, 3);
    expect(room(g)).toBe("Path");
    py(g, 'do_act("sit")');
    step(g, 3);
    expect(room(g)).toBe("Board");
    py(g, 'finish_match(global_vars.run, "won", "checkmate")\nset_buttons()');
    step(g);
    press(g, "enter");
    step(g, 3);
    expect([room(g), run(g, '["room"]'), run(g, '["cleared"]["result"]')]).toEqual(["Path", 1, "won"]);
    py(g, 'global_vars.run["room"] = 2\ndo_act("sit")');
    step(g, 3);
    py(g, 'finish_match(global_vars.run, "lost", "checkmate")\ndo_act("on")');
    step(g, 3);
    expect([room(g), run(g, '["floor"]'), run(g, '["room"]')]).toEqual(["Path", 2, 0]);
    expect(g.saved().deepest).toBe(2);
    py(g, 'do_act("sit")');
    step(g, 3);
    py(g, 'global_vars.run["dread"] = 99\nfinish_match(global_vars.run, "drawn", "repetition")\nset_buttons()');
    step(g, 2);
    expect(run(g, '["stage"]')).toBe("lost");
    py(g, 'do_act("on")');
    step(g, 3);
    expect(room(g)).toBe("End");
    expect(g.saved().run).toBeUndefined();
  });

  it("the dark always takes a mate in one, and grows stronger deeper down", async () => {
    const g = await start();
    const choose = (fen: string, depth: number, noise: number, seed: number) =>
      py<string>(g, `move_name(think_all(think(from_fen(${JSON.stringify(fen)}), ${depth}, ${noise}, "s${seed}")))`);
    const mateIn1 = "3r2k1/8/8/8/8/8/5PPP/6K1 b - - 0 1";
    for (let s = 0; s < 6; s++) expect(choose(mateIn1, 1, 300, s)).toBe("d8d1");
    // a queen left hanging: the deepest dark always takes it; the first floor's sometimes doesn't see the best
    const hanging = "rnb1kbnr/pppp1ppp/8/4p1q1/3P4/2N5/PPP1PPPP/R1BQKBNR w KQkq - 0 1";
    for (let s = 0; s < 4; s++) expect(choose(hanging, 3, 10, s)).toBe("c1g5");
    const minds = py<[number, number][][]>(g, "MINDS");
    const flat = minds.flat();
    expect(flat[0]![0]).toBe(1);
    expect(flat[0]![1]).toBeGreaterThan(flat.at(-1)![1]);
    expect(flat.at(-1)![0]).toBeGreaterThan(flat[0]![0]);
  }, 60_000);
});
