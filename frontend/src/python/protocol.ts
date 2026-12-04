/**
 * Messages between the editor (main thread) and the game worker.
 *
 * Why a worker: a student's `while True:` with no way out would otherwise
 * freeze the whole page, editor included, with no way to stop it but closing
 * the tab. In the worker, the page stays responsive, notices the game has
 * gone quiet, and interrupts it (see gameHost.ts).
 *
 * The game draws in the worker too, on an OffscreenCanvas, so the shared
 * state array never has to be copied to the page. All that crosses per frame
 * is input going in; stats and output come out a few times a second.
 */
import type { PythonGameError, TouchSpec } from "../engine/engine";
import type { GameDefinition, NetMessageIn, NetOut, NetPlayerState, RaidNews, RaidOrder, SoundOrder } from "../engine/game";
import type { PadState } from "../engine/input";

export type InputMessage =
  | { k: "down"; code: number }
  | { k: "up"; code: number }
  | { k: "mdown"; button: number }
  | { k: "mup"; button: number }
  | { k: "move"; x: number; y: number }
  | { k: "wheel"; n: number }
  | { k: "blur" }
  | { k: "pads"; pads: PadState[] };

export type ToWorker =
  | { type: "init"; indexURLs: string[]; interrupt: SharedArrayBuffer | null }
  | { type: "play"; def: GameDefinition; canvas: OffscreenCanvas; debug: boolean }
  | { type: "stop" }
  | { type: "input"; events: InputMessage[] }
  | { type: "debug"; on: boolean }
  | { type: "eval"; id: number; code: string }
  | { type: "snapshot"; id: number }
  /** The debugger: stop the game's steps (still drawn), take one step, look inside an instance. */
  | { type: "freeze"; on: boolean }
  | { type: "step" }
  /** What a multiplayer room sent back (player/net.ts): the others' state, and new messages. */
  | { type: "net"; players: NetPlayerState[] | null; msgs: NetMessageIn[]; host?: number | null }
  /** A Python check question is waiting for a good moment (question_waiting()). */
  | { type: "questionWaiting"; on: boolean }
  /** What the server said about raids (player/raids.ts). */
  | { type: "raid"; news: RaidNews }
  | { type: "inspect"; id: number; at: { x: number; y: number } | { slot: number } };

export interface WorkerStats {
  fps: number;
  drawFps: number;
  instances: number;
  pythonMs: number;
  motionMs: number;
  /** Tiles the renderer is drawing (only those near the view). */
  tiles: number;
}

export type GameState = "loading" | "running" | "stopped" | "crashed";

export type FromWorker =
  | { type: "ready" }
  | { type: "state"; state: GameState }
  | { type: "output"; lines: { text: string; kind: "out" | "err" | "warn" }[] }
  | { type: "error"; error: PythonGameError }
  | { type: "stats"; stats: WorkerStats | null }
  | { type: "room"; width: number; height: number }
  | { type: "eval"; id: number; value?: unknown; error?: string }
  | { type: "fatal"; message: string }
  | { type: "sounds"; orders: SoundOrder[] }
  | { type: "snapshot"; id: number; png: Blob | null }
  | { type: "save"; data: Record<string, unknown> }
  | { type: "score"; score: number; board?: string }
  | { type: "net"; out: NetOut }
  | { type: "raid"; orders: RaidOrder[] }
  | { type: "questionOk"; ok: boolean }
  | { type: "touch"; spec: TouchSpec | null };
