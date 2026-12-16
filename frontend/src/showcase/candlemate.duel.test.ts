/**
 * Candlemate's duels: two students in a room play each other, two real games stepped side by
 * side as the server would (Undertow's way). Each sends only its own moves; both replay the
 * one game, with Dread, fog and a piece that won't obey for each player, a clock each, and
 * yielding, claiming, playing again with colours swapped, and a reload mid-game.
 * Runs when the game has been built (python3 showcase/candlemate/build.py).
 */
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildGame } from "../python/codegen";
import { PythonGame } from "../python/bridge";
import { KEY_CODE } from "../engine/input";
import type { Project } from "../store/project";
import type { NetJoined, NetMessageIn, NetOut, NetPlayerState } from "../engine/game";

const BUILT = resolve(__dirname, "../../../showcase/candlemate/out/project.json");
const have = existsSync(BUILT);

async function start(save: Record<string, unknown> = {}, net?: NetJoined) {
  const project = JSON.parse(readFileSync(BUILT, "utf8")) as Project;
  const { def } = buildGame(project, new Map());
  let saved: Record<string, unknown> = save;
  const oks: boolean[] = [];
  const sent: NetOut[] = [];
  const { game, error } = await PythonGame.load({ ...def, save, ...(net ? { net } : {}) } as typeof def, {
    stdout: () => undefined, stderr: () => undefined, warning: () => undefined,
    save: (d) => (saved = d),
    questionOk: (ok) => oks.push(ok),
    net: (o) => sent.push(o),
  });
  if (error) throw new Error(`${error.object} ${error.event} line ${error.line}: ${error.message}`);
  step(game, 2);
  return Object.assign(game, { saved: () => saved, oks, sent });
}
type Game = Awaited<ReturnType<typeof start>>;
function step(game: PythonGame, n = 1) {
  for (let i = 0; i < n; i++) {
    const e = game.step();
    if (e) throw new Error(`Python error: ${e.object} ${e.event} line ${e.line}: ${e.message}\n${e.traceback}`);
  }
}
const py = <T = never>(g: PythonGame, code: string) => g.evalPython(code) as T;

interface Seat { g: Game; number: number; name: string; here: boolean; state: Record<string, unknown>; read: number }
class Room {
  seats: Seat[] = [];
  async join(number: number, name: string, save: Record<string, unknown> = {}) {
    const g = await start(save, { code: "WXYZ", number, name, state: {} });
    const seat: Seat = { g, number, name, here: true, state: {}, read: g.sent.length };
    this.seats.push(seat);
    return seat;
  }
  step(n = 1) {
    for (let i = 0; i < n; i++) {
      const here = this.seats.filter((s) => s.here);
      const host = Math.min(...here.map((s) => s.number));
      for (const s of here) {
        const others: NetPlayerState[] = here
          .filter((o) => o !== s && Object.keys(o.state).length)
          .map((o) => ({ number: o.number, name: o.name, state: o.state }));
        s.g.netArrive(others, [] as NetMessageIn[], host);
        step(s.g);
      }
      for (const s of here) {
        for (const out of s.g.sent.slice(s.read)) if (out.state) s.state = out.state;
        s.read = s.g.sent.length;
      }
    }
  }
}
function press(g: PythonGame, key: string) {
  g.engine.input.keyDown(KEY_CODE.get(key)!);
  step(g);
  g.engine.input.keyUp(KEY_CODE.get(key)!);
}
/** The middle of a square on the screen, by its name, as `black` (turned round) or White sees it. */
function at(name: string, black: boolean): [number, number] {
  let f = "abcdefgh".indexOf(name[0]!);
  let r = Number(name[1]) - 1;
  if (black) [f, r] = [7 - f, 7 - r];
  return [262 + f * 64 + 32, 32 + (7 - r) * 64 + 32];
}
/** A move by two clicks in one player's game, the room stepping round it. */
function move(room: Room, s: Seat, from: string, to: string) {
  const black = py<boolean>(s.g, "colour(duel_now()) == -1");
  for (const sq of [from, to]) {
    const [x, y] = at(sq, black);
    s.g.engine.input.mouseMove(x, y);
    room.step();
    s.g.engine.input.mouseDown(0);
    room.step();
    s.g.engine.input.mouseUp(0);
    room.step();
  }
  room.step(3);
}
const san = (s: Seat) => py<string[]>(s.g, 'duel_game(duel_now())["san"]');
const result = (s: Seat) => py<[string, string] | undefined>(s.g, "duel_result(duel_now())") ?? null;

/** Two students in room WXYZ, both on the Duel screen, the room settled. */
async function duel(saves: [Record<string, unknown>, Record<string, unknown>] = [{}, {}]) {
  const room = new Room();
  const a = await room.join(1, "Ana", saves[0]);
  const b = await room.join(2, "Ben", saves[1]);
  room.step(3);
  for (const s of [a, b]) {
    expect(py(s.g, "room_name()")).toBe("Title");
    expect(py(s.g, "global_vars.focus.act if global_vars.focus else [b.act for b in instances('Button') if b.hot][0]")).toBe("duel");
    press(s.g, "enter");
  }
  room.step(5);
  for (const s of [a, b]) expect(py(s.g, "room_name()")).toBe("Duel");
  return { room, a, b };
}

describe.runIf(have)("Candlemate duels", () => {
  it("duels: two students in a room play each other, the lower number White first; Black sees the board turned round", async () => {
    const { room, a, b } = await duel();
    expect([py(a.g, "colour(duel_now())"), py(b.g, "colour(duel_now())")]).toEqual([1, -1]);
    expect([py(a.g, "global_vars.flip"), py(b.g, "global_vars.flip")]).toEqual([false, true]);
    expect(py(b.g, 'duel_now()["name"]')).toBe("Ana");
    move(room, b, "e7", "e5");                                  // not Black's move: nothing
    expect(san(a)).toEqual([]);
    move(room, a, "e2", "e4");
    move(room, b, "e7", "e5");
    move(room, a, "g1", "f3");
    expect(san(a)).toEqual(["e4", "e5", "Nf3"]);
    expect(san(b)).toEqual(["e4", "e5", "Nf3"]);
    // each sends only its own moves
    expect([a.state.moves, b.state.moves]).toEqual([["e2e4", "g1f3"], ["e7e5"]]);
    // Black's pieces stand at the bottom of Black's screen
    expect(py(b.g, 'square_xy(square_named("e8"))[1] > square_xy(square_named("e1"))[1]')).toBe(true);
    // a question only when it isn't your move
    room.step(30);
    expect([a.g.oks.at(-1), b.g.oks.at(-1)]).toEqual([true, false]);           // Ana waits on Ben
    expect(py(a.g, "my_turn(duel_now())")).toBe(false);
  });

  it("a move the rules don't allow is never played, however it was sent", async () => {
    const { room, a, b } = await duel();
    move(room, a, "e2", "e4");
    // Ben's game is changed to send a Queen's leap and a second move in a row
    py(b.g, 'duel_now()["moves"] = ["d8h4", "a7a6"]');
    room.step(3);
    expect(san(a)).toEqual(["e4"]);
    expect(py(a.g, 'duel_game(duel_now())["bad"]')).toBe(1);
    expect(py(a.g, "my_turn(duel_now())")).toBe(false);
    py(b.g, 'duel_now()["moves"] = ["e7e5"]');
    room.step(3);
    expect(san(a)).toEqual(["e4", "e5"]);
    expect(py(a.g, 'duel_move(duel_now(), "e1e3")')).toBe(false);
  });

  it("Dread for both: pieces lost and checks raise yours, pieces taken ease it; Fearful fogs their pieces, Haunted one of yours won't obey, full loses", async () => {
    const g = await start();
    const rp = <T,>(code: string) => py<T>(g, code);
    // 1. e4 d5 2. exd5 Qxd5 3. Nc3 Qe5+: White loses a pawn and is checked, Black a pawn
    rp('G = replay(["e2e4", "e4d5", "b1c3"], ["d7d5", "d8d5", "d5e5"], "s")');
    expect(rp('[G["dread"][1], G["dread"][-1]]')).toEqual([10 + 3 + 4, 10 + 3]);
    // Fearful: White can't see Black's pieces out of reach; Black, Steady, sees everything
    rp('G["dread"][1] = 60');
    expect(rp("[duel_fogged(G, 1), duel_fogged(G, -1)]")).toEqual([true, false]);
    expect(rp('square_named("a8") in duel_sight(G, 1)')).toBe(false);
    expect(rp('square_named("e5") in duel_sight(G, 1)')).toBe(true);    // the checking Queen always shows
    // Haunted: the side to move has a piece that won't obey, the same in both games
    rp('G["dread"][1] = 80');
    const u = rp<number>('duel_unruly(G, "s")');
    expect(u).not.toBeNull();
    expect(rp(`any(m[0] == ${u} for m in duel_moves(G, "s"))`)).toBe(false);
    expect(rp(`move_name(next(m for m in legal_moves(G["pos"]) if m[0] == ${u})) and allowed_move(G, move_name(next(m for m in legal_moves(G["pos"]) if m[0] == ${u})), "s")`) ?? null).toBeNull();
    // full Dread loses: 1. e3 e5 2. Qg4 d5 3. a3 Bxg4, with a Queen lost costing 95
    rp("_replays.clear()");
    expect(rp(`old = dict(DUEL_TAKEN)
DUEL_TAKEN[5] = 95
G = replay(["e2e3", "d1g4", "a2a3"], ["e7e5", "d7d5", "c8g4"], "u")
DUEL_TAKEN.update(old)
_replays.clear()
G["end"]`)).toEqual([-1, "dread"]);
  });

  it("a clock each: yours runs only on your move while they're here; out of time loses", async () => {
    const { room, a, b } = await duel();
    const left = (s: Seat) => py<number>(s.g, 'duel_now()["left"]');
    room.step(60);                                               // White's move: Ana's clock runs
    expect(left(a)).toBeCloseTo(600 - 1, 0);
    expect(left(b)).toBe(600);
    expect(py(b.g, "their_left(duel_now())")).toBeCloseTo(left(a), 0);
    // Ben away (a question): Ana's clock waits, and she may still move
    b.here = false;
    room.step(120);
    expect(left(a)).toBeCloseTo(600 - 1, 0);
    move(room, a, "e2", "e4");
    b.here = true;
    room.step(3);
    expect(san(b)).toEqual(["e4"]);
    // Ben's flag falls
    py(b.g, 'duel_now()["left"] = 0.02');
    room.step(3);
    expect([result(a), result(b)]).toEqual([["won", "their time ran out"], ["lost", "your time ran out"]]);
  });

  it("yield, then play again with colours swapped; a match claimed when they've gone; a reload carries on", async () => {
    const { room, a, b } = await duel();
    move(room, a, "e2", "e4");
    py(b.g, 'do_act("dyield")');
    room.step(3);
    expect([result(a), result(b)]).toEqual([["won", "your opponent yielded"], ["lost", "you yielded"]]);
    py(a.g, 'do_act("dagain")');
    room.step(3);
    expect(py(a.g, 'duel_now()["game"]')).toBe(0);                // one wanting it isn't enough
    press(b.g, "enter");                                          // Play again, by the keys
    room.step(5);
    expect([py(a.g, 'duel_now()["game"]'), py(b.g, 'duel_now()["game"]')]).toEqual([1, 1]);
    expect([py(a.g, "colour(duel_now())"), py(b.g, "colour(duel_now())")]).toEqual([-1, 1]);
    expect([san(a), result(a)]).toEqual([[], null]);
    // the board turned round for both: every piece drawn on its own square, none on another
    for (const s of [a, b]) {
      expect(py(s.g, "all((o.x, o.y) == square_xy(o.s) for o in instances('Piece') if not o.leaving)")).toBe(true);
      expect(py(s.g, "len({(o.x, o.y) for o in instances('Piece') if not o.leaving})")).toBe(32);
    }
    move(room, b, "d2", "d4");
    expect(san(a)).toEqual(["d4"]);
    // a reload of Ana's page: back in the room, the duel goes on from its save
    const saved = a.g.saved();
    room.seats = room.seats.filter((s) => s !== a);
    const a2 = await room.join(1, "Ana", saved);
    room.step(3);
    press(a2.g, "enter");
    room.step(5);
    expect([py(a2.g, "room_name()"), san(a2), py(a2.g, "colour(duel_now())")]).toEqual(["Duel", ["d4"], -1]);
    move(room, a2, "d7", "d5");
    expect(san(b)).toEqual(["d4", "d5"]);
    // Ana gone for good: Ben may claim the match once she's been missing a while, not before
    a2.here = false;
    room.step(60);
    expect(py(b.g, "can_claim(duel_now())")).toBe(false);
    py(b.g, 'duel_now()["missing"] = DUEL_GONE');
    room.step(2);
    expect(py(b.g, '[x.words for x in instances("Button") if x.act == "dclaim"]')).toEqual(["Claim the match"]);
    py(b.g, 'do_act("dclaim")');
    expect(result(b)).toEqual(["won", "your opponent left"]);
  });

  it("outside a room there's no duel: the title offers none", async () => {
    const g = await start();
    expect(py(g, "room_name()")).toBe("Title");
    expect(py(g, '[b.act for b in instances("Button") if b.act == "duel"]')).toEqual([]);
    py(g, 'do_act("duel")');
    step(g, 3);
    expect(py(g, "room_name()")).toBe("Title");
  });
});
