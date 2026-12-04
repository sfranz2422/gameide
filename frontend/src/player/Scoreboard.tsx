/**
 * The school's high scores, either side of a published game: first names and
 * scores from the viewer's own school (publishing.py decides who that is). The
 * left board is the top ten; the right is the viewer's best and the next ten.
 * A game only has boards if its code calls high_score().
 */
import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../store/api";
import type { Project } from "../store/project";

export interface Board {
  signedIn: boolean;
  school: boolean;
  scores: { name: string; score: number; me: boolean }[];
  mine: { score: number; rank: number } | null;
  /** From the published game's settings. */
  lowest: boolean;
  unit: string;
  /** Which board this is ("" the game's own), and all the game's boards, for the tabs. */
  board?: string;
  boards?: { name: string; label: string }[];
  /** XP the last score just earned (showcase games: a new best, a place at school), shown a moment. */
  earned?: number;
}

/** A score as the board shows it: "time" scores are kept in hundredths of a second. */
export function showScore(score: number, unit: string) {
  if (unit !== "time") return score.toLocaleString();
  const seconds = Math.floor(score / 100);
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}.${String(score % 100).padStart(2, "0")}`;
}

/** Does this game ever call high_score()? Reads the whole project, so blocks and sheets count. */
export const usesScores = (project: Project) => JSON.stringify(project).includes("high_score(");

/** Other students' scores arrive this often while the page is open. */
const REFRESH_MS = 60_000;
/** A game can raise its score every step: the server hears at most this often. */
const SEND_MS = 2_000;
/** How long "+40 XP" stays on the board after a score earns it. */
const EARNED_MS = 6_000;

/**
 * A game's boards: the one shown (`shown`, "" the game's own; a game with more than one,
 * high_score(n, "Unlimited"), switches with tabs, and to whichever board it just scored on),
 * and `send`, which holds each board's score SEND_MS and sends the best.
 */
export function useScores(slug: string | null) {
  const [board, setBoard] = useState<Board | null>(null);
  const [shown, setShown] = useState("");
  const [earned, setEarned] = useState(0);
  const waiting = useRef(new Map<string, number>());
  const rules = useRef({ lowest: false });
  rules.current.lowest = board?.lowest ?? false;
  const timers = useRef(new Map<string, number>());
  const shownRef = useRef(shown);
  shownRef.current = shown;

  const load = useCallback(async () => {
    if (!slug) return;
    const which = shownRef.current;
    try {
      const got = await api<Board>(`/api/play/${encodeURIComponent(slug)}/scores${which ? `?board=${encodeURIComponent(which)}` : ""}`);
      if (shownRef.current === which) setBoard(got);
    } catch {
      /* the boards are extra: a game still plays without them */
    }
  }, [slug]);

  useEffect(() => {
    void load();
  }, [load, shown]);
  useEffect(() => {
    const every = window.setInterval(() => document.visibilityState === "visible" && void load(), REFRESH_MS);
    const all = timers.current;
    return () => {
      clearInterval(every);
      for (const t of all.values()) clearTimeout(t);
    };
  }, [load]);

  const send = useCallback(
    (score: number, which = "") => {
      if (!slug) return;
      // Two scores for one board inside one wait: keep the better, as the game may send a worse one after.
      const lowest = rules.current.lowest;
      const held = waiting.current.get(which);
      waiting.current.set(which, held === undefined ? score : lowest ? Math.min(held, score) : Math.max(held, score));
      if (timers.current.has(which)) return;
      timers.current.set(which, window.setTimeout(() => {
        timers.current.delete(which);
        const n = waiting.current.get(which);
        waiting.current.delete(which);
        if (n === undefined) return;
        api<{ kept: boolean; xp?: number }>(`/api/play/${encodeURIComponent(slug)}/score`, { json: which ? { score: n, board: which } : { score: n } }).then((r) => {
          // A showcase game's score can earn XP (the kids' ask, 2026-11-20): say so on the board.
          if (r.xp) {
            setEarned(r.xp);
            window.setTimeout(() => setEarned(0), EARNED_MS);
          }
          if (shownRef.current !== which) setShown(which);   // show the board just scored on
          else void load();
        }, () => undefined);
      }, SEND_MS));
    },
    [slug, load],
  );
  return { board: board && earned ? { ...board, earned } : board, send, shown, show: setShown };
}

function Rows({ rows, first, unit }: { rows: Board["scores"]; first: number; unit: string }) {
  return (
    <ol>
      {rows.map((r, i) => (
        <li key={first + i} className={r.me ? "me" : undefined}>
          <span className="score-rank">{first + i}</span>
          <span className="score-name">{r.name}</span>
          <span>{showScore(r.score, unit)}</span>
        </li>
      ))}
    </ol>
  );
}

export function Scoreboard({ side, board, show }: { side: "left" | "right"; board: Board | null; show?: (name: string) => void }) {
  const shown = side === "left" ? board?.scores.slice(0, 10) : board?.scores.slice(10, 20);
  const boards = board?.boards ?? [];
  return (
    <aside className="score-board" data-testid={`scores-${side}`}>
      {side === "left" ? (
        <>
          <h2>School high scores</h2>
          {boards.length > 1 && (
            <div className="score-tabs" role="tablist" data-testid="score-tabs">
              {boards.map((b) => (
                <button
                  key={b.name}
                  role="tab"
                  aria-selected={b.name === (board?.board ?? "")}
                  className={b.name === (board?.board ?? "") ? "on" : undefined}
                  onClick={() => show?.(b.name)}
                  data-testid={`score-tab-${b.name || "main"}`}
                >
                  {b.label}
                </button>
              ))}
            </div>
          )}
          {board && (board.unit || board.lowest) && (
            <p className="muted small score-unit" data-testid="scores-unit">
              {board.unit === "time" ? "Time" : board.unit}
              {board.unit && board.lowest ? ", " : ""}
              {board.lowest ? "lowest wins" : ""}
            </p>
          )}
          {board && !board.signedIn && <p className="muted small">Sign in to see your school's high scores.</p>}
          {board?.signedIn && !board.school && <p className="muted small">Scores are shared within a school. Sign in with your school email to see them.</p>}
          {board?.school && shown?.length === 0 && <p className="muted small">No scores yet. Be the first!</p>}
          {shown && <Rows rows={shown} first={1} unit={board?.unit ?? ""} />}
        </>
      ) : (
        <>
          <h2>Your best</h2>
          {board?.mine ? (
            <p className="score-mine">
              {showScore(board.mine.score, board.unit)} (number {board.mine.rank})
            </p>
          ) : (
            <p className="muted small">{board?.school ? "Play to get on the board." : "Your best score shows here."}</p>
          )}
          {board?.earned ? (
            <p className="score-xp" data-testid="score-xp">
              +{board.earned} XP
            </p>
          ) : null}
          {shown && shown.length > 0 && <Rows rows={shown} first={11} unit={board?.unit ?? ""} />}
        </>
      )}
    </aside>
  );
}
