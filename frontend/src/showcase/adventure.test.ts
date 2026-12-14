/**
 * The dice adventure showcase game, Duskbell, played headless in the real Pyodide.
 * Runs when the game has been built (python3 showcase/adventure/build.py).
 */
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { createHash } from "node:crypto";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";

const HERE = resolve(__dirname, "../../../showcase/adventure");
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
const button = (g: PythonGame, act: string, arg = "None") =>
  py<[number, number]>(g, `[[b.x + b.wide / 2, b.y + b.high / 2] for b in instances("Button") if b.act == "${act}" and b.shown and (${arg} is None or b.arg == ${arg})][0]`);

/** The build's fingerprint of game/, scenes/ and the checker, as build.py makes it. */
function sourcePrint() {
  const h = createHash("sha256");
  const files = [
    ...readdirSync(resolve(HERE, "game")).filter((f) => f.endsWith(".py")).sort().map((f) => resolve(HERE, "game", f)),
    ...readdirSync(resolve(HERE, "scenes")).filter((f) => f.endsWith(".txt")).sort().map((f) => resolve(HERE, "scenes", f)),
    resolve(HERE, "check_scenes.py"),
  ];
  for (const f of files) {
    h.update(Buffer.concat([Buffer.from(f.split("/").pop()!), Buffer.from([0]), readFileSync(f), Buffer.from([0])]));
  }
  return h.digest("hex");
}

describe.runIf(have)("Duskbell", () => {
  it("is built from today's source (a story the build refused leaves the old game)", () => {
    expect(readFileSync(resolve(HERE, "out/source.txt"), "utf8").trim()).toBe(sourcePrint());
  });

  it("makes a hero by clicking: a class, scores (the set, or 4d6 rolled once), a name", async () => {
    const g = await start();
    expect(room(g)).toBe("Title");
    click(g, ...button(g, "new"));
    step(g, 2);
    expect(room(g)).toBe("Create");
    click(g, ...button(g, "pick_class", '"fighter"'));
    step(g, 2);
    expect(py(g, "[b.off for b in instances('Button') if b.act == 'to_names'][0]")).toBe(true);
    click(g, ...button(g, "scores", '"roll"'));
    step(g, 2);
    const rolled = py<number[]>(g, "making()['rolled']");
    expect(rolled).toHaveLength(6);
    for (const v of rolled) expect(v).toBeGreaterThanOrEqual(3);
    for (const v of rolled) expect(v).toBeLessThanOrEqual(18);
    click(g, ...button(g, "scores", '"roll"'));                 // asking again keeps the same roll
    step(g, 2);
    expect(py(g, "making()['rolled']")).toEqual(rolled);
    click(g, ...button(g, "scores", '"standard"'));
    step(g, 2);
    click(g, ...button(g, "to_names"));
    step(g, 2);
    click(g, ...button(g, "pick_name", '"Maud"'));
    step(g, 2);
    click(g, ...button(g, "begin"));
    step(g, 3);
    expect(room(g)).toBe("Story");
    const h = py<{ name: string; cls: string; scores: Record<string, number>; hp: number; max_hp: number; scene: string }>(g, "hero()");
    expect([h.name, h.cls, h.scene]).toEqual(["Maud", "fighter", "start"]);
    // the standard set, biggest first in the class's order
    expect(h.scores).toEqual({ str: 15, con: 14, dex: 13, wis: 12, cha: 10, int: 8 });
    // a hero alone: the d10 twice at first level, + Constitution (+2)
    expect([h.hp, h.max_hp]).toEqual([22, 22]);
    expect(py(g, "armor_class(hero())")).toBe(18);
    expect((g.saved().hero as { name: string }).name).toBe("Maud");
    press(g, "space");                                // the keys press the first choice
    expect(py(g, "hero()['scene']")).toBe("inn_arrive");
  });

  it("rolls a check: a d20 + the ability's modifier, + proficiency when trained (twice for an expert)", async () => {
    const g = await start();
    expect(py(g, "[modifier(v) for v in (1, 8, 9, 10, 11, 12, 15, 18, 20)]")).toEqual([-5, -1, -1, 0, 0, 1, 2, 4, 5]);
    py(g, 'r = new_hero("rogue", "Wren", 4)\nf = new_hero("fighter", "Maud", 4)');
    // the rogue: Dexterity 15 (+2), proficiency +2, Stealth an expertise (+4)
    expect(py(g, "[skill_bonus(r, 'dex', 'stealth'), skill_bonus(r, 'dex', 'acrobatics'), skill_bonus(r, 'dex', None)]")).toEqual([6, 4, 2]);
    // saving throws: trained in the class's two
    expect(py(g, "[skill_bonus(f, 'str', 'save'), skill_bonus(f, 'dex', 'save'), skill_bonus(f, 'str', None)]")).toEqual([4, 1, 2]);
    // the die decides against the DC; the total is shown as it was rolled
    py(g, "_dice = [11, 9]\ndie = lambda h, s: _dice.pop(0)");
    expect(py(g, "c = check(r, 'dex', 'stealth', 17)\n[c['die'], c['total'], c['ok']]")).toEqual([11, 17, true]);
    expect(py(g, "c = check(r, 'dex', 'stealth', 16)\n[c['die'], c['total'], c['ok']]")).toEqual([9, 15, false]);
    // advantage: two dice, the higher counts
    py(g, "_dice = [4, 15]");
    expect(py(g, "c = check(r, 'dex', None, 10, 1)\n[c['dice'], c['die']]")).toEqual([[4, 15], 15]);
  });

  it("rolls from the seed: a reload rolls the same number, so a check can't be tried again", async () => {
    const g = await start();
    py(g, 'h = new_hero("wizard", "Edda", 99)\nenter(h, "start")\nglobal_vars.hero = h\nkeep()');
    step(g);
    const saved = JSON.parse(JSON.stringify(g.saved()));
    py(g, "r = choose(hero(), 1)");
    const first = py<{ die: number; ok: boolean }>(g, "r['check']");
    const scene = py<string>(g, "hero()['scene']");
    const again = await start(saved);
    py(again, "load_hero()\nr = choose(hero(), 1)");
    expect(py(again, "r['check']")).toEqual(first);
    expect(py(again, "hero()['scene']")).toBe(scene);
  });

  it("shows a check's die landing, then the page it led to; questions wait for the die", async () => {
    const g = await start();
    py(g, 'h = new_hero("cleric", "Hew", 3)\nenter(h, "start")\nglobal_vars.hero = h\nroom_goto("Story")');
    step(g, 3);
    g.questionOk.length = 0;
    click(g, ...button(g, "choose", "1"));
    expect(py(g, "global_vars.roll is not None")).toBe(true);
    expect(py(g, "len(controls())")).toBe(0);                         // the die covers the page
    expect(g.questionOk.at(-1)).toBe(false);
    const scene = py<string>(g, "hero()['scene']");
    expect(["road_saw", "road_nothing"]).toContain(scene);           // the rules have already turned the page
    step(g, 80);
    click(g, 500, 300);
    step(g, 2);
    expect(py(g, "global_vars.roll")).toBeUndefined();
    expect(g.questionOk.at(-1)).toBe(true);
    expect(py(g, "[b.words for b in controls()][0]")).toBe("Into the village");
  });

  it("offers choices by flag, class, thing and gold; a once-choice goes; gold short is greyed", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nenter(h, "wenna")');
    const words = () => py<string[]>(g, "[c['words'] for i, c, ok in choices(h)]");
    expect(words()).not.toContain("Pray with her at dawn");            // clerics only
    py(g, 'h["gold"] = 9');
    expect(py(g, "[ok for i, c, ok in choices(h) if c['words'].startswith('Buy a Potion')]")).toEqual([false]);
    expect(py(g, "choose(h, 0)['kind']")).toBe("no");
    py(g, 'h["gold"] = 30');
    expect(py(g, "r = choose(h, 0)\n[r['kind'], h['gold'], h['items']['potion'], h['scene']]")).toEqual(["go", 20, 3, "wenna_bought"]);
    py(g, 'c = new_hero("cleric", "Hew", 5)\nenter(c, "wenna")');
    const i = py<number>(g, "[i for i, ch, ok in choices(c) if ch['words'].startswith('Pray')][0]");
    py(g, `choose(c, ${i})\nenter(c, "wenna")`);
    expect(py(g, "[ch['words'] for i, ch, ok in choices(c)]")).not.toContain("Pray with her at dawn");
    expect(py(g, "c['items']['holy_water']")).toBe(3);                // Wenna's gift and the two from praying
    // a flag opens a way: the widow's key opens the crypt door
    py(g, 'enter(h, "crypt_door")');
    expect(words()).not.toContain("Unlock it with Mother Crane's key");
    py(g, 'set_flag(h, "crypt_key")');
    expect(words()).toContain("Unlock it with Mother Crane's key");
    expect(words()).not.toContain("Pick the lock");                    // rogues only
  });

  it("a hero who asked about the bell, then for a bed, can still get to the cellar and the hill", async () => {
    // a student's save: the cellar was never mentioned again, so the hill never opened
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nfor k in ("start", "inn_arrive", "inn_bell", "inn"): enter(h, k)');
    py(g, "def take(words):\n    return choose(h, next(i for i, c, ok in choices(h) if c['words'].startswith(words)))");
    py(g, "take('\"Someone should')\ntake('\"Show me')");
    expect(py(g, "h['scene']")).toBe("cellar_top");
    py(g, 'enter(h, "inn")');
    expect(py(g, "[c['words'] for i, c, ok in choices(h)]")).not.toContain('"Someone should go down into that crypt."');
    py(g, 'enter(h, "square")');
    expect(py(g, "' '.join(words(h))")).toContain("Odile at the Lantern");   // why the hill is closed, and who to ask
  });

  it("a failed one-time check comes back after a night's rest, in saves from before too; a passed one doesn't", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nenter(h, "chapel")');
    const offered = () => py<string[]>(g, "[c['words'] for i, c, ok in choices(h) if c.get('check')]");
    const all = ["Search the vestry", "Study the swaying rope", "Climb the tower to the bell"];
    expect(offered()).toEqual(all);
    py(g, "real_die, die = die, lambda hh, s: 1");
    expect(py(g, "choose(h, 2)['notes']")).toContain("You can try that again after a night's rest");
    py(g, 'enter(h, "chapel")\nchoose(h, 0)\nenter(h, "chapel")');
    expect(offered()).toEqual([all[1]]);
    py(g, "die = lambda hh, s: s\nchoose(h, 1)\nenter(h, 'chapel')");   // the rope: a 20
    expect(offered()).toEqual([]);
    py(g, "apply(h, [['rest', 'short']])");
    expect(offered()).toEqual([]);
    py(g, "apply(h, [['rest', 'long']])");
    expect(offered()).toEqual([all[0], all[2]]);
  });

  it("applies a scene's effects: once the first time, every time for `do`; a story's hurt never drops you", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)');
    expect(py(g, 'n = enter(h, "cellar_done")\n[h["gold"], h["xp"], h["level"], "cellar_done" in h["flags"]]')).toEqual([10, 225, 1, true]);
    expect(py(g, "n")).toContain("+225 XP");
    py(g, 'enter(h, "cellar_done")');
    expect(py(g, '[h["gold"], h["xp"]]')).toEqual([10, 225]);
    py(g, 'h["hp"] = 2\n_dice = [6]\ndie = lambda hh, s: _dice.pop(0) if _dice else 1\nenter(h, "tower_fall")');
    expect(py(g, 'h["hp"]')).toBe(1);
    py(g, 'h["gold"] = 9\nenter(h, "fallen")');
    expect(py(g, '[h["hp"] == h["max_hp"], h["gold"], h["scene"]]')).toEqual([true, 5, "fallen"]);
  });

  it("refuses a story that can't go on: a dead end, a misspelt flag, nothing leading somewhere", () => {
    const check = (text: string) => {
      const out = execFileSync("python3", ["-c", `
import sys, tempfile, pathlib
sys.path.insert(0, ${JSON.stringify(HERE)})
import check_scenes as c
p = pathlib.Path(tempfile.mkdtemp()) / "t.txt"
p.write_text(sys.stdin.read())
try:
    print("\\n".join(c.problems(c.read([p]))))
except c.Bad as e:
    print(e)
`], { input: text }).toString();
      return out.trim();
    };
    const ok = "=== start\nHi.\n* On :: go fallen\n=== fallen\nend\nDone.\n";
    expect(check(ok)).toBe("");
    expect(check(ok + "=== lost\nNobody comes here.\n* Back :: go start\n")).toContain("nothing leads to lost");
    expect(check("=== start\nHi.\n* On :: if seen_it; go fallen\n=== fallen\nend\nx\n")).toContain("no choice open to everyone");
    expect(check("=== start\n? sawit: Hi.\n* On :: do set saw_it; go fallen\n=== fallen\nend\nx\n")).toContain("the flag sawit is never set");
    expect(check("=== start\nHi.\n* On :: go nowhere\n=== fallen\nend\nx\n")).toContain("no scene called nowhere");
    expect(check("=== start\nHi.\n* Sneak :: check str stealth 12 fallen fallen\n=== fallen\nend\nx\n")).toContain("stealth isn't a str skill");
    // a circle: every page has a button, but asking the wrong thing first closes the only way on
    const circle = (more: string) => "=== start\nHi.\n* Ask :: if !asked; go told\n* Wait :: go start\n" + more +
      "=== told\nonce: set asked\nOh.\n* Go now :: go fallen\n* Later :: go start\n=== fallen\nend\nx\n";
    expect(check(circle(""))).toContain("stuck for good");
    expect(check(circle("* Go :: if asked; go fallen\n"))).toBe("");
    // a way out that needs luck, or is there only once, isn't one
    expect(check(circle("* Go :: if asked; check str athletics 12 fallen start\n"))).toContain("stuck for good");
    expect(check(circle("* Go :: if asked; once; go fallen\n"))).toContain("stuck for good");
    expect(check("=== start\nHi.\n* Fight :: fight dragons start fallen\n=== fallen\nend\nx\n")).toContain("no fight called dragons");
  });

  it("levels up at 300 and 900 XP: more hit points, more spell slots, a new feature", async () => {
    const g = await start();
    py(g, 'h = new_hero("wizard", "Edda", 5)');
    expect(py(g, "[h['level'], h['max_hp'], h['slots'], known_spells(h)]"))
      .toEqual([1, 14, [2], ["fire_bolt", "ray_of_frost", "magic_missile", "burning_hands"]]);
    expect(py(g, "gain_xp(h, 299)")).toEqual([]);
    expect(py(g, "gain_xp(h, 1)")).toEqual([2]);
    expect(py(g, "[h['level'], h['max_hp'], h['hp'], h['slots']]")).toEqual([2, 20, 20, [3]]);   // + d6 average (4) + Con 2
    expect(py(g, "gain_xp(h, 600)")).toEqual([3]);
    expect(py(g, "[h['slots'], 'scorching_ray' in known_spells(h)]")).toEqual([[4, 2], true]);
    py(g, 'f = new_hero("fighter", "Maud", 5)\ngain_xp(f, 900)');
    expect(py(g, "[has(f, 'second_wind'), has(f, 'action_surge'), has(f, 'improved_critical')]")).toEqual([true, true, true]);
  });

  it("rests: a short rest spends hit dice and brings back a fighter's powers; a long rest restores all", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\ngain_xp(h, 300)\nh["hp"] = 3\nh["used"] = ["second_wind", "action_surge"]');
    py(g, "_dice = [7, 7, 7]\ndie = lambda hh, s: _dice.pop(0)");
    expect(py(g, "short_rest(h)")).toBe(18);                            // two hit dice: (7 + 2) each
    expect(py(g, "[h['hp'], h['hit_dice'], h['used']]")).toEqual([21, 0, []]);
    py(g, 'h["hp"] = 1\nlong_rest(h)');
    expect(py(g, "[h['hp'] == h['max_hp'], h['hit_dice']]")).toEqual([true, 2]);
    py(g, 'w = new_hero("wizard", "Edda", 5)\nw["slots"] = [0]\nshort_rest(w)\nfirst = list(w["slots"])\nshort_rest(w)');
    expect(py(g, "[first, w['slots']]")).toEqual([[1], [1]]);            // Arcane Recovery: once a day
  });

  // ---- fights

  /** A battle on this map, at the start of the hero's turn, every die 10 unless rigged. */
  const ARENA = `
def rig(*ns):
    global _dice
    _dice = list(ns)

_dice = []
die = lambda h, s: _dice.pop(0) if _dice else 10

def arena(cls, rows, foes, level=1):
    global h, b
    h = new_hero(cls, "T", 7)
    if level > 1:
        gain_xp(h, XP_AT[level - 1])
    FIGHTS["test"] = {"name": "Test", "floor": "flagstone", "wall": "crypt", "map": rows, "foes": foes, "gold": 4,
                      "deed": ["fight:test", 2]}
    h["battle"] = b = new_battle(h, "test")
    b["win"], b["lose"] = "inn", "square"
    hu = hero_unit(b)
    b["order"] = [hu["id"]] + [u["id"] for u in b["units"] if u["side"] == 1]
    b["turn"], b["moves"], b["action"], b["bonus"], b["events"] = 0, SPEED, True, True, []
    rows = [list(r) for r in rows]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "@":
                hu["x"], hu["y"] = x, y
    k = 0
    spots = [(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in foes]
    for u in b["units"]:
        # the monsters may have had a turn as the battle began: undo all of it
        u["cond"], u["reaction"], u["hp"] = {}, True, u["max"]
        if u["side"] == 1:
            u["x"], u["y"] = spots[k]
            k += 1
    sync_hero(b, h)
    return b

def said():
    return [e[1] for e in b["events"] if e[0] == "say"]

def kinds():
    return [e[0] for e in b["events"]]
`;

  it("attacks: a d20 plus its bonus against AC; a 20 always hits and doubles the dice, a 1 always misses", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#####", "#@s.#", "#####"], {"s": "skeleton"})\nfoe = b["units"][1]');
    // the longsword: +4 to hit (Strength 15, proficiency 2), 1d8 + 2
    py(g, 'rig(9, 5)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[e for e in b['events'] if e[0] == 'attack'][0][5:9]")).toEqual([9, 4, 13, true]);
    expect(py(g, "foe['max'] - foe['hp']")).toBe(7);
    py(g, 'b["action"] = True\nb["events"] = []\nfoe["ac"] = 3\nfoe["hp"] = foe["max"]\nrig(1)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[e[8] for e in b['events'] if e[0] == 'attack']")).toEqual([false]);       // a natural 1
    py(g, 'b["action"] = True\nb["events"] = []\nfoe["ac"] = 30\nrig(20, 3, 4)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[e[8:10] for e in b['events'] if e[0] == 'attack']")).toEqual([[true, true]]);
    expect(py(g, "foe['max'] - foe['hp']")).toBe(3 + 4 + 2);                                  // two d8s, + 2 once
  });

  it("damage types: the dead's vulnerabilities double it, resistances halve it", async () => {
    const g = await start();
    py(g, ARENA);
    // a cleric's mace (bludgeoning) on a skeleton: Strength 13 (+1), 1d6 + 1, doubled
    py(g, 'arena("cleric", ["#####", "#@s.#", "#####"], {"s": "skeleton"})\nfoe = b["units"][1]\nrig(15, 4)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[foe['max'] - foe['hp'], [e[4] for e in b['events'] if e[0] == 'damage']]")).toEqual([10, ["vulnerable"]]);
    // a longsword (slashing) on a shadow: halved, rounded down
    py(g, 'arena("fighter", ["#####", "#@h.#", "#####"], {"h": "shadow"})\nfoe = b["units"][1]\nrig(15, 7)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[foe['max'] - foe['hp'], [e[4] for e in b['events'] if e[0] == 'damage']]")).toEqual([4, ["resists"]]);
  });

  it("walking: six squares a turn, difficult ground costs two, no cutting a wall's corner, no walking through foes", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["########", "#@~....#", "#.#....#", "#....r.#", "########"], {"r": "giant_rat"})');
    const cost = (x: number, y: number) => py<number | null>(g, `moves_for(b).get((${x}, ${y}))`);
    expect(cost(2, 1)).toBe(2);
    expect(cost(2, 3)).toBe(3);                    // round the wall's corner, not across it
    expect(cost(5, 3)).toBeUndefined();            // the rat's own square
    expect(py(g, "max(moves_for(b).values())")).toBeLessThanOrEqual(6);
    expect(py(g, "hero_move(b, h, 2, 1)\n[hero_unit(b)['x'], b['moves']]")).toEqual([2, 4]);
    expect(py(g, "hero_move(b, h, 5, 3)")).toBe("You can't get there this turn.");
  });

  it("an opportunity attack as you leave a foe's reach, none after Disengage", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#.....#", "#######"], {"r": "giant_rat"})\nhero_move(b, h, 1, 2)');
    expect(py(g, "said()")).toEqual([]);                                  // still beside it
    py(g, "hero_move(b, h, 4, 2)");
    expect(py(g, "said()")).toContain("It strikes as you pull away!");
    expect(py(g, "[e[1] for e in b['events'] if e[0] == 'attack']")).toEqual([1]);
    py(g, 'arena("rogue", ["#######", "#@r...#", "#.....#", "#######"], {"r": "giant_rat"}, 2)\nhero_do(b, h, "disengage")\nhero_move(b, h, 5, 2)');
    expect(py(g, "[b['action'], b['bonus'], 'attack' in kinds()]")).toEqual([true, false, false]);   // a bonus action: Cunning Action
  });

  it("sight: no shooting through a wall; long range or a foe beside you means disadvantage", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("rogue", ["#########", "#@..#..a#", "#...#...#", "#.......#", "#########"], {"a": "skeleton_archer"})\nfoe = b["units"][1]');
    expect(py(g, "hero_attack(b, h, foe['id'], 'shortbow')")).toBe("You can't see it from here.");
    py(g, "hero_move(b, h, 5, 3)");
    expect(py(g, "sight(b, hero_unit(b), foe)")).toBe(true);
    py(g, 'b["events"] = []\nrig(5, 18, 1)\nhero_attack(b, h, foe["id"], "shortbow")');
    expect(py(g, "[e[4] for e in b['events'] if e[0] == 'attack']")).toEqual([[5]]);              // one die: no disadvantage
    py(g, 'arena("rogue", ["#######", "#@r..a#", "#######"], {"r": "giant_rat", "a": "skeleton_archer"})\nrig(15, 4, 1)\nhero_attack(b, h, b["units"][2]["id"], "shortbow")');
    expect(py(g, "[e[4:6] + [e[10]] for e in b['events'] if e[0] == 'attack']")).toEqual([[[15, 4], 4, -1]]);
  });

  it("Sneak Attack: only with advantage (strike from hiding), once a turn", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("rogue", ["#########", "#@.....r#", "#########"], {"r": "zombie"})\nfoe = b["units"][1]\nrig(15, 4)\nhero_attack(b, h, foe["id"], "shortbow")');
    expect(py(g, "said()")).toEqual([]);
    py(g, 'arena("rogue", ["#########", "#@.....r#", "#########"], {"r": "zombie"})\nfoe = b["units"][1]\nrig(15)\nhero_do(b, h, "hide")');
    expect(py(g, "[hero_unit(b)['cond'].get('hidden'), b['action']]")).toEqual([true, false]);      // level 1: Hide is the action
    py(g, 'b["action"] = True\nrig(12, 3, 4, 2)\nhero_attack(b, h, foe["id"], "shortbow")');
    expect(py(g, "[e for e in b['events'] if e[0] == 'attack'][-1][4]")).toEqual([12, 3]);          // advantage: two dice
    expect(py(g, "said()")).toContain("Sneak Attack! +2");
    expect(py(g, "hero_unit(b)['cond'].get('hidden')")).toBe(undefined);                             // striking gives you away
    py(g, 'b["action"] = True\nhero_unit(b)["cond"]["hidden"] = True\nb["events"] = []\nrig(12, 3, 4, 2)\nhero_attack(b, h, foe["id"], "shortbow")');
    expect(py(g, "said()")).toEqual([]);                                                             // once a turn
  });

  it("Undead Fortitude: a zombie dropped to 0 may stand again at 1, but never to radiant or a critical hit", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#####", "#@z.#", "#####"], {"z": "zombie"})\nfoe = b["units"][1]\nfoe["hp"] = 3\nrig(15, 1, 18)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "foe['hp']")).toBe(1);                                    // 18 + 3 against DC 5 + 3
    py(g, 'foe["hp"] = 3\nb["action"] = True\nrig(15, 1, 2)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "[foe['hp'], b['done']]")).toEqual([0, "won"]);           // 2 + 3 against 8
    py(g, 'arena("cleric", ["#######", "#@...z#", "#######"], {"z": "zombie"}, 1)\nfoe = b["units"][1]\nfoe["hp"] = 3\nrig(1, 6, 20)\nhero_cast(b, h, "sacred_flame", foe["id"])');
    expect(py(g, "foe['hp']")).toBe(0);                                    // radiant: no getting up
  });

  it("the Hollow Sexton calls the dead at half health, into the niches, once; they fall with him; calm, he calls none", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'h = new_hero("fighter", "T", 7)\ngain_xp(h, 900)\nb = new_battle(h, "bell_crypt")\nboss = [u for u in b["units"] if u["kind"] == "hollow_sexton"][0]');
    expect(py(g, "boss['hp']")).toBe(32);
    py(g, 'damage(b, h, boss, 15, "slashing")');
    expect(py(g, "len(b['units'])")).toBe(2);                              // 17 of 32 left: more than half
    py(g, 'damage(b, h, boss, 1, "slashing")\nrisen = [u for u in b["units"] if u.get("caller") == boss["id"]]');
    expect(py(g, "sorted((u['x'], u['y']) for u in risen)")).toEqual([[14, 1], [14, 8]]);
    py(g, 'damage(b, h, boss, 1, "slashing")');
    expect(py(g, "len(b['units'])")).toBe(4);                              // once
    py(g, 'damage(b, h, boss, 99, "slashing")');
    expect(py(g, "[[u['hp'] for u in risen], b['done'], b['xp']]")).toEqual([[0, 0], "won", 450 + 50 + 50]);
    py(g, 'b = new_battle(h, "bell_crypt_calm")\nboss = [u for u in b["units"] if u["kind"] == "hollow_sexton"][0]\ndamage(b, h, boss, 20, "slashing")');
    expect(py(g, "len(b['units'])")).toBe(2);
  });

  it("Turn Undead: the dead that fail their save flee and strike no one; hurting one ends it", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("cleric", ["##########", "#@z......#", "#.s......#", "##########"], {"z": "zombie", "s": "skeleton"}, 2)\nz, s = b["units"][1], b["units"][2]');
    py(g, 'rig(2, 20)\nhero_do(b, h, "turn_undead")');
    expect(py(g, "[z['cond'].get('turned'), s['cond'].get('turned')]")).toEqual([3, undefined]);
    py(g, 'b["events"] = []\nend_turn(b, h)');
    // the skeleton strikes; the zombie only runs (and you strike at it as it pulls away)
    expect(py(g, "[e[1] for e in b['events'] if e[0] == 'attack']")).toEqual([0, 2]);
    expect(py(g, "z['x'] > 2")).toBe(true);                                // it fled
    py(g, 'damage(b, h, z, 1, "bludgeoning")');
    expect(py(g, "z['cond'].get('turned')")).toBeUndefined();
    expect(py(g, "'turn_undead' in h['used']")).toBe(true);
  });

  it("the monsters' turn: they walk to you and strike; an archer with no shot comes round the wall", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["##########", "#@.......#", "#.......r#", "##########"], {"r": "giant_rat"})\nr = b["units"][1]\nend_turn(b, h)');
    expect(py(g, "[dist(r, hero_unit(b)), 'attack' in kinds(), heros_turn(b), b['round']]")).toEqual([1, true, true, 2]);
    // no square with a shot is in reach this turn: it comes round the wall, not away from it
    // (backing off left an archer behind a pillar for ever, and the fight could never end)
    py(g, 'arena("fighter", ["##############", "#@...#.......#", "#....#.......#", "#....#......a#", "#.............#", "##############"], {"a": "skeleton_archer"})\na = b["units"][1]');
    expect(py(g, "reachable_shots = [k for k in reachable(b, a, a['speed'])[0] if sight(b, {'x': k[0], 'y': k[1]}, hero_unit(b))]\nreachable_shots")).toEqual([]);
    py(g, "end_turn(b, h)");
    expect(py<number>(g, "a['x']")).toBeLessThan(9);
    py(g, "end_turn(b, h)");
    expect(py(g, "sight(b, a, hero_unit(b))")).toBe(true);
  });

  it("plays a battle by clicks and keys: a lit square, a foe, the number keys, E to end the turn", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["##########", "#@......r#", "#........#", "##########"], {"r": "giant_rat"})\nglobal_vars.hero = h\nkeep()\nroom_goto("Battle")');
    step(g, 3);
    expect(room(g)).toBe("Battle");
    const sq = (x: number, y: number) => py<[number, number]>(g, `[a + SQUARE / 2 for a in screen_of(hero()['battle'], ${x}, ${y})]`);
    click(g, ...sq(4, 1));
    step(g, 60);
    expect(py(g, "[hero_unit(hero()['battle'])['x'], hero()['battle']['moves']]")).toEqual([4, 3]);
    expect((g.saved().hero as { battle: { moves: number } }).battle.moves).toBe(3);   // saved every move
    // the keys: arrows move the box, Space walks there
    press(g, "right");
    press(g, "right");
    press(g, "space");
    step(g, 60);
    expect(py(g, "hero_unit(hero()['battle'])['x']")).toBe(6);
    press(g, "2");                                                         // the second button: the handaxe
    expect(py(g, "global_vars.mode")).toEqual(["weapon", "handaxe"]);
    click(g, ...sq(8, 1));
    expect(py(g, "global_vars.mode")).toBeUndefined();
    expect(py(g, "hero()['battle']['action']")).toBe(false);
    press(g, "e");
    expect(py(g, "showing()")).toBe(true);                                 // the rat's turn being shown
    expect(g.questionOk.at(-1)).toBe(false);                               // no questions while it plays (sent on a change)
    for (let i = 0; i < 400 && py<boolean>(g, "showing()"); i++) step(g);
    step(g, 2);
    expect(py(g, "heros_turn(hero()['battle'])")).toBe(true);
    expect(g.questionOk.at(-1)).toBe(true);
  });

  it("wins on the screen: the last foe down, Onward, back to the story with the spoils", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#######"], {"r": "giant_rat"})\nb["win"] = "cellar_won"\nb["units"][1]["hp"] = 1\nglobal_vars.hero = h\nkeep()\nroom_goto("Battle")');
    step(g, 3);
    const sq = py<[number, number]>(g, "[a + SQUARE / 2 for a in screen_of(hero()['battle'], 2, 1)]");
    py(g, "rig(15, 5)");                              // a sure hit
    click(g, ...sq);
    for (let i = 0; i < 400 && py<boolean>(g, "showing()"); i++) step(g);
    step(g, 2);
    expect(py(g, "hero()['battle']['done']")).toBe("won");
    click(g, ...button(g, "finish"));                  // the frame that ends the fight still draws
    step(g, 3);
    expect(room(g)).toBe("Story");
    expect(py(g, "[hero()['scene'], hero()['battle'], hero()['xp']]")).toEqual(["cellar_won", undefined, 25]);
  });

  it("a reload mid-fight finds it where it was, shown from where it was", async () => {
    const g = await start();
    py(g, ARENA);
    // a real fight (a test arena isn't in a new game's FIGHTS)
    py(g, 'h = new_hero("fighter", "T", 7)\nh["battle"] = b = new_battle(h, "cellar_rats")\nb["win"], b["lose"] = "inn", "square"\nu = hero_unit(b)\nb["turn"] = b["order"].index(u["id"])\nb["moves"], b["action"] = SPEED, True\nfor f in foes(b):\n    f["x"], f["y"] = 9, 2\n    break\nfor f in foes(b)[1:]:\n    f["x"], f["y"] = 10, 1\nu["x"], u["y"] = 1, 5\nb["events"] = []\nhero_move(b, h, 3, 5)\nglobal_vars.hero = h\nkeep()');
    step(g);
    const again = await start(JSON.parse(JSON.stringify(g.saved())));
    click(again, ...py<[number, number]>(again, `[[b.x + 5, b.y + 5] for b in instances("Button") if b.act == "continue"][0]`));
    step(again, 3);
    expect(room(again)).toBe("Battle");
    // the rules have the hero at 3; the screen plays the walk not yet shown, from 1
    expect(py(again, "[hero_unit(hero()['battle'])['x'], hero()['battle']['moves']]")).toEqual([3, 4]);
    expect(py<number>(again, "fx()['pos'][hero_unit(hero()['battle'])['id']][0]")).toBeLessThan(3);
    for (let i = 0; i < 200 && py<boolean>(again, "showing()"); i++) step(again);
    expect(py(again, "fx()['pos'][hero_unit(hero()['battle'])['id']]")).toEqual([3, 5]);
  });

  it("after a fight: a win pays XP, gold and renown (once, ever); a fall wakes at the Dawn House; fleeing goes back", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#####", "#@r.#", "#####"], {"r": "giant_rat"})\ndamage(b, h, b["units"][1], 99, "slashing")\nto, notes = finish_battle(h)');
    expect(py(g, "[to, h['xp'], h['gold'], h['battle']]")).toEqual(["inn", 25, 9, undefined]);
    expect(py(g, "notes")).toEqual(["+25 XP", "+4 gold", "First Giant Rat beaten: +1 renown", "+2 renown"]);
    py(g, 'arena("fighter", ["#####", "#@r.#", "#####"], {"r": "giant_rat"})\ndamage(b, h, b["units"][1], 99, "slashing")\nto, notes = finish_battle(h)');
    expect(py(g, "notes")).toEqual(["+25 XP", "+4 gold"]);                 // the deeds were done
    py(g, 'arena("fighter", ["#####", "#@r.#", "#####"], {"r": "giant_rat"})\ndamage(b, h, hero_unit(b), 99, "piercing")');
    expect(py(g, "[b['done'], finish_battle(h)[0]]")).toEqual(["lost", "fallen"]);
    py(g, 'arena("fighter", ["#####", "#@r.#", "#####"], {"r": "giant_rat"})');
    expect(py(g, "hero_do(b, h, 'flee')")).toBe("Get to a way out first.");
    py(g, 'arena("fighter", ["#####", "#@rx#", "#.x.#", "#####"], {"r": "giant_rat"})\nhero_move(b, h, 2, 2)\nhero_do(b, h, "flee")');
    expect(py(g, "[b['done'], finish_battle(h)[0]]")).toEqual(["fled", "square"]);
  });

  it("a fight once won stays won: no fighting the same dead again for XP", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nenter(h, "yard_gate")');
    const fights = () => py<number>(g, "len([c for i, c, ok in choices(h) if c.get('fight')])");
    expect(fights()).toBe(1);
    py(g, 'enter(h, "yard_won")\nenter(h, "yard_gate")');
    expect(fights()).toBe(0);
    py(g, 'enter(h, "crypt_stair_won")\nenter(h, "crypt_door")');
    expect(py(g, "[c['words'] for i, c, ok in choices(h)]")).toEqual(["Go down", "Back up into the chapel"]);
    py(g, 'enter(h, "ossuary_won")\nenter(h, "crypt_niche")');
    const ways = py<string[]>(g, "[c['go'] for i, c, ok in choices(h) if 'go' in c]");
    expect(ways).toContain("sexton_hall");
    expect(ways).not.toContain("ossuary_door");
  });

  it("renown: each deed pays once, ever, across heroes; a quest pays more the first time as each class", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 3)\nn1 = apply(h, [["finish", "quest:cellar", 5]])\nn2 = apply(h, [["finish", "quest:cellar", 5]])\nh2 = new_hero("rogue", "Wren", 4)\nn3 = apply(h2, [["finish", "quest:cellar", 5]])');
    expect(py(g, "[n1, n2, n3]")).toEqual([["+15 renown"], [], ["+10 renown"]]);
    step(g);
    expect(g.scores.at(-1)).toBe(25);                                      // the board hears the total
    expect(g.saved().deeds).toEqual({ "quest:cellar": 5, "quest:cellar:fighter": 10, "quest:cellar:rogue": 10 });
  });

  // ---- chapter two

  it("level 4 raises the best ability by 2; level 5 brings Extra Attack, Uncanny Dodge, Destroy Undead and stronger cantrips", async () => {
    const g = await start();
    py(g, 'r = new_hero("rogue", "Wren", 5)\ngain_xp(r, 2700)');
    expect(py(g, "[r['level'], r['scores']['dex'], armor_class(r)]")).toEqual([4, 17, 14]);     // Dexterity 15 → 17: AC up too
    expect(py(g, "gain_xp(r, 3800)")).toEqual([5]);
    expect(py(g, "[prof(r), has(r, 'uncanny_dodge'), r['scores']['dex']]")).toEqual([3, true, 17]);    // only once
    py(g, 'w = new_hero("wizard", "Edda", 5)');
    expect(py(g, "spell_dice(w, SPELLS['fire_bolt'])")).toBe("1d10");
    py(g, "gain_xp(w, 6500)");
    expect(py(g, "[spell_dice(w, SPELLS['fire_bolt']), spell_dice(w, SPELLS['magic_missile']), 'fireball' in known_spells(w)]")).toEqual(["2d10", "1d4+1", true]);
  });

  it("Extra Attack: a fighter at level 5 strikes twice with one action, and not a third time", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#######"], {"r": "dire_wolf"}, 5)\nfoe = b["units"][1]\nrig(15, 4, 15, 4, 15, 4)');
    expect(py(g, "hero_attack(b, h, foe['id'])")).toBe(undefined);
    expect(py(g, "[b['action'], can_strike(b, h)]")).toEqual([false, true]);
    expect(py(g, "hero_attack(b, h, foe['id'])")).toBe(undefined);
    expect(py(g, "hero_attack(b, h, foe['id'])")).toBe("You've used your action this turn.");
    expect(py(g, "len([e for e in b['events'] if e[0] == 'attack'])")).toBe(2);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#######"], {"r": "dire_wolf"}, 4)\nfoe = b["units"][1]\nrig(15, 4)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "can_strike(b, h)")).toBe(false);                    // level 4: one blow
  });

  it("Uncanny Dodge halves the first hit each round; a cleric's Destroy Undead ends weak restless outright", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("rogue", ["#######", "#@r...#", "#######"], {"r": "wolf"}, 5)\nu = hero_unit(b)\nwolf = b["units"][1]\nhp = u["hp"]');
    py(g, "rig(15, 4, 4, 20, 15, 4, 4)\nfoe_attack(b, h, wolf, u)\nfirst = hp - u['hp']\nhp = u['hp']\nfoe_attack(b, h, wolf, u)");
    expect(py(g, "[first, hp - u['hp']]")).toEqual([5, 10]);           // (4+4+2) halved, then whole
    py(g, 'arena("cleric", ["##########", "#@z....h.#", "##########"], {"z": "zombie", "h": "will_o_wisp"}, 5)\nz, w = b["units"][1], b["units"][2]\nrig(1, 1)\nhero_do(b, h, "turn_undead")');
    expect(py(g, "[z['hp'], w['hp'] > 0, w['cond'].get('turned')]")).toEqual([0, true, 3]);   // a wisp is too strong to destroy
  });

  it("gear: the forge's armour sets AC, one suit at a time; magic weapons overcome steel-shrugging foes; the cloak guards", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nh["gold"] = 100\nset_flag(h, "bell_quiet")\nenter(h, "forge")');
    const words = () => py<string[]>(g, "[c['words'] for i, c, ok in choices(h)]");
    expect(words()).toContain("Buy Splint Armour (AC 19)");
    expect(words()).not.toContain("Buy Studded Leather (AC 12 + Dexterity)");          // rogues only
    py(g, "choose(h, [i for i, c, ok in choices(h) if c['words'].startswith('Buy Splint')][0])\nenter(h, 'forge')");
    expect(py(g, "[armor_class(h), h['gold'], h['gear']]")).toEqual([19, 40, ["splint"]]);
    expect(words()).not.toContain("Buy Splint Armour (AC 19)");                        // you're wearing it
    py(g, 'wear(h, "studded_leather")');                                               // a second suit replaces the first
    expect(py(g, "[h['gear'], armor_class(h)]")).toEqual([["studded_leather"], 13]);
    py(g, 'wear(h, "splint")');
    py(g, 'wear(h, "cloak_of_protection")\nwear(h, "weir_blade")');
    expect(py(g, "[armor_class(h), skill_bonus(h, 'str', 'save'), weapon_bonus(h, 'longsword')]")).toEqual([20, 5, 5]);
    py(g, 'w = new_hero("wizard", "Edda", 5)\nbefore = [spell_attack(w), spell_dc(w)]\nwear(w, "rowan_wand")');
    expect(py(g, "[before, [spell_attack(w), spell_dc(w)]]")).toEqual([[4, 12], [5, 13]]);
    // a shadow halves ordinary steel, not a magic edge
    py(g, ARENA);
    py(g, 'arena("fighter", ["#####", "#@h.#", "#####"], {"h": "shadow"})\nfoe = b["units"][1]\nrig(15, 7)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "foe['max'] - foe['hp']")).toBe(4);
    py(g, 'arena("fighter", ["#####", "#@h.#", "#####"], {"h": "shadow"})\nwear(h, "weir_blade")\nfoe = b["units"][1]\nrig(15, 7)\nhero_attack(b, h, foe["id"])');
    expect(py(g, "foe['max'] - foe['hp']")).toBe(10);                     // 7 + 2 + 1, whole
  });

  it("a wolf's bite knocks you down: standing takes half your move, and foes beside you strike with advantage", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#.....#", "#######"], {"r": "wolf"})\nu = hero_unit(b)\nwolf = b["units"][1]\nrig(15, 2, 2, 2)\nfoe_attack(b, h, wolf, u)');
    expect(py(g, "[u['cond'].get('prone'), said()]")).toEqual([true, ["You're knocked to the ground!"]]);
    py(g, "b['events'] = []\nrig(3, 15, 1, 1)\nfoe_attack(b, h, wolf, u)");
    expect(py(g, "[e[4] for e in b['events'] if e[0] == 'attack']")).toEqual([[3, 15]]);       // advantage
    py(g, 'rig(10, 10)\nb["order"] = [u["id"]]\nb["turn"] = 0\nbegin_turn(b, h)');
    expect(py(g, "[u['cond'].get('prone'), b['moves']]")).toEqual([undefined, 3]);
    py(g, 'arena("fighter", ["#######", "#@r...#", "#.....#", "#######"], {"r": "wolf"})\nu = hero_unit(b)\nrig(15, 2, 2, 20)\nfoe_attack(b, h, b["units"][1], u)');
    expect(py(g, "u['cond'].get('prone')")).toBe(undefined);               // saved
  });

  it("the spider's web holds you: no walking, easier to hit, an Athletics check to break free; its bite's poison is halved by a save", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["##########", "#@.....s.#", "##########"], {"s": "giant_spider"})\nu = hero_unit(b)\nsp = b["units"][1]\nrig(15)\nfoe_turn(b, h, sp)');
    expect(py(g, "[u['cond'].get('webbed'), sp['x']]")).toEqual([12, 7]);          // it webbed you instead of walking
    expect(py(g, "hero_move(b, h, 2, 1)")).toBe("You're stuck fast in the web: break free first.");
    py(g, "b['events'] = []\nrig(3, 9, 1)\nfoe_turn(b, h, sp)");                    // a 3: the web isn't ready, it comes to bite
    expect(py(g, "[e[4] for e in b['events'] if e[0] == 'attack'][0]")).toEqual([9, 1]);     // two dice: advantage on the webbed
    py(g, 'b["action"] = True\nrig(2)');
    expect(py(g, "hero_do(b, h, 'break_free')\nu['cond'].get('webbed')")).toBe(12);         // 2 + 4 < 12
    py(g, 'b["action"] = True\nrig(10)\nhero_do(b, h, "break_free")');
    expect(py(g, "u['cond'].get('webbed')")).toBe(undefined);
    py(g, 'arena("fighter", ["#######", "#@s...#", "#######"], {"s": "giant_spider"})\nu = hero_unit(b)\nsp = b["units"][1]\nsp["cond"]["web_ready"] = False\nrig(1, 15, 4, 6, 6, 20)\nhp = u["hp"]\nfoe_turn(b, h, sp)');
    expect(py(g, "hp - u['hp']")).toBe(7 + 6);                            // bite 4 + 3, poison 12 halved
  });

  it("Fireball bursts where it's sent and catches everyone near, the wizard too; Spirit Guardians hurt foes that start beside you", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("wizard", ["################", "#@...r...r.....#", "################"], {"r": "giant_rat"}, 5)\nu = hero_unit(b)');
    expect(py(g, "hero_cast(b, h, 'fireball', at=(3, 1))\n[e for e in b['events'] if e[0] == 'save'][0][1]")).toBe(0);   // you were in it
    py(g, 'arena("wizard", ["################", "#@...r...r.....#", "################"], {"r": "giant_rat"}, 5)\nu = hero_unit(b)\nhp = u["hp"]\nhero_cast(b, h, "fireball", at=(9, 1))');
    expect(py(g, "[u['hp'] == hp, [e[1] for e in b['events'] if e[0] == 'save']]")).toEqual([true, [1, 2]]);
    py(g, 'arena("cleric", ["##########", "#@r.....r#", "##########"], {"r": "dire_wolf"}, 5)\nnear, far = b["units"][1], b["units"][2]\nhero_cast(b, h, "spirit_guardians")');
    expect(py(g, "[b['guardians'], h['slots'][2]]")).toEqual([10, 1]);
    py(g, "rig(6, 6, 6, 1)\nfoe_turn(b, h, near)\nfoe_turn(b, h, far)");
    expect(py(g, "[near['max'] - near['hp'], far['max'] - far['hp']]")).toEqual([18, 0]);
  });

  it("frogs and wisps glide over the reeds that slow the hero", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["########", "#@~~~~f#", "########"], {"f": "giant_frog"})\nfrog = b["units"][1]');
    expect(py(g, "[paths(b, hero_unit(b))[(5, 1)][0], paths(b, frog)[(2, 1)][0]]")).toEqual([8, 4]);
  });

  it("chapter two opens on the notice board once the bell is quiet; its last note waits for both quests", async () => {
    const g = await start();
    py(g, 'h = new_hero("fighter", "Maud", 5)\nenter(h, "square")');
    const words = () => py<string[]>(g, "[c['words'] for i, c, ok in choices(h)]");
    expect(words()).not.toContain("The notice board by the well");
    py(g, 'set_flag(h, "bell_quiet")\nenter(h, "notices")');
    expect(words().filter((w) => w.startsWith('"'))).toHaveLength(2);
    py(g, 'set_flag(h, "weir_done")\nenter(h, "notices")');
    expect(words()).not.toContain("Read the note pinned under them all");
    py(g, 'set_flag(h, "wood_done")\nenter(h, "notices")');
    expect(words()).toEqual(["Read the note pinned under them all", "Back to the square"]);
  });

  it("a bot plays chapter one to its end as every class, through the game's own rules", async () => {
    const g = await start();
    py(g, readFileSync(resolve(__dirname, "adventure.bot.py"), "utf8"));
    for (const cls of ["fighter", "rogue", "wizard", "cleric"]) {
      py(g, `save_clear()\nout = play_story("${cls}", 2)`);
      const out = py<{ done: boolean; level: number; renown: number }>(g, "{k: out[k] for k in ('done', 'level', 'renown', 'falls')}");
      expect(out.done, cls).toBe(true);
      expect(out.level, cls).toBe(3);
      expect(out.renown, cls).toBeGreaterThan(60);
    }
  });

  // ---- chapter three

  it("the bellfounder strikes his bell: a save for half, only when you're near, not again until a 5 or 6; he and the armour strike twice", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'arena("fighter", ["########", "#.@F...#", "########"], {"F": "bellfounder"}, 5)\nu = hero_unit(b)\nf = b["units"][1]\nhp = u["hp"]');
    py(g, "rig(6, 6, 20)\nfoe_turn(b, h, f)");                         // 2d8 = 12, saved: 6
    expect(py(g, "[hp - u['hp'], 'toll' in kinds(), [e[5] for e in b['events'] if e[0] == 'save']]")).toEqual([6, true, [true]]);
    py(g, "b['events'] = []\nrig(3, 15, 4, 15, 4)\nfoe_turn(b, h, f)");      // a 3: not ready; two hammer blows
    expect(py(g, "['toll' in kinds(), kinds().count('attack')]")).toEqual([false, 2]);
    py(g, "b['events'] = []\nrig(5, 1, 1, 1)\nfoe_turn(b, h, f)");          // a 5: ready, and rung
    expect(py(g, "'toll' in kinds()")).toBe(true);
    py(g, 'arena("fighter", ["########", "#@....F#", "########"], {"F": "bellfounder"}, 5)\nb["events"] = []\nfoe_turn(b, h, b["units"][1])');
    expect(py(g, "'toll' in kinds()")).toBe(false);                       // too far: he walks instead
    py(g, 'arena("fighter", ["#######", "#@a...#", "#######"], {"a": "animated_armor"}, 5)\nrig(15, 2, 15, 2)\nfoe_turn(b, h, b["units"][1])');
    expect(py(g, "kinds().count('attack')")).toBe(2);
  });

  it("awards come from the deeds: each told once as it's earned, and an older save has what it earned", async () => {
    const g = await start();
    py(g, 'save_clear()\nh = new_hero("rogue", "Wren", 5)');
    expect(py(g, "[earned(), news(h)]")).toEqual([[], []]);
    py(g, 'deed(h, "quest:cellar", 5)');
    expect(py(g, "[earned(), news(h), news(h)]")).toEqual([["rats"], ["Award: Rat-Catcher!"], []]);
    py(g, 'deed(h, "sneak:yard", 3)\ndeed(h, "sneak:stair", 3)');
    expect(py(g, "'quiet' in earned()")).toBe(false);
    py(g, 'deed(h, "sneak:shades", 3)');
    expect(py(g, "['quiet' in earned(), news(h)]")).toEqual([true, ["Award: Light Feet!"]]);
    // a save from before awards: its deeds already earn them, with nothing told
    py(g, 'save_set("deeds", {"ending:mercy": 15, "ending:rung": 15, "ending:broken": 15})');
    expect(py(g, "[k for k in earned() if k in ('mercy', 'rung', 'hammer', 'endings')]")).toEqual(["mercy", "rung", "hammer", "endings"]);
    py(g, `save_set("deeds", {f"foe:{k}": 1 for k in list(MONSTERS)[1:]})`);
    expect(py(g, "'bestiary' in earned()")).toBe(false);
    py(g, 'deed(h, f"foe:{list(MONSTERS)[0]}", 1)');
    expect(py(g, "'bestiary' in earned()")).toBe(true);
  });

  it("shows the awards on the title, earned ones counted", async () => {
    const g = await start({ deeds: { "quest:cellar": 5, "quest:bell": 20 } });
    expect(room(g)).toBe("Title");
    expect(py(g, "[b.words for b in instances('Button') if b.act == 'awards']")).toEqual([`Awards  2/${py<number>(g, "len(AWARDS)")}`]);
    click(g, ...button(g, "awards"));
    step(g, 2);
    expect(py(g, "[global_vars.awards, [b.words for b in instances('Button')]]")).toEqual([true, ["Close"]]);
    press(g, "space");
    step(g, 2);
    expect(py(g, "global_vars.awards")).toBe(false);
  });

  it("chapter three: the road opens after chapter two; three endings, each paying once and leading home", async () => {
    const g = await start();
    py(g, ARENA);
    py(g, 'save_clear()\nh = new_hero("fighter", "Maud", 5)\nenter(h, "square")');
    const words = () => py<string[]>(g, "[c['words'] for i, c, ok in choices(h)]");
    expect(words()).not.toContain("The road up the valley to Mourning Vale");
    py(g, 'set_flag(h, "two_done")\nenter(h, "square")');
    expect(words()).toContain("The road up the valley to Mourning Vale");
    // at the bell pit: the letter makes talking easier
    py(g, 'enter(h, "bell_pit_top")');
    expect(words().filter((w) => w.startsWith("Show") || w.startsWith('"'))).toEqual(['"Twenty years is long enough. Let them rest."']);
    py(g, 'set_flag(h, "letter")\nenter(h, "bell_pit_top")');
    const show = py<number>(g, "[i for i, c, ok in choices(h) if c['words'].startswith('Show')][0]");
    py(g, `rig(12)\nchoose(h, ${show})`);                                     // 12 + 0 Charisma: DC 12 passes
    expect(py(g, "[h['scene'], 'vale_done' in h['flags']]")).toEqual(["ending_mercy", true]);
    expect(py(g, "sorted(k for k in deeds() if 'vale' in k or 'ending' in k)")).toEqual(["ending:mercy", "quest:vale", "quest:vale:fighter"]);
    expect(words()).toEqual(["Walk home to Ashby Fen"]);
    py(g, 'enter(h, "bell_pit_top")');
    expect(words()).toEqual(["Back up the ramp"]);                       // it's over: no fighting him again
    // after beating him: ring the bell only with the true note
    py(g, 'h2 = new_hero("cleric", "Ida", 5)\nh = h2\nenter(h, "bell_pit_won")');
    expect(words()).toEqual(["Break the last mould"]);
    py(g, 'set_flag(h, "true_note")\nenter(h, "bell_pit_won")');
    expect(words()).toEqual(["Ring the great bell with the true note", "Break the last mould"]);
    py(g, "choose(h, 0)");
    expect(py(g, "[h['scene'], deeds().get('ending:rung'), deeds().get('quest:vale'), deeds().get('quest:vale:cleric')]")).toEqual(["ending_rung", 15, 30, 10]);
  });

  it("a bot plays the whole story to an ending as every class, reaching level 5", async () => {
    const g = await start();
    py(g, readFileSync(resolve(__dirname, "adventure.bot.py"), "utf8"));
    for (const cls of ["fighter", "rogue", "wizard", "cleric"]) {
      py(g, `save_clear()\nout = play_story("${cls}", 3, "vale_done")`);
      const out = py<{ done: boolean; level: number; gear: string[]; ending: string; two: boolean }>(g,
        "{'done': out['done'], 'level': out['level'], 'gear': out['hero']['gear'], 'ending': out['scene'], 'two': 'chapter_two_end' in out['hero']['seen']}");
      expect(out.done, cls).toBe(true);
      expect(out.two, cls).toBe(true);
      expect(out.level, cls).toBe(5);
      expect(out.gear, cls).toContain("cloak_of_protection");
      expect(out.ending, cls).toMatch(/^ending_/);
    }
  }, 300_000);
});
