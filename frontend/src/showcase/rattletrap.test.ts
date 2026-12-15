/**
 * The junk-car showcase game, Rattletrap, played headless in the real Pyodide with the
 * real physics: building a car (money, turning, the one Bandit, what's joined to what),
 * every level won with all three stars by its example car (cars.py), cars that shouldn't
 * make it and don't, joints breaking, motors, fans, rockets and balloons, the stars kept,
 * the board, and questions only at fair moments. Runs when the game has been built
 * (python3 showcase/rattletrap/build.py, which needs only the repo).
 */
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const HERE = resolve(__dirname, "../../../showcase/rattletrap");
const BUILT = resolve(HERE, "out/project.json");
const have = existsSync(BUILT);

type Part = [across: number, down: number, kind: string, turn: number];
interface Car {
  parts: Part[];
  drive: { gas?: number; fans?: number[]; rockets?: number[] };
}
const CARS = have ? (JSON.parse(execFileSync("python3", ["-c", "import json, cars; print(json.dumps(cars.CARS))"], { cwd: HERE, encoding: "utf8" })) as Car[]) : [];

type Game = PythonGame & { saved: () => Record<string, unknown>; scores: number[]; fair: () => boolean };

async function start(save: Record<string, unknown> = {}): Promise<Game> {
  const project = JSON.parse(readFileSync(BUILT, "utf8")) as Project;
  const { def } = buildGame(project, new Map());
  let saved: Record<string, unknown> = save;
  const scores: number[] = [];
  const oks: boolean[] = [];
  const { game, error } = await PythonGame.load({ ...def, save } as typeof def, {
    stdout: () => undefined, stderr: () => undefined, warning: () => undefined,
    save: (d) => (saved = d),
    score: (n) => scores.push(n),
    questionOk: (ok) => oks.push(ok),
  });
  if (error) throw new Error(`${error.object} ${error.event} line ${error.line}: ${error.message}`);
  step(game, 2);
  return Object.assign(game, { saved: () => saved, scores, fair: () => oks.at(-1) ?? true });
}
function step(game: PythonGame, n = 1) {
  for (let i = 0; i < n; i++) {
    const e = game.step();
    if (e) throw new Error(`Python error: ${e.object} ${e.event} line ${e.line}: ${e.message}\n${e.traceback}`);
  }
}
const py = <T = never>(g: PythonGame, code: string) => g.evalPython(code) as T;
const mode = (g: PythonGame) => py<string>(g, "global_vars.mode");
const down = (g: PythonGame, key: string) => g.engine.input.keyDown(KEY_CODE.get(key)!);
const up = (g: PythonGame, key: string) => g.engine.input.keyUp(KEY_CODE.get(key)!);
function press(g: PythonGame, key: string) {
  down(g, key);
  step(g);
  up(g, key);
  step(g);
}
/** The middle of a cell of the grid, or of a button, on the screen: where the mouse has to go. */
const cellAt = (g: PythonGame, c: number, r: number) =>
  py<number[]>(g, `[(a - b) * zoom() for a, b in zip(cell_xy(${c}, ${r}), (view_x, view_y))]`) as [number, number];
function buttonAt(g: PythonGame, act: string, arg = "None"): [number, number] {
  return py<number[]>(g, `next(button_centre(b) for b in instances("Button") if b.act == "${act}" and (${arg} is None or b.arg == ${arg}))`) as [number, number];
}
function move(g: PythonGame, at: [number, number]) {
  g.engine.input.mouseMove(...at);
  step(g);
}
function click(g: PythonGame, at: [number, number], button = 0) {
  move(g, at);
  g.engine.input.mouseDown(button);
  step(g);
  g.engine.input.mouseUp(button);
  step(g);
}
/** A level's workshop, with a car already in it. */
async function workshop(i: number, parts: Part[] = [], save: Record<string, unknown> = {}) {
  const g = await start({ ...save, [`car_${i}`]: parts });
  py(g, `open_track(${i})`);
  step(g, 3);
  return g;
}
/** A car drawn as cars.py draws them. */
const KINDS: Record<string, string> = { D: "driver", C: "crate", S: "steel", o: "wheel", O: "tire", M: "motor", F: "fan", R: "rocket", B: "balloon",
  G: "spring", A: "umbrella", N: "snow", U: "drum", P: "paddle" };
const car = (...rows: string[]): Part[] => rows.flatMap((row, r) => [...row].flatMap((ch, c) => (ch === " " ? [] : [[c, r, KINDS[ch]!, 0] as Part])));

/** Drives a run to its end, through the keys. Gives back how it went. */
function drive(g: PythonGame, how: Car["drive"], seconds = 60) {
  press(g, "enter");
  expect(mode(g), py<string>(g, "global_vars.told")).toBe("run");
  const fans = [...(how.fans ?? [])];
  const rockets = [...(how.rockets ?? [])];
  for (let n = 0; n < seconds * 60 && mode(g) === "run" && !py<boolean>(g, "stuck()"); n++) {
    const [x, speed] = py<number[]>(g, "(global_vars.driver.x / METER, global_vars.driver.hspeed)");
    if (how.gas && speed! < how.gas) down(g, "right");
    else up(g, "right");
    if (rockets.length && x! >= rockets[0]!) {
      rockets.shift();
      down(g, "space");
    } else up(g, "space");
    if (fans.length && x! >= fans[0]!) {
      fans.shift();
      down(g, "up");
    } else up(g, "up");
    step(g);
  }
  return { mode: mode(g), won: py<number[]>(g, "global_vars.won"), lost: py<number>(g, "global_vars.lost") };
}

describe.skipIf(!have)("Rattletrap", () => {
  it("is built from today's source (a build that refused left the old game)", () => {
    const h = createHash("sha256");
    const files = [...readdirSync(join(HERE, "game")).filter((f) => f.endsWith(".py")).sort().map((f) => join(HERE, "game", f)), join(HERE, "cars.py")];
    for (const f of files) h.update(Buffer.concat([Buffer.from(f.split("/").at(-1)!), Buffer.from([0]), readFileSync(f), Buffer.from([0])]));
    expect(readFileSync(join(HERE, "out/source.txt"), "utf8").trim()).toBe(h.digest("hex"));
  });

  describe("every level can be won with all three stars", () => {
    CARS.forEach((c, i) => {
      it(`level ${i + 1}`, async () => {
        const g = await workshop(i, c.parts);
        expect(drive(g, c.drive)).toEqual({ mode: "done", won: [1, 1, 1], lost: 0 });
      }, 60_000);
    });
  });

  describe("the workshop", () => {
    it("a click puts the picked part in a cell, and the money goes down by its price", async () => {
      const g = await workshop(1);
      click(g, buttonAt(g, "pick", '"motor"'));
      click(g, cellAt(g, 1, 1));
      expect(py(g, "plan() == {(1, 1): ['motor', 0]}")).toBe(true);
      expect(py(g, "spent(plan())")).toBe(8);
      expect(py(g, "instance_number('Motor')")).toBe(1);
      click(g, cellAt(g, 1, 1), 1); // a right click takes it out
      expect(py(g, "len(plan())")).toBe(0);
      expect(py(g, "instance_number('Part')")).toBe(0);
    });

    it("never spends more than the level's money, and swapping a part gives its price back", async () => {
      const g = await workshop(1); // $26
      py(g, "for c in range(3): place((c, 0), 'motor')\nplan_changed()");
      expect(py(g, "spent(plan())")).toBe(24);
      click(g, buttonAt(g, "pick", '"wheel"'));
      click(g, cellAt(g, 3, 0));
      expect(py(g, "(3, 0) in plan()")).toBe(false);
      expect(py(g, "global_vars.told")).toMatch(/Not enough money.*\$3/);
      click(g, cellAt(g, 2, 0)); // $8 back, $3 spent
      expect(py(g, "spent(plan())")).toBe(19);
    });

    it("has one Bandit: putting him somewhere else moves him", async () => {
      const g = await workshop(0, car("D"));
      py(g, "place((2, 1), 'driver')\nplan_changed()");
      expect(py(g, "plan() == {(2, 1): ['driver', 0]}")).toBe(true);
    });

    it("drags paint crates, and a part dragged out of the shop lands only where it's let go", async () => {
      const g = await workshop(2);
      click(g, buttonAt(g, "pick", '"crate"'));
      move(g, cellAt(g, 0, 0));
      g.engine.input.mouseDown(0);
      for (const c of [0, 1, 2]) move(g, cellAt(g, c, 0));
      g.engine.input.mouseUp(0);
      step(g);
      expect(py(g, "sorted(plan())")).toEqual([[0, 0], [1, 0], [2, 0]]);
      move(g, buttonAt(g, "pick", '"wheel"'));
      g.engine.input.mouseDown(0);
      step(g);
      for (const c of [0, 1, 2, 3]) move(g, cellAt(g, c, 2));
      g.engine.input.mouseUp(0);
      step(g);
      expect(py(g, "[k for k, v in plan().items() if v[0] == 'wheel']")).toEqual([[3, 2]]);
    });

    it("clicking a fan again turns it, and the turn is kept", async () => {
      const g = await workshop(5, car("D"));
      click(g, buttonAt(g, "pick", '"fan"'));
      click(g, cellAt(g, 1, 0));
      click(g, cellAt(g, 1, 0));
      expect(py(g, "plan()[(1, 0)]")).toEqual(["fan", 1]);
      expect(py(g, "instances('Fan')[0].image_angle")).toBe(90);
      expect((g.saved().car_5 as Part[]).find((p) => p[2] === "fan")).toEqual([1, 0, "fan", 1]);
    });

    it("plays from the keys alone: pick, move, put, turn, take out", async () => {
      const g = await workshop(5);
      press(g, "space"); // Bandit, bottom left
      press(g, "e"); // on to the crate
      press(g, "right");
      press(g, "space");
      expect(py(g, "plan() == {(0, 2): ['driver', 0], (1, 2): ['crate', 0]}")).toBe(true);
      press(g, "x");
      expect(py(g, "len(plan())")).toBe(1);
      py(g, "global_vars.tool = 'fan'");
      press(g, "space");
      press(g, "r");
      expect(py(g, "plan()[(1, 2)]")).toEqual(["fan", 1]);
    });

    it("joins parts side by side, hangs a wheel from one of them, and ties a balloon to the one below", async () => {
      const g = await workshop(8, car("", " B", "CDC", "o o"));
      const links = py<[number[], number[], string][]>(g, "links(plan())");
      expect(links.filter((l) => l[2] === "weld")).toEqual([[[0, 2], [1, 2], "weld"], [[1, 2], [2, 2], "weld"]]);
      expect(links.filter((l) => l[2] === "hinge")).toEqual([[[0, 3], [0, 2], "hinge"], [[2, 3], [2, 2], "hinge"]]);
      expect(links.filter((l) => l[2] === "rope")).toEqual([[[1, 1], [1, 2], "rope"]]);
    });

    it("won't go without Bandit, or with a part that isn't joined to him", async () => {
      const g = await workshop(1, car("C"));
      press(g, "enter");
      expect(mode(g)).toBe("build");
      expect(py(g, "global_vars.told")).toMatch(/Bandit/);
      py(g, "place((2, 2), 'driver')\nplan_changed()");
      press(g, "enter");
      expect(mode(g)).toBe("build");
      expect(py(g, "global_vars.told")).toMatch(/aren't joined/);
      py(g, "take((0, 0))\nplan_changed()");
      press(g, "enter");
      expect(mode(g)).toBe("run");
    });

    it("keeps each level's car for next time, less anything its shop doesn't sell", async () => {
      const g = await workshop(1, [...car("CD"), [2, 0, "rocket", 0], [9, 9, "crate", 0]]);
      expect(py(g, "sorted(plan().items())")).toEqual([[[0, 0], ["crate", 0]], [[1, 0], ["driver", 0]]]);
    });
  });

  describe("a first-time player", () => {
    it("is walked through level 1, part by part, to a car that wins", async () => {
      const g = await workshop(0);
      for (let n = 0; n < 5; n++) {
        const [c, r, kind] = py<[number, number, string]>(g, "next_to_show()");
        click(g, buttonAt(g, "pick", `"${kind}"`));
        click(g, cellAt(g, c, r));
      }
      expect(py(g, "next_to_show()")).toBeUndefined();
      step(g);
      expect(py(g, "[b.hot for b in instances('Button') if b.act == 'go']")).toEqual([true]);
      expect(drive(g, {}).won).toEqual([1, 1, 1]);
      py(g, "do_act('rebuild')");
      step(g, 2);
      py(g, "plan().clear()");
      expect(py(g, "next_to_show()")).toBeUndefined(); // won once: no more showing
    });

    it("is told what will stop a car, and every car that wins is told nothing", async () => {
      const g = await workshop(1);
      const says = (...rows: string[]) => {
        py(g, `global_vars.plan = {(c, r): [k, t] for c, r, k, t in ${JSON.stringify(car(...rows))}}`);
        return py<string>(g, "advice(plan())");
      };
      expect(says("", "", "CDM")).toMatch(/no wheels/);
      expect(says("", "", "oDM")).toMatch(/drags on the ground/); // the wheel beside Bandit, as a class built it
      expect(says("", "DM", "o")).toMatch(/tips over/);
      expect(says("", "CDC", "o o")).toMatch(/Add a motor/);
      expect(says("", "CDM", "o o")).toBe("");
      CARS.forEach((c, i) => {
        py(g, `global_vars.level = ${i}\nglobal_vars.plan = {(c, r): [k, t] for c, r, k, t in ${JSON.stringify(c.parts)}}`);
        expect(py(g, "advice(plan())"), `level ${i + 1}`).toBe("");
      });
    });

    it("is told why Right does nothing without a motor", async () => {
      const g = await workshop(1, car("", "CDC", "o o"));
      press(g, "enter");
      press(g, "right");
      expect(py(g, "global_vars.told")).toMatch(/no motor/);
    });

    it("is told which key to press when a good car just sits there", async () => {
      const g = await workshop(1, car("", "CDM", "o o"));
      press(g, "enter");
      step(g, 200);
      expect(py(g, "what_to_press()")).toMatch(/Hold the Right arrow/);
      down(g, "right");
      step(g, 30);
      expect(py(g, "what_to_press()")).toBe("");
      const f = await workshop(5, car("", "CDF", "o o"));
      press(f, "enter");
      step(f, 200);
      expect(py(f, "what_to_press()")).toMatch(/Press Up/);
    });

    it("is told the real reason when stuck: the motor that broke off, wheels that slip", async () => {
      const g = await workshop(2, car("", "CDM", "o o"));
      press(g, "enter");
      py(g, "m = instances('Motor')[0]\nfor j, pair in list(global_vars.joints.items()):\n    if m in pair and global_vars.driver in pair:\n        m.push(60, 0)");
      step(g, 3);
      expect(py(g, "global_vars.told")).toBe("The motor broke off!");
      expect(py(g, "why_stuck()")).toMatch(/motor broke off/);
      const s = await workshop(3, car("", "CDMC", "o  o"));
      drive(s, { gas: 99 }, 30);
      expect(py(s, "(stuck(), why_stuck())")).toEqual([true, "The wheels are slipping. Truck tires grip."]);
    });

    // The teacher couldn't pass levels 2 and 3 with good cars, holding Right: only cars.py's
    // had ever been driven. These are cars a class builds, driven the way a class drives.
    const ORDINARY: [number, string[][], { fans?: number[]; rockets?: number[] }?][] = [
      [3, [["", "CDM", "o o"], ["", "MDC", "o o"], ["", "CDMC", "o  o"], ["", "CDCM", "o  o"], [" M", "CDC", "o o"], [" D", "CMC", "o o"]]],
      [4, [["", "CDM", "O O"], ["", "MDC", "O O"], ["", "CDMC", "O  O"], [" D", "CMC", "O O"]]],
      [5, [["", "CDM", "o o"], ["", "CDMC", "o  o"], ["", "CDM", "O O"], ["", "SDMS", "O  O"], ["", "MDC", "o o"]]],
      [6, [["", "CDF", "o o"], ["", "FDC", "o o"], ["", "FDFC", "o  o"]], { fans: [0] }],
      [7, [["", "", "SDMS", "O  O"], ["", "", "SMDS", "O  O"], ["", "", "CDM", "O O"], ["", "", "MDC", "O O"]]],
      [8, [["", "RDMC", "o  o"], ["", "RDMC", "O  O"]], { rockets: [29] }],
      [9, [["", "", "CDM", "o o"], ["", "", "MDC", "o o"], ["", "BB", "CDM", "o o"], ["", "BBB", "SDM", "O O"]]],
      [10, [["", "", "CDM", "o o"], ["", "", "CDMC", "O  O"], ["", "", "SDMS", "O  O"], ["", "", "RDMC", "o  o"]]],
      [11, [["", "BB", "CDM", "o o"], ["", "BBB", "SDM", "O O"], ["", "BBB", "FDM", "o o"]], { fans: [0] }],
      [12, [["", "", "CDM", "o o"], ["", "", "CDMC", "O  O"], ["", "", "SDMS", "O  O"], ["", "", "MDC", "O O"], ["", "", "CDF", "o o"]], { fans: [0] }],
      [13, [["", "CDM", "N N"], ["", "CDM", "o N"], ["", "CDM", "N o"], [" D", "CMC", "N N"]]],
      [14, [["", "CDM", "N N"], ["", "MDC", "N N"], ["", "CDMC", "N  N"], ["", "CDMC", "o  N"]]],
      [15, [["", "CDM", "N N"], ["", "MDC", "N N"], ["", "SDMS", "N  N"], ["", "CDMC", "N  N"]]],
      [16, [["", "CDM", "G G", "O O"], ["", "MDC", "G G", "O O"], ["", "CDMC", "G  G", "O  O"], ["", "", "CDM", "O O"]]],
      [17, [["", "CDM", "G G", "o o"], ["", "CDM", "G G", "O O"], ["", "CDMC", "G  G", "O  O"], ["", "SDMS", "G  G", "O  O"]]],
      [18, [["", "A A", "CDM", "o o"], ["A A", "CDM", "G G", "o o"], ["", "A  A", "CDMC", "o  o"], ["", "AAA", "CDM", "o o"]]],
      [19, [["", "CDF", "o o"], ["", "FDC", "o o"], ["", "FDFC", "o  o"]], { fans: [0] }],
      [20, [["", "CDM", "N N"], ["", "MDC", "N N"], ["", "SDMS", "N  N"]]],
      [21, [["", "A A", "CDM", "o o"], ["A A", "CDM", "G G", "o o"], ["", "A  A", "CDMC", "o  o"]]],
      [22, [["", "", "CDM", "N N"], ["", "CDM", "G G", "N N"], ["", "", "SDMS", "N  N"]]],
      [23, [["", "", "CDM", "N N"], ["", "A A", "CDM", "N N"], ["", "B  B", "CDMC", "N  N"]]],
      [24, [["", "", "SDMS", "N  N"], ["", "A  A", "CDMC", "N  N"], ["", "SDMS", "G  G", "N  N"], ["A  A", "CDMC", "G  G", "N  N"]]],
      [25, [["", "UDM", "P P"], ["", "UDMU", "P  P"], ["", "UDMU", "P  o"], ["DM", "UCU", "P P"]]],
      [26, [["", "UDMU", "P  P"], ["", "UMDU", "P  P"], ["", "UDMU", "P  o"], ["CDM", "UCU", "P P"]]],
      [27, [["", "UDFU", "o  o"], ["", "FUDU", "o  o"], ["", "UDFF", "o  o"]], { fans: [0] }],
      [28, [["", "UDMU", "P  P"], ["", "UDMU", "o  P"], ["CDM", "UCU", "P P"], ["D", "UMU", "P P"]]],
      [29, [["", "UDMU", "P  P"], ["", "UMDU", "P  P"], ["CDM", "UCU", "P P"]]],
      [30, [["", "", "UDMU", "P  P"], ["", "", "UMDU", "P  P"], ["", "D", "UMU", "P P"]]],
      [31, [["", "", "UDMU", "P  P"], ["", "A  A", "UDMU", "P  P"], ["", "CDM", "UCU", "P P"]]],
      [32, [["", "", "UDMU", "P  P"], ["", "UDMU", "G  G", "P  P"], ["", "D", "UMU", "P P"]]],
      [33, [["", "UDMU", "P  P"], ["", "UMDU", "P  P"], ["CDM", "UCU", "P P"]]],
      [34, [["", "UDMU", "P  O"], ["", "UDMU", "O  P"], ["", "UDMU", "P  P"]]],
      [35, [["", "", "UDMU", "P  P"], ["", "", "UDMMU", "P   P"], ["", "A  A", "UDMU", "P  P"]]],
      [36, [["", "", "UDMU", "P  P"], ["", "", "UDMMU", "P   P"], ["", "UDMU", "G  G", "P  O"]]],
    ];
    ORDINARY.forEach(([n, cars, how]) => {
      it(`gets over level ${n}'s line in ordinary cars, just holding Right`, async () => {
        for (const rows of cars) expect(drive(await workshop(n - 1, car(...rows)), { gas: 99, ...how }, 45).mode, rows.join("/")).toBe("done");
      }, 60_000);
    });

    it("wins level 2 with any sensible car, holding Right all the way", async () => {
      const cars = [["", "CDM", "o o"], ["", "MDC", "o o"], ["", "CDCM", "o  o"], ["", "DM", "oo"], ["", "CDM", "ooo"], [" D", "CMC", "o o"], ["  M", "CDC", "o o"], ["", "CDCM", "oooo"]];
      for (const rows of cars) expect(drive(await workshop(1, car(...rows)), { gas: 99 }, 20).mode, rows.join("/")).toBe("done");
    }, 60_000);

    it("sees ground that stays still: no picture cut in pieces animates", async () => {
      // the whole ground slid along under the workshop, and screenshots never showed it
      const g = await workshop(0);
      const frames = () => py<number[]>(g, "[o.image_index for k in ('Dirt', 'Crust') for o in instances(k)]");
      const before = frames();
      expect(before.length).toBeGreaterThan(100);
      step(g, 30);
      expect(frames()).toEqual(before);
    });
  });

  describe("on the road", () => {
    it("a motor drives the wheels forward and back, and without one the gas does nothing", async () => {
      const go = async (parts: Part[], key: string) => {
        const g = await workshop(1, parts);
        press(g, "enter");
        py(g, "for o in instances('Part'): o.hspeed = 0");
        down(g, key);
        step(g, 60);
        return py<number>(g, "global_vars.driver.hspeed");
      };
      expect(await go(car("", "CDM", "o o"), "right")).toBeGreaterThan(2);
      expect(await go(car("", "CDM", "o o"), "left")).toBeLessThan(-2);
      expect(Math.abs(await go(car("", "CDC", "o o"), "right"))).toBeLessThan(0.5);
    });

    it("two motors pull harder than one", async () => {
      const after = async (parts: Part[]) => {
        const g = await workshop(9, parts);
        press(g, "enter");
        down(g, "right");
        step(g, 50);
        return py<number>(g, "global_vars.driver.hspeed");
      };
      // the same weight: a motor's place taken by steel and a crate's worth
      expect(await after(car("", "", "MDM", "O O"))).toBeGreaterThan((await after(car("", "", "MDS", "O O"))) + 0.5);
    });

    it("cart wheels slip on Tin Hill, where truck tires climb", async () => {
      const slip = await workshop(3, car("", "CDMC", "o  o"));
      expect(drive(slip, { gas: 99 }, 15).mode).toBe("run");
      const grip = await workshop(3, car("", "CDMC", "O  O"));
      expect(drive(grip, { gas: 99 }, 15).mode).toBe("done");
    });

    it("a cart-wheel car comes apart on the icicle drop, and the same car on springs doesn't", async () => {
      const fast = drive(await workshop(16, car("", "", "CDM", "o o")), { gas: 99 }, 15);
      expect(fast.lost).toBeGreaterThan(0);
      const slow = drive(await workshop(16, car("", "CDM", "G G", "o o")), { gas: 99 }, 25);
      expect(slow).toEqual({ mode: "done", won: [1, 1, 1], lost: 0 });
    });

    it("what breaks off is counted, and its motor stops working the wheels", async () => {
      const g = await workshop(1, car("", "CDM", "o o"));
      press(g, "enter");
      py(g, "for j, (a, b) in list(global_vars.joints.items()):\n    if 'motor' in (a.kind, b.kind) and 'driver' in (a.kind, b.kind):\n        a.push(-40, 0) if a.kind == 'motor' else b.push(40, 0)");
      step(g, 2);
      expect(py(g, "len(working('motor'))")).toBe(0);
      expect(py(g, "global_vars.lost")).toBe(py(g, "[o.on_car for o in instances('Part')].count(False)"));
      expect(py<number>(g, "global_vars.lost")).toBeGreaterThan(1); // the motor, and the wheel it was holding
      step(g, 60);
      down(g, "right");
      step(g, 60);
      expect(py(g, "max(abs(w.spin) for w in instances('Wheel')) < 8")).toBe(true); // nothing turns them now
    });

    it("a part that fell off costs the second star but not the first", async () => {
      const g = await workshop(0, CARS[0]!.parts, {});
      press(g, "enter");
      py(g, "global_vars.lost = 1\nfor o in instances('Part'): o.x += global_vars.road['finish'] - 100 - global_vars.driver.x * 0");
      step(g, 60);
      expect(mode(g)).toBe("done");
      expect(py(g, "global_vars.won")).toEqual([1, 0, 1]);
    });

    it("what falls off past the line doesn't count: the window says what the stars do", async () => {
      const g = await workshop(0, CARS[0]!.parts);
      expect(drive(g, CARS[0]!.drive).won).toEqual([1, 1, 1]);
      py(g, "for j in list(global_vars.joints):\n    global_vars.joints.pop(j)\n    physics_unjoin(j)\ncount_lost()");
      expect(py(g, "(global_vars.lost, [o.on_car for o in instances('Part')].count(True))")).toEqual([0, 1]);
    });

    it("a fan pushes the way it points, until Up turns it off", async () => {
      const g = await workshop(5, car("", "FDC", "o o"));
      press(g, "enter");
      py(g, "for o in instances('Part'): o.hspeed = 0");
      step(g, 30);
      expect(Math.abs(py<number>(g, "global_vars.driver.hspeed"))).toBeLessThan(0.3);
      press(g, "up");
      step(g, 40);
      const fast = py<number>(g, "global_vars.driver.hspeed");
      expect(fast).toBeGreaterThan(1.5);
      press(g, "up");
      step(g, 40);
      expect(py<number>(g, "global_vars.driver.hspeed")).toBeLessThan(fast + 0.1);
      const back = await workshop(5, [...car("", " DC", "o o"), [0, 1, "fan", 2]]);
      press(back, "enter");
      press(back, "up");
      step(back, 60);
      expect(py<number>(back, "global_vars.driver.hspeed")).toBeLessThan(0);
    });

    it("Space sets off one rocket at a time, and each burns out", async () => {
      const g = await workshop(7, car("R", "RDMC", "o  o"));
      press(g, "enter");
      press(g, "space");
      expect(py(g, "[o.lit for o in working('rocket')].count(True)")).toBe(1);
      step(g, 60);
      expect(py(g, "sorted(o.fuel for o in instances('Rocket'))")).toEqual([0, 45]);
      press(g, "space");
      expect(py(g, "sorted(o.fuel for o in instances('Rocket'))[1]")).toBeLessThan(45);
      expect(py(g, "fire_rocket()")).toBe(false);
    });

    it("balloons take weight off, and one let go floats away without counting as lost", async () => {
      const g = await workshop(8, car("", " BB", "CDMC", "o  o"));
      press(g, "enter");
      step(g, 60);
      const up1 = py<number>(g, "min(o.y for o in instances('Balloon'))");
      expect(up1).toBeLessThan(py<number>(g, "global_vars.driver.y") - 25); // pulling up on its rope
      press(g, "down");
      expect(py(g, "(len(working('balloon')), global_vars.lost)")).toEqual([1, 0]);
      step(g, 60);
      expect(py<number>(g, "min(o.y for o in instances('Balloon'))")).toBeLessThan(up1 - 100);
      expect(py(g, "global_vars.lost")).toBe(0);
    });

    it("the rickety bridge drops a heavy car", async () => {
      const g = await workshop(8, car("", "", "SDMS", "O  O"));
      expect(drive(g, { gas: 99 }, 20).mode).toBe("lost");
      expect(py(g, "global_vars.why")).toMatch(/pit/);
    });

    it("says so when the car's stuck, and R goes back to the workshop with the car as it was", async () => {
      const g = await workshop(1, car("", "CDC", "o o"));
      press(g, "enter");
      step(g, 900);
      expect(py(g, "stuck()")).toBe(true);
      press(g, "r");
      step(g, 2);
      expect(mode(g)).toBe("build");
      expect(py(g, "len(plan())")).toBe(5);
      expect(py(g, "instances('Bandit')[0].x")).toBe(py(g, "cell_xy(1, 1)[0]"));
    });
  });

  describe("snow and marsh", () => {
    it("cart wheels hardly move off on ice, and snow tires go", async () => {
      const after = async (wheels: string) => {
        const g = await workshop(12, car("", "CDM", wheels));
        press(g, "enter");
        py(g, "for o in instances('Part'): o.x += 20 * METER; o.hspeed = 0");
        down(g, "right");
        step(g, 60);
        expect(py(g, "on_ice(global_vars.driver.x)")).toBe(true);
        return py<number>(g, "global_vars.driver.hspeed");
      };
      expect(await after("o o")).toBeLessThan(2);
      expect(await after("N N")).toBeGreaterThan(4);
      const s = await workshop(12, car("", "CDM", "o o"));
      expect(drive(s, { gas: 99 }, 30).mode).toBe("run");
      expect(py(s, "why_stuck()")).toBe("The wheels are slipping on the ice. Snow tires grip.");
    });

    it("a wheel under a spring gives, and the spring is drawn as far squashed", async () => {
      const g = await workshop(16, car("", "CDM", "G G", "o o"));
      expect(py(g, "[k for a, b, k in links(plan())].count('shock')")).toBe(2);
      press(g, "enter");
      py(g, "for o in instances('Part'): o.y -= 100; o.hspeed = 0");
      let least = 99;
      for (let n = 0; n < 120; n++) {
        step(g);
        least = Math.min(least, py<number>(g, "min(o.wheel.y - o.y for o in instances('Spring'))"));
      }
      expect(least).toBeLessThan(24); // came up…
      expect(py<number>(g, "min(o.wheel.y - o.y for o in instances('Spring'))")).toBeGreaterThan(25); // …and went back
      expect(py(g, "global_vars.lost")).toBe(0);
    });

    it("umbrellas open by themselves in a fall, slow it, and shut again", async () => {
      const fall = async (parts: Part[]) => {
        const g = await workshop(17, parts);
        press(g, "enter");
        py(g, "for o in instances('Part'): o.y -= 250; o.hspeed = 0");
        let most = 0, open = false;
        for (let n = 0; n < 130; n++) {
          step(g);
          most = Math.max(most, py<number>(g, "global_vars.driver.vspeed"));
          open ||= py<boolean>(g, "any(o.open for o in instances('Umbrella'))");
        }
        return { most, open, after: py<boolean>(g, "any(o.open for o in instances('Umbrella'))") };
      };
      const bare = await fall(car("", "", "CDM", "o o")), slowed = await fall(car("", "A A", "CDM", "o o"));
      expect(bare.most).toBeGreaterThan(9);
      expect(slowed.most).toBeLessThan(5);
      expect([slowed.open, slowed.after]).toEqual([true, false]);
    });

    it("drums float a car with Bandit's head up; without them he goes under and the run ends", async () => {
      const dunk = async (parts: Part[]) => {
        const g = await workshop(25, parts);
        press(g, "enter");
        py(g, "for o in instances('Part'): o.x += 24 * METER; o.hspeed = 0");
        step(g, 200);
        return g;
      };
      const boat = await dunk(car("", "UDMU", "P  P"));
      expect(mode(boat)).toBe("run");
      expect(py<number>(boat, "global_vars.driver.y - pond_at(global_vars.driver.x)")).toBeLessThan(8);
      down(boat, "right");
      step(boat, 60);
      expect(py<number>(boat, "global_vars.driver.hspeed")).toBeGreaterThan(1.5); // the paddles push
      const still = await dunk(car("", "UDMU", "o  o"));
      down(still, "right");
      step(still, 60);
      expect(py<number>(still, "global_vars.driver.hspeed")).toBeLessThan(0.5); // ordinary wheels don't
      const brick = await dunk(car("", "CDM", "o o"));
      expect([mode(brick), py(brick, "global_vars.why")]).toEqual(["lost", "Bandit went under!"]);
    });

    it("the workshop warns of a car that will sink, tip, or have nothing to push it in water", async () => {
      const g = await workshop(25);
      const says = (...rows: string[]) => {
        py(g, `global_vars.plan = {(c, r): [k, t] for c, r, k, t in ${JSON.stringify(car(...rows))}}`);
        return py<string>(g, "advice(plan())");
      };
      expect(says("", "CDM", "P P")).toMatch(/sink/);
      expect(says("", "UDM", "P P")).toMatch(/drum at each end/);
      expect(says("", "UDMU", "o  o")).toMatch(/Add a paddle wheel/);
      expect(says("", "UDMU", "P  P")).toBe("");
    });

    it("in the air the car levels out: off a ledge it doesn't land on its nose", async () => {
      const g = await workshop(16, car("", "", "CDM", "O O"));
      press(g, "enter");
      down(g, "right");
      let tilt = 0;
      for (let n = 0; n < 400 && py<number>(g, "global_vars.driver.x / METER") < 35; n++) {
        step(g);
        tilt = Math.max(tilt, Math.abs(py<number>(g, "global_vars.driver.image_angle")));
      }
      expect(py<number>(g, "global_vars.driver.x / METER")).toBeGreaterThan(34); // off the first ledge
      expect(tilt).toBeLessThan(40);
    });

    it("a lower far side of a gap is lower, not a wall over the gap", async () => {
      const g = await workshop(20);
      const tops = py<number[]>(g, "[l[1][1] for l in global_vars.road['lines'][1:]]");
      const before = py<number[]>(g, "[l[-2][1] for l in global_vars.road['lines'][:-1]]");
      tops.forEach((y, k) => expect(y).toBeGreaterThan(before[k]! + 60));
    });

    it("a place opens with enough stars, or by finishing the one before", async () => {
      const few = await start({ stars_0: [1, 1, 1] });
      expect(py(few, "[open_world(w) for w in range(3)]")).toEqual([true, false, false]);
      click(few, buttonAt(few, "world", "1"));
      expect(py(few, "(global_vars.world, global_vars.told)")).toEqual([0, "Win 15 stars, or finish level 12."]);
      const last = await start({ stars_11: [1, 0, 0] });
      expect(py(last, "[open_level(i) for i in (12, 13, 24)]")).toEqual([true, false, false]);
      const many = await start(Object.fromEntries([0, 1, 2, 3, 4].map((i) => [`stars_${i}`, [1, 1, 1]])));
      expect(py(many, "open_level(12)")).toBe(true);
      click(many, buttonAt(many, "world", "1"));
      step(many, 2);
      expect(py(many, "sorted(b.arg for b in instances('LevelCard'))")).toEqual(Array.from({ length: 12 }, (_, k) => 12 + k));
    });
  });

  describe("stars", () => {
    it("are kept once won, from any run, and open the next level", async () => {
      const g = await start({ stars_0: [1, 0, 1] });
      expect(py(g, "[open_level(i) for i in range(3)]")).toEqual([true, true, false]);
      py(g, "global_vars.level, global_vars.plan, global_vars.lost, global_vars.steps = 0, {}, 0, 60 * 99\nglobal_vars.driver = instance_create(0, 0, 'Bandit')\nfinish_run()");
      step(g);
      expect(py(g, "global_vars.won")).toEqual([1, 1, 0]);
      expect(g.saved().stars_0).toEqual([1, 1, 1]);
      expect(py(g, "global_vars.new_stars")).toBe(1);
    });

    it("the title's cards: an open level goes to its workshop, a closed one says why", async () => {
      const g = await start({ stars_0: [1, 0, 0] });
      click(g, buttonAt(g, "level", "2"));
      expect(py(g, "room_name()")).toBe("Title");
      expect(py(g, "global_vars.told")).toBe("Finish level 2 first.");
      click(g, buttonAt(g, "level", "1"));
      step(g, 2);
      expect(py(g, "(room_name(), global_vars.level)")).toEqual(["Track", 1]);
    });

    it("after a win, Next level is one key away", async () => {
      const g = await workshop(0, CARS[0]!.parts);
      drive(g, CARS[0]!.drive);
      step(g, 60);
      press(g, "space");
      step(g, 2);
      expect(py(g, "(room_name(), global_vars.level, global_vars.mode)")).toEqual(["Track", 1, "build"]);
    });
  });

  it("asks questions in the workshop and between runs, never while the car's moving", async () => {
    const g = await workshop(0, CARS[0]!.parts);
    expect(g.fair()).toBe(true);
    press(g, "enter");
    step(g, 30);
    expect(g.fair()).toBe(false);
    for (let n = 0; n < 1200 && mode(g) === "run"; n++) step(g);
    step(g);
    expect(g.fair()).toBe(true);
  });

  it("the build refuses a level or an example car that can't be right", () => {
    const problems = (change: string) =>
      execFileSync("python3", ["-c", `import build\nL = build.LEVELS[1]\nC = build.CARS[1]\n${change}\nprint(build.GAME["level_problems"](L) + build.car_problems(1))`], { cwd: HERE, encoding: "utf8" }).trim();
    expect(problems("pass")).toBe("[]");
    expect(problems("L['road'].append(('flat', 900))")).toMatch(/longer than the room/);
    expect(problems("L['road'].append(('put', 'Piano', 1))")).toMatch(/Piano/);
    expect(problems("L['money'] = 5")).toMatch(/costs/);
    expect(problems("C['parts'].append([0, 0, 'rocket', 0])")).toMatch(/which its shop doesn't/);
    expect(problems("C['parts'].append([7, 0, 'crate', 0])")).toMatch(/outside the grid/);
  });
});
