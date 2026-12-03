/**
 * The platformer showcase game, Clockwork Rivet, played headless in the real Pyodide:
 * Rivet's run and jump (higher held, higher running, a skid, a slide on ice), bumping
 * crates and bricks, powers, stomping each kind of enemy, shells, sparks, getting hurt,
 * falling, the goal and the clock's points, checkpoints, the world map's paths, the boss,
 * saving, the board, and questions only at fair moments. Runs when the game has been
 * built (python3 showcase/rivet/build.py).
 */
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const HERE = resolve(__dirname, "../../../showcase/rivet");
const BUILT = resolve(HERE, "out/project.json");
const have = existsSync(BUILT);

type Game = PythonGame & { saved: () => Record<string, unknown>; scores: number[]; questionOk: boolean[] };

async function start(save: Record<string, unknown> = {}): Promise<Game> {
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
  return Object.assign(game, { saved: () => saved, scores, questionOk });
}
function step(game: PythonGame, n = 1) {
  for (let i = 0; i < n; i++) {
    const e = game.step();
    if (e) throw new Error(`Python error: ${e.object} ${e.event} line ${e.line}: ${e.message}\n${e.traceback}`);
  }
}
const py = <T = never>(g: PythonGame, code: string) => g.evalPython(code) as T;
const room = (g: PythonGame) => py<string>(g, "room_name()");
const down = (g: PythonGame, key: string) => g.engine.input.keyDown(KEY_CODE.get(key)!);
const up = (g: PythonGame, key: string) => g.engine.input.keyUp(KEY_CODE.get(key)!);
function press(g: PythonGame, key: string) {
  down(g, key);
  step(g);
  up(g, key);
  step(g);
}
/** Into a level's room straight from the map's rules: as entering it does. */
function enter(g: PythonGame, rm: string) {
  py(g, `room_goto(${JSON.stringify(rm)})`);
  step(g, 3);
}
const P = (g: PythonGame, what: string) => py<number>(g, `player().${what}`);

describe.skipIf(!have)("Clockwork Rivet", () => {
  it("is built from today's source (a build that refused left the old game)", () => {
    const h = createHash("sha256");
    const files = [
      ...readdirSync(join(HERE, "game")).filter((f) => f.endsWith(".py")).sort().map((f) => join(HERE, "game", f)),
      ...readdirSync(join(HERE, "levels")).filter((f) => f.endsWith(".txt")).sort().map((f) => join(HERE, "levels", f)),
    ];
    for (const f of files) {
      h.update(Buffer.concat([Buffer.from(f.split("/").at(-1)!), Buffer.from([0]), readFileSync(f), Buffer.from([0])]));
    }
    expect(readFileSync(join(HERE, "out/source.txt"), "utf8").trim()).toBe(h.digest("hex"));
  });

  it("the route checker refuses a level whose goal can't be reached", () => {
    const dir = mkdtempSync(join(tmpdir(), "rivet-"));
    const level = readFileSync(join(HERE, "levels/W1_1.txt"), "utf8");
    const rows = level.split("\n");
    const at = rows.indexOf("map:");
    // a pit eight tiles wide across the whole level, just past the start
    const wide = rows.map((r, i) => (i > at ? r.slice(0, 30) + " ".repeat(8) + r.slice(38) : r)).join("\n");
    writeFileSync(join(dir, "fine.txt"), level);
    writeFileSync(join(dir, "wide.txt"), wide);
    const run = (f: string) => {
      try {
        execFileSync("python3", [join(HERE, "check_routes.py"), join(dir, f)], { encoding: "utf8" });
        return "ok";
      } catch (e) {
        return String((e as { stdout: string }).stdout);
      }
    };
    expect(run("fine.txt")).toBe("ok");
    expect(run("wide.txt")).toContain("NOT REACHED");
  });

  it("starts on the title, goes to the map, and plays a level without an error", async () => {
    const g = await start();
    expect(room(g)).toBe("Title");
    press(g, "enter");
    step(g, 3);
    expect(room(g)).toBe("Map");
    step(g, 30);
    press(g, "right");
    step(g, 40);
    expect(py<string>(g, "game()['node']")).toBe("1-1");
    press(g, "enter");
    step(g, 3);
    expect(room(g)).toBe("W1_1");
    py(g, "for e in instances('Enemy'): e.destroy()");
    down(g, "right");
    for (let i = 0; i < 400; i++) {
      if (i % 40 === 0) down(g, "z");
      if (i % 40 === 25) up(g, "z");
      step(g);
    }
    up(g, "right");
    expect(P(g, "x")).toBeGreaterThan(200);
  });

  /** A level with nothing in it but Rivet at (x, ground): enemies, blocks and bolts gone. */
  async function clean(rm = "W1_2", x = 400) {
    const g = await start();
    enter(g, rm);
    py(g, `for e in instances("Enemy"): e.destroy()
for b in instances("Block"): b.destroy()
for b in instances("Bolt"): b.destroy()
p = player()
p.x, p.y = ${x}, 416
p.vx = p.vy = 0
global_vars.hud = instances("Hud")[0]
global_vars.hud.banner = 0`);
    step(g, 4);
    return g;
  }
  /** Holds Jump for `hold` steps from standing; the highest the feet got above the ground. */
  function jumpHeight(g: Game, hold: number, run = 0) {
    const y0 = P(g, "y");
    let top = y0;
    down(g, "z");
    for (let i = 0; i < 90; i++) {
      if (i === hold) up(g, "z");
      step(g);
      top = Math.min(top, P(g, "y"));
      if (i > 5 && P(g, "on_ground")) break;
    }
    up(g, "z");
    void run;
    return y0 - top;
  }
  const spawn = (g: Game, obj: string, x: number, y: number, code = "") =>
    py(g, `_o = instance_create(${x}, ${y}, ${JSON.stringify(obj)})\n${code}`);

  it("jumps higher the longer Jump is held, and higher still running", async () => {
    const g = await clean();
    const tap = jumpHeight(g, 1);
    step(g, 20);
    const held = jumpHeight(g, 80);
    expect(tap).toBeLessThan(60);
    expect(held).toBeGreaterThan(104);           // over three tiles: a crate four up is bumped from below
    expect(held).toBeLessThan(132);
    step(g, 20);
    py(g, "player().x = 120");
    down(g, "right");
    down(g, "x");
    step(g, 60);                                 // up to running speed
    expect(P(g, "vx")).toBeCloseTo(5.2, 1);
    const running = jumpHeight(g, 80);
    up(g, "right");
    up(g, "x");
    expect(running).toBeGreaterThan(held + 20);
  });

  it("skids to turn round, and slides much further on ice", async () => {
    const g = await clean();
    down(g, "right");
    step(g, 60);
    up(g, "right");
    down(g, "left");
    step(g);
    expect(py<boolean>(g, "player().skidding")).toBe(true);
    up(g, "left");
    step(g, 60);
    const ground = await clean("W1_2", 200);
    down(ground, "right");
    step(ground, 50);
    up(ground, "right");
    const x0 = P(ground, "x");
    step(ground, 120);
    const onGround = P(ground, "x") - x0;
    const ice = await clean("W1_5", 200);
    down(ice, "right");
    step(ice, 120);
    up(ice, "right");
    expect(py<boolean>(ice, "player().on_ice")).toBe(true);
    const x1 = P(ice, "x");
    step(ice, 200);
    const onIce = P(ice, "x") - x1;
    expect(onGround).toBeLessThan(32);
    expect(onIce).toBeGreaterThan(onGround * 4);
  });

  it("bumps a crate for a bolt, and a power crate's gear makes Rivet bigger", async () => {
    const g = await clean();
    spawn(g, "Crate", 400, 320);
    step(g);
    jumpHeight(g, 80);
    expect(py<number>(g, "game()['bolts']")).toBe(1);
    expect(py<boolean>(g, "instances('Crate')[0].used")).toBe(true);
    step(g, 10);
    const bolts = py<number>(g, "game()['bolts']");
    jumpHeight(g, 80);                            // spent: nothing more
    expect(py<number>(g, "game()['bolts']")).toBe(bolts);
    py(g, "for b in instances('Block'): b.destroy()");
    spawn(g, "Crate", 400, 320, "_o.holds = 'power'");
    step(g);
    jumpHeight(g, 80);
    expect(py<string>(g, "instances('Item')[0].kind")).toBe("gear");
    step(g, 90);                                  // out of the crate, it rolls off and drops: catch it
    py(g, "_i = instances('Item')[0]\nplayer().x = _i.x");
    step(g, 3);
    expect(P(g, "power")).toBe(1);
    expect(py<number>(g, "game()['power']")).toBe(1);
    expect(py<string>(g, "player().sprite")).toMatch(/^rivet_big_/);
    expect(py<boolean>(g, "player().place_free(player().x, 416 - 40)")).toBe(true);
    // a second power crate, now big: a spark plug
    py(g, "for b in instances('Block'): b.destroy()");
    spawn(g, "Crate", 400, 320, "_o.holds = 'power'");
    py(g, "player().x = 400");
    step(g, 2);
    jumpHeight(g, 80);
    expect(py<string>(g, "instances('Item')[0].kind")).toBe("spark");
  });

  it("a jump that clips a crate's corner slides past it", async () => {
    const g = await clean();
    spawn(g, "Crate", 400, 320);                   // the crate spans 192-208
    py(g, "player().x = 422");                     // Rivet's box (206-216) overlaps it by two pixels
    step(g, 2);
    const h = jumpHeight(g, 80);
    expect(h).toBeGreaterThan(104);                 // past it, not stopped under it
    expect(py<boolean>(g, "instances('Crate')[0].used")).toBe(false);
  });

  it("a hundred bolts are a life", async () => {
    const g = await clean();
    py(g, "game()['bolts'] = 99");
    const lives = py<number>(g, "game()['lives']");
    spawn(g, "Bolt", 400, 416);
    step(g, 2);
    expect(py<number>(g, "game()['bolts']")).toBe(0);
    expect(py<number>(g, "game()['lives']")).toBe(lives + 1);
  });

  it("breaks bricks only when big; a small Rivet just bumps them", async () => {
    const g = await clean();
    spawn(g, "Brick", 400, 320);
    step(g);
    jumpHeight(g, 80);
    expect(py<number>(g, "instance_number('Brick')")).toBe(1);
    step(g, 10);
    py(g, "player().power = 1\ngame()['power'] = 1");
    step(g, 2);
    jumpHeight(g, 80);
    expect(py<number>(g, "instance_number('Brick')")).toBe(0);
  });

  it("a brick holding bolts pays out its run and then nothing, however often it's bumped", async () => {
    const g = await clean();
    for (const [holds, pays] of [["'bolts'", py<number>(g, "MULTI_BOLTS")], ["'bolt'", 1]] as const) {
      py(g, "for b in instances('Block'): b.destroy()\ngame()['bolts'] = 0\ngame()['lives'] = 3");
      spawn(g, "Brick", 400, 320, `_o.holds = ${holds}`);
      py(g, "player().x = 400");
      step(g, 2);
      for (let i = 0; i < pays + 4; i++) {
        jumpHeight(g, 80);
        step(g, 10);
      }
      expect(py<number>(g, "game()['bolts']")).toBe(pays);
      expect(py<boolean>(g, "instances('Brick')[0].used")).toBe(true);
    }
  });

  it("finds a hidden block only by jumping into it from below", async () => {
    const g = await clean();
    spawn(g, "Hidden", 400, 320);
    step(g);
    expect(py<boolean>(g, "instances('Hidden')[0].visible")).toBe(false);
    py(g, "player().x = 480");                   // walking past underneath finds nothing
    step(g, 5);
    py(g, "player().x = 400");
    step(g, 2);
    const lives = py<number>(g, "game()['lives']");
    jumpHeight(g, 80);
    expect(py<boolean>(g, "instances('Hidden')[0].visible")).toBe(true);
    expect(py<boolean>(g, "instances('Hidden')[0].solid")).toBe(true);
    expect(py<string>(g, "instances('Item')[0].kind")).toBe("battery");
    step(g, 90);
    py(g, "player().x = instances('Item')[0].x");
    step(g, 3);
    expect(py<number>(g, "game()['lives']")).toBe(lives + 1);
  });

  it("stomps a rustbug flat, and each enemy more without landing is worth more", async () => {
    const g = await clean();
    spawn(g, "Rustbug", 400, 416);
    spawn(g, "Rustbug", 400, 416, "_o.x = 400");
    py(g, "for e in instances('Enemy'): e.awake = True; e.vx = 0\ninstances('Enemy')[1].y = 300\ninstances('Enemy')[1].x = 19998");
    py(g, "p = player()\np.y = 320\np.vy = 4");
    const score0 = py<number>(g, "game()['score']");
    step(g, 12);
    expect(py<string>(g, "instances('Rustbug')[0].state")).toBe("squashed");
    expect(py<number>(g, "game()['score']")).toBe(score0 + 100);
    expect(P(g, "vy")).toBeLessThan(0);                       // he bounces
    // a second one under him before he lands: 200
    py(g, "_e = instances('Rustbug')[1]\n_e.x = player().x\n_e.y = 416");
    step(g, 60);
    expect(py<number>(g, "game()['score']")).toBe(score0 + 300);
    step(g, 40);
    expect(py<number>(g, "instance_number('Rustbug')")).toBe(0);
  });

  it("walking into an enemy hurts: big shrinks, small is out and back to the map a life down", async () => {
    const g = await clean();
    py(g, "player().power = 1\ngame()['power'] = 1");
    spawn(g, "Rustbug", 460, 416, "_o.awake = True");
    const lives = py<number>(g, "game()['lives']");
    down(g, "right");
    step(g, 40);
    up(g, "right");
    expect(P(g, "power")).toBe(0);
    expect(P(g, "hurt")).toBeGreaterThan(0);
    expect(P(g, "dead")).toBe(0);
    step(g, 110);                                   // the flashing wears off
    py(g, "_e = instances('Rustbug')[0]\n_e.x = player().x + 20\n_e.vx = -1");
    step(g, 30);
    expect(P(g, "dead")).toBeGreaterThan(0);
    step(g, 160);
    expect(room(g)).toBe("Map");
    expect(py<number>(g, "game()['lives']")).toBe(lives - 1);
  });

  it("a stomped shellbot is a shell, a touch kicks it, and it knocks out what it meets", async () => {
    const g = await clean();
    spawn(g, "Shellbot", 400, 416, "_o.awake = True\n_o.vx = 0");
    py(g, "p = player()\np.y = 320\np.vy = 4");
    step(g, 12);
    expect(py<string>(g, "instances('Shellbot')[0].state")).toBe("shell");
    py(g, "player().x = 240");                    // away, or he'd land on it again (which kicks it)
    step(g, 40);
    spawn(g, "Rustbug", 660, 416, "_o.awake = True\n_o.vx = 0");
    py(g, "p = player()\np.x = 360\np.y = 416\np.vy = 0");
    down(g, "right");
    for (let i = 0; i < 60 && py<string>(g, "instances('Shellbot')[0].state") !== "spin"; i++) step(g);
    up(g, "right");
    expect(py<string>(g, "instances('Shellbot')[0].state")).toBe("spin");
    expect(P(g, "dead")).toBe(0);                    // kicking it doesn't hurt
    step(g, 50);
    expect(py<string>(g, "instances('Rustbug')[0].state")).toBe("out");
    // a shell just kicked can't hurt him even while it's still touching; later it can
    py(g, "for e in instances('Enemy'): e.destroy()\np = player()\np.x, p.y, p.vx, p.vy = 300, 416, 0, 0");
    step(g, 3);
    spawn(g, "Shellbot", 304, 416, "_o.awake = True\n_o.state = 'spin'\n_o.vx = 0\n_o.kicked_by = 12");
    step(g, 5);
    expect(P(g, "dead")).toBe(0);
    step(g, 15);
    expect(P(g, "dead")).toBeGreaterThan(0);
  });

  it("a careful shellbot turns back at a ledge; a rustbug walks off", async () => {
    const g = await clean("W1_2", 80);
    // the first gap in 1-2 starts at column 31 (992): put both near its edge, walking to it
    spawn(g, "Shellbot", 900, 416, "_o.careful = True\n_o.awake = True\n_o.vx = 1");
    spawn(g, "Rustbug", 900, 416, "_o.awake = True\n_o.vx = 1");
    step(g, 170);
    expect(py<number>(g, "instances('Shellbot')[0].x")).toBeLessThan(1010);
    expect(py<number>(g, "instances('Shellbot')[0].vx")).toBeLessThan(0);
    expect(py<number>(g, "instance_number('Rustbug')")).toBe(0);    // fell out of the level
  });

  it("can't stomp a spikeball, but a spark knocks it out", async () => {
    const g = await clean();
    py(g, "player().power = 1\ngame()['power'] = 1");
    spawn(g, "Spikeball", 400, 416, "_o.awake = True\n_o.vx = 0");
    py(g, "p = player()\np.y = 300\np.vy = 4");
    step(g, 20);
    expect(P(g, "power")).toBe(0);                    // landing on spikes hurts
    expect(py<boolean>(g, "instances('Spikeball')[0].alive")).toBe(true);
    py(g, "p = player()\np.power = 2\ngame()['power'] = 2\np.hurt = 0\np.x = 240\np.y = 416\np.vy = 0\np.facing = 1");
    step(g, 4);
    press(g, "x");
    step(g, 40);
    expect(py<string>(g, "instances('Spikeball')[0].state")).toBe("out");
    expect(py<number>(g, "instance_number('Spark')")).toBe(0);
  });

  it("only two sparks fly at once", async () => {
    const g = await clean();
    py(g, "p = player()\np.power = 2\ngame()['power'] = 2");
    for (let i = 0; i < 5; i++) press(g, "x");
    expect(py<number>(g, "instance_number('Spark')")).toBe(2);
  });

  it("falling into a pit is the end of that try", async () => {
    const g = await clean("W1_2", 900);
    down(g, "right");
    step(g, 60);
    up(g, "right");
    step(g, 20);
    expect(P(g, "dead")).toBeGreaterThan(0);
  });

  it("the clock running out ends the try; ticks left are points at the goal", async () => {
    const g = await clean();
    py(g, "global_vars.hud.time = 1\nglobal_vars.hud.sub = 0");
    step(g, 45);
    expect(P(g, "dead")).toBeGreaterThan(0);
  });

  it("reaching the goal clears the level, pays for the clock, and the map opens the next path", async () => {
    const g = await clean("W1_1", 6250);
    py(g, "global_vars.hud.time = 102");
    const score0 = py<number>(g, "game()['score']");
    down(g, "right");
    step(g, 60);
    up(g, "right");
    expect(py<boolean>(g, "player().goal")).toBe(true);
    for (let i = 0; i < 400 && room(g) !== "Map"; i++) step(g);
    expect(room(g)).toBe("Map");
    expect(py<string[]>(g, "game()['cleared']")).toEqual(["1:1-1"]);
    // at least the lowest goal points and the clock: 100 ticks × 50
    expect(py<number>(g, "game()['score']")).toBeGreaterThanOrEqual(score0 + 100 + 100 * 50);
    expect(g.scores.at(-1)).toBe(py<number>(g, "game()['score']"));
    step(g, 25);
    press(g, "enter");                                 // a cleared level can't be played again
    step(g, 3);
    expect(room(g)).toBe("Map");
    press(g, "up");
    step(g, 70);
    expect(py<string>(g, "game()['node']")).toBe("1-2");
    press(g, "right");                                  // 1-2 isn't cleared: no further
    step(g, 70);
    expect(py<string>(g, "game()['node']")).toBe("1-2");
    press(g, "down");                                   // but back is fine
    step(g, 70);
    expect(py<string>(g, "game()['node']")).toBe("1-1");
  });

  it("the goal's key is worth more the higher it's grabbed", async () => {
    const g = await clean("W1_1", 6250);
    py(g, "_k = instances('Goal')[0]\n_k.key_dir = 0\n_k.key_y = _k.top + 16\nglobal_vars.hud.time = 0");
    const lives = py<number>(g, "game()['lives']");
    py(g, "p = player()\np.x = instances('Goal')[0].x - 4\np.y = instances('Goal')[0].top + 40\np.vy = -2");
    step(g, 2);
    expect(py<number>(g, "game()['lives']")).toBe(lives + 1);
  });

  it("starts again from a checkpoint once it's been touched", async () => {
    const g = await clean("W1_1", 2600);
    const cp = py<number>(g, "instances('Checkpoint')[0].x");
    py(g, `player().x = ${cp}`);
    step(g, 3);
    expect(py<number[]>(g, "game()['checkpoints']['W1_1']")).toEqual([cp, 416]);
    py(g, "kill_player(player())");
    for (let i = 0; i < 300 && room(g) !== "Map"; i++) step(g);
    enter(g, "W1_1");
    expect(P(g, "x")).toBe(cp);
  });

  it("enemies wait off-screen until Rivet comes near", async () => {
    const g = await start();
    enter(g, "W1_1");
    const far = py<number>(g, "max(instances('Rustbug'), key=lambda e: e.x).x");
    step(g, 200);
    expect(py<number>(g, "max(instances('Rustbug'), key=lambda e: e.x).x")).toBe(far);
  });

  it("the tower's boss takes three stomps, then its mainspring clears the tower", async () => {
    const g = await start();
    enter(g, "W1_T");
    py(g, "for e in instances('Enemy'):\n    if e.object_name != 'Gremlin': e.destroy()");
    const bx = py<number>(g, "instances('Gremlin')[0].x");
    py(g, `p = player()\np.x = ${bx - 240}\np.y = 416`);
    step(g, 30);
    expect(py<boolean>(g, "instances('Gremlin')[0].started")).toBe(true);
    expect(py<number>(g, "instances('Gremlin')[0].hp")).toBe(3);
    for (let hit = 0; hit < 3; hit++) {
      py(g, "_b = instances('Gremlin')[0]\n_b.hurt = 0\np = player()\np.hurt = 999\np.x = _b.x\np.y = _b.y - 80\np.vy = 6");
      step(g, 4);
    }
    expect(py<number>(g, "instances('Gremlin')[0].hp")).toBe(0);
    step(g, 10);
    expect(py<number>(g, "instance_number('Mainspring')")).toBe(1);
    py(g, "m = instances('Mainspring')[0]\np = player()\np.dead = 0\np.x = m.x\np.y = m.y");
    step(g, 3);
    for (let i = 0; i < 400 && room(g) !== "Map"; i++) step(g);
    expect(py<string[]>(g, "game()['cleared']")).toContain("1:tower");
  });

  it("the clock tower's lieutenant throws nuts, and beating it leads to the next world, and the last built to the ending", async () => {
    const g = await start();
    enter(g, "W1_C");
    py(g, "for e in instances('Enemy'):\n    if e.object_name != 'Gremlin': e.destroy()");
    const bx = py<number>(g, "instances('Gremlin')[0].x");
    py(g, `p = player()\np.x = ${bx - 300}\np.y = 416\np.hurt = 9999`);
    let nuts = 0;
    for (let i = 0; i < 300; i++) {
      step(g);
      nuts = Math.max(nuts, py<number>(g, "instance_number('Nut')"));
    }
    expect(nuts).toBeGreaterThan(0);
    expect(py<number>(g, "instances('Gremlin')[0].hp")).toBe(5);
    py(g, "_b = instances('Gremlin')[0]\n_b.hp = 1\n_b.hurt = 0\np = player()\np.x = _b.x\np.y = _b.y - 80\np.vy = 6");
    step(g, 20);
    py(g, "m = instances('Mainspring')[0]\np = player()\np.x = m.x\np.y = m.y");
    for (let i = 0; i < 400 && room(g) !== "Map"; i++) step(g);
    expect(room(g)).toBe("Map");
    expect(py<number>(g, "game()['world']")).toBe(2);
    expect(py<string>(g, "game()['node']")).toBe("start");
    py(g, "game()['world'] = 8");
    enter(g, "W8_C");
    py(g, "global_vars.goal_reached = True\nplayer().goal = True\nglobal_vars.hud.time = 0" .replace("global_vars.hud", "instances('Hud')[0]"));
    for (let i = 0; i < 400 && room(g) !== "Ending"; i++) step(g);
    expect(room(g)).toBe("Ending");
  });

  it("with no lives left the game's over: the score starts again, cleared levels stay", async () => {
    const g = await clean();
    py(g, "g = game()\ng['lives'] = 0\ng['score'] = 12345\ng['cleared'] = ['1:1-1']");
    py(g, "kill_player(player())");
    for (let i = 0; i < 300 && room(g) !== "Map"; i++) step(g);
    expect(py<number>(g, "game()['lives']")).toBe(4);
    expect(py<number>(g, "game()['score']")).toBe(0);
    expect(py<number>(g, "game()['best']")).toBe(12345);
    expect(py<string[]>(g, "game()['cleared']")).toEqual(["1:1-1"]);
    expect(g.scores.at(-1)).toBe(12345);                  // the board keeps the best
  });

  it("saves the game and continues it from the title", async () => {
    const g = await clean();
    py(g, "g = game()\ng['cleared'] = ['1:1-1', '1:1-2']\ng['node'] = '1-2'\ng['score'] = 4200\nkeep()");
    step(g);
    const saved = g.saved();
    const h = await start(saved);
    expect(room(h)).toBe("Title");
    expect(py<string[]>(h, "instances('Title')[0].options")).toEqual(["Continue", "New game", "Awards"]);
    press(h, "enter");
    step(h, 3);
    expect(room(h)).toBe("Map");
    expect(py<string>(h, "game()['node']")).toBe("1-2");
    expect(py<number>(h, "game()['score']")).toBe(4200);
  });

  it("questions wait for a fair moment: standing, never mid-jump", async () => {
    const g = await clean();
    step(g, 5);
    expect(g.questionOk.at(-1) ?? true).toBe(true);     // told only when it changes
    down(g, "z");
    step(g, 6);
    expect(g.questionOk.at(-1)).toBe(false);
    up(g, "z");
    step(g, 60);
    expect(g.questionOk.at(-1)).toBe(true);
  });

  // ------------------------------------------------------------ phase 2
  it("every level opens and runs a while without an error, with Rivet standing in it", async () => {
    const g = await start();
    const rooms = py<string[]>(g, "[n[4] for w in WORLDS for n in w['nodes'] if n[4] and n[3] != 'shop']");
    expect(rooms.length).toBe(64);
    for (const rm of rooms) {
      py(g, `game()['world'] = ${rm[1]}`);
      enter(g, rm);
      expect(room(g)).toBe(rm);
      step(g, 20);
      expect(P(g, "dead"), rm).toBe(0);
      expect(py<boolean>(g, "player().on_ground"), rm).toBe(true);
    }
  }, 60000);

  it("in water Rivet sinks slowly, and each press of Jump is a stroke; from the top he jumps out", async () => {
    const g = await clean("W2_5", 12 * 32);
    py(g, "p = player()\np.x, p.y, p.vy = 14 * 32, 17 * 32, 0");
    step(g, 10);
    expect(py<boolean>(g, "player().in_water")).toBe(true);
    expect(P(g, "vy")).toBeLessThanOrEqual(2.4);
    const y0 = P(g, "y");
    press(g, "z");
    step(g, 10);
    expect(P(g, "y")).toBeLessThan(y0 - 20);
    press(g, "z");                                   // in mid-water, off the ground: again
    step(g, 2);
    expect(P(g, "vy")).toBeLessThan(0);
    py(g, "p = player()\np.y = 13 * 32 + 20\np.vy = 0");
    step(g, 1);
    press(g, "z");
    let top = 999;
    for (let i = 0; i < 30; i++) { step(g); top = Math.min(top, P(g, "y")); }
    expect(top).toBeLessThan(13 * 32 - 20);          // out, clear of the surface
  });

  it("a fish can't be stomped, and a crab scuttles and stops", async () => {
    const g = await clean();
    spawn(g, "Fish", 400, 410, "_o.awake = True\n_o.vx = 0");
    py(g, "p = player()\np.y = 300\np.vy = 4");
    step(g, 25);
    expect(P(g, "dead")).toBeGreaterThan(0);
    const h = await clean();
    spawn(h, "Crab", 600, 416, "_o.awake = True");
    const xs: number[] = [];
    for (let i = 0; i < 180; i++) { step(h); xs.push(py<number>(h, "instances('Crab')[0].x")); }
    const moves = xs.slice(1).map((x, i) => Math.abs(x - xs[i]!));
    expect(Math.max(...moves)).toBeGreaterThan(2);
    expect(moves.filter((m) => m === 0).length).toBeGreaterThan(40);
  });

  it("belts carry Rivet, each its own way", async () => {
    const g = await clean("W4_2", 200);
    const at = (c: number) => py(g, `p = player()\np.x, p.y, p.vx, p.vy = ${c} * 32, 416, 0, 0`);
    at(14);                                          // columns 12-25 run right
    step(g, 3);
    const x0 = P(g, "x");
    step(g, 30);
    expect(P(g, "x") - x0).toBeCloseTo(42, 0);
    at(35);                                          // columns 31-46 run left
    step(g, 3);
    const x1 = P(g, "x");
    step(g, 30);
    expect(P(g, "x") - x1).toBeCloseTo(-42, 0);
  });

  it("honey slows walking and lowers jumps", async () => {
    const g = await clean("W4_3", 300);
    const walk = () => { const x = P(g, "x"); down(g, "right"); step(g, 60); up(g, "right"); return P(g, "x") - x; };
    py(g, "player().x = 80");
    const plain = walk();
    step(g, 60);
    py(g, "p = player()\np.x, p.vx = 80, 0");
    step(g, 5);
    const hop = jumpHeight(g, 80);
    py(g, "p = player()\np.x, p.y, p.vx = 13 * 32, 416, 0");
    step(g, 5);
    expect(py<boolean>(g, "player().on_honey")).toBe(true);
    const low = jumpHeight(g, 80);
    expect(low).toBeLessThan(hop * 0.75);
    py(g, "p = player()\np.x, p.y, p.vx = 13 * 32, 416, 0");
    step(g, 5);
    expect(walk()).toBeLessThan(plain * 0.65);
  });

  it("a cart runs to and fro on its track and carries Rivet", async () => {
    const g = await clean("W3_1", 300);
    py(g, "_c = min(instances('Cart'), key=lambda c: c.x)\np = player()\np.x, p.y, p.vx, p.vy = _c.x, _c.y - 32, 0, 0");
    step(g, 5);
    const gap = P(g, "x") - py<number>(g, "_c.x");
    const x0 = py<number>(g, "_c.x");
    step(g, 60);
    expect(Math.abs(py<number>(g, "_c.x") - x0)).toBeGreaterThan(60);
    expect(P(g, "x") - py<number>(g, "_c.x")).toBeCloseTo(gap, 0);
    let least = 1e9, most = 0;
    for (let i = 0; i < 600; i++) { step(g); const x = py<number>(g, "_c.x"); least = Math.min(least, x); most = Math.max(most, x); }
    expect(least).toBeGreaterThanOrEqual(py<number>(g, "_c.left"));
    expect(most).toBeLessThanOrEqual(py<number>(g, "_c.right"));
    expect(most - least).toBeGreaterThan(200);
  });

  it("the propeller lets Rivet down slowly while Jump is held", async () => {
    const g = await clean();
    const drop = (power: number, hold: boolean) => {
      py(g, `p = player()\np.power = ${power}\np.x, p.y, p.vy, p.coyote, p.on_ground = 400, 100, 0, 0, False`);
      if (hold) down(g, "z");
      step(g, 30);
      const y = P(g, "y");
      up(g, "z");
      step(g, 60);
      return y;
    };
    expect(drop(3, true)).toBeLessThan(180);
    expect(drop(3, false)).toBeGreaterThan(250);
    expect(drop(1, true)).toBeGreaterThan(250);
  });

  it("a propeller crate gives a propeller, but a gear to a small Rivet", async () => {
    const g = await clean();
    spawn(g, "Crate", 400, 320, "_o.holds = 'prop'");
    step(g);
    jumpHeight(g, 80);
    expect(py<string>(g, "instances('Item')[0].kind")).toBe("gear");
    py(g, "for b in instances('Block'): b.destroy()\nfor i in instances('Item'): i.destroy()\np = player()\np.power = 1");
    spawn(g, "Crate", 400, 320, "_o.holds = 'prop'");
    py(g, "player().x = 400");
    step(g, 2);
    jumpHeight(g, 80);
    expect(py<string>(g, "instances('Item')[0].kind")).toBe("prop");
    step(g, 60);
    py(g, "_i = instances('Item')[0]\np = player()\np.x, p.y = _i.x, _i.y");
    step(g, 3);
    expect(P(g, "power")).toBe(3);
    expect(py<string>(g, "player().sprite")).toMatch(/^rivet_prop_/);
  });

  it("a toy soldier charges when Rivet is level with it, and a drone flies to and fro", async () => {
    const g = await clean();
    spawn(g, "Soldier", 560, 416, "_o.awake = True");
    step(g, 25);
    expect(py<number>(g, "instances('Soldier')[0].vx")).toBeLessThan(-2);
    const h = await clean();
    spawn(h, "Soldier", 700, 416, "_o.awake = True");
    step(h, 25);
    expect(Math.abs(py<number>(h, "instances('Soldier')[0].vx"))).toBeLessThan(1.2);      // too far to see him
    py(h, "instances('Soldier')[0].destroy()");
    spawn(h, "Drone", 700, 250, "_o.awake = True");
    const ys: number[] = [], xs: number[] = [];
    for (let i = 0; i < 300; i++) { step(h); ys.push(py<number>(h, "instances('Drone')[0].y")); xs.push(py<number>(h, "instances('Drone')[0].x")); }
    expect(Math.max(...ys) - Math.min(...ys)).toBeGreaterThan(60);
    expect(Math.max(...xs) - Math.min(...xs)).toBeGreaterThan(200);
    expect(Math.max(...xs) - Math.min(...xs)).toBeLessThan(300);
  });

  it("a boss with a dash warns, then rushes", async () => {
    const g = await start();
    enter(g, "W3_T");
    py(g, "for e in instances('Enemy'):\n    if e.object_name != 'Gremlin': e.destroy()");
    const bx = py<number>(g, "instances('Gremlin')[0].x");
    py(g, `p = player()\np.x = ${bx - 260}\np.y = 416\np.hurt = 99999`);
    let fastest = 0, still = 0;
    for (let i = 0; i < 260; i++) {
      step(g);
      py(g, "player().hurt = 99999");
      const b = py<number>(g, "abs(instances('Gremlin')[0].vx)");
      if (b === 0) still++;
      fastest = Math.max(fastest, b);
    }
    expect(fastest).toBeCloseTo(6, 1);
    expect(still).toBeGreaterThan(15);
  });

  it("a workshop gives one part, once; parts are used on the map", async () => {
    const g = await start();
    py(g, "g = game()\ng['world'] = 2\ng['node'] = 'shop'\ng['cleared'] = ['2:2-1']");
    enter(g, "Map");
    step(g, 25);
    press(g, "enter");
    step(g, 3);
    expect(room(g)).toBe("Workshop");
    step(g, 25);
    press(g, "right");                               // from the middle to the right: the propeller
    press(g, "z");
    expect(py<string[]>(g, "game()['items']")).toEqual(["prop"]);
    press(g, "z");
    step(g, 3);
    expect(room(g)).toBe("Map");
    step(g, 25);
    press(g, "enter");                               // not twice
    step(g, 3);
    expect(room(g)).toBe("Map");
    press(g, "x");                                   // the parts
    expect(py<boolean>(g, "instances('Map')[0].bag")).toBe(true);
    press(g, "z");
    expect(py<number>(g, "game()['power']")).toBe(3);
    expect(py<string[]>(g, "game()['items']")).toEqual([]);
    enter(g, "W2_2");
    expect(P(g, "power")).toBe(3);
  });

  it("a game saved before phase 2 carries on", async () => {
    const g = await start({ game: { world: 1, node: "1-2", cleared: ["1:1-1"], lives: 3, score: 900, bolts: 4, power: 0, checkpoints: {}, best: 900 } });
    press(g, "enter");
    step(g, 25);
    expect(room(g)).toBe("Map");
    expect(py<string[]>(g, "game()['items']")).toEqual([]);
  });

  it("Rivet can walk each world's map from its start to its clock tower", async () => {
    const g = await start();
    const ok = py<boolean>(g, "all(_walks(w) for w in range(1, len(WORLDS) + 1))".replace("_walks(w)", "(lambda seen: [seen.update(neighbours(k, w)) for _ in range(20) for k in list(seen)] and 'clock' in seen and len(seen) == len(world_data(w)['nodes']))({'start'})"));
    expect(ok).toBe(true);
    // and every link is straight, so an arrow leads along it
    expect(py<boolean>(g, "all(node(a, w)[1] == node(b, w)[1] or node(a, w)[2] == node(b, w)[2] for w in range(1, len(WORLDS) + 1) for a, b in world_data(w)['links'])")).toBe(true);
  });

  it("the cheat word opens every level to look round, keeping nothing; typed again, the real game's back", async () => {
    const real = { world: 1, node: "start", cleared: ["1:1-1"], lives: 3, score: 900, bolts: 4, power: 0, checkpoints: {}, best: 900, items: ["spark"] };
    const g = await start({ game: real });
    press(g, "enter");
    step(g, 30);
    for (const k of "tour") press(g, k);
    step(g, 30);
    expect(py<boolean>(g, "touring()")).toBe(true);
    press(g, "3");
    step(g, 30);
    expect(py<number>(g, "game()['world']")).toBe(3);
    for (const way of ["right", "right"]) { press(g, way); step(g, 60); }      // past a level not cleared
    expect(py<string>(g, "game()['node']")).toBe("3-2");
    press(g, "enter");
    step(g, 3);
    expect(room(g)).toBe("W3_2");
    press(g, "m");
    step(g, 30);
    expect(room(g)).toBe("Map");
    press(g, "enter");
    step(g, 3);
    py(g, "kill_player(player())");
    for (let i = 0; i < 300 && room(g) !== "Map"; i++) step(g);
    expect(py<number>(g, "game()['lives']")).toBe(3);
    enter(g, "W3_2");
    py(g, "add_points(5000)\nlevel_won()");
    enter(g, "Map");
    step(g, 30);
    press(g, "enter");                                  // cleared, and it opens again
    step(g, 3);
    expect(room(g)).toBe("W3_2");
    expect(g.saved()).toEqual({ game: real });          // nothing kept
    expect(Math.max(0, ...g.scores)).toBeLessThanOrEqual(900);
    enter(g, "Map");
    step(g, 30);
    for (const k of "tour") press(g, k);
    step(g, 30);
    expect(py<boolean>(g, "touring()")).toBe(false);
    expect(py<string>(g, "str(game())")).toBe(py<string>(g, "str(save_get('game'))"));
    press(g, "3");                                      // and the numbers do nothing
    step(g, 30);
    expect(py<number>(g, "game()['world']")).toBe(1);
  });

  it("a number or a wrong word opens nothing", async () => {
    const g = await start();
    press(g, "enter");
    step(g, 30);
    press(g, "2");
    for (const k of "trou") press(g, k);
    step(g, 30);
    expect(py<boolean>(g, "touring()")).toBe(false);
    expect(py<number>(g, "game()['world']")).toBe(1);
  });

  // ------------------------------------------------------------ phase 3
  it("beat blocks swap with the beat, after warning ticks, and never close on Rivet", async () => {
    const g = await clean("W5_1", 300);
    py(g, "for b in instances('BeatBlock'): b.destroy()");
    spawn(g, "BeatBlock", 600, 300, "_o.colour = 1\n_a = _o");
    spawn(g, "BeatBlock", 700, 300, "_o.colour = 2\n_b = _o");
    py(g, "global_vars.beat = 0");
    step(g, 3);
    expect(py<boolean[]>(g, "[_a.solid, _b.solid]")).toEqual([true, false]);
    step(g, 130);
    expect(py<boolean[]>(g, "[_a.solid, _b.solid]")).toEqual([false, true]);
    py(g, "global_vars.beat = 250\np = player()\np.x, p.y, p.vx, p.vy = 300, 416, 0, 0\n_a.x, _a.y = 300, 416");
    step(g, 20);
    expect(py<number>(g, "beat_now()")).toBe(1);
    expect(py<boolean>(g, "_a.solid")).toBe(false);          // Rivet is in it
    py(g, "player().x = 200");
    step(g, 3);
    expect(py<boolean>(g, "_a.solid")).toBe(true);
  });

  it("a drum's pins carry Rivet round and up, and a kite carries him and sags", async () => {
    const g = await clean("W5_2", 300);
    py(g, "_d = min(instances('Drum'), key=lambda d: d.x)");
    step(g, 3);
    py(g, "_n = max(_d.pins, key=lambda n: n.y)\np = player()\np.x, p.y, p.vx, p.vy = _n.x, _n.y - 16, 0, 0");
    const y0 = py<number>(g, "_n.y");
    let on = 0, high = 1e9;
    for (let i = 0; i < 150; i++) {
      step(g);
      if (Math.abs(P(g, "y") - (py<number>(g, "_n.y") - 16)) < 4) on++;
      high = Math.min(high, P(g, "y"));
    }
    expect(on).toBeGreaterThan(140);
    expect(high).toBeLessThan(y0 - 100);
    const k = await clean("W6_1", 300);
    py(k, "_k = min(instances('Kite'), key=lambda d: d.x)\np = player()\np.x, p.y, p.vx, p.vy = _k.x, _k.y - 16, 0, 0");
    const x0 = py<number>(k, "_k.x");
    step(k, 60);
    expect(py<number>(k, "_k.x") - x0).toBeGreaterThan(60);
    expect(Math.abs(P(k, "x") - py<number>(k, "_k.x"))).toBeLessThan(6);
    expect(py<number>(k, "_k.sag")).toBe(12);
    py(k, "player().x = 100\nplayer().y = 416");
    step(k, 40);
    expect(py<number>(k, "_k.sag")).toBe(0);
  });

  it("a chime throws Rivet higher the faster he lands; a string bounces him with Jump held", async () => {
    const g = await clean();
    spawn(g, "Chime", 400, 416, "_u = _o");
    const bounce = (from: number) => {
      py(g, `p = player()\np.x, p.y, p.vx, p.vy, p.coyote, p.on_ground = 400, ${from}, 0, 0, 0, False`);
      for (let i = 0; i < 60 && P(g, "vy") >= 0; i++) step(g);
      return -P(g, "vy");
    };
    const low = bounce(375);
    const high = bounce(200);
    expect(low).toBeCloseTo(9, 0);
    expect(high).toBeGreaterThan(low + 1);
    const s = await clean("W6_2", 300);
    const on = (hold: boolean) => {
      py(s, "p = player()\np.x, p.y, p.vx, p.vy, p.coyote, p.on_ground = 14 * 32 + 16, 300, 0, 0, 0, False");
      if (hold) down(s, "z");
      let up_ = 0;
      for (let i = 0; i < 60; i++) { step(s); up_ = Math.max(up_, -P(s, "vy")); }
      up(s, "z");
      step(s, 60);
      return up_;
    };
    expect(on(true)).toBeGreaterThan(9.5);
    expect(on(false)).toBeLessThan(1);
  });

  it("an updraught lifts Rivet, the propeller faster, and a gust pushes him only in the air", async () => {
    const rise = async (power: number) => {
      const g = await clean("W6_3", 300);
      py(g, `p = player()\np.power = ${power}\np.x, p.y, p.vx, p.vy = 14 * 32 + 16, 400, 0, 0`);
      step(g, 40);
      return 400 - P(g, "y");
    };
    const plain = await rise(0), prop = await rise(3);
    expect(plain).toBeGreaterThan(100);
    expect(prop).toBeGreaterThan(plain * 1.2);
    const g = await clean("W6_1", 300);
    py(g, "_w = instance_create(0, 0, 'Wind')\n_w.left, _w.right, _w.fx = 0, 2000, 1");
    step(g, 30);
    expect(P(g, "x")).toBeCloseTo(300, 0);
    const walked = (fx: number) => {
      py(g, `_w.fx = ${fx}\np = player()\np.x, p.vx = 100, 0`);
      down(g, "right");
      step(g, 20);
      up(g, "right");
      const x = P(g, "x");
      step(g, 40);
      return x;
    };
    expect(walked(-1)).toBeCloseTo(walked(0), 1);             // walking into it on the ground is no slower
    py(g, "_w.fx = 1\np = player()\np.x, p.vx = 300, 0");
    step(g, 5);
    jumpHeight(g, 80);
    expect(P(g, "x")).toBeGreaterThan(320);
  });

  it("a dancer can be stomped only while she rests; a metronome never, and its weight hurts", async () => {
    const g = await clean();
    const drop = () => { py(g, "p = player()\np.hurt = 0\np.power = 1\np.x, p.y, p.vy = _n.x, _n.y - 70, 4"); step(g, 12); };
    spawn(g, "Dancer", 500, 416, "_n = _o\n_o.awake = True\n_o.beat = 100");
    drop();
    expect(py<string>(g, "_n.state")).toBe("walk");
    expect(P(g, "power")).toBe(0);
    py(g, "_n.beat = -5");
    step(g, 1);
    drop();
    expect(py<string>(g, "_n.state")).toBe("squashed");
    const h = await clean();
    spawn(h, "Metronome", 600, 416, "_t = _o\n_o.awake = True");
    step(h, 3);
    py(h, "player().power = 1");
    for (let i = 0; i < 4; i++) { py(h, "p = player()\np.x, p.y, p.vy = _t.wx, _t.wy + 20, 0"); step(h); }
    expect(P(h, "power")).toBe(0);
  });

  it("a paper plane dives at Rivet and climbs back, and a balloon drops nuts", async () => {
    const g = await clean();
    spawn(g, "Plane", 420, 220, "_p = _o\n_o.awake = True");
    py(g, "player().hurt = 9999");
    let low = 0;
    for (let i = 0; i < 60; i++) { step(g); low = Math.max(low, py<number>(g, "_p.y")); }
    expect(low).toBeGreaterThan(300);
    py(g, "player().x = 60");
    step(g, 120);
    expect(py<number>(g, "_p.y")).toBeCloseTo(220, 0);
    spawn(g, "Balloon", 600, 200, "_o.awake = True");
    let nuts = 0;
    for (let i = 0; i < 200; i++) { step(g); nuts = Math.max(nuts, py<number>(g, "instance_number('Nut')")); }
    expect(nuts).toBeGreaterThan(0);
  });

  it("the long flight scrolls by itself, pushes Rivet along, and stops at its end", async () => {
    const g = await start();
    py(g, "game()['world'] = 6");
    enter(g, "W6_5");
    py(g, "for e in instances('Enemy'): e.destroy()\ninstances('Hud')[0].banner = 0\nplayer().hurt = 99999");
    step(g, 5);
    const v0 = py<number>(g, "view_x");
    step(g, 100);
    expect(py<number>(g, "view_x") - v0).toBeCloseTo(130, -1);
    for (let i = 0; i < 120; i++) { step(g); if (P(g, "dead")) break; }
    expect(P(g, "x")).toBeGreaterThanOrEqual(py<number>(g, "view_x") + 16);
    const other = await clean("W1_1", 300);
    const v = py<number>(other, "view_x");
    step(other, 60);
    expect(py<number>(other, "view_x")).toBe(v);             // and no other level does
  });

  // ------------------------------------------------------------ phase 4
  it("lava rises and sinks, and takes whoever is under it", async () => {
    const g = await clean("W7_1", 300);
    py(g, "_t = instances('Tide')[0]\nplayer().hurt = 99999");
    let top = 1e9, low = 0;
    for (let i = 0; i < 560; i++) { step(g); const y = py<number>(g, "_t.surface"); top = Math.min(top, y); low = Math.max(low, y); }
    expect(top).toBeCloseTo(py<number>(g, "_t.high"), 0);
    expect(low).toBe(py<number>(g, "_t.low"));
    py(g, "_t.t = TIDE_STEPS // 2 - 2\np = player()\np.x, p.y, p.vy = (_t.left + _t.right) / 2, _t.high + 20, 0");
    step(g, 2);
    expect(P(g, "dead")).toBeGreaterThan(0);
    const h = await clean("W7_1", 300);
    py(h, "_t = instances('Tide')[0]\n_t.t = TIDE_STEPS // 2 - 2\np = player()\np.x, p.y, p.vy = (_t.left + _t.right) / 2, _t.high - 4, -2");
    step(h, 2);
    expect(P(h, "dead")).toBe(0);                             // a ledge above it is safe
  });

  it("a lantern stays lit once touched and holds a ghost; a ghost comes through walls and can't be stomped", async () => {
    const g = await clean();
    spawn(g, "Lamp", 700, 416, "_l = _o");
    spawn(g, "Ghost", 640, 400, "_g = _o\n_o.awake = True");
    spawn(g, "Crate", 560, 416);
    step(g, 60);
    expect(py<number>(g, "_g.x")).toBeLessThan(590);          // at Rivet, through the crate
    py(g, "_g.x = 650\n_l.lit = True");
    step(g, 60);
    expect(py<number>(g, "_g.x")).toBe(650);
    py(g, "_l.lit = False\nplayer().x = 700");
    step(g, 3);
    py(g, "player().x = 100");
    step(g, 10);
    expect(py<boolean>(g, "_l.lit")).toBe(true);
    py(g, "p = player()\np.power = 1\np.hurt = 0\np.x, p.y, p.vy = _g.x, _g.y - 60, 5");
    step(g, 12);
    expect(py<boolean>(g, "_g.alive")).toBe(true);
    expect(P(g, "power")).toBe(0);
  });

  it("a crumbling floor gives way under Rivet and grows back, and a coffin lifts him", async () => {
    const g = await clean();
    spawn(g, "Crumble", 400, 300, "_c = _o");
    py(g, "p = player()\np.x, p.y, p.vy = 400, 266, 1");
    step(g, 12);
    expect(P(g, "y")).toBe(268);
    step(g, 30);
    expect(py<boolean>(g, "_c.solid")).toBe(false);
    expect(P(g, "y")).toBeGreaterThan(290);
    py(g, "player().x = 100");
    step(g, 160);
    expect(py<boolean>(g, "_c.solid")).toBe(true);
    const h = await clean();
    spawn(h, "Coffin", 400, 416, "_v = _o");
    py(h, "p = player()\np.x, p.y, p.vy = 400, 416 - 24, 0");
    step(h, 90);
    expect(P(h, "y")).toBeLessThan(260);
    step(h, 110);                                             // the lid opens at the top
    expect(P(h, "y")).toBeGreaterThan(300);
  });

  it("a trick crate lets out a bat; bats, pumpkins and loaders each behave", async () => {
    const g = await clean();
    spawn(g, "Crate", 400, 320, "_o.holds = 'trick'");
    step(g);
    jumpHeight(g, 80);
    expect(py<number>(g, "instance_number('Bat')")).toBe(1);
    expect(py<number>(g, "instance_number('Item')")).toBe(0);
    const h = await clean();
    const onto = (what: string) => { py(h, `p = player()\np.hurt = 0\np.x, p.y, p.vy = ${what}.x, ${what}.y - 60, 5`); step(h, 10); };
    spawn(h, "Pumpkin", 600, 416, "_m = _o\n_o.awake = True\n_o.vx = 0");
    onto("_m");
    expect(py<number[]>(h, "[e.small for e in instances('Pumpkin')]")).toEqual([true, true]);
    py(h, "for e in instances('Pumpkin'): e.destroy()");
    spawn(h, "Loader", 600, 416, "_a = _o\n_o.awake = True\n_o.vx = -0.2");
    step(h, 2);
    onto("_a");
    expect(py<boolean>(h, "_a.dented and _a.alive")).toBe(true);
    py(h, "_a.vx = 0");
    onto("_a");
    expect(py<string>(h, "_a.state")).toBe("squashed");
    spawn(h, "Bat", 500, 150, "_b = _o\n_o.awake = True");
    py(h, "p = player()\np.hurt = 9999\np.x, p.y = 200, 416");
    step(h, 20);
    expect(py<boolean>(h, "_b.hang")).toBe(true);
    py(h, "player().x = 500");
    step(h, 40);
    expect(py<number>(h, "_b.y")).toBeGreaterThan(190);
  });

  it("a broom sweeps Rivet along without hurting him", async () => {
    const g = await clean();
    spawn(g, "Broom", 390, 416, "_o.way = 1");
    step(g, 40);
    expect(P(g, "x")).toBeGreaterThan(440);
    expect(P(g, "dead")).toBe(0);
  });

  it("a magnet pulls Rivet up and holds him, then lets go; a press hurts only as it falls; a wire only when on", async () => {
    const g = await clean();
    spawn(g, "Magnet", 400, 250, "_m = _o");
    py(g, "global_vars.t = 0");
    step(g, 60);
    expect(py<boolean>(g, "_m.on")).toBe(true);
    expect(P(g, "y")).toBeLessThan(300);
    py(g, "global_vars.t = 152");
    step(g, 60);
    expect(P(g, "y")).toBe(416);
    const h = await clean();
    spawn(h, "Press", 400, 290, "_p = _o\n_o.state = 'rise'\n_o.y = 410");
    py(h, "player().power = 1");
    step(h, 3);
    expect(P(h, "power")).toBe(1);
    py(h, "_p.state, _p.y = 'fall', _p.top");
    step(h, 14);
    expect(P(h, "power")).toBe(0);
    const w = await clean();
    spawn(w, "Wire", 400, 416, "_w = _o");
    py(w, "player().power = 1\nglobal_vars.t = 2 * 180 - 400 % 180 + WIRE_ON + 5");
    step(w, 20);
    expect(P(w, "power")).toBe(1);
    py(w, "global_vars.t = 2 * 180 - 400 % 180 + 5");
    step(w, 3);
    expect(P(w, "power")).toBe(0);
  });

  it("the Baron overwinds at half, vanishing and coming back in his hall", async () => {
    const g = await start();
    enter(g, "W8_C");
    py(g, "for e in instances('Enemy'):\n    if e.object_name != 'Gremlin': e.destroy()\n_b = instances('Gremlin')[0]\np = player()\np.x, p.y, p.hurt = _b.x - 200, 416, 99999");
    step(g, 20);
    expect(py<string>(g, "_b.sprite")).toBe("baron");
    expect(py<number>(g, "_b.hp")).toBe(10);
    for (let i = 0; i < 5; i++) { py(g, "_b.hurt = 0\nboss_hit(_b)"); step(g, 2); }
    expect(py<string>(g, "_b.kind")).toBe("overwound");
    expect(py<number>(g, "_b.hp")).toBe(5);
    let leap = 0, x = py<number>(g, "_b.x");
    for (let i = 0; i < 300; i++) {
      step(g);
      py(g, "player().hurt = 99999");
      const n = py<number>(g, "_b.x");
      leap = Math.max(leap, Math.abs(n - x));
      x = n;
      expect(py<boolean>(g, "_b.place_free(_b.x, _b.y)")).toBe(true);
    }
    expect(leap).toBeGreaterThan(60);
  });

  it("awards are earned, told, kept across games and shown; not while looking round", async () => {
    const g = await clean();
    py(g, "game()['bolts'] = 99\nadd_bolt()\nearn('first')");
    step(g, 2);
    expect(g.saved().awards).toEqual(["bolts", "first"]);
    expect(py<string[]>(g, "global_vars.toasts")).toEqual(["Pocketful", "First Winding"]);
    step(g, 420);
    expect(py<string[]>(g, "global_vars.toasts")).toEqual([]);
    py(g, "set_tour(True)\nearn('won')");
    step(g, 2);
    expect(g.saved().awards).toEqual(["bolts", "first"]);
    const h = await start(g.saved());
    py(h, "instances('Title')[0].choice = instances('Title')[0].options.index('Start')");
    press(h, "enter");
    step(h, 5);
    expect(py<string[]>(h, "save_get('awards')")).toEqual(["bolts", "first"]);
    enter(h, "Awards");
    step(h, 20);
    press(h, "z");
    step(h, 3);
    expect(room(h)).toBe("Title");
  });

  it("the rest of the awards come from what they say", async () => {
    const g = await clean();
    const kept = () => (g.saved().awards ?? []) as string[];
    py(g, "p = player()\np.chain = 4");
    spawn(g, "Rustbug", 600, 416, "_o.awake = True\n_o.vx = 0\n_r = _o");
    py(g, "p = player()\np.x, p.y, p.vy, p.chain, p.on_ground = 600, 350, 5, 4, False");
    step(g, 10);
    expect(kept()).toContain("chain");
    py(g, "g = game()\ng['cleared'] = [f'{w}:clock' for w in (1, 2, 3)] + [f'{w}:shop' for w in (2, 3, 4, 5, 6, 7)]\ng['world'] = 8\ntake_part(0)\ng['score'] = 100000\nkeep()");
    step(g, 2);
    expect(kept()).toEqual(expect.arrayContaining(["shops", "points"]));
    py(g, "game()['world'] = 4");
    enter(g, "W4_C");
    py(g, "_b = instances('Gremlin')[0]\n_b.started = True\n_b.hp = 1\nglobal_vars.unhurt = True\nboss_hit(_b)\nlevel_won()");
    step(g, 2);
    expect(kept()).toEqual(expect.arrayContaining(["unhurt", "first", "world", "half"]));
    expect(kept()).not.toContain("won");
    py(g, "game()['world'] = 8");
    enter(g, "W8_C");
    py(g, "global_vars.unhurt = True\np = player()\np.power, p.hurt = 1, 0\nhurt_player(p)");
    expect(py<boolean>(g, "global_vars.unhurt")).toBe(false);
    py(g, "level_won()");
    step(g, 2);
    expect(kept()).toContain("won");
  });

  it("the ending turns its pages and goes home to the title", async () => {
    const g = await start();
    enter(g, "Ending");
    for (let i = 0; i < 6; i++) { step(g, 45); press(g, "z"); }
    step(g, 5);
    expect(room(g)).toBe("Title");
  });
});
