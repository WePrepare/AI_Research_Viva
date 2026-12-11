/**
 * Screen 2 — Talk about it (ui §2; spec §6.7, FR-9.12).
 *
 * Saying one card out loud, to an interviewer, once, inside two minutes. The
 * checklist sits beside the answer, not after it, so the student knows the
 * four things it is graded on before they speak.
 *
 * States, as the design lists them:
 * - waiting: "Press the mic or start talking", the mic in the panel, no timer;
 * - speaking: a live caption and a timer; at 1:00 the timer turns warn and
 *   says "finish your sentence"; at 1:30 the page stops listening;
 * - follow-up: the question changes and the caption clears, nothing else does;
 * - no microphone, or no recogniser: typed mode, which is a full mode;
 * - the interviewer speaking: the mic is shut until they finish.
 */

import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";

import { Icon, InterviewerPhoto } from "@ai/core";

import { useCard, useStartTalk, useTalk, useTalkAnswer } from "../../api";
import { KIND_LABEL, ageOf, clock } from "../../lib/format";
import { paths } from "../../lib/paths";
import { useInterviewer } from "../../lib/useInterviewer";
import { useSpokenAnswer } from "../../lib/useSpokenAnswer";
import { BackLink, FIELD, Failed, Loading, OutLink, Panel, Pill, SampleDataLine } from "../../ui/kit";
import { Levels } from "../../ui/meters";
import type { DailyCard, TalkAttempt } from "../../types";

/** The answer's length: a minute, then "finish your sentence", then stop. */
const TARGET_S = 60;
const STOP_S = 90;

export function TalkPage() {
  const { itemId = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const attemptId = params.get("a");
  const from = params.get("from");
  const card = useCard(itemId);
  const start = useStartTalk();
  const talk = useTalk(attemptId);

  // One attempt per visit: made once, then kept in the address so a reload
  // carries on with it rather than starting a second.
  const started = useRef(false);
  useEffect(() => {
    if (attemptId || started.current || !card.data || card.data.withdrawn) return;
    started.current = true;
    start.mutate(itemId, {
      onSuccess: (attempt) => {
        const next = new URLSearchParams(params);
        next.set("a", attempt.id);
        setParams(next, { replace: true });
      },
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [attemptId, card.data, itemId]);

  if (card.isPending) return <Loading label="Opening the card" />;
  if (card.isError) return <Failed what="This card can't be loaded." onRetry={() => card.refetch()} />;
  if (card.data.withdrawn) {
    return (
      <div>
        <BackLink to={paths.today()}>Today in AI</BackLink>
        <p className="mt-8 max-w-[40rem] text-ink-soft">
          This card was withdrawn on its source's request ({card.data.withdrawn.reason}), so there is nothing to talk about here.
        </p>
      </div>
    );
  }
  const attempt = talk.data ?? (start.data?.id === attemptId ? start.data : undefined);
  if (start.isError || talk.isError) {
    return <Failed what="Practice is unavailable right now." onRetry={() => (talk.isError ? talk.refetch() : start.mutate(itemId))} />;
  }
  return <Stage card={card.data} attempt={attempt ?? null} from={from} />;
}

function Stage({ card, attempt, from }: { card: DailyCard; attempt: TalkAttempt | null; from: string | null }) {
  const navigate = useNavigate();
  const answer = useTalkAnswer(attempt?.id ?? "");
  const turn = attempt?.turns[attempt.turns.length - 1] ?? null;
  const turnKey = attempt && turn ? `${attempt.id}-${attempt.turns.length}` : "none";
  const isFollowUp = turn?.kind === "follow_up";

  const interviewer = useInterviewer(attempt?.interviewer, turn ? { key: turnKey, text: turn.text } : null);

  const [mode, setMode] = useState<"voice" | "typing">("voice");
  const [armed, setArmed] = useState(true);
  const [typed, setTyped] = useState("");
  const [typingSince, setTypingSince] = useState<number | null>(null);
  const [note, setNote] = useState<string | null>(null);

  const send = (text: string, durationMs: number, spoken: boolean) => {
    if (!attempt) return;
    if (!text.trim()) {
      setNote("I didn't catch that. Say it again, or type it.");
      spokenAnswer.reset();
      return;
    }
    setNote(null);
    answer.mutate(
      { text: text.trim(), spoken, duration_ms: durationMs },
      {
        onSuccess: (next) => {
          setTyped("");
          setTypingSince(null);
          if (next.status === "done" || next.status === "scoring") {
            navigate(paths.feedback(card.item_id, next.id, from), { replace: true });
          }
        },
      },
    );
  };

  const live = !!attempt && (attempt.status === "open" || attempt.status === "follow_up");
  const spokenAnswer = useSpokenAnswer({
    on: mode === "voice" && armed && live && !interviewer.speaking && !answer.isPending,
    turnKey,
    context: () => turn?.text,
    playing: interviewer.playing,
    onAnswer: (text, ms) => send(text, ms, true),
  });

  // No microphone, or nothing to write the words down: typed mode, with one line.
  const voiceDown = spokenAnswer.available === false;
  const typing = mode === "typing" || voiceDown;

  // The clock: from the first word, ticking only while an answer is spoken.
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (spokenAnswer.startedAt === null || spokenAnswer.finishing) return;
    const timer = window.setInterval(() => setNow(Date.now()), 250);
    return () => window.clearInterval(timer);
  }, [spokenAnswer.startedAt, spokenAnswer.finishing]);
  const elapsed = spokenAnswer.startedAt === null ? 0 : Math.max(0, (now - spokenAnswer.startedAt) / 1000);
  const over = elapsed >= TARGET_S;

  const finish = spokenAnswer.finish;
  useEffect(() => {
    if (elapsed >= STOP_S && !spokenAnswer.finishing) finish();
  }, [elapsed, spokenAnswer.finishing, finish]);

  const switchToTyping = () => {
    setTyped((t) => t || [spokenAnswer.said, spokenAnswer.heard].filter(Boolean).join(" "));
    setMode("typing");
  };

  const kindLine = [KIND_LABEL[card.kind], card.topic].join(" · ");

  return (
    <div>
      <SampleDataLine />
      <BackLink to={paths.today()}>Today in AI</BackLink>

      <div className="mt-[22px] grid gap-14 min-[1100px]:grid-cols-[minmax(0,1fr)_320px]">
        <section className="min-w-0">
          <div className="border-b border-line pb-[22px]">
            <span className="text-xs text-ink-faint">Talk about it · {kindLine}</span>
            <h1 className="mt-1 text-[21px] font-[420] tracking-[-0.014em] text-ink">{card.headline}</h1>
            <OutLink href={card.url} className="mt-2">
              {card.publisher} · {ageOf(card.published_at)}
            </OutLink>
          </div>

          <div className="mt-[30px] grid grid-cols-[64px_minmax(0,1fr)] gap-[18px]">
            {attempt ? (
              <InterviewerPhoto persona={attempt.interviewer.id} name={attempt.interviewer.name} size={64} speaking={interviewer.speaking} />
            ) : (
              <span aria-hidden className="h-16 w-16 rounded-full bg-surface-sunken" />
            )}
            <div aria-live="polite">
              {attempt ? (
                <>
                  <p className="text-[14px] text-ink-soft">
                    <b className="font-medium text-ink">{attempt.interviewer.name}</b> · {attempt.interviewer.role}
                    {isFollowUp && <span className="text-ink-faint"> · follow-up</span>}
                  </p>
                  <p className="mt-1.5 font-voice text-[25px] leading-[1.4] tracking-[-0.01em] text-balance text-ink">
                    “{turn?.text}”
                  </p>
                </>
              ) : (
                <p className="pt-4 text-ink-faint">The interviewer is reading the card…</p>
              )}
            </div>
          </div>

          {typing ? (
            <div className="mt-[30px]">
              {voiceDown && spokenAnswer.unavailableReason && (
                <p className="mb-3 flex items-center gap-2 text-[14px] text-ink-soft">
                  <Icon name="info" size={16} />
                  {spokenAnswer.unavailableReason}
                </p>
              )}
              <label htmlFor="typed-answer" className="sr-only">
                Your answer
              </label>
              <textarea
                id="typed-answer"
                value={typed}
                rows={6}
                onChange={(e) => {
                  if (typingSince === null) setTypingSince(Date.now());
                  setTyped(e.target.value);
                }}
                placeholder="Say what it is, what the source claims, and what you think of it."
                className={`${FIELD} min-h-[164px] resize-y rounded-[18px] px-[22px] py-[18px] text-[17.5px] leading-[1.65]`}
              />
            </div>
          ) : (
            <LivePanel
              answer={spokenAnswer}
              armed={armed}
              onArm={() => setArmed(true)}
              asking={interviewer.speaking}
              interviewerName={attempt?.interviewer.name.split(" ")[0] ?? "The interviewer"}
              elapsed={elapsed}
              over={over}
            />
          )}

          {(note || answer.isError) && (
            <p role="alert" className="mt-3 text-[14px] text-reported">
              {note ?? "Your answer didn't reach the server. Try sending it again."}
            </p>
          )}

          <div className="mt-[22px] flex flex-wrap items-center gap-2.5">
            {typing ? (
              <Pill
                variant="main"
                size="lg"
                icon="check"
                disabled={!typed.trim() || answer.isPending || !live}
                onClick={() => send(typed, typingSince ? Date.now() - typingSince : 0, false)}
              >
                {answer.isPending ? "Sending…" : "Send my answer"}
              </Pill>
            ) : (
              <Pill
                variant="main"
                size="lg"
                icon="check"
                disabled={spokenAnswer.startedAt === null || spokenAnswer.finishing || answer.isPending}
                onClick={finish}
              >
                {spokenAnswer.finishing || answer.isPending ? "Writing it down…" : "Done talking"}
              </Pill>
            )}
            {typing ? (
              !voiceDown && (
                <Pill variant="line" icon="mic" onClick={() => setMode("voice")}>
                  Speak instead
                </Pill>
              )
            ) : (
              <Pill variant="line" icon="keyboard" onClick={switchToTyping}>
                Type instead
              </Pill>
            )}
            <Pill
              variant="ghost"
              icon="refresh"
              onClick={() => {
                setNote(null);
                setTyped("");
                setTypingSince(null);
                spokenAnswer.reset();
              }}
            >
              Start again
            </Pill>
            <span className="ml-auto text-xs text-ink-faint">
              {isFollowUp ? "Your last answer on this card" : "One follow-up question comes after this"}
            </span>
          </div>
        </section>

        <aside className="grid content-start gap-7">
          <Panel title="A strong answer" sub="What the feedback looks for">
            <ul className="mt-3 grid list-none gap-3 p-0">
              {[
                ["Says what it is in one line", "A listener could repeat it."],
                ["Names the evidence", "What the source actually claims, and where."],
                ["Gives your view, with a reason", "What you'd bet on, or doubt."],
                ["Adds nothing the source doesn't say", "An invented number is the one thing marked down hard."],
              ].map(([head, body]) => (
                <li key={head} className="grid grid-cols-[20px_minmax(0,1fr)] gap-2.5 text-[14px] leading-[1.5] text-ink-soft">
                  <Icon name="checkCircle" size={20} className="mt-px text-line-strong" />
                  <span>
                    <b className="block font-medium text-ink">{head}</b>
                    {body}
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
          {card.why && (
            <Panel title="The source, in brief">
              <p className="mt-2 text-[14px] leading-[1.55] text-ink-soft">{card.why}</p>
              <OutLink href={card.url} tone="brand" className="mt-2.5">
                Read the source
              </OutLink>
            </Panel>
          )}
        </aside>
      </div>
    </div>
  );
}

function LivePanel({
  answer,
  armed,
  onArm,
  asking,
  interviewerName,
  elapsed,
  over,
}: {
  answer: ReturnType<typeof useSpokenAnswer>;
  armed: boolean;
  onArm: () => void;
  asking: boolean;
  interviewerName: string;
  elapsed: number;
  over: boolean;
}) {
  const waiting = answer.startedAt === null;
  return (
    <div className="mt-[30px] rounded-[18px] border border-line bg-surface px-[22px] pt-5 pb-[22px]">
      {waiting ? (
        <div className="flex items-center gap-4">
          <button
            type="button"
            onClick={onArm}
            disabled={asking}
            aria-pressed={armed && answer.active}
            aria-label={armed && answer.active ? "The microphone is on" : "Turn the microphone on"}
            className="grid h-12 w-12 flex-none cursor-pointer place-items-center rounded-full bg-brand text-on-brand disabled:cursor-default disabled:opacity-55"
          >
            <Icon name="mic" size={20} />
          </button>
          <div className="text-[14px] text-ink-soft">
            {asking ? (
              <p>{interviewerName} is asking. Listening starts when they finish.</p>
            ) : answer.active ? (
              <p className="flex items-center gap-2.5">
                <span className="font-medium text-brand">Listening</span>
                <Levels level={answer.level} live={answer.speaking} />
                Start talking when you're ready.
              </p>
            ) : (
              <p>Press the mic or start talking.</p>
            )}
          </div>
        </div>
      ) : (
        <>
          <div className="flex items-center gap-3 text-[13.5px] text-ink-soft">
            <span className="inline-flex items-center gap-2 font-medium text-brand">
              <Levels level={answer.level} live={answer.speaking} />
              {answer.finishing ? "Writing down what you said" : answer.speaking ? "You're speaking" : "Listening"}
            </span>
            <span className={`ml-auto tabular-nums ${over ? "font-medium text-reported" : ""}`}>
              {over ? `${clock(Math.min(elapsed, TARGET_S))}, finish your sentence` : `${clock(elapsed)} of ${clock(TARGET_S)}`}
            </span>
          </div>
          <div aria-hidden className="mt-3 h-1 overflow-hidden rounded-full bg-surface-sunken">
            <i className={`block h-full rounded-full ${over ? "bg-reported" : "bg-brand"}`} style={{ width: `${Math.min(100, (elapsed / TARGET_S) * 100)}%` }} />
          </div>
          <p aria-live="off" className="mt-4 text-[17.5px] leading-[1.65] text-pretty text-ink">
            {answer.said}
            {answer.heard && <span className="text-ink-faint">{answer.said ? " " : ""}{answer.heard}</span>}
            <span aria-hidden className="ml-0.5 inline-block h-[1.05em] w-0.5 bg-brand align-[-2px]" />
          </p>
        </>
      )}
    </div>
  );
}
