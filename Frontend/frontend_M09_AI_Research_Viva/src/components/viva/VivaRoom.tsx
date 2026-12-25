/**
 * Screen 5 — the viva room (`RoomBar`, `MaterialPane`, `EstimateWorkings`,
 * `Dock`; ui §5; spec §7, FR-9.6).
 *
 * One question at a time, with somewhere to work. Research interviews are
 * spoken and worked: the student talks through a derivation while writing it,
 * so the two sit side by side and neither hides the other. The working is read
 * with the speech, so a right number said aloud and a wrong one written down
 * is caught. No app chrome: the room takes the whole window.
 *
 * States: the interviewer speaking (the mic shut until they finish); a hint
 * used (one per question, shown under it, noted in the report); paused (the
 * pane dims, the clock stops, one line with Resume); the connection lost
 * ("Reconnecting…" in the room bar, nothing already said is lost).
 *
 * Keys (listed under Help): Space for the mic, Enter to show the working,
 * Ctrl+Enter for "I'm done with this one".
 */

import { useCallback, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { Icon, InterviewerPhoto, isOffline } from "@ai/core";

import { useRoom, useRoomAction } from "../../api";
import { clock } from "../../lib/format";
import { paths } from "../../lib/paths";
import { useInterviewer } from "../../lib/useInterviewer";
import { useSpokenAnswer } from "../../lib/useSpokenAnswer";
import { FIELD, Pill, Rich, Tabs, pillClass } from "../../ui/kit";
import { Levels } from "../../ui/meters";
import type { RoomState, WorkingLine } from "../../types";

type PaneTab = "working" | "paper" | "project";

export function VivaRoom() {
  const { sessionId = "" } = useParams();
  const room = useRoom(sessionId);

  if (room.isPending) {
    return (
      <div className="fixed inset-x-0 bottom-0 top-[var(--shell-room-top,0px)] grid place-items-center bg-canvas">
        <p role="status" className="text-sm text-ink-faint">
          Opening the room…
        </p>
      </div>
    );
  }
  if (room.isError) {
    return (
      <div className="fixed inset-x-0 bottom-0 top-[var(--shell-room-top,0px)] grid place-items-center bg-canvas px-6">
        <div className="max-w-[34rem] text-center">
          <p className="text-[17px] text-ink">This viva can't be opened.</p>
          <p className="mt-2 text-[14px] text-ink-soft">It may have been someone else's, or the service isn't answering.</p>
          <Link to={paths.home} className={`${pillClass("line", "md")} mt-5`}>
            Back to the AI research viva
          </Link>
        </div>
      </div>
    );
  }
  return <Room state={room.data} />;
}

function Room({ state }: { state: RoomState }) {
  const navigate = useNavigate();
  const action = useRoomAction(state.id);
  const q = state.question;
  const live = state.status === "live";
  const paused = state.status === "paused";

  useEffect(() => {
    if (state.status === "ended") navigate(paths.report(state.id), { replace: true });
  }, [state.status, state.id, navigate]);

  // ── The clock: counted here, corrected by every answer from the server ──
  const [left, setLeft] = useState(state.seconds_left);
  useEffect(() => setLeft(state.seconds_left), [state.seconds_left, q.id, state.status]);
  useEffect(() => {
    if (!live) return;
    const timer = window.setInterval(() => setLeft((s) => Math.max(0, s - 1)), 1000);
    return () => window.clearInterval(timer);
  }, [live]);
  const timeUp = useRef(false);
  useEffect(() => {
    if (left === 0 && live && !timeUp.current) {
      timeUp.current = true;
      action.mutate({ kind: "end" });
    }
  }, [left, live, action]);

  // ── The interviewer, and the student's answer ──────────────────────────
  const interviewer = useInterviewer(state.interviewer, { key: q.id, text: q.text });
  const [typing, setTyping] = useState(false);
  const [micOn, setMicOn] = useState(true);
  const [typed, setTyped] = useState("");
  const [note, setNote] = useState<string | null>(null);

  const sendAnswer = (text: string, durationMs: number, spoken: boolean) => {
    if (!text.trim() && !state.working.length) {
      setNote("I didn't catch that. Say it again, or type it.");
      spoken && answer.reset();
      return;
    }
    setNote(null);
    action.mutate({ kind: "answer", body: { text: text.trim() || state.working.at(-1)?.text || "", spoken, duration_ms: durationMs, question_turn_id: state.question.id } }, { onSuccess: () => setTyped("") });
  };

  const answer = useSpokenAnswer({
    on: !typing && micOn && live && !interviewer.speaking && !action.isPending,
    turnKey: q.id,
    context: () => q.ask ?? q.text,
    playing: interviewer.playing,
    onAnswer: (text, ms) => sendAnswer(text, ms, true),
  });
  const voiceDown = answer.available === false;
  const byTyping = typing || voiceDown;

  const done = useCallback(() => {
    if (!live || action.isPending) return;
    if (byTyping) sendAnswer(typed, 0, false);
    else if (answer.startedAt === null) sendAnswer("", 0, true);
    else answer.finish();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [live, action.isPending, byTyping, typed, answer]);

  // ── The pane ───────────────────────────────────────────────────────────
  const defaultTab: PaneTab = q.kind === "paper" ? "paper" : state.round.key === "P" ? "project" : "working";
  const [tab, setTab] = useState<PaneTab>(defaultTab);
  useEffect(() => setTab(defaultTab), [q.id, defaultTab]);

  // ── Keys: Space for the mic, Ctrl+Enter for "I'm done with this one" ───
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const inField = !!target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);
      if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        done();
      } else if (e.key === " " && !inField && target?.tagName !== "BUTTON") {
        e.preventDefault();
        setMicOn((on) => !on);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [done]);

  const offline = action.isError && isOffline(action.error);
  const [ending, setEnding] = useState(false);

  const status: ReactNode = paused ? (
    <span className="text-ink-soft">Paused</span>
  ) : interviewer.speaking ? (
    <span className="text-ink-soft">{state.interviewer.name.split(" ")[0]} is asking</span>
  ) : answer.finishing || action.isPending ? (
    <span className="text-ink-soft">Writing down what you said</span>
  ) : byTyping ? (
    <span className="text-ink-soft">Typing</span>
  ) : !micOn ? (
    <span className="text-ink-soft">Mic off · press Space to talk</span>
  ) : (
    <>
      <Levels level={answer.level} live={answer.speaking} />
      Listening
    </>
  );

  return (
    <div className="fixed inset-x-0 bottom-0 top-[var(--shell-room-top,0px)] z-30 flex flex-col bg-canvas">
      {/* ── RoomBar ── */}
      <header className="flex h-14 flex-none items-center gap-3.5 border-b border-line bg-surface px-7">
        <div className="flex items-center gap-2.5 text-[14.5px]">
          <Icon name="sparkles" size={16} className="text-brand" />
          <b className="font-medium text-ink">AI research viva</b>
          <span className="border-l border-line pl-2.5 leading-none text-ink-faint">{state.lab_name}</span>
        </div>
        <div className="mx-auto flex items-center gap-3.5 text-[14px] text-ink-soft">
          <span>
            {state.round.title} · question {q.number} of {q.of}
          </span>
          <span className="inline-flex gap-[5px]" role="progressbar" aria-label="Questions in this round" aria-valuemin={0} aria-valuemax={q.of} aria-valuenow={q.number}>
            {Array.from({ length: q.of }, (_, i) => (
              <i
                key={i}
                className={`block h-1 w-[26px] rounded-full ${i < q.number - 1 ? "bg-brand" : i === q.number - 1 ? "bg-brand/45" : "bg-line-strong"}`}
              />
            ))}
          </span>
        </div>
        {offline ? (
          <span role="status" className="inline-flex items-center gap-1.5 text-[14px] font-medium text-reported">
            <Icon name="refresh" size={16} />
            Reconnecting…
          </span>
        ) : (
          <span className="inline-flex items-center gap-1.5 text-[14px] text-ink-soft tabular-nums">
            <Icon name="clock" size={16} />
            {clock(left)} left
          </span>
        )}
        {ending ? (
          <span className="flex items-center gap-2">
            <span className="text-[13.5px] text-ink-soft">End now? Rounds not reached are marked so.</span>
            <Pill size="sm" variant="ghost" onClick={() => setEnding(false)}>
              Keep going
            </Pill>
            <Pill size="sm" variant="line" onClick={() => action.mutate({ kind: "end" })}>
              End
            </Pill>
          </span>
        ) : (
          <Pill size="sm" variant="line" onClick={() => setEnding(true)}>
            End
          </Pill>
        )}
      </header>

      <div className="relative grid min-h-0 flex-1 grid-cols-[minmax(0,1fr)_minmax(0,1.08fr)] max-[900px]:grid-cols-1 max-[900px]:overflow-y-auto">
        <div className={`contents ${paused ? "[&>section]:opacity-35" : ""}`}>
          {/* ── The speaker column ── */}
          <section className="flex min-h-0 flex-col overflow-y-auto border-r border-line pt-[52px] pr-14 pb-10 pl-16 max-[1200px]:px-8">
            <div className="flex items-center gap-4">
              <InterviewerPhoto persona={state.interviewer.id} name={state.interviewer.name} size={72} speaking={interviewer.speaking} />
              <div>
                <b className="block text-base font-medium text-ink">{state.interviewer.name}</b>
                <small className="text-[13.5px] text-ink-faint">{state.interviewer.role} · your interviewer</small>
              </div>
            </div>
            <p aria-live="polite" className="mt-[34px] font-voice text-[27px] leading-[1.42] tracking-[-0.012em] text-pretty text-ink">
              “<Question text={q.text} ask={q.ask} />”
            </p>
            {q.hint && (
              <p className="mt-4 flex gap-2 text-[15px] leading-[1.55] text-ink-soft">
                <Icon name="help" size={16} className="mt-[3px] flex-none" />
                <span>
                  <span className="text-ink-faint">Hint: </span>
                  {q.hint}
                </span>
              </p>
            )}

            <div className="mt-auto pt-8">
              <div className="flex items-center gap-2.5 text-[13.5px] font-medium text-brand">{status}</div>
              {byTyping ? (
                <div className="mt-2.5">
                  {voiceDown && answer.unavailableReason && <p className="mb-2 text-[13.5px] text-ink-soft">{answer.unavailableReason}</p>}
                  <label htmlFor="room-answer" className="sr-only">
                    Your answer
                  </label>
                  <textarea
                    id="room-answer"
                    rows={4}
                    value={typed}
                    disabled={!live}
                    onChange={(e) => setTyped(e.target.value)}
                    placeholder="Your answer. Ctrl+Enter when you're done with this one."
                    className={`${FIELD} max-w-[34rem] resize-y py-3 text-[16px] leading-[1.6]`}
                  />
                </div>
              ) : (
                (answer.said || answer.heard) && (
                  <p className="mt-2.5 max-w-[34rem] text-[17px] leading-[1.6] text-ink-soft">
                    “{answer.said}
                    {answer.heard && <span className="text-ink-faint">{answer.said ? " " : ""}{answer.heard}</span>}…”
                  </p>
                )
              )}
              {(note || (action.isError && !offline)) && (
                <p role="alert" className="mt-2 text-[14px] text-reported">
                  {note ?? "That didn't reach the server. Try again."}
                </p>
              )}
            </div>
          </section>

          {/* ── MaterialPane ── */}
          <section className="flex min-h-0 flex-col overflow-y-auto bg-surface px-10 pt-7 pb-8">
            <Tabs<PaneTab>
              label="Material"
              value={tab}
              onChange={setTab}
              className="[&>button]:pt-1.5"
              items={[
                { value: "working", label: "Working" },
                { value: "paper", label: "Paper", disabled: !state.paper },
                { value: "project", label: "Your project", disabled: !state.project },
              ]}
            />
            <div className="mt-[22px] flex flex-1 flex-col">
              {tab === "working" && (
                <EstimateWorkings
                  key={q.id}
                  lines={state.working}
                  disabled={!live || action.isPending}
                  onShow={(lines) => action.mutate({ kind: "working", lines })}
                />
              )}
              {tab === "paper" && state.paper && (
                <article className="max-w-[40rem]">
                  <h2 className="text-[19px] leading-[1.35] font-[450] text-ink">{state.paper.title}</h2>
                  <p className="mt-1 text-xs text-ink-faint">{state.paper.authors}</p>
                  <h3 className="mt-5 text-xs text-ink-faint">Abstract</h3>
                  <p className="mt-1 text-[15px] leading-[1.65] text-ink">{state.paper.abstract}</p>
                  {state.paper.figure && <p className="mt-4 border-l-2 border-line pl-3 text-[14px] text-ink-soft">{state.paper.figure}</p>}
                  <a href={state.paper.url} target="_blank" rel="noopener noreferrer" className="mt-4 inline-flex items-center gap-1 text-[14px] text-brand underline underline-offset-[0.28em]">
                    <Icon name="externalLink" size={14} />
                    The paper on arXiv
                  </a>
                </article>
              )}
              {tab === "project" && state.project && (
                <article className="max-w-[40rem]">
                  <h2 className="text-[19px] leading-[1.35] font-[450] text-ink">{state.project.title}</h2>
                  <p className="mt-2 text-[15px] leading-[1.65] text-ink-soft">{state.project.entry}</p>
                  <h3 className="mt-5 text-xs text-ink-faint">Files the interviewer may cite</h3>
                  <ul className="mt-2 list-none border-t border-line p-0">
                    {state.project.files.map((f) => (
                      <li key={f.path} className="grid grid-cols-[minmax(0,14rem)_minmax(0,1fr)] gap-4 border-b border-line py-2.5 text-[14px]">
                        <code className="font-mono text-[13.5px] text-ink">{f.path}</code>
                        <span className="text-ink-soft">{f.note}</span>
                      </li>
                    ))}
                  </ul>
                </article>
              )}
            </div>
          </section>
        </div>

        {paused && (
          <div className="absolute inset-0 grid place-items-center">
            <div className="flex items-center gap-4 rounded-full border border-line bg-surface px-6 py-3 shadow-[var(--shadow-card)]">
              <span className="text-[16px] text-ink tabular-nums">Paused · {clock(left)} left</span>
              <Pill variant="main" size="sm" onClick={() => action.mutate({ kind: "resume" })}>
                Resume
              </Pill>
            </div>
          </div>
        )}
      </div>

      {/* ── Dock ── */}
      <footer className="flex h-[76px] flex-none items-center gap-2.5 border-t border-line bg-surface px-7">
        {!byTyping && (
          <button
            type="button"
            onClick={() => setMicOn((on) => !on)}
            disabled={!live}
            aria-pressed={micOn}
            aria-label={micOn ? "Turn the microphone off (Space)" : "Turn the microphone on (Space)"}
            className={`grid h-12 w-12 cursor-pointer place-items-center rounded-full disabled:cursor-default disabled:opacity-55 ${
              micOn ? "bg-brand text-on-brand" : "border border-line-strong bg-surface text-ink-soft"
            }`}
          >
            <Icon name="mic" size={20} />
          </button>
        )}
        {byTyping ? (
          !voiceDown && (
            <Pill variant="ghost" icon="mic" onClick={() => setTyping(false)}>
              Speak instead
            </Pill>
          )
        ) : (
          <Pill
            variant="ghost"
            icon="keyboard"
            onClick={() => {
              setTyped((t) => t || [answer.said, answer.heard].filter(Boolean).join(" "));
              setTyping(true);
            }}
          >
            Type instead
          </Pill>
        )}
        <span className="flex-1" />
        {(q.hint || q.hint_available) && (
          <Pill variant="ghost" icon="help" disabled={!live || !!q.hint || action.isPending} onClick={() => action.mutate({ kind: "hint" })}>
            {q.hint ? "Hint used" : "Hint"}
          </Pill>
        )}
        <Pill variant="ghost" icon="clock" disabled={!live || action.isPending} onClick={() => action.mutate({ kind: "pause" })}>
          Pause
        </Pill>
        <Pill variant="main" iconAfter="arrowRight" disabled={!live || action.isPending || answer.finishing} onClick={done}>
          I'm done with this one
        </Pill>
      </footer>
    </div>
  );
}

/** The turn as spoken, with the part that is the actual question underlined. */
function Question({ text, ask }: { text: string; ask: string | null }) {
  const at = ask ? text.lastIndexOf(ask) : -1;
  if (!ask || at < 0 || ask.length === text.length) return <>{text}</>;
  return (
    <>
      {text.slice(0, at)}
      <span className="shadow-[inset_0_-2px_0_var(--color-brand-line)]">{ask}</span>
      {text.slice(at + ask.length)}
    </>
  );
}

/**
 * Numbered lines in monospace. Enter (or "Show the interviewer") sends every
 * line; what the system checked comes back appended in brand (FR-9.6: verify,
 * then score). Plain text by default, with ^ and _; LaTeX when switched.
 */
function EstimateWorkings({
  lines,
  disabled,
  onShow,
}: {
  lines: WorkingLine[];
  disabled: boolean;
  onShow: (lines: string[]) => void;
}) {
  const [draft, setDraft] = useState("");
  const [latex, setLatex] = useState(false);
  const sent = lines.map((l) => (l.note ? `${l.text} ${l.note}` : l.text));

  const show = () => {
    const line = draft.trim();
    const next = line ? [...sent, latex ? `$${line}$` : line] : sent;
    if (!next.length) return;
    onShow(next);
    setDraft("");
  };

  return (
    <>
      {lines.length === 0 ? (
        <p className="text-[14px] text-ink-faint">Nothing written yet. Working here is optional, and it is read with what you say.</p>
      ) : (
        <ol className="m-0 list-none p-0">
          {lines.map((line, i) => (
            <li key={i} className="grid grid-cols-[28px_minmax(0,1fr)] border-b border-dashed border-line py-[9px]">
              <span className="pt-1 text-[12.5px] text-ink-faint tabular-nums">{i + 1}</span>
              <span className="font-mono text-[16px] leading-[1.9] text-ink">
                <Rich text={line.text} />
                {line.checked && <span className="text-brand"> {line.checked}</span>}
                {line.note && <span className="text-ink-faint"> {line.note}</span>}
              </span>
            </li>
          ))}
        </ol>
      )}
      <div className="mt-auto grid grid-cols-[minmax(0,1fr)_auto] gap-2.5 pt-[22px]">
        <label htmlFor="working-line" className="sr-only">
          Add a line of working
        </label>
        <input
          id="working-line"
          value={draft}
          disabled={disabled}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.ctrlKey && !e.metaKey) {
              e.preventDefault();
              show();
            }
          }}
          placeholder={latex ? "A line of LaTeX: 2 \\times 32 \\times 8 \\times 128 \\times 2\\,\\mathrm{B}" : "Add a line… numbers and units are fine (“4 GiB”, “4096 MB”)"}
          className={`${FIELD} h-12 font-mono text-[15px] placeholder:font-sans`}
        />
        <Pill variant="line" className="h-12" disabled={disabled || (!draft.trim() && !lines.length)} onClick={show}>
          Show the interviewer
        </Pill>
      </div>
      <p className="mt-2 text-[12.5px] text-ink-faint">
        {latex ? "LaTeX: each line is sent as written, between $ signs. " : "Type plain text, or "}
        <button type="button" onClick={() => setLatex((l) => !l)} className="cursor-pointer text-brand underline underline-offset-[0.28em]">
          {latex ? "back to plain text" : "switch to LaTeX"}
        </button>
        {latex ? "." : ". ^ and _ work."} Your working is read along with what you say.
      </p>
    </>
  );
}
