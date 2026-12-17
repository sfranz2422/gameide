/**
 * The courtroom showcase game, Counterpoint, played headless in the real Pyodide.
 * Runs when the game has been built (python3 showcase/counterpoint/build.py).
 */
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const HERE = resolve(__dirname, "../../../showcase/counterpoint");
const BUILT = resolve(HERE, "out/project.json");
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
/** The middle of the button doing `act` (with `arg`, a Python value, if given). */
const button = (g: PythonGame, act: string, arg = "None") =>
  py<[number, number]>(g, `[[b.x + b.wide / 2, b.y + b.high / 2] for b in instances("Button") if b.act == "${act}" and b.shown and (${arg} is None or b.arg == ${arg})][0]`);
const hasButton = (g: PythonGame, act: string, arg = "None") =>
  py<boolean>(g, `any(b.act == "${act}" and b.shown and (${arg} is None or b.arg == ${arg}) for b in instances("Button"))`);
const kind = (g: PythonGame) => py<string | null>(g, "(beat(case_now()) or [None])[0] if case_now() else None") ?? null;
const cs = <T = unknown>(g: PythonGame, field: string) => (py<T>(g, `case_now()["${field}"]`) ?? null) as T;

/** Click through lines (and wait out shouts) until the case wants something else. */
function read(g: Game, most = 400) {
  for (let n = 0; n < most; n++) {
    const k = kind(g);
    if (k === "say" || k === "get") {
      click(g, 500, 300);                           // the first click finishes the line...
      if (kind(g) === k && py<boolean>(g, "instances('Textbox')[0].done")) click(g, 500, 300);  // ...the next goes on
    } else if (k === "shout" || k === "gavel" || k === "verdict") {
      step(g, 160);
    } else return k;
  }
  throw new Error("still reading");
}

/** Present a piece of evidence the way a player does: the Court Record, pick it, Present. */
function presentByClicks(g: Game, ev: string) {
  click(g, ...button(g, "record"));
  step(g, 2);
  click(g, ...button(g, "pick", `"${ev}"`));
  step(g, 2);
  click(g, ...button(g, "present", `"${ev}"`));
  step(g, 2);
}

/** Investigate everything there is, the way a player clicks: every look, every talk, every place. */
function investigate(g: Game) {
  const visited = new Set<string>();
  for (let round = 0; round < 40 && cs<string>(g, "mode") === "investigate"; round++) {
    read(g);
    if (cs<string>(g, "mode") !== "investigate") break;
    const here = cs<string>(g, "place");
    visited.add(here);
    // look at each spot not yet seen, by clicking it
    for (;;) {
      read(g);
      if (cs<string>(g, "mode") !== "investigate") return;
      const spot = py<[number, number] | null>(g, `([[(s['rect'][0] + s['rect'][2]) / 2, (s['rect'][1] + s['rect'][3]) / 2] for n, s, seen in looks(case_now()) if not seen] or [None])[0]`) ?? null;
      if (!spot) break;
      // still examining after a look (one click per spot): Examine is only clicked the first time
      if (py(g, "global_vars.menu") !== "examine") {
        click(g, ...button(g, "menu", '"examine"'));
        step(g, 2);
      }
      click(g, ...spot);
      step(g, 2);
    }
    if (py(g, "global_vars.menu") === "examine") {
      click(g, ...button(g, "menu", "None"));               // Done looking
      step(g, 2);
    }
    for (;;) {
      read(g);
      if (cs<string>(g, "mode") !== "investigate") return;
      const n = py<number | null>(g, "([n for n, topic, done in talks(case_now()) if not done] or [None])[0]") ?? null;
      if (n === null) break;
      click(g, ...button(g, "menu", '"talk"'));
      step(g, 2);
      click(g, ...button(g, "talk", String(n)));
      step(g, 2);
    }
    read(g);
    if (cs<string>(g, "mode") !== "investigate") return;
    // on to a place not yet visited (or anywhere, to reach one further off)
    const go = py<string[]>(g, "place(case_now())['go']");
    const to = go.find((p) => !visited.has(p)) ?? go[round % go.length];
    click(g, ...button(g, "menu", '"move"'));
    step(g, 2);
    click(g, ...button(g, "go", `"${to}"`));
    step(g, 2);
  }
}

/** The trial with the right answers, found from the case script itself. */
function playTrial(g: Game) {
  for (let n = 0; n < 60; n++) {
    const k = read(g);
    if (k === null) return;
    if (k === "testimony") {
      const right = py<number>(g, "[i for i, s in enumerate(beat(case_now())[3]) if s[2]][0]");
      while (cs<number>(g, "at") !== right) {
        click(g, ...button(g, "stmt", "1"));
        step(g);
      }
      presentByClicks(g, py<string>(g, "statement(case_now())[2][0]"));
    } else if (k === "present") {
      presentByClicks(g, py<string>(g, "beat(case_now())[2][0]"));
    } else if (k === "choose") {
      const right = py<number>(g, "[i for i, a in enumerate(beat(case_now())[2]) if a[1]][0]");
      click(g, ...button(g, "answer", String(right)));
      step(g, 2);
    } else throw new Error(`stuck at ${k}`);
  }
}

/** The build's fingerprint of game/, cases/ and the checker, as build.py makes it. */
function sourcePrint() {
  const h = createHash("sha256");
  const files = [
    ...readdirSync(resolve(HERE, "game")).filter((f) => f.endsWith(".py")).sort().map((f) => resolve(HERE, "game", f)),
    ...readdirSync(resolve(HERE, "cases")).filter((f) => f.endsWith(".txt")).sort().map((f) => resolve(HERE, "cases", f)),
    resolve(HERE, "check_case.py"),
  ];
  for (const f of files) {
    h.update(Buffer.concat([Buffer.from(f.split("/").pop()!), Buffer.from([0]), readFileSync(f), Buffer.from([0])]));
  }
  return h.digest("hex");
}

/** check_case.py on case 1 changed by `edit` (old text → new): what it says is wrong. */
function checkerSays(edits: [string, string][]) {
  let text = readFileSync(resolve(HERE, "cases/01_lens.txt"), "utf8");
  for (const [a, b] of edits) {
    expect(text.includes(a)).toBe(true);
    text = text.replace(a, b);
  }
  const dir = mkdtempSync(join(tmpdir(), "counterpoint-"));
  const f = join(dir, "01_lens.txt");
  writeFileSync(f, text);
  return execFileSync("python3", ["-c", `import sys; sys.path.insert(0, ${JSON.stringify(HERE)}); import check_case; from pathlib import Path; print(check_case.main([Path(${JSON.stringify(f)})]))`],
    { encoding: "utf8" }).trim();
}

describe.runIf(have)("Counterpoint", () => {
  it("is built from today's source (a case the build refused leaves the old game)", () => {
    expect(readFileSync(resolve(HERE, "out/source.txt"), "utf8").trim()).toBe(sourcePrint());
  });

  it("the checker refuses a case that can't be solved", () => {
    expect(checkerSays([])).toBe("[]");
    // evidence the trial waits for that the investigation never finds
    expect(checkerSays([["> get outage\n", ""]])).toContain("never finds outage");
    // a testimony with no lie in it
    expect(checkerSays([[" | press dunn_t2 | object map -> dunn_desk", " | press dunn_t2"]])).toContain("can be objected to");
    // a label nothing plays
    expect(checkerSays([["=== label look_photos\n", "=== label look_photos\n> set x\n=== label orphan\n"]])).toContain("orphan");
    // a trial that stops in the middle
    expect(checkerSays([["> goto dunn_testify\n", ""]])).toContain("the trial runs off the end of pell_caught");
    // a misspelt label, person, mood or piece of evidence
    expect(checkerSays([["look 430 240 550 358 |", "look 430 240 550 540 |"]])).toContain("above the words' strip");
    expect(checkerSays([["-> look_bag", "-> look_bagg"]])).toContain("no label called look_bagg");
    expect(checkerSays([["milo happy: That's why", "milo grinning: That's why"]])).toContain("milo has no grinning face");
    expect(checkerSays([["| ok boots ->", "| ok bootz ->"]])).toContain("no evidence called bootz");
    // a question with no right answer
    expect(checkerSays([["- That Milo Hart took it -> court_right_question", "- That Milo Hart took it -> x"]])).toContain("one of them right");
    // a talk that can never be had
    expect(checkerSays([["talk The guard -> milo_guard | if heard_dunn", "talk The guard -> milo_guard | if heard_dun"]])).toContain("never set");
  });

  it("plays the whole first case by clicking: investigate everything, then win the trial; the board counts it", async () => {
    const g = await start();
    expect(room(g)).toBe("Title");
    click(g, ...button(g, "play", '"lens"'));
    step(g, 3);
    expect(room(g)).toBe("Case");
    expect(cs(g, "mode")).toBe("investigate");
    investigate(g);
    expect(cs(g, "mode")).toBe("court");
    expect(cs<string[]>(g, "evidence").sort()).toEqual(py<string[]>(g, "CASES['lens']['ready']").sort());
    playTrial(g);
    step(g, 3);
    expect(room(g)).toBe("Title");
    expect(g.saved().solved).toEqual(["lens"]);
    expect(g.saved().case ?? null).toBe(null);
    expect(g.scores.at(-1)).toBe(1);
    expect(py(g, "len(solved_cases())")).toBe(1);
  });

  it("presses a statement and comes back to it; a wrong objection costs patience; none left goes back to the last safe point", async () => {
    const g = await start();
    py(g, 'global_vars.cs = new_case("lens")\ncs = case_now()\ncs["evidence"] = list(CASES["lens"]["ready"])\ncs["label"], cs["i"], cs["inline"], cs["stack"] = "all_found", 0, [], []\nsettle(cs)\nkeep()');
    py(g, 'room_goto("Case")');
    step(g, 3);
    expect(read(g)).toBe("choose");
    click(g, ...button(g, "answer", "1"));
    step(g, 2);
    expect(read(g)).toBe("testimony");
    expect(py(g, "beat(case_now())[1]")).toBe("The Scene");
    // press the second statement: its own words, then back where we were
    click(g, ...button(g, "stmt", "1"));
    expect(cs(g, "at")).toBe(1);
    click(g, ...button(g, "press"));
    step(g);
    expect(cs(g, "label")).toBe("pell_p2");
    expect(read(g)).toBe("testimony");
    expect([cs(g, "label"), cs(g, "at")]).toEqual(["pell_testify", 1]);
    // the wrong evidence: a shout, the court's reply, a gavel's worth of patience
    expect(cs(g, "patience")).toBe(5);
    presentByClicks(g, "map");
    expect(kind(g)).toBe("shout");
    expect(read(g)).toBe("testimony");
    expect(cs(g, "patience")).toBe(4);
    // four more wrong: guilty, and back to the start of this testimony with full patience
    for (let k = 0; k < 4; k++) {
      presentByClicks(g, "report");
      read(g);
    }
    expect(read(g)).toBe("testimony");
    expect([cs(g, "label"), cs(g, "patience"), cs(g, "wrongs")]).toEqual(["pell_testify", 5, 5]);
    // a right answer at the wrong statement is wrong too
    presentByClicks(g, "mop");
    read(g);
    expect(cs(g, "patience")).toBe(4);
    // and evidence not yet found can't be presented at all
    py(g, 'case_now()["evidence"].remove("mop")\ncase_now()["at"] = 3');
    expect(py(g, 'present(case_now(), "mop")') ?? null).toBe(null);
    expect([kind(g), cs(g, "patience")]).toEqual(["testimony", 4]);
  });

  it("a wrong answer costs patience and the question is asked again", async () => {
    const g = await start();
    py(g, 'global_vars.cs = new_case("lens")\ncs = case_now()\ncs["evidence"] = list(CASES["lens"]["ready"])\ncs["label"], cs["i"], cs["inline"], cs["stack"] = "all_found", 0, [], []\nsettle(cs)\nkeep()\nroom_goto("Case")');
    step(g, 3);
    expect(read(g)).toBe("choose");
    click(g, ...button(g, "answer", "0"));
    step(g, 2);
    expect(kind(g)).toBe("say");
    expect(read(g)).toBe("choose");
    expect([cs(g, "label"), cs(g, "patience")]).toEqual(["court_open", 4]);
    click(g, ...button(g, "answer", "1"));
    step(g, 2);
    expect([cs(g, "label"), cs(g, "patience")]).toEqual(["court_right_question", 4]);
  });

  it("a reload carries on from the very line being read, Court Record and all", async () => {
    const g = await start();
    click(g, ...button(g, "play", '"lens"'));
    step(g, 3);
    for (let k = 0; k < 5; k++) {
      click(g, 500, 300);
      click(g, 500, 300);
    }
    const where = [cs(g, "label"), cs(g, "i"), cs(g, "evidence")];
    expect(where[0]).toBe("intro");
    const g2 = await start(g.saved());
    expect(hasButton(g2, "continue")).toBe(true);
    click(g2, ...button(g2, "continue"));
    step(g2, 3);
    expect([cs(g2, "label"), cs(g2, "i"), cs(g2, "evidence")]).toEqual(where);
    // starting a case over asks first
    const g3 = await start(g.saved());
    click(g3, ...button(g3, "sure", '"lens"'));
    step(g3, 2);
    expect(room(g3)).toBe("Title");
    click(g3, ...button(g3, "play", '"lens"'));
    step(g3, 3);
    expect([cs(g3, "label"), cs(g3, "i"), cs(g3, "evidence")]).toEqual(["intro", 1, []]);   // its first line
  });

  it("plays from the keys: Space reads on, the glass examines, R opens the Court Record", async () => {
    const g = await start();
    press(g, "space");                                  // the title's first button: case 1
    step(g, 3);
    expect(room(g)).toBe("Case");
    // the opening, at the office: Teo is drawn while he talks, and stays while Juno answers him
    const speaker = () => (kind(g) === "say" ? py<string>(g, "beat(case_now())[1]") : null);
    // alone in the office at first, Juno herself is shown, not an empty room
    for (let n = 0; n < 10 && speaker() !== "juno"; n++) press(g, "space");
    step(g, 2);
    expect(py(g, "instances('Person')[0].who")).toBe("juno");
    for (let n = 0; n < 30 && speaker() !== "teo"; n++) press(g, "space");
    step(g, 2);
    expect(py(g, "instances('Person')[0].who")).toBe("teo");
    for (let n = 0; n < 10 && speaker() !== "juno"; n++) press(g, "space");
    step(g, 2);
    expect(py(g, "instances('Person')[0].who")).toBe("teo");
    for (let n = 0; n < 60 && cs(g, "place") === null; n++) press(g, "space");
    expect(cs(g, "place")).toBe("detention");
    step(g, 2);
    expect(py(g, "instances('Person')[0].who")).toBe("milo");     // the place's own person, Teo left behind
    expect(cs<string[]>(g, "evidence")).toEqual(["report"]);
    // what Milo can be asked about the guard waits until the guard's been met
    expect(py<string[]>(g, "[t[1] for t in talks(case_now())]")).toEqual(["Friday night", "The lens"]);
    // and only the places this one leads to can be gone to
    expect(py(g, 'move(case_now(), "gallery")')).toBe(false);
    press(g, "space");                                  // Examine is the first button
    expect(py(g, "global_vars.menu")).toBe("examine");
    // right above the property bag (x 430-550, y 240-358): nothing there, if a spot is where it's drawn
    py(g, "global_vars.glass = [480, 60]");
    press(g, "space");
    expect(py(g, "beat(case_now())[3]")).toBe("Nothing special there.");
    press(g, "space");
    press(g, "space");
    expect(kind(g)).toBe(null);
    // still examining once it's said, and Milo has stepped out of the picture so all of it shows
    expect(py(g, "global_vars.menu")).toBe("examine");
    step(g, 10);
    expect(py(g, "instances('Person')[0].fade")).toBe(0);
    g.engine.input.keyDown(KEY_CODE.get("left")!);
    step(g, 40);
    g.engine.input.keyUp(KEY_CODE.get("left")!);
    step(g);
    const x = py<number[]>(g, "global_vars.glass")[0];
    expect(x).toBeLessThan(330);
    expect(x).toBeGreaterThan(120);
    py(g, "global_vars.glass[1] = 100");
    press(g, "space");
    expect(cs(g, "label")).toBe("look_window");
    press(g, "r");
    expect(py(g, "global_vars.record is not None")).toBe(true);
    expect(py(g, "instance_number('Record')")).toBe(1);
    expect(hasButton(g, "present")).toBe(false);        // nothing to present to, investigating
    press(g, "escape");
    expect(py(g, "global_vars.record") ?? null).toBe(null);
  });

  it("asks a Python check question only when a line is all written, never during a shout", async () => {
    const g = await start();
    click(g, ...button(g, "play", '"lens"'));
    step(g, 5);
    expect(py(g, "instances('Textbox')[0].done")).toBe(false);
    expect(g.questionOk.at(-1)).toBe(false);
    // a click finishes the line being written; only the next one goes on
    const at = cs<number>(g, "i");
    click(g, 500, 300);
    expect([cs(g, "i"), py(g, "instances('Textbox')[0].done")]).toEqual([at, true]);
    click(g, 500, 300);
    expect(cs(g, "i")).toBe(at + 1);
    step(g, 120);
    expect(g.questionOk.at(-1)).toBe(true);
    py(g, 'cs = case_now()\ncs["inline"] = [["shout", "juno", "objection"]]\nglobal_vars.rebuild = True');
    step(g, 3);
    expect(py(g, "instance_number('Shout')")).toBe(1);
    expect(g.questionOk.at(-1)).toBe(false);
    step(g, 80);
    expect(py(g, "instance_number('Shout')")).toBe(0);
  });
});
