/**
 * The smaller editors: a sprite's origin and preview, a room's settings and
 * instance list, a script, the game's settings, and the starter sprite
 * picker. Sprite import and slicing (Phase 4) and the drag-and-drop room
 * editor (Phase 5) replace parts of these.
 */
import { Suspense, useEffect, useRef, useState } from "react";
import { emptyBlocks } from "../blocks/blockState";
import { find, type ScriptResource } from "../store/project";
import { STARTER_SPRITES } from "../store/starterArt";
import { CodeEditor } from "./code/CodeEditor";
import { MAX_DRAW_SIDE } from "./sprites/SpriteEditor";
import { readSave, saveKey } from "./gameHost";
import { blockNamesFor, BlocksEditor, confirmToPython, isBlocks, ModeTabs, projectNames, toBlocks, toPython } from "./codeMode";
import { useProjectApi } from "./useProject";

export function SpritePicker({
  onPick,
  onDraw,
  onImport,
  onLibrary,
  onClose,
}: {
  onPick: (key: string) => void;
  onDraw: (width: number, height: number, name: string) => void;
  onImport: () => void;
  onLibrary: () => void;
  onClose: () => void;
}) {
  const [thumbs, setThumbs] = useState<Record<string, string>>({});
  const [w, setW] = useState(32);
  const [h, setH] = useState(32);
  const [name, setName] = useState("drawing");
  const side = (v: number) => Math.max(1, Math.min(MAX_DRAW_SIDE, Math.round(v) || 1));
  useEffect(() => {
    const out: Record<string, string> = {};
    for (const s of STARTER_SPRITES) {
      const c = document.createElement("canvas");
      c.width = s.width;
      c.height = s.height;
      s.paint(c.getContext("2d") as unknown as OffscreenCanvasRenderingContext2D, 0);
      out[s.key] = c.toDataURL();
    }
    setThumbs(out);
  }, []);
  return (
    <div className="modal-back" onPointerDown={onClose}>
      <div className="modal" role="dialog" aria-label="Add a sprite" onPointerDown={(e) => e.stopPropagation()}>
        <h3>Add a sprite</h3>
        <div className="import-own draw-own" data-tutorial="draw-sprite">
          <b>Draw your own</b>
          <span className="muted small">A clear picture to draw on, this many pixels across and down. Small is easier: 16 or 32 is plenty for a character.</span>
          <label className="num">
            Name
            <input value={name} onChange={(e) => setName(e.target.value)} aria-label="New sprite's name" data-testid="draw-name" />
          </label>
          <div className="row">
            {[16, 32, 64].map((n) => (
              <button key={n} className={`btn small ${w === n && h === n ? "on" : ""}`} onClick={() => (setW(n), setH(n))}>
                {n} × {n}
              </button>
            ))}
            <label className="num">
              <input type="number" min={1} max={MAX_DRAW_SIDE} value={w} onChange={(e) => setW(side(Number(e.target.value)))} aria-label="Width" data-testid="draw-width" />
            </label>
            ×
            <label className="num">
              <input type="number" min={1} max={MAX_DRAW_SIDE} value={h} onChange={(e) => setH(side(Number(e.target.value)))} aria-label="Height" data-testid="draw-height" />
            </label>
            <button className="btn go" onClick={() => onDraw(w, h, name)} data-testid="draw-new">
              Start drawing
            </button>
          </div>
        </div>
        <button className="import-own" onClick={onImport} data-testid="import-picture" data-tutorial="import-picture">
          <b>Import your own picture…</b>
          <span className="muted small">PNG, JPG or GIF — one picture, a sprite sheet, or an animated GIF. You can also drop a picture anywhere in the editor, or paste one.</span>
        </button>
        <button className="import-own" onClick={onLibrary} data-testid="open-library" data-tutorial="open-library">
          <b>Free art library…</b>
          <span className="muted small">Characters, tiles and ships by Kenney, free for any game (public domain), and the showcase games' art made with Google Gemini (please credit it). Sprites, or whole tilesets.</span>
        </button>
        <p className="muted small">Or start with one of these:</p>
        <div className="sprite-grid">
          {STARTER_SPRITES.map((s) => (
            <button key={s.key} className="sprite-card" onClick={() => onPick(s.key)} data-testid={`starter-${s.key}`}>
              {thumbs[s.key] && <img src={thumbs[s.key]} alt="" />}
              <span>{s.name}</span>
            </button>
          ))}
        </div>
        <div className="modal-foot">
          <button className="btn" onClick={onClose}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}

export function ScriptEditor({ scriptId, focus }: { scriptId: string; focus: { line: number; nonce: number } | null }) {
  const { project, mutate } = useProjectApi();
  const projectRef = useRef(project);
  projectRef.current = project;
  const script = find(project, "scripts", scriptId);
  if (!script) return <div className="empty-pane">This script was deleted.</div>;
  // Code, typed or blocks: out of the project's undo, like typing (history.ts).
  const edit = (recipe: (s: ScriptResource) => void) => mutate((p) => recipe(find(p, "scripts", scriptId)!), { history: "skip" });
  return (
    <div className="script-editor">
      <ModeTabs
        holder={script}
        testPrefix="script"
        onBlocks={() => edit((s) => toBlocks(s, "script"))}
        onPython={() => confirmToPython(script, `the script ${script.name}`) && edit(toPython)}
      />
      {isBlocks(script) ? (
        <Suspense fallback={<div className="empty-pane">Loading blocks…</div>}>
          <BlocksEditor
            key={script.id}
            eventId={script.id}
            kind="script"
            signature=""
            state={script.blocks ?? emptyBlocks("script")}
            code={script.code}
            onChange={(blocks, code) =>
              edit((s) => {
                s.blocks = blocks;
                s.code = code;
              })
            }
            names={() => blockNamesFor(projectRef.current, scriptId)}
            onConvert={() => confirmToPython(script, `the script ${script.name}`) && edit(toPython)}
            errorLine={focus}
          />
        </Suspense>
      ) : (
        <>
          <div className="signature">Functions and values here can be used by every object. Scripts run in order, before any object.</div>
          <CodeEditor
            docKey={script.id}
            value={script.code}
            onChange={(code) => edit((s) => void (s.code = code))}
            names={() => projectNames(project)}
            errorLine={focus}
            testId="script-code"
          />
        </>
      )}
    </div>
  );
}

export function SettingsEditor() {
  const { project, mutate } = useProjectApi();
  return (
    <div className="settings-editor pad">
      <label className="field">
        Game name
        <input value={project.name} onChange={(e) => mutate((p) => void (p.name = e.target.value), { label: "rename the game" })} />
      </label>
      <label className="field">
        Steps per second
        <input
          type="number"
          min={1}
          max={240}
          value={project.settings.stepsPerSecond}
          onChange={(e) => mutate((p) => void (p.settings.stepsPerSecond = Math.min(240, Math.max(1, Number(e.target.value) || 60))), { label: "change steps per second" })}
        />
        <span className="muted small">How many times a second Step runs. 60 is usual; speeds are in pixels per step.</span>
      </label>
      <label className="check field">
        <input
          type="checkbox"
          checked={project.settings.pixelScaling !== false}
          onChange={(e) => mutate((p) => void (p.settings.pixelScaling = e.target.checked))}
          data-testid="pixel-scaling"
        />
        Crisp pixel scaling
        <span className="muted small">
          Grow the game window only by whole steps (2×, 3×…), so every pixel stays square. Turn off to fill the space exactly, and smoothly: for painted pictures and photos.
        </span>
      </label>
      <label className="check field">
        <input
          type="checkbox"
          checked={!!project.settings.scoreboard?.lowest}
          onChange={(e) => mutate((p) => void (p.settings.scoreboard = { ...p.settings.scoreboard, lowest: e.target.checked }), { label: "scoreboard lowest" })}
          data-testid="score-lowest"
        />
        Lowest score wins
        <span className="muted small">For games that call high_score(): golf strokes, fastest times. Takes effect when the game is published again.</span>
      </label>
      <label className="field">
        What the score counts
        <input
          value={project.settings.scoreboard?.unit ?? ""}
          maxLength={20}
          placeholder="points"
          onChange={(e) => mutate((p) => void (p.settings.scoreboard = { ...p.settings.scoreboard, unit: e.target.value }), { label: "scoreboard unit" })}
          data-testid="score-unit"
        />
        <span className="muted small">Shown over the board beside your game. Type "time" and high_score(seconds) shows as a clock.</span>
      </label>
      <label className="field">
        Other boards
        <input
          value={(project.settings.scoreboard?.boards ?? []).map((b) => b.name).join(", ")}
          maxLength={120}
          placeholder="Unlimited, Speed run"
          onChange={(e) =>
            mutate(
              (p) =>
                void (p.settings.scoreboard = {
                  ...p.settings.scoreboard,
                  boards: e.target.value.split(",").map((n) => ({ name: n.trimStart().slice(0, 24) })).filter((b, i, all) => b.name || i === all.length - 1),
                }),
              { label: "scoreboard boards" },
            )
          }
          data-testid="score-boards"
        />
        <span className="muted small">
          Names of more boards, by commas: high_score(score, "Unlimited") puts a score on that one. Each ranks the way above. Takes effect when the game is published again.
        </span>
      </label>
      <SavedData gameId={project.id} />
    </div>
  );
}

/**
 * What this game has saved in this browser (save_set), with a way to wipe
 * it — testing "first time playing" otherwise means digging in the
 * browser's settings.
 */
function SavedData({ gameId }: { gameId: string }) {
  const [data, setData] = useState(() => readSave(gameId));
  const keys = Object.keys(data);
  return (
    <div className="field" data-testid="saved-data">
      Saved data
      <span className="muted small">
        {keys.length
          ? `In this browser, the game has saved: ${keys.slice(0, 8).join(", ")}${keys.length > 8 ? "…" : ""}.`
          : "Nothing saved yet. save_set() keeps values here between plays."}
      </span>
      {keys.length > 0 && (
        <button
          className="btn small"
          onClick={() => {
            if (!confirm("Forget everything this game has saved in this browser?")) return;
            try {
              localStorage.removeItem(saveKey(gameId));
            } catch {
              /* nothing was stored, or storage is blocked */
            }
            setData({});
          }}
          data-testid="clear-save"
        >
          Clear saved data
        </button>
      )}
    </div>
  );
}
