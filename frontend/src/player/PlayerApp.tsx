/**
 * The player: one game, full window, nothing of the editor. It runs an
 * exported game (from the folder it sits in) and published games (at
 * /play/<id> on our server, with the game's title, author, likes, Remix and
 * Report around it).
 *
 * A game starts on a click, never by itself: browsers only allow sound
 * after the player has clicked something, and the click also gives the
 * game the keyboard.
 */
import { lazy, Suspense, useEffect, useRef, useState } from "react";
import type { PythonGameError } from "../engine/engine";
import { GameHost } from "../editor/gameHost";
import { buildGame } from "../python/codegen";
import { RaidLink, usesRaids } from "./raids";
import { CloudSaver, settle } from "./cloudSave";
import { api } from "../store/api";

/** A POST to our server, as a result rather than a throw: the header shows the sentence. */
async function post<T>(path: string, json: unknown): Promise<{ ok: true; data: T } | { ok: false; error: string }> {
  try {
    return { ok: true, data: await api<T>(path, { json }) };
  } catch (e) {
    return { ok: false, error: (e as Error).message };
  }
}
// Only a showcase game loads it: the questions need the notes' renderer, and most games don't need that.
const PythonCheck = lazy(() => import("./PythonCheck"));
import { Scoreboard, useScores, usesScores } from "./Scoreboard";
import { NetSession, usesNet, type Joined } from "./net";
import { NetBar, NetLobby } from "./NetLobby";
import { loadExported, loadPublished, PlayError, type GamePackage, type PublishedInfo } from "./source";

/** /play/<id> on our server; anywhere else, an exported game's own folder. */
export const publishedId = () => location.pathname.match(/\/play\/([\w-]+)\/?$/)?.[1] ?? null;

/**
 * A phone in the hand: a touch screen with a short side under 600 pixels
 * (tablets keep the page). On one, Play fills the screen with the game.
 */
export const isPhone = () => matchMedia("(pointer: coarse)").matches && Math.min(screen.width, screen.height) < 600;

/**
 * The whole screen, turned sideways. Android's Chrome allows both, after a
 * tap; an iPhone allows neither (Safari has no full screen for a page, and
 * no orientation lock), so there the game fills the browser's window, and
 * held upright it asks to be turned. Each step may be refused: the game
 * fills the window whatever happens.
 */
async function goLandscape() {
  try {
    await document.documentElement.requestFullscreen?.({ navigationUI: "hide" });
    await (screen.orientation as ScreenOrientation & { lock?: (o: string) => Promise<void> }).lock?.("landscape");
  } catch {
    /* refused: the window it is */
  }
}

function leaveLandscape() {
  try {
    screen.orientation?.unlock?.();
  } catch {
    /* never locked */
  }
  if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined);
}

type Phase = { kind: "loading" } | { kind: "ready" } | { kind: "playing" } | { kind: "failed"; message: string; status?: number } | { kind: "crashed"; error: PythonGameError };

export function PlayerApp() {
  const id = publishedId();
  const [phase, setPhase] = useState<Phase>({ kind: "loading" });
  const [pkg, setPkg] = useState<GamePackage | null>(null);
  const [info, setInfo] = useState<PublishedInfo | null>(null);
  const [pythonReady, setPythonReady] = useState(false);
  const [phone, setPhone] = useState(false);
  const stage = useRef<HTMLDivElement>(null);
  const host = useRef<GameHost | null>(null);
  const hasBoards = !!id && !!pkg && usesScores(pkg.project);
  const scores = useScores(hasBoards ? id : null);
  const sendScore = useRef(scores.send);
  sendScore.current = scores.send;
  // A game whose code uses net_ functions asks for a room before it starts (published games only, for now).
  const multi = !!id && !!pkg && usesNet(pkg.project);
  // A one-against-one game (its rooms hold two) gets "Find me a match" in its lobby.
  const matchable = multi && pkg?.project.settings.netPlayers === 2;
  const net = useRef<NetSession | null>(null);
  /** Sends the game's saves to the player's account (cloudSave.ts); none for an exported game. */
  const cloud = useRef<CloudSaver | null>(null);
  /** Raids with other players' kingdoms (raids.ts), for a published game whose code uses raid_. */
  const raids = useRef<RaidLink | null>(null);
  const [joined, setJoined] = useState<Joined | null>(null);
  const [alone, setAlone] = useState(false);
  const [here, setHere] = useState(1);
  const [ping, setPing] = useState(0);
  const [netGone, setNetGone] = useState<string | null>(null);
  useEffect(() => () => net.current?.stop(), []);

  // Python starts loading at once, alongside the game's files.
  useEffect(() => {
    // The engine itself failing (Pixi, WebGL — not the game's Python) comes
    // as an output line and then "crashed" with no error. The player once
    // dropped both, and a game that couldn't start was a black screen.
    let failure = "";
    const h = new GameHost({
      state: (s) =>
        setPhase((p) =>
          s === "running" ? { kind: "playing" } : s === "crashed" && p.kind !== "crashed" ? { kind: "failed", message: failure || "The game couldn't start in this browser." } : p,
        ),
      output: (lines) => {
        for (const l of lines) if (l.kind === "err") failure = l.text;
      },
      error: (error) => setPhase({ kind: "crashed", error }),
      stats: () => undefined,
      ready: setPythonReady,
      score: (n, board) => sendScore.current(n, board),
      saved: (data, at) => cloud.current?.saved(data, at),
      net: (o) => net.current?.out(o),
      raid: (o) => raids.current?.handle(o),
      held: (on) => net.current?.hold(on),
    });
    host.current = h;
    (window as unknown as Record<string, unknown>).__gameide = { host: h };
    h.container = stage.current;
    return () => {
      cloud.current?.stop();
      raids.current?.stop();
      h.dispose();
    };
  }, []);

  useEffect(() => {
    (id ? loadPublished(id) : loadExported().then((pkg) => ({ info: null, pkg })))
      .then(({ info, pkg: p }) => {
        setInfo(info);
        setPkg(p);
        // A published game by the title it was published under; an exported one by its project's name.
        document.title = info ? `${info.title} — GameIDE` : p.project.name;
        setPhase({ kind: "ready" });
      })
      .catch((e: Error) => setPhase({ kind: "failed", message: e.message, ...(e instanceof PlayError ? { status: e.status } : {}) }));
  }, [id]);

  const start = () => void begin();
  const begin = async () => {
    if (!pkg || !host.current) return;
    // A published game's save is kept in the player's account too, when they're
    // signed in (cloudSave.ts): the newer copy is played, and new saves go up.
    if (id) {
      setPhase({ kind: "playing" });
      await settle(id, `play:${id}`);
      cloud.current?.stop();
      cloud.current = new CloudSaver(id, (text) => console.warn(text));
    }
    const { def: built } = buildGame(pkg.project, pkg.assets);
    // In a room, the game starts knowing who it is there (net_room, net_me).
    const def = net.current ? { ...built, net: net.current.forGame } : built;
    // Saves are per game, kept apart from the same game in the editor.
    if (isPhone() && !autostart) {
      setPhone(true);
      host.current.fillScreen = true;
      void goLandscape();
    }
    void host.current.play(def, id ? `play:${id}` : `export:${pkg.project.id}`);
    if (id && usesRaids(pkg.project)) {
      raids.current?.stop();
      const h = host.current;
      raids.current = new RaidLink(id, (news) => h.raidArrive(news));
      raids.current.start();
    }
    setPhase({ kind: "playing" });
    if (id) void fetch(`/api/play/${encodeURIComponent(id)}/played`, { method: "POST" }).catch(() => undefined);
  };

  // ?autostart (the Steam build's desktop app): no Play button. A web page
  // must wait for a click before it may make sound; the desktop app is
  // allowed sound from the start, so the game simply begins.
  const autostart = new URLSearchParams(location.search).has("autostart");
  const leavePhone = () => {
    leaveLandscape();
    setPhone(false);
    if (host.current) host.current.fillScreen = false;
  };
  useEffect(() => {
    document.body.classList.toggle("phone-play", phone);
  }, [phone]);
  useEffect(() => {
    if (autostart && pythonReady && phase.kind === "ready") start();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autostart, pythonReady, phase.kind]);

  const title = info?.title ?? pkg?.project.name ?? "";
  const onJoined = (j: Joined) => {
    if (!host.current) return;
    net.current?.stop();
    net.current = new NetSession(j, host.current, (n, ms) => (setHere(n), setPing(ms)), setNetGone);
    (window as unknown as { __gameide: Record<string, unknown> }).__gameide.net = net.current;
    setJoined(j);
    setNetGone(null);
    start();
  };
  const lobby = multi && !joined && !alone;
  return (
    <div className={`player-page${info ? " published" : ""}${hasBoards ? " has-boards" : ""}${phone ? " phone" : ""}`} data-testid="player-page">
      {info && <PublishedHeader info={info} setInfo={setInfo} host={host.current} />}
      {joined && <NetBar joined={joined} here={here} ping={ping} gone={netGone} />}
      <div className={`player-middle${hasBoards ? " with-boards" : ""}`}>
      {hasBoards && <Scoreboard side="left" board={scores.board} show={scores.show} />}
      <div className="player-stage" ref={stage} data-testid="player-stage">
        {phone && (
          <>
            <button className="phone-leave" onClick={leavePhone} aria-label="Leave full screen" data-testid="phone-leave">
              ✕
            </button>
            <div className="phone-turn" data-testid="phone-turn">
              <span className="phone-turn-icon">⟲</span>
              Turn your phone sideways
            </div>
          </>
        )}
        {info?.showcase && phase.kind === "playing" && host.current && (
          <Suspense fallback={null}>
            <PythonCheck slug={info.id} host={host.current} />
          </Suspense>
        )}
        {phase.kind !== "playing" && (
          <div className="player-overlay">
            {phase.kind === "loading" && <p>Loading…</p>}
            {phase.kind === "ready" && lobby && (
              <NetLobby
                slug={id!}
                title={title}
                signedIn={!!info?.signedIn}
                matchable={matchable}
                ready={pythonReady}
                onJoined={onJoined}
                onAlone={() => {
                  setAlone(true);
                  start();
                }}
              />
            )}
            {phase.kind === "ready" && !lobby && (
              <button className="btn primary player-start" onClick={start} disabled={!pythonReady} data-testid="player-start">
                {pythonReady ? `▶ Play ${title}` : "Getting Python ready…"}
              </button>
            )}
            {phase.kind === "failed" && (
              <div className="player-message" role="alert">
                <p>{phase.message}</p>
                {phase.status === 401 && (
                  <a className="btn" href={`/login?next=${encodeURIComponent(location.pathname)}`}>
                    Sign in to play it
                  </a>
                )}
              </div>
            )}
            {phase.kind === "crashed" && (
              <div className="player-message" role="alert" data-testid="player-error">
                <p>The game stopped with an error{phase.error.object ? ` in ${phase.error.object}` : ""}:</p>
                <pre>{phase.error.message}</pre>
                <button className="btn" onClick={start}>
                  Start again
                </button>
              </div>
            )}
          </div>
        )}
      </div>
      {hasBoards && <Scoreboard side="right" board={scores.board} />}
      </div>
      {info && (
        <footer className="player-about">
          {info.description && <p className="player-description">{info.description}</p>}
          {info.remixOf && (
            <p className="muted small">
              A remix of <a href={`/play/${info.remixOf.id}`}>{info.remixOf.title}</a> by {info.remixOf.author}.
            </p>
          )}
          <p className="muted small">
            Made with <a href="/">GameIDE</a>. <a href="/#/explore">More games</a>
          </p>
        </footer>
      )}
    </div>
  );
}

function PublishedHeader({ info, setInfo, host }: { info: PublishedInfo; setInfo: (i: PublishedInfo) => void; host: GameHost | null }) {
  const [note, setNote] = useState<string | null>(null);
  const install = useInstallPrompt();
  const like = async () => {
    const r = await post<{ liked: boolean; likes: number }>(`/api/play/${info.id}/like`, {});
    if (r.ok) setInfo({ ...info, liked: r.data.liked, likes: r.data.likes });
  };
  const remix = async () => {
    const r = await post<{ slug: string }>(`/api/play/${info.id}/remix`, {});
    if (r.ok) location.href = `/#/p/${r.data.slug}`;
    else setNote(r.error);
  };
  const report = async () => {
    const reason = prompt("What's wrong with this game? Your teacher and the site's admin will see this.");
    if (!reason?.trim()) return;
    const r = await post(`/api/play/${info.id}/report`, { reason });
    setNote(r.ok ? "Thanks — it has been reported." : r.error);
  };
  return (
    <header className="player-head">
      <div>
        <h1 data-testid="player-title">{info.title}</h1>
        <span className="muted">
          by {info.author} · <span data-testid="player-plays">{info.plays}</span> plays
        </span>
      </div>
      <span className="spacer" />
      {note && <span className="muted small" role="status">{note}</span>}
      <button
        className={`btn small${info.liked ? " on" : ""}`}
        onClick={() => void like()}
        disabled={!info.signedIn}
        title={info.signedIn ? "Like this game" : "Sign in to like games"}
        data-testid="player-like"
      >
        ♥ {info.likes}
      </button>
      {info.allowRemix && (
        <button className="btn small" onClick={() => void remix()} disabled={!info.signedIn} title={info.signedIn ? "Copy this game into your account, to change it" : "Sign in to remix"} data-testid="player-remix">
          Remix
        </button>
      )}
      {install && (
        <button className="btn small" onClick={install} title="Install it as an app, with its own window and icon (it still needs the internet to start)" data-testid="player-install">
          Install
        </button>
      )}
      <button className="btn small" onClick={() => host?.fullscreen()} title="Full screen (Esc to leave)">
        ⛶
      </button>
      <button className="btn small" onClick={() => void report()} disabled={!info.signedIn} title={info.signedIn ? "Report a problem with this game" : "Sign in to report a game"} data-testid="player-report">
        Report
      </button>
    </header>
  );
}

/** The browser's "install this app" offer, when it has one (Chrome, Edge). */
function useInstallPrompt(): (() => void) | null {
  const [event, setEvent] = useState<(Event & { prompt: () => Promise<void> }) | null>(null);
  useEffect(() => {
    const on = (e: Event) => {
      e.preventDefault();
      setEvent(e as Event & { prompt: () => Promise<void> });
    };
    window.addEventListener("beforeinstallprompt", on);
    return () => window.removeEventListener("beforeinstallprompt", on);
  }, []);
  return event ? () => void event.prompt().then(() => setEvent(null)) : null;
}
