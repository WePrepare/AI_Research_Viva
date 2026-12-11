/**
 * One spoken answer, from the first word to "Done talking".
 *
 * Talk about it (screen 2) and the viva room (screen 5) both end an answer on
 * the student's say-so, not on a pause: someone talking through a KV-cache
 * estimate stops to think, and a pause is not the end of their answer. So the
 * spoken turns Core's `useTurnTaking` hears (one per breath, written down by
 * M11's recogniser) are joined into one answer, and the answer is handed over
 * only when `finish()` is called.
 *
 * Words come from M11 when its recogniser is up; when it is not, from the
 * browser's own recognition (lib/liveCaption.ts), which is also the live
 * caption whenever the browser has one. With neither, or with no microphone,
 * `available` is false and the page opens in typed mode, which is a full mode,
 * not a fallback (ui §2, states).
 */
import { useCallback, useEffect, useRef, useState } from "react";

import { serverAsrAvailable, useTurnTaking, type SpokenTurn } from "@ai/core";

import { useLiveCaption } from "./liveCaption";

/** How often a recogniser that was not there is asked again (M20: 10 s). */
const RECHECK_MS = 10_000;
/** The longest a finished answer waits for its last words to be written down. */
const FINISH_WAIT_MS = 8_000;

export interface SpokenAnswerOptions {
  /** The microphone should be open now. */
  on: boolean;
  /** Changes for each new question: a fresh caption and a fresh answer. */
  turnKey: string;
  /** The question being answered: the recogniser's prompt. */
  context?: () => string | null | undefined;
  /** Whether the interviewer is speaking right now. */
  playing?: () => boolean;
  onAnswer: (text: string, durationMs: number) => void;
}

export interface SpokenAnswer {
  /** Voice can be used here: null while that is still being found out. */
  available: boolean | null;
  /** Why it can't, in words for the student. */
  unavailableReason: string | null;
  active: boolean;
  speaking: boolean;
  level: () => number;
  /** Settled words, and the words still being heard. */
  said: string;
  heard: string;
  /** When the student first spoke in this answer (epoch ms). */
  startedAt: number | null;
  /** The answer is being written down. */
  finishing: boolean;
  finish: () => void;
  reset: () => void;
}

export function useSpokenAnswer(options: SpokenAnswerOptions): SpokenAnswer {
  const latest = useRef(options);
  latest.current = options;

  // ── Is M11's recogniser there? ──────────────────────────────────────────
  const [recogniser, setRecogniser] = useState<boolean | null>(null);
  useEffect(() => {
    let live = true;
    let timer: number | undefined;
    const check = () => {
      void serverAsrAvailable().then((ok) => {
        if (!live) return;
        setRecogniser(ok);
        if (!ok) timer = window.setTimeout(check, RECHECK_MS);
      });
    };
    check();
    return () => {
      live = false;
      window.clearTimeout(timer);
    };
  }, []);

  // ── The answer being built ──────────────────────────────────────────────
  const [resets, setResets] = useState(0);
  const [finishing, setFinishing] = useState(false);
  const [startedAt, setStartedAt] = useState<number | null>(null);
  const [m11Said, setM11Said] = useState("");
  const turns = useRef<string[]>([]);
  const pending = useRef(false);
  const finishTimer = useRef<number | undefined>(undefined);

  const browser = useLiveCaption(options.on && !finishing, `${options.turnKey}-${resets}`);
  const voiceOk = recogniser === true || browser.working;
  const enabled = options.on && voiceOk;

  const clear = useCallback(() => {
    turns.current = [];
    pending.current = false;
    window.clearTimeout(finishTimer.current);
    setM11Said("");
    setStartedAt(null);
    setFinishing(false);
    setResets((n) => n + 1);
  }, []);

  useEffect(clear, [options.turnKey, clear]);

  const browserText = useRef("");
  browserText.current = browser.text;
  const startedRef = useRef<number | null>(null);
  startedRef.current = startedAt;

  const complete = useCallback(() => {
    if (!pending.current) return;
    pending.current = false;
    window.clearTimeout(finishTimer.current);
    const fromM11 = turns.current.join(" ").trim();
    const text = fromM11 || browserText.current.trim();
    const began = startedRef.current;
    latest.current.onAnswer(text, began === null ? 0 : Math.max(0, Date.now() - began));
  }, []);

  const listening = useTurnTaking({
    enabled,
    // Where the browser cannot caption the answer, M11 does (FR-11.3).
    caption: recogniser === true && !browser.working,
    playing: () => latest.current.playing?.() ?? false,
    context: () => latest.current.context?.() ?? null,
    onSpeechStart: () => {
      if (startedRef.current === null) {
        startedRef.current = Date.now();
        setStartedAt(startedRef.current);
      }
    },
    onTurn: (turn: SpokenTurn) => {
      const words = turn.text?.trim();
      if (words) {
        turns.current.push(words);
        setM11Said(turns.current.join(" "));
      }
      complete();
    },
  });

  const finish = useCallback(() => {
    if (pending.current) return;
    pending.current = true;
    setFinishing(true);
    if (listening.speaking || listening.deciding || listening.writing) {
      // End the turn with what has been said; its words arrive in onTurn.
      listening.flush();
      finishTimer.current = window.setTimeout(complete, FINISH_WAIT_MS);
    } else {
      complete();
    }
  }, [listening, complete]);

  useEffect(() => () => window.clearTimeout(finishTimer.current), []);

  const unavailableReason = listening.error
    ? `${listening.error} Typing works the same.`
    : recogniser === false && !browser.working
      ? "Voice isn't available right now; typing works the same."
      : null;

  const rolling = listening.caption?.words.map((w) => w.word).join(" ") ?? "";

  return {
    available: listening.error ? false : recogniser === null && !browser.working ? null : voiceOk,
    unavailableReason,
    active: listening.active,
    speaking: listening.speaking,
    level: listening.level,
    said: browser.working ? browser.said : m11Said,
    heard: browser.working ? browser.heard : rolling,
    startedAt,
    finishing,
    finish,
    reset: clear,
  };
}
