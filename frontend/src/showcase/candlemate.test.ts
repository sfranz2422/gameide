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
    // full Dread with a Scar borne ends the descent at once, even mid-match
    await seat(g, "", 1, 0, 'run["dread"] = 99\nrun["traits"] = ["hopeless"]');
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

  it("from door to door: a match done goes on to the next; after the Warden's, the floor below; Dread full with a Scar ends it", async () => {
    const g = await start();
    py(g, 'do_act("new")');
    step(g, 3);
    expect(room(g)).toBe("Pilgrims");
    press(g, "enter");                                                          // the Lamplighter goes down
    step(g, 3);
    expect([room(g), run(g, '["pilgrim"]')]).toEqual(["Path", "lamplighter"]);
    py(g, 'do_act("sit")');
    step(g, 3);
    expect(room(g)).toBe("Board");
    py(g, 'finish_match(global_vars.run, "won", "checkmate")\nset_buttons()');
    step(g);
    press(g, "enter");
    step(g, 3);
    expect([room(g), run(g, '["room"]'), run(g, '["cleared"]["result"]')]).toEqual(["Peddler", 1, "won"]);
    press(g, "enter");                                                          // on, past the stall
    step(g, 3);
    expect(room(g)).toBe("Path");
    py(g, 'global_vars.run["room"] = 2\ndo_act("sit")');
    step(g, 3);
    py(g, 'finish_match(global_vars.run, "lost", "checkmate")\ndo_act("on")');
    step(g, 3);
    expect([room(g), run(g, '["floor"]'), run(g, '["room"]')]).toEqual(["Peddler", 2, 0]);
    py(g, 'do_act("leave")');                                                    // after a Warden's: the camp
    step(g, 3);
    expect(room(g)).toBe("Camp");
    py(g, 'do_act("camp", "scavenge")');
    step(g, 3);
    expect([room(g), run(g, '["gold"]')]).toEqual(["Path", py<number>(g, "START_GOLD + GOLD_WON['hall'] + CAMP_GOLD")]);
    expect(g.saved().deepest).toBe(2);
    py(g, 'do_act("sit")');
    step(g, 3);
    // Dread full with a Scar already borne: the candle goes out (without one, the nerve breaks: below)
    py(g, 'global_vars.run["dread"] = 99\nglobal_vars.run["traits"] = ["shaking"]\nfinish_match(global_vars.run, "drawn", "repetition")\nset_buttons()');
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

  // ---------------------------------------------------------------- phase 2

  it("a match won pays gold by its chamber and floor; a draw a little; a loss nothing", async () => {
    const g = await start();
    const paid = async (floor: number, at: number, result: string, why = "checkmate", relics = "[]", after = "") => {
      await seat(g, `run["relics"] = ${relics}`, floor, at, after);
      py(g, `finish_match(run, "${result}", "${why}")`);
      return run<number>(g, '["paid"]');
    };
    expect(await paid(1, 0, "won")).toBe(5);
    expect(await paid(1, 1, "won")).toBe(6);
    expect(await paid(3, 2, "won")).toBe(12);
    expect(await paid(3, 0, "drawn", "repetition")).toBe(2);
    expect(await paid(3, 0, "lost")).toBe(0);
    expect(await paid(3, 0, "won", "the dark yields", '["lucky_coin"]')).toBe(10);
    expect(await paid(3, 2, "won", "the dark yields", '["beggars_cup"]')).toBe(20);
    expect(await paid(3, 0, "won", "checkmate", '["death_mask"]')).toBe(10);
    expect(await paid(3, 0, "won", "the dark yields", "[]", 'run["gilded"] = True')).toBe(14);
    expect(run(g, '["gold"]')).toBe(py<number>(g, "START_GOLD") + 14);
  });

  it("a match won by the mouse has a button on: mate, then click On, deeper (students found none)", async () => {
    const g = await start();
    await seat(g);
    setFen(g, "6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1");
    step(g, 3);
    drag(g, "a1", "a8");                                    // Ra8, mate
    step(g, 30);
    expect([run(g, '["stage"]'), run(g, '["result"]')]).toEqual(["over", "won"]);
    const on = py<[number, number] | null>(g, '([[b.x + b.wide / 2, b.y + b.high / 2] for b in instances("Button") if b.act == "on"] or [None])[0]') ?? null;
    expect(on).not.toBe(null);
    g.engine.input.mouseMove(...on!);
    step(g);
    g.engine.input.mouseDown(0);
    step(g);
    g.engine.input.mouseUp(0);
    step(g, 4);
    expect(room(g)).toBe("Peddler");
  });

  it("the Peddler: the same wares after a reload; a recruit stands on your third rank from the next match", async () => {
    const g = await start();
    await seat(g, 'run["gold"] = 100');
    py(g, 'finish_match(run, "won", "checkmate")\ndo_act("on")');
    step(g, 3);
    expect(room(g)).toBe("Peddler");
    const wares = py<unknown[]>(g, "[ware(global_vars.run, s) for s in SLOTS]");
    const again = await start(g.saved());
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Peddler");
    expect(py<unknown[]>(again, "[ware(global_vars.run, s) for s in SLOTS]")).toEqual(wares);
    // a stock is the seed's: stocked again from the same place, the same wares
    expect(py(g, 'r = global_vars.run\nstock(r)\nfirst = [ware(r, s) for s in SLOTS]\nstock(r)\nfirst == [ware(r, s) for s in SLOTS]')).toBe(true);
    // buy the recruit by pressing its button
    py(g, 'global_vars.run["shop"]["recruit"] = KNIGHT');
    step(g);
    const b = py<[number, number]>(g, '[[b.x + 5, b.y + 5] for b in instances("Button") if b.act == "buy" and b.arg == "p0"][0]');
    g.engine.input.mouseMove(b[0], b[1]);
    step(g);
    g.engine.input.mouseDown(0);
    step(g);
    g.engine.input.mouseUp(0);
    step(g);
    expect(run(g, '["army"]')).toEqual([2]);
    expect(run(g, '["gold"]')).toBe(100 + 5 - 9);
    expect(py(g, 'why_not(global_vars.run, "p0")')).toBe("Sold");
    py(g, 'do_act("leave")\ndo_act("sit")');
    step(g, 3);
    expect(py(g, 'position(global_vars.run)["b"][square_named("b3")]')).toBe(2);
    // four at most; relics to sell; a fresh stock costs more each time
    py(g, 'run = global_vars.run\nrun["army"] = [2, 3, 4, 5]\nrun["stage"] = "shop"\nopen_shop(run)\nrun["shop"]["recruit"] = 1');
    expect(py(g, 'why_not(global_vars.run, "p0")')).toBe("Your third rank is full");
    const price = py<number>(g, "reroll_price(global_vars.run)");
    py(g, "reroll(global_vars.run)");
    expect(py<number>(g, "reroll_price(global_vars.run)")).toBeGreaterThan(price);
    const purse = run<number>(g, '["gold"]');
    py(g, 'run["relics"] = ["lucky_coin"]\nsell(run, 0)');
    expect(run(g, '["relics"]')).toEqual([]);
    expect(run(g, '["gold"]')).toBe(purse + 4);
    py(g, 'run["relics"] = ["ledger"]');
    expect(py(g, 'recruit_price(run, QUEEN)')).toBe(18);                       // the Gambler's Ledger
  });

  it("the dark brings a host of its own deeper down, and yields only when far behind where it began", async () => {
    const g = await start();
    await seat(g, "", 2);
    expect(py(g, "host(run)")).toEqual([]);
    await seat(g, "", 4);
    expect(py(g, '[position(run)["b"][square_named(n)] for n in ("b6", "g6")]')).toEqual([-2, -3]);
    expect(py(g, "host(run)")).toEqual([2, 3]);
    await seat(g, "", 9);
    expect(py(g, "host(run)")).toEqual([2, 3, 4, 5]);
    // your four recruits put you a Queen and more ahead: a level game isn't yielded for that
    await seat(g, 'run["army"] = [5, 4, 3, 2]', 1);
    py(g, 'play(run, move_named(position(run), "e2e4"))\nrun["moves"] = ["x"] * 41');
    expect(py(g, "the_dark_yields(run)")).toBe(false);
  });

  it("every relic bends its rule", async () => {
    const g = await start();
    const relic = (k: string, floor = 1, at = 0, after = "") => seat(g, `run["relics"] = ["${k}"]`, floor, at, after);
    await relic("crows_eye", 1, 0, 'run["dread"] = 80');
    expect(py(g, "fogged(run)")).toBe(false);
    await relic("bone_lantern", 1, 0, 'run["dread"] = 80');
    setFen(g, "4k3/8/8/8/8/8/8/R2QK3 w - - 0 1");
    expect(py(g, "unruly(run)") ?? null).toBeNull();                             // only the Queen and Rook could
    await relic("severed_hand");
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5d2"))');
    expect(run(g, '["dread"]')).toBe(20);
    await relic("saints_ash", 1, 2);
    expect(run(g, '["dread"]')).toBe(0);
    await relic("tooth_rosary");
    setFen(g, "4k3/8/8/3q4/8/8/3R4/4K3 w - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d2d5"))');
    expect(run(g, '["dread"]')).toBe(20 - 4 - 2 - 0);
    await relic("blood_chalice");
    setFen(g, "4k3/8/8/3q4/8/8/3R4/4K3 w - - 0 1");
    py(g, 'run["dread"] = 30; play(run, move_named(position(run), "d2d5"))');
    expect(run(g, '["dread"]')).toBe(30 - 4 - 10);
    await relic("black_mirror");
    setFen(g, "4k3/8/8/3q4/8/8/8/4K3 b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5e5"))');
    expect(run(g, '["dread"]')).toBe(20);
    await relic("grave_spade");
    expect(py(g, 'position(run)["b"][square_named("h7")]')).toBe(0);
    for (const [k, r, d] of [["last_rites", "lost", 20], ["burial_shroud", "drawn", 0], ["fear_eater", "won", -11]] as const) {
      await relic(k, 1, 0, 'run["dread"] = 40');
      py(g, `finish_match(run, "${r}", "x")`);
      expect(run(g, '["dread"]'), k).toBe(40 + d);
    }
    await relic("tallow_idol", 1, 0, 'run["dread"] = 40');
    py(g, 'finish_match(run, "drawn", "repetition")');
    expect([run(g, '["result"]'), run(g, '["dread"]'), run(g, '["paid"]')]).toEqual(["won", 35, 5]);
    await relic("headsman_hood");
    setFen(g, "4k3/8/8/8/8/8/PPPPP3/RNBQK3 b Q - 0 1");
    py(g, 'run["moves"] = ["x"] * 25');
    expect(py(g, "the_dark_yields(run)")).toBe(true);
    await relic("myrrh_censer", 1, 2, 'run["wardens"] = ["abbess"] * 7');
    expect(py(g, '[curse(run), position(run)["b"][square_named("c1")]]')).toEqual([null, 3].map((v) => v ?? undefined));
  });

  it("the Twin Candles take back a move once a match, Dread and all", async () => {
    const g = await start();
    await seat(g, 'run["relics"] = ["twin_candles"]');
    const fen = run<string>(g, '["fen"]');
    const dread = run<number>(g, '["dread"]');
    click(g, "e2");
    click(g, "e4");
    awaitDark(g);
    py(g, 'global_vars.run["dread"] += 10');                                   // as if the dark's reply had frightened you
    expect(py(g, "candles_ready(global_vars.run)")).toBe(true);
    py(g, 'do_act("candles")');
    step(g, 20);
    expect([run(g, '["fen"]'), run(g, '["moves"]'), run(g, '["dread"]')]).toEqual([fen, [], dread]);
    expect(py(g, 'len([o for o in instances("Piece") if not o.leaving])')).toBe(32);
    expect(py(g, '[o.p for o in instances("Piece") if not o.leaving and o.s == square_named("e2")]')).toEqual([1]);
    click(g, "d2");
    click(g, "d4");
    awaitDark(g);
    expect(py(g, "candles_ready(global_vars.run)")).toBe(false);                // once a match
  }, 60_000);

  it("the Raven Quill shows a good move you may make, once a match", async () => {
    const g = await start();
    await seat(g, 'run["relics"] = ["raven_quill"]\nrun["wardens"] = ["mire"] * 7', 1, 2);
    setFen(g, "4k3/8/8/3q4/8/8/3R4/4K3 w - - 0 1");
    step(g, 2);
    py(g, 'do_act("hint")');
    step(g, 30);
    expect(py(g, "move_name(global_vars.hint)")).toBe("d2d5");                   // take the Queen
    expect(py(g, "hint_ready(global_vars.run)")).toBe(false);
    // a curse's move is never suggested: under the Weeping Choir a pawn becomes only a Knight
    await seat(g, 'run["relics"] = ["raven_quill"]\nrun["wardens"] = ["choir"] * 7', 1, 2);
    setFen(g, "7k/P7/8/8/8/8/8/4K3 w - - 0 1");
    step(g, 2);
    py(g, 'do_act("hint")');
    step(g, 60);
    expect(py(g, "global_vars.hint in your_moves(global_vars.run)")).toBe(true);
    expect(py(g, "move_name(global_vars.hint)")).not.toBe("a7a8q");
  }, 60_000);

  it("every rite does what it says, once", async () => {
    const g = await start();
    const rite = (k: string, after = "") => seat(g, `run["rites"] = ["${k}"]`, 3, 0, after);
    await rite("burning");
    const minors = () => py<number>(g, 'sum(1 for s in SQUARES if position(run)["b"][s] in (-KNIGHT, -BISHOP))');
    const before = minors();
    py(g, 'do_act("rite", 0)');
    expect([minors(), run(g, '["rites"]')]).toEqual([before - 1, []]);
    await rite("raising");
    py(g, 'play(run, move_named(position(run), "e2e4"))\nplay(run, move_named(position(run), "a7a6"))\ndo_act("rite", 0)');
    expect(py(g, 'position(run)["b"][square_named("e4")]')).toBe(2);
    await rite("waxing", 'run["dread"] = 60');
    py(g, 'do_act("rite", 0)');
    expect(py(g, "fogged(run)")).toBe(false);
    await rite("mirroring");
    const fen = run<string>(g, '["fen"]');
    py(g, 'your_move(run, move_named(position(run), "e2e4"))\nplay(run, move_named(position(run), "a7a6"))\ndo_act("rite", 0)');
    expect(run(g, '["fen"]')).toBe(fen);
    await rite("gilding");
    py(g, 'do_act("rite", 0)\nfinish_match(run, "won", "x")');
    expect(run(g, '["paid"]')).toBe(2 * (5 + 2));
    await rite("blooding");
    const [d, n] = py<[number, number]>(g, "mind_of(run)");
    py(g, 'do_act("rite", 0)');
    expect(py(g, "mind_of(run)")).toEqual([Math.max(1, d - 1), n + py<number>(g, "BLOODING_NOISE")]);
    await rite("candlemass", 'run["dread"] = 40');
    py(g, 'do_act("rite", 0)');
    expect(run(g, '["dread"]')).toBe(25);
    await rite("alms");
    const gold = run<number>(g, '["gold"]');
    py(g, 'do_act("rite", 0)');
    expect(run(g, '["gold"]')).toBe(gold + 6);
    // a rite for your move can't be used on the dark's
    await rite("gilding");
    py(g, 'play(run, move_named(position(run), "e2e4"))');
    expect(py(g, 'rite_ok(run, "gilding")')).toBe(false);
  });

  it("the camp: rest, read or search; reading needs room for a rite", async () => {
    const g = await start();
    await seat(g, 'run["dread"] = 50', 1, 2);
    py(g, 'finish_match(run, "won", "checkmate")\nleave_match(run)\nleave_shop(run)');
    expect(run(g, '["stage"]')).toBe("camp");
    const d = run<number>(g, '["dread"]');
    py(g, 'make_camp(run, "rest")');
    expect([run(g, '["stage"]'), run(g, '["dread"]')]).toEqual(["path", d - 25]);
    py(g, 'run["stage"] = "camp"\nrun["rites"] = ["alms"] * 3');
    expect(py(g, 'make_camp(run, "study")')).toBe(false);
    py(g, 'run["rites"] = []\nmake_camp(run, "study")');
    expect(run(g, '["rites"]')).toEqual([py(g, "camp_rite(run)")]);
  });

  // ---------------------------------------------------------------- phase 3

  it("omens: only while Uneasy or worse, never at a Warden's, the same from the same seed", async () => {
    const g = await start();
    await seat(g);
    const omens = (dread: number) => py<number>(g, `n = 0
for seed in range(200):
    r = new_run(seed)
    r["dread"] = ${dread}
    for room in (0, 1, 2):
        r["room"] = room
        omen_ahead(r)
        if r["omen"]:
            n += 1 if room < 2 else 1000
n`);
    expect(omens(0)).toBe(0);
    const uneasy = omens(30);
    const haunted = omens(80);
    expect(uneasy).toBeGreaterThan(80);           // about 35% of 400 Halls and Crypts
    expect(uneasy).toBeLessThan(200);
    expect(haunted).toBeGreaterThan(300);         // about 85%, and none at a Warden's (that would be 1000s)
    expect(haunted).toBeLessThan(400);
    expect(py(g, `r = new_run(5); r["dread"] = 80; r["room"] = 1; omen_ahead(r); a = r["omen"]; omen_ahead(r); a == r["omen"]`)).toBe(true);
    // a save from before omens and Scars gets them, empty
    expect(py(g, `r = new_run(3)
for k in ("omen", "traits", "broke", "breaks", "greater", "won_game"):
    del r[k]
bring_up_to_date(r)
[r["traits"], r["breaks"], len(r["greater"]), r["won_game"]]`)).toEqual([[], 0, 5, false]);
    // decided as the path reaches the door, and shown there
    py(g, 'run = global_vars.run\nrun["seed"] = 11\nrun["dread"] = 90\nfinish_match(run, "won", "checkmate")\nleave_match(run)');
    expect(run(g, '["omen"]') ?? null).toBeNull();
    py(g, "leave_shop(run)");
    expect(run(g, '["omen"]')).toBe(py(g, 'r = new_run(11); r["dread"] = run["dread"]; r["room"] = 1; omen_ahead(r); r["omen"]'));
  });

  it("every omen does what it says, and the Censer of Myrrh wards them off", async () => {
    const g = await start();
    const omen = (k: string, before = "") => seat(g, `run["omen"] = "${k}"\n${before}`);
    await omen("draught");
    expect(py(g, "mind_of(run)")).toEqual([2, 300]);
    await omen("shadows");
    expect([run(g, '["dread"]'), py(g, "fogged(run)")]).toEqual([3, true]);
    await omen("rats");
    const sq = (n: string) => py<number>(g, `position(global_vars.run)["b"][square_named("${n}")]`);
    expect([sq("a2"), sq("h2"), sq("b2")]).toEqual([0, 0, 1]);
    await omen("rot");
    setFen(g, "4k3/8/8/3q4/8/8/3P4/7K b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5d2"))');
    expect(run(g, '["dread"]')).toBe(20 + 1 + 2);
    await omen("silence", 'run["relics"] = ["crows_eye", "lucky_coin"]');
    expect([py(g, 'has(run, "crows_eye")'), py(g, 'has(run, "lucky_coin")')]).toEqual([false, true]);
    await omen("gutter");
    setFen(g, "4k3/8/8/8/8/8/4P3/4K3 w - - 0 1");
    py(g, `run["moves"] = ["…"] * 78
play(run, move_named(position(run), "e2e3"))`);
    expect(run(g, '["stage"]')).toBe("play");               // your 40th move…
    py(g, 'play(run, move_named(position(run), "e8d8"))');
    expect([run(g, '["result"]'), run(g, '["why"]')]).toEqual(["drawn", "the light gutters out"]);   // …and no win
    // the Censer of Myrrh: no omen touches you
    await omen("rats", 'run["relics"] = ["myrrh_censer"]');
    expect([sq("a2"), py(g, "omen_now(run)") ?? null]).toEqual([1, null]);
    // the omen goes as the match is left
    py(g, 'finish_match(run, "won", "checkmate")\nleave_match(run)');
    expect(run(g, '["omen"]') ?? null).toBeNull();
  });

  it("Dread full breaks your nerve (a Scar or Resolve, told on its own screen) and play goes on; full again with a Scar ends it", async () => {
    const g = await start();
    await seat(g);
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'run["dread"] = 99\nplay(run, move_named(position(run), "d5d2"))\nkeep()');
    const k = run<string>(g, '["broke"]');
    expect(run(g, '["traits"]')).toEqual([k]);
    const scar = py<boolean>(g, `"${k}" in SCAR_KEYS`);
    expect(run(g, '["dread"]')).toBe(scar ? 60 : 40);
    expect(run(g, '["stage"]')).toBe("play");
    // the same seed breaks the same way
    expect(py(g, 'r = new_run(7); r["dread"] = 100; dread_full(r); r["broke"]')).toBe(k);
    step(g, 3);
    expect(room(g)).toBe("Broken");
    const again = await start(g.saved());                    // a reload still tells it
    py(again, 'do_act("continue")');
    step(again, 3);
    expect(room(again)).toBe("Broken");
    press(g, "enter");
    step(g, 3);
    expect([room(g), run(g, '["broke"]') ?? null, run(g, '["stage"]')]).toEqual(["Board", null, "play"]);
    // full again with a Scar: the candle goes out
    py(g, 'run = global_vars.run\nrun["traits"] = ["paranoid"]\nrun["dread"] = 99\nsetFen = None');
    setFen(g, "4k3/8/8/3q4/8/8/3R4/7K b - - 0 1");
    py(g, 'play(run, move_named(position(run), "d5d2"))');
    expect([run(g, '["stage"]'), run(g, '["why"]')]).toEqual(["lost", "dread"]);
    // Resolve comes now and then, never the same one twice
    const kinds = py<number[]>(g, `got = [0, 0]
for seed in range(300):
    r = new_run(seed)
    r["dread"] = 100
    dread_full(r)
    got[r["broke"] in RESOLVE_KEYS] += 1
got`);
    expect(kinds[1]).toBeGreaterThan(40);
    expect(kinds[1]).toBeLessThan(120);
    expect(py(g, `ok = True
for seed in range(20):
    r = new_run(seed)
    r["traits"] = list(RESOLVE_KEYS)
    r["dread"] = 100
    dread_full(r)
    ok = ok and r["broke"] in SCAR_KEYS
ok`)).toBe(true);
  });

  it("every Scar and Resolve bends its rule", async () => {
    const g = await start();
    const bear = (k: string, after = "", roomAt = 0) => seat(g, `run["traits"] = ["${k}"]`, 1, roomAt, after);
    await bear("paranoid");
    expect(py(g, 'position(run)["castle"]')).toBe("kq");
    await bear("hopeless");
    expect(run(g, '["dread"]')).toBe(3 + 4);
    await bear("shaking");
    setFen(g, "4k3/8/8/3q4/8/8/3P4/7K b - - 0 1");
    py(g, 'run["dread"] = 20; play(run, move_named(position(run), "d5d2"))');
    expect(run(g, '["dread"]')).toBe(20 + 1 + 2);
    await bear("haunted", 'run["dread"] = 30');
    expect(py(g, "fogged(run)")).toBe(true);
    await seat(g, "", 1, 0, 'run["dread"] = 30');
    expect(py(g, "fogged(run)")).toBe(false);
    await bear("steadfast", 'run["dread"] = 80');
    expect(py(g, "unruly(run)") ?? null).toBeNull();
    await bear("clear", 'run["dread"] = 80');
    expect(py(g, "fogged(run)")).toBe(false);
    await bear("fervent", 'run["dread"] = 50');
    py(g, 'finish_match(run, "won", "checkmate")');
    expect(run(g, '["dread"]')).toBe(50 - 5 - 8);
  });

  it("the Lightless One waits on floor 8: beaten, home a winner or on into the Deep", async () => {
    const g = await start();
    await seat(g, "", 8, 2);
    expect(py(g, "warden(run)")).toBe("lightless");
    expect([run(g, '["dread"]'), py(g, "fogged(run)")]).toEqual([9, true]);     // the fog, however steady
    setFen(g, "4k3/8/8/8/8/8/4P3/4K3 w - - 0 1");
    py(g, `run["moves"] = ["…"] * 10
play(run, move_named(position(run), "e2e3"))`);                                  // your 6th move
    expect([run(g, '["dread"]'), run(g, '["said"]')]).toEqual([12, ["The dark deepens."]]);
    // beaten: the End screen asks
    py(g, 'finish_match(run, "won", "checkmate")\nset_buttons()');
    step(g);
    press(g, "enter");
    step(g, 3);
    expect([room(g), run(g, '["stage"]'), run(g, '["floor"]'), run(g, '["won_game"]')]).toEqual(["End", "won", 9, true]);
    expect(g.scores.at(-1)).toBe(9);
    const saved = g.saved();
    // home a winner: the descent is over and forgotten
    py(g, 'do_act("home")');
    step(g, 3);
    expect([room(g), g.saved().run]).toEqual(["End", undefined]);
    // or on into the Deep: the Peddler, then the Greater Wardens
    const deep = await start(saved);
    py(deep, 'do_act("continue")');
    step(deep, 3);
    expect(room(deep)).toBe("End");
    py(deep, 'do_act("deep")');
    step(deep, 3);
    expect(room(deep)).toBe("Peddler");
    expect(py(deep, 'r = global_vars.run; r["room"] = 2; [warden(r) == r["greater"][0], sorted(r["greater"]) == sorted(k for k, _, _ in GREATER)]')).toEqual([true, true]);
    // lost to the Lightless One: on down all the same, not a winner
    await seat(g, "", 8, 2);
    py(g, 'finish_match(run, "lost", "checkmate")\nleave_match(run)');
    expect([run(g, '["stage"]'), run(g, '["floor"]'), run(g, '["won_game"]')]).toEqual(["shop", 9, false]);
  });

  it("every Greater Warden's curse does what it says", async () => {
    const g = await start();
    const greater = (k: string, after = "") => seat(g, `run["greater"] = ["${k}"] * 5`, 9, 2, after);
    const sq = (n: string) => py<number>(g, `position(global_vars.run)["b"][square_named("${n}")]`);
    await greater("bride");
    expect([sq("d1"), sq("e1")]).toEqual([0, 6]);
    await greater("twins");
    expect([sq("b7"), sq("g7"), sq("c7")]).toEqual([-2, -2, -1]);
    await greater("worm");
    setFen(g, "4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1");
    expect(py<string[]>(g, "[move_name(m) for m in your_moves(run)]")).not.toContain("e4d5");
    expect(py<string[]>(g, "[move_name(m) for m in your_moves(run)]")).toContain("e4e5");
    await greater("tithe", 'run["gold"] = 5');
    setFen(g, "4k3/8/8/3q4/8/8/3P4/7K b - - 0 1");
    py(g, 'play(run, move_named(position(run), "d5d2"))');
    expect(run(g, '["gold"]')).toBe(3);
    await greater("saint", 'run["relics"] = ["crows_eye", "lucky_coin"]');
    expect([py(g, 'has(run, "crows_eye")'), py(g, 'has(run, "lucky_coin")')]).toEqual([false, false]);
    await greater("saint", 'run["relics"] = ["crows_eye", "myrrh_censer"]');
    expect(py(g, 'has(run, "crows_eye")')).toBe(true);
  });

  // ---------------------------------------------------------------- phase 4

  it("pilgrims: only the Lamplighter at first; each other is opened by an award and brings what it says", async () => {
    const g = await start();
    py(g, 'do_act("new")');
    step(g, 3);
    expect(room(g)).toBe("Pilgrims");
    const offs = py<boolean[]>(g, '[b.off for b in sorted(instances("Button"), key=lambda b: b.order) if b.act == "pilgrim"]');
    expect(offs).toEqual([false, true, true, true, true, true]);
    py(g, 'do_act("pilgrim", "heretic")');                                   // locked: refused
    step(g, 3);
    expect([room(g), py(g, "run_now()") ?? null]).toEqual(["Pilgrims", null]);
    py(g, 'save_set("awards", [a for _, _, _, a in PILGRIMS if a])');
    py(g, 'room_goto("Pilgrims")');
    step(g, 3);
    expect(py<boolean[]>(g, '[b.off for b in instances("Button") if b.act == "pilgrim"]').every((o) => !o)).toBe(true);
    const out = (k: string) => py<[number, number[], string[], string[], string[]]>(g,
      `r = set_out(new_run(3), "${k}")\n[r["gold"], r["army"], r["relics"], r["rites"], r["traits"]]`);
    expect(out("lamplighter")).toEqual([5, [], [], [], []]);
    expect(out("gravedigger")).toEqual([0, [1], ["grave_spade"], [], []]);
    expect(out("thief")).toEqual([0, [], ["crows_eye"], [], []]);
    expect(out("penitent")).toEqual([5, [], ["tooth_rosary"], ["candlemass"], []]);
    expect(out("alchemist")).toEqual([5, [], [], ["gilding", "blooding"], []]);
    expect(out("heretic")).toEqual([5, [2, 3], ["fear_eater"], [], ["shaking"]]);
    // the Penitent sits down calmer; the Alchemist's rites are cheaper
    expect(py(g, 'r = set_out(new_run(3), "penitent"); sit(r); r["dread"]')).toBe(1);
    expect(py(g, 'r = set_out(new_run(3), "alchemist"); [rite_price(r, "candlemass"), rite_price(new_run(3), "candlemass")]')).toEqual([3, 5]);
    // the chosen pilgrim goes down, and the End names them
    py(g, 'do_act("pilgrim", "thief")');
    step(g, 3);
    expect([room(g), run(g, '["pilgrim"]'), run(g, '["relics"]')]).toEqual(["Path", "thief", ["crows_eye"]]);
  });

  it("awards are earned where they happen and kept across descents, each told once", async () => {
    const g = await start();
    const earned = () => run<string[]>(g, '["earned"]');
    // a Warden beaten by a quick checkmate, without losing a piece, after… no Queen lost
    await seat(g, "", 1, 2);
    py(g, 'finish_match(run, "won", "checkmate")');
    expect(earned()).toEqual(["chamber", "warden", "spotless", "quick"]);
    await seat(g, "", 1, 0);
    py(g, 'run["moves"] = ["…"] * 60\nfinish_match(run, "won", "checkmate")');
    expect(earned()).toEqual(["chamber"]);                                    // 31 moves: not swift
    await seat(g, "", 1, 2);
    py(g, 'finish_match(run, "drawn", "repetition")');
    expect(earned()).toEqual([]);                                             // a draw earns nothing
    await seat(g, "", 1, 2);
    setFen(g, "4k3/8/8/3q4/8/8/3P4/7K b - - 0 1");
    py(g, 'play(run, move_named(position(run), "d5d2"))\nfinish_match(run, "won", "checkmate")');
    expect(earned()).toEqual(["chamber", "warden", "quick"]);               // a pawn lost: not spotless
    await seat(g, "", 1, 0);
    setFen(g, "4k3/8/8/3q4/8/8/3Q4/7K b - - 0 1");
    py(g, 'play(run, move_named(position(run), "d5d2"))\nfinish_match(run, "won", "the dark yields")');
    expect(earned()).toEqual(["chamber", "yielded", "queenless"]);
    await seat(g, "", 1, 0);
    setFen(g, "4k3/P7/8/3pP3/8/8/8/4K3 w - d6 0 1");
    py(g, 'play(run, move_named(position(run), "e5d6"))');
    expect(earned()).toEqual(["passant"]);
    py(g, 'play(run, move_named(position(run), "e8f7"))\nplay(run, move_named(position(run), "a7a8q"))');
    expect(earned()).toEqual(["passant", "promote"]);
    await seat(g, "", 1, 0);
    setFen(g, "4k3/P7/8/8/8/8/8/4K3 w - - 0 1");
    py(g, 'play(run, move_named(position(run), "a7a8n"))');
    expect(earned()).toEqual([]);                                             // a Knight isn't a Queen
    // breaking, the bottom, and what you hold
    expect(py(g, 'r = new_run(7); r["dread"] = 100; dread_full(r); r["earned"]')).toEqual(
      py<boolean>(g, 'r["broke"] in RESOLVE_KEYS') ? ["broken", "resolve"] : ["broken"]);
    await seat(g, "", 8, 2);
    py(g, 'finish_match(run, "won", "checkmate")\nleave_match(run)');
    expect(earned()).toContain("bottom");
    expect(py(g, `r = new_run(3)
r.update(floor=10, gold=60, army=[1] * 4, relics=["lucky_coin"] * 4, rites_used=5)
check_held(r)
sorted(r["earned"])`)).toEqual(["army", "deep", "floor3", "floor5", "miser", "relics", "rites"]);
    expect(py(g, 'r = new_run(3); r["rites"] = ["alms"]; use_rite(r, 0); r["rites_used"]')).toBe(1);
    // kept across descents, even one ended by the very move that earned it; told once
    const fresh = await start();
    await seat(fresh, 'run["traits"] = ["shaking"]', 1, 0, 'run["dread"] = 99');
    setFen(fresh, "4k3/8/8/3q4/8/8/3Q4/7K b - - 0 1");
    py(fresh, 'finish_match(run, "won", "checkmate")\nrun["dread"] = 100\ndread_ended(run)\nkeep()');
    step(fresh);
    expect(run(fresh, '["stage"]')).toBe("lost");
    expect(fresh.saved().run).toBeUndefined();
    expect(fresh.saved().awards).toEqual(["chamber", "quick"]);
    expect(py(fresh, "[k for k, _ in global_vars.toasts]")).toEqual(["chamber", "quick"]);
    py(fresh, "keep()");
    expect(py(fresh, "len(global_vars.toasts)")).toBe(2);                    // not told twice
    step(fresh, 450);                                                         // each shows a while, then goes
    expect(py(fresh, "len(global_vars.toasts)")).toBe(0);
    const again = await start(fresh.saved());
    expect(py(again, 'save_get("awards", [])')).toEqual(["chamber", "quick"]);
    py(again, 'do_act("awards")');
    step(again, 3);
    expect(room(again)).toBe("Awards");
  });
});
