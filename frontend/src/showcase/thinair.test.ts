/**
 * The word-climbing showcase game, Thin Air, played headless in the real Pyodide:
 * judging answers (other ways of saying them, plurals, a little spelling, the wrong
 * part of a list, short words exact), tiers from where an answer falls, the day's
 * prompts (the same for everyone, never two from a list), a whole day typed on the
 * keyboard and on the on-screen keys, time running out, a prompt left open being
 * lost, the board, the save, and questions only between prompts. Runs when the game
 * has been built (python3 showcase/thinair/build.py).
 */
import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const HERE = resolve(__dirname, "../../../showcase/thinair");
const BUILT = resolve(HERE, "out/project.json");
const have = existsSync(BUILT);
const DAY = 740000;                              // a day number the tests play on

type Game = PythonGame & { saved: () => Record<string, unknown>; scores: number[]; boardScores: [number, string][]; questionOk: boolean[] };

async function start(save: Record<string, unknown> = {}, day = DAY): Promise<Game> {
  const project = JSON.parse(readFileSync(BUILT, "utf8")) as Project;
  const { def } = buildGame(project, new Map());
  let saved: Record<string, unknown> = save;
  const scores: number[] = [];
  const boardScores: [number, string][] = [];
  const questionOk: boolean[] = [];
  const { game, error } = await PythonGame.load({ ...def, save } as typeof def, {
    stdout: () => undefined, stderr: () => undefined, warning: () => undefined,
    save: (d) => (saved = d),
    score: (n, board) => (board ? boardScores.push([n, board]) : scores.push(n)),
    questionOk: (ok) => questionOk.push(ok),
  });
  if (error) throw new Error(`${error.object} ${error.event} line ${error.line}: ${error.message}`);
  game.evalPython(`global_vars.today = ${day}\nglobal_vars.climb = None\nroom_restart()`);
  step(game, 2);
  return Object.assign(game, { saved: () => saved, scores, boardScores, questionOk });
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
/** Types words on the keyboard, a key a step, then Enter. */
function type(g: PythonGame, words: string, enter = true) {
  for (const ch of words.toLowerCase()) {
    const k = ch === " " ? "space" : ch;
    if (KEY_CODE.has(k)) press(g, k);
  }
  if (enter) press(g, "enter");
}
function click(g: PythonGame, x: number, y: number) {
  g.engine.input.mouseMove(x, y);
  step(g);
  g.engine.input.mouseDown(0);
  step(g);
  g.engine.input.mouseUp(0);
  step(g);
}
/** The middle of a button, in screen pixels, by its act and arg. */
const button = (g: PythonGame, act: string, arg = "None") =>
  py<[number, number]>(g, `[[b.bx + b.wide / 2, b.by + b.high / 2] for b in instances("Button") if b.act == "${act}" and b.arg == ${arg} and b.shown][0]`);
const judge = (g: PythonGame, pid: string, typed: string) =>
  py<[string, string | null]>(g, `_v, _e = judge(prompt_by_id(${JSON.stringify(pid)}), ${JSON.stringify(typed)})\n[_v, _e["name"] if _e else None]`);
/** Into the climb and past the ready card: the first prompt showing. */
function begin(g: PythonGame) {
  press(g, "enter");                               // the title: today's climb
  step(g, 2);
  expect(room(g)).toBe("Climb");
  press(g, "enter");                               // the ready card: go
  expect(py(g, "instances('Climb')[0].state")).toBe("ask");
}

describe.skipIf(!have)("Thin Air", () => {
  it("is built from today's source (a build that refused left the old game)", () => {
    const h = createHash("sha256");
    for (const f of readdirSync(join(HERE, "game")).filter((f) => f.endsWith(".py")).sort()) {
      h.update(Buffer.concat([Buffer.from(f), Buffer.from([0]), readFileSync(join(HERE, "game", f)), Buffer.from([0])]));
    }
    expect(readFileSync(join(HERE, "out/source.txt"), "utf8").trim()).toBe(h.digest("hex"));
  });

  it("judges an answer: other ways of saying it, case, plurals, accents and a little spelling", async () => {
    const g = await start();
    expect(judge(g, "country|", "USA")).toEqual(["ok", "United States"]);
    expect(judge(g, "country|", "the united states of america")).toEqual(["ok", "United States"]);
    expect(judge(g, "country|", "  bahamas ")).toEqual(["ok", "Bahamas"]);
    expect(judge(g, "country|", "Côte d'Ivoire")).toEqual(["ok", "Ivory Coast"]);
    expect(judge(g, "country|", "Perú")).toEqual(["ok", "Peru"]);          // too short to be forgiven: the accent goes
    expect(judge(g, "fruit|", "apples")).toEqual(["ok", "apple"]);
    expect(judge(g, "fruit|berry", "blueberries")).toEqual(["ok", "blueberry"]);
    // a letter wrong in a long word is forgiven; two in a short one isn't
    expect(judge(g, "country|", "madagaskar")).toEqual(["ok", "Madagascar"]);
    expect(judge(g, "country|", "mozambiqe")).toEqual(["ok", "Mozambique"]);
    expect(judge(g, "country|", "chad")).toEqual(["ok", "Chad"]);
    expect(judge(g, "country|", "chaf")[0]).toBe("unknown");          // four letters: exact only
    // in the list, but not this prompt's part: Austria is in Europe, not Oceania
    expect(judge(g, "country|oc", "austria")).toEqual(["off", "Austria"]);
    expect(judge(g, "country|oc", "australia")).toEqual(["ok", "Australia"]);
    // a spelling is only forgiven toward this prompt's own answers
    expect(judge(g, "country|af", "Austrlia")[0]).toBe("unknown");
    expect(judge(g, "country|", "atlantis")[0]).toBe("unknown");
    expect(judge(g, "country|", "   ")[0]).toBe("empty");
    // a filter by letter, and a party room's answers already said
    expect(judge(g, "country|^b", "brazil")).toEqual(["ok", "Brazil"]);
    expect(judge(g, "country|^b", "chile")).toEqual(["off", "Chile"]);
    expect(py(g, 'judge(prompt_by_id("country|"), "peru", ["Peru"])[0]')).toBe("said");
  });

  it("an answer's tier is where it falls among the prompt's answers, most familiar first", async () => {
    const g = await start();
    expect(py(g, "[tier_at(i, 100) for i in (0, 14, 15, 34, 35, 59, 60, 84, 85, 99)]"))
      .toEqual(["worn", "worn", "find", "find", "rare", "rare", "vrare", "vrare", "thin", "thin"]);
    expect(py(g, 'tier_of(prompt_by_id("country|"), judge(prompt_by_id("country|"), "usa")[1])')).toBe("worn");
    expect(py(g, 'tier_of(prompt_by_id("country|"), judge(prompt_by_id("country|"), "eswatini")[1])')).toBe("thin");
    // a part of a list has tiers of its own: Egypt is common in Africa, Eswatini isn't
    expect(py(g, 'tier_of(prompt_by_id("country|af"), judge(prompt_by_id("country|af"), "egypt")[1])')).toBe("worn");
    expect(py(g, 'tier_of(prompt_by_id("country|af"), judge(prompt_by_id("country|af"), "ghana")[1])')).toBe("worn");
    expect(py(g, 'tier_of(prompt_by_id("country|"), judge(prompt_by_id("country|"), "ghana")[1])')).toBe("find");
    expect(py(g, "[TIER_POINTS[k] for k, _, _, _ in TIERS]")).toEqual([10, 25, 50, 75, 100]);
  });

  it("the day's prompts: the same for everyone that day, seven from seven lists, new the next day", async () => {
    const g = await start();
    const day = py<string[]>(g, `day_prompts(${DAY})`);
    expect(day.length).toBe(7);
    expect(new Set(day.map((id) => id.split("|")[0])).size).toBe(7);
    expect(py(g, `day_prompts(${DAY})`)).toEqual(day);
    expect(py(g, `day_prompts(${DAY + 1})`)).not.toEqual(day);
    // through a whole cycle, no prompt comes twice, and no day asks twice from one list
    const days = py<string[][]>(g, `_cycle(${DAY} // len(_cycle(0)))`);
    const ids = days.flat();
    expect(new Set(ids).size).toBe(ids.length);
    for (const d of days) expect(new Set(d.map((id) => id.split("|")[0])).size).toBe(7);
    expect(py(g, "climb()['ids']")).toEqual(day);
    // another player's game deals the same day
    const other = await start();
    expect(py(other, `day_prompts(${DAY})`)).toEqual(day);
  });

  it("a whole day typed on the keyboard: rare answers climb Pip to the moon, onto the board", async () => {
    const g = await start();
    begin(g);
    // Pip climbs to the points at its own pace, not in one jump
    type(g, py<string>(g, "answers(prompt_now(climb()))[-1]['keys'][0]"));
    expect(py<number>(g, "instances('Pip')[0].h")).toBeLessThan(20);
    step(g, 200);
    expect(py(g, "instances('Pip')[0].h")).toBe(100);
    press(g, "enter");
    for (let i = 1; i < 7; i++) {
      // the rarest answer each time, typed as letters
      const word = py<string>(g, "answers(prompt_now(climb()))[-1]['keys'][0]");
      type(g, word);
      expect(py(g, "instances('Climb')[0].state")).toBe("show");
      expect(py(g, "instances('Climb')[0].result['tier']")).toBe("thin");
      press(g, "enter");                             // next prompt (or the end)
    }
    step(g, 2);
    expect(room(g)).toBe("End");
    expect(py(g, "total(climb())")).toBe(700);
    expect(g.scores.at(-1)).toBe(700);
    expect((g.saved().day as { at: number }).at).toBe(7);
    expect(g.saved().best).toBe(700);
    step(g, 60 * 12);                                // Pip climbs at its own pace
    expect(py(g, "instances('Pip')[0].h")).toBe(700);
    expect(py(g, "zone_of(instances('Pip')[0].h)[0]")).toBe("moon");
    // the title now shows today's climb, not a new one
    press(g, "escape");
    step(g, 2);
    expect(room(g)).toBe("Title");
    expect(py(g, '[b.words for b in instances("Button") if b.act == "climb"][0]')).toBe("See today's climb");
  }, 60_000);

  it("a wrong answer costs nothing: it says why, and another try can still score", async () => {
    const g = await start();
    begin(g);
    py(g, 'climb()["ids"][0] = "country|oc"');
    type(g, "atlantis");
    expect(py(g, "instances('Climb')[0].state")).toBe("ask");
    expect(py<string>(g, "instances('Climb')[0].say")).toContain("isn't on our list");
    type(g, "austria");
    expect(py<string>(g, "instances('Climb')[0].say")).toContain("Austria doesn't fit");
    type(g, "fiji");
    expect(py(g, "instances('Climb')[0].state")).toBe("show");
    expect(py(g, "climb()['answers'][0]['said']")).toBe("Fiji");
  });

  it("time running out ends a prompt with no points", async () => {
    const g = await start();
    begin(g);
    type(g, "zzz", false);
    step(g, 25 * 60 + 2);
    expect(py(g, "instances('Climb')[0].state")).toBe("show");
    expect(py(g, "climb()['answers'] == [{'said': None, 'tier': None, 'points': 0}]")).toBe(true);
    expect(py(g, "climb()['at']")).toBe(1);
  });

  it("a prompt left open is lost: reloading can't show it again with a fresh clock", async () => {
    const g = await start();
    begin(g);
    const first = py<string>(g, "climb()['ids'][0]");
    const saved = g.saved();
    expect((saved.day as { open: boolean }).open).toBe(true);
    const again = await start(saved);
    expect(py(again, "climb()['at']")).toBe(1);
    expect(py(again, "climb()['answers'][0]['points']")).toBe(0);
    expect(py(again, "climb()['ids'][0]")).toBe(first);
    // leaving by the Title button loses it the same way
    const h = await start();
    begin(h);
    py(h, 'do_act("title")');
    step(h, 2);
    py(h, 'do_act("climb")');
    step(h, 2);
    expect(py(h, "climb()['at']")).toBe(1);
  });

  it("the on-screen keyboard types, deletes and enters; a real key lights its twin", async () => {
    const g = await start();
    begin(g);
    py(g, 'climb()["ids"][0] = "country|"');
    for (const k of ["c", "h", "x"]) click(g, ...button(g, "key", `"${k}"`));
    click(g, ...button(g, "key", '"backspace"'));
    for (const k of ["i", "l", "e"]) click(g, ...button(g, "key", `"${k}"`));
    expect(py(g, "instances('Climb')[0].typed")).toBe("chile");
    click(g, ...button(g, "key", '"enter"'));
    expect(py(g, "climb()['answers'][0]['said']")).toBe("Chile");
    // two letters in one step keep their order (keyboard_typed)
    press(g, "enter");
    g.engine.input.keyDown(KEY_CODE.get("p")!);
    g.engine.input.keyDown(KEY_CODE.get("e")!);
    step(g);
    expect(py(g, "instances('Climb')[0].typed")).toBe("pe");
    expect(py(g, '[b.down_at for b in instances("Button") if b.arg == "p"][0] == global_vars.t')).toBe(true);
  });

  it("plays on a GameIDE from before keyboard_typed, typing by pressed keys", async () => {
    const g = await start();
    py(g, "del keyboard_typed");                    // as the site was when it crashed at the title
    begin(g);
    py(g, 'climb()["ids"][0] = "country|"');
    type(g, "chile");
    expect(py(g, "climb()['answers'][0]['said']")).toBe("Chile");
  });

  it("questions only between prompts: never while one is open", async () => {
    const g = await start();
    expect(g.questionOk).not.toContain(false);         // the title (only changes are sent)
    begin(g);
    step(g, 3);
    expect(g.questionOk.at(-1)).toBe(false);
    type(g, py<string>(g, "answers(prompt_now(climb()))[0]['keys'][0]"));
    step(g, 2);
    expect(g.questionOk.at(-1)).toBe(true);
  });

  it("a new day is a new climb, and days in a row are counted", async () => {
    const g = await start();
    begin(g);
    type(g, py<string>(g, "answers(prompt_now(climb()))[0]['keys'][0]"));
    const saved = g.saved();
    const tomorrow = await start(saved, DAY + 1);
    expect(py(tomorrow, "[climb()['day'], climb()['at'], climb()['answers']]")).toEqual([DAY + 1, 0, []]);
    expect(py(tomorrow, "streak()")).toBe(1);        // yesterday's, today's not started
    py(tomorrow, `keep(climb())`);
    expect(py(tomorrow, "streak()")).toBe(2);
    const later = await start(tomorrow.saved(), DAY + 5);
    expect(py(later, "streak()")).toBe(0);
  });

  // ---------------------------------------------------------------- unlimited

  it("unlimited: prompt after prompt, the points on a board of their own, Pip a quarter as quick", async () => {
    const g = await start();
    py(g, 'do_act("unlimited")');
    step(g, 2);
    expect(room(g)).toBe("Unlimited");
    expect(py(g, '[b.words for b in instances("Button") if b.act == "unlimited"]')).toEqual([]);
    press(g, "enter");                                  // the ready card: go
    const u = "instances('Unlimited')[0]";
    expect(py(g, `${u}.state`)).toBe("ask");
    const asked = new Set<string>();
    for (let i = 0; i < 3; i++) {
      asked.add(py<string>(g, "run_now()['p']"));
      type(g, py<string>(g, "answers(prompt_by_id(run_now()['p']))[-1]['keys'][0]"));
      expect(py(g, `${u}.state`)).toBe("show");
      expect(py(g, `${u}.result['tier']`)).toBe("thin");
      press(g, "enter");
    }
    expect(asked.size).toBe(3);                          // no prompt twice in a run
    // every prompt comes before any comes again: with all but one asked, the next is that one
    expect(py(g, "_used[:] = [p['id'] for p in all_prompts()][1:]\nnext_prompt(new_run())['id'] == all_prompts()[0]['id']")).toBe(true);
    expect(py(g, "run_now()['points']")).toBe(300);
    expect(g.boardScores.at(-1)).toEqual([300, "Unlimited"]);
    expect(g.scores).toEqual([]);                        // the daily board isn't touched
    expect(py(g, "save_get(SAVE_UNLIMITED_BEST)")).toBe(300);
    step(g, 60 * 5);
    expect(py(g, "instances('Pip')[0].h")).toBe(75);     // 300 points, a quarter as high
  }, 60_000);

  it("unlimited: time running out pops a balloon; the third ends the run, and Play again starts afresh", async () => {
    const g = await start();
    py(g, 'do_act("unlimited")');
    step(g, 2);
    press(g, "enter");
    const u = "instances('Unlimited')[0]";
    expect(g.questionOk.at(-1)).toBe(false);             // never mid-prompt
    type(g, py<string>(g, "answers(prompt_by_id(run_now()['p']))[0]['keys'][0]"));
    expect(g.questionOk.at(-1)).toBe(true);
    for (let k = 1; k <= 3; k++) {
      press(g, "enter");
      step(g, 25 * 60 + 2);
      expect(py(g, "run_now()['lives']")).toBe(3 - k);
      expect(py(g, `${u}.state`)).toBe(k < 3 ? "show" : "over");
    }
    expect(py(g, '[b.shown for b in instances("Button") if b.act == "again"][0]')).toBe(true);
    expect(py(g, "run_now()['points']")).toBe(10);
    press(g, "enter");                                  // play again
    expect(py(g, "[run_now()['points'], run_now()['lives'], " + u + ".state]")).toEqual([0, 3, "ask"]);
    expect(py(g, "save_get(SAVE_UNLIMITED_BEST)")).toBe(10);
  }, 60_000);

  it("the game names its two boards: today's climb (daily: it empties at midnight) and Unlimited", async () => {
    const project = JSON.parse(readFileSync(BUILT, "utf8")) as Project;
    expect(project.settings.scoreboard).toEqual({ unit: "points", name: "Today's climb", daily: true, boards: [{ name: "Unlimited", daily: true }] });
  });
});
