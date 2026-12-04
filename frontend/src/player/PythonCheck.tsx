/**
 * A showcase game's Python check, over the game: when the server says one is
 * due, the game is held and a question asked, in any of the notes' self-marked
 * kinds. Right, and the game goes on. Wrong, and it says why and asks another.
 * Three wrong in a row (the server counts), and they're out for a while.
 *
 * Everything that matters is decided by the server (backend/pycheck.py): when
 * one is due, whether it's right, and whether they may play. Reloading this
 * page changes none of them.
 */
import { useCallback, useEffect, useRef, useState } from "react";
import type { GameHost } from "../editor/gameHost";
import { QuestionCard, type Reply } from "../notes/NotesPane";
import { parseQuiz } from "../notes/quiz";
import { api } from "../store/api";

/** Seconds of playing the page counts up before telling the server. */
const TICK_EVERY = 5;

/** The longest a question waits for the game to say it's a fair moment, if the server doesn't say (it does: pycheck.FAIR_WAIT). */
export const QUESTION_WAIT_MS = 120_000;

interface Start { every: number; dueIn: number; locked: number; practice: boolean; strikes: number; fairWait?: number; off?: boolean }
interface Answered extends Reply { rightAnswer?: string; explain?: string; strikes?: number; strikesOut?: number; locked?: number }

type View =
  | { kind: "playing" }
  | { kind: "question"; block: string; n: number; reply: Answered | null }
  | { kind: "out"; left: number };

export default function PythonCheck({ slug, host }: { slug: string; host: GameHost }) {
  const [view, setView] = useState<View>({ kind: "playing" });
  const [note, setNote] = useState<string | null>(null);
  const [practice, setPractice] = useState(false);
  const every = useRef(300);
  const fairWait = useRef(QUESTION_WAIT_MS);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const asked = useRef(0);
  const base = `/api/play/${encodeURIComponent(slug)}/check`;

  const ask = useCallback(async () => {
    try {
      const q = await api<{ block: string }>(`${base}/next`, { json: {} });
      // Not in the middle of a jump: the game says when stopping is fair (question_ok),
      // and after the server's fairWait it's asked anyway, so no game can put it off for ever.
      await host.whenQuestionOk(fairWait.current);
      host.holdForQuestion(true);
      setView({ kind: "question", block: q.block, n: ++asked.current, reply: null });
    } catch {
      // Not quite time by the server's clock, or a bad connection: try again shortly, game held or not.
      timer.current = setTimeout(() => void ask(), 3000);
    }
  }, [base, host]);

  // Only PLAYING counts toward the next question (the teacher's choice): a second
  // counts while host.playing() (running, on show, touched in the last half
  // minute), and the server hears it every TICK_EVERY of them. It decides when
  // one's due; this asks when it says so.
  const dueLeft = useRef<number | null>(null);
  const played = useRef(0);
  const sending = useRef(false);
  const wait = useCallback((seconds: number) => {
    if (timer.current) clearTimeout(timer.current);
    dueLeft.current = seconds;
    played.current = 0;
  }, []);
  useEffect(() => {
    const beat = setInterval(() => {
      if (dueLeft.current === null || sending.current) return;
      if (host.playing()) {
        played.current++;
        dueLeft.current--;
      }
      if (played.current >= TICK_EVERY || dueLeft.current <= 0) {
        const seconds = played.current;
        played.current = 0;
        sending.current = true;
        void api<{ dueIn: number }>(`${base}/tick`, { json: { seconds } })
          .then((r) => {
            if (dueLeft.current === null) return;
            dueLeft.current = r.dueIn;
            if (r.dueIn <= 0) {
              dueLeft.current = null;
              void ask();
            }
          }, () => {
            played.current += seconds; // offline for a moment: say it next time
          })
          .finally(() => (sending.current = false));
      }
    }, 1000);
    return () => clearInterval(beat);
  }, [base, host, ask]);

  useEffect(() => {
    void api<Start>(`${base}/start`, { json: {} }).then((s) => {
      if (s.off) return; // the teacher turned questions off: nothing is counted or asked
      every.current = s.every;
      if (s.fairWait) fairWait.current = s.fairWait * 1000;
      setPractice(s.practice);
      if (s.locked) {
        host.holdForQuestion(true);
        setView({ kind: "out", left: s.locked });
      } else {
        wait(s.dueIn);
      }
    }, (e: Error) => setNote(e.message));
    return () => {
      if (timer.current) clearTimeout(timer.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Out: counts down, then the page starts afresh, and the server decides.
  useEffect(() => {
    if (view.kind !== "out") return;
    if (view.left <= 0) {
      location.reload();
      return;
    }
    const t = setTimeout(() => setView({ kind: "out", left: view.left - 1 }), 1000);
    return () => clearTimeout(t);
  }, [view]);

  if (note) return <p className="player-check-note">{note}</p>;
  if (view.kind === "playing") return null;
  if (view.kind === "out") {
    return (
      <div className="player-check" data-testid="check-out">
        <div className="player-check-card">
          <h2>Too many wrong in a row</h2>
          <p>Time to look over what you've been learning. You can play again in {view.left} seconds.</p>
          <a className="btn" href="/#/tutorials">Go to the lessons</a>
        </div>
      </div>
    );
  }
  const reply = view.reply;
  const carryOn = () => {
    host.holdForQuestion(false);
    setView({ kind: "playing" });
    wait(every.current);
  };
  return (
    <div className="player-check" data-testid="python-check">
      <div className="player-check-card">
        <h2>Python check{practice ? " (practice)" : ""}</h2>
        <p className="muted small">Answer to keep playing.</p>
        <QuestionCard
          key={view.n}
          q={parseQuiz(view.block)}
          assignment={null}
          block={view.block}
          reply={reply ?? undefined}
          practice={false}
          onAnswer={(_id: string, r: Reply) => setView({ ...view, reply: r as Answered })}
          submit={(response: string) => api<Answered>(`${base}/answer`, { json: { response } })}
        />
        {reply?.correct && (
          <div className="player-check-result right" data-testid="check-right">
            <p>That's right!</p>
            <button className="btn primary" onClick={carryOn} data-testid="check-continue">Keep playing</button>
          </div>
        )}
        {reply && !reply.correct && (
          <div className="player-check-result wrong" data-testid="check-wrong">
            <p>Not quite. The answer:</p>
            <pre data-testid="check-answer">{reply.rightAnswer}</pre>
            {reply.explain && <p data-testid="check-explain">{reply.explain}</p>}
            {!!reply.strikes && <p className="muted small">{reply.strikes} wrong in a row. {reply.strikesOut} and you're out for a while.</p>}
            {reply.locked ? (
              <button className="btn" onClick={() => setView({ kind: "out", left: reply.locked! })} data-testid="check-next">Continue</button>
            ) : (
              <button className="btn primary" onClick={() => void ask()} data-testid="check-next">Try another question</button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
