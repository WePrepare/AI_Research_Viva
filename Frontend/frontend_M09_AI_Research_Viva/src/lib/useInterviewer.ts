/**
 * The interviewer says each new line aloud, in the voice M11 casts for them
 * (Core's `useInterviewerVoice`; the browser's own voice when M11 is not
 * running), and the page knows when they are still speaking, so the mic stays
 * shut until they finish: an interviewer heard by the mic would be heard as
 * the answer (ui §5, "Interviewer speaking").
 */
import { useEffect, useRef, useState } from "react";

import { VOICE_SUPPORTED, useInterviewerVoice } from "@ai/core";

import type { Interviewer } from "../types";

/** A line handed to the voice that has not started yet still counts as being
 *  asked, for this long: M11 takes a moment to make it (M20, 2026-10-28). */
const START_GRACE_MS = 3_000;

export function useInterviewer(interviewer: Interviewer | null | undefined, line: { key: string; text: string } | null) {
  const voice = useInterviewerVoice(interviewer?.voice_id ?? null, { personaId: interviewer?.id ?? null });
  const [waitingFor, setWaitingFor] = useState<string | null>(null);
  const spoken = useRef<string | null>(null);
  const audible = VOICE_SUPPORTED && voice.enabled && !voice.blocked;

  useEffect(() => {
    if (!line || spoken.current === line.key) return;
    // A tick later: StrictMode mounts twice in development, and a line queued
    // by the first mount is cancelled by its unmount (M06, 2026-10-05).
    const timer = window.setTimeout(() => {
      spoken.current = line.key;
      voice.speak(line.text, line.key);
      if (audible) setWaitingFor(line.key);
    }, 0);
    return () => window.clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [line?.key]);

  useEffect(() => {
    if (waitingFor && voice.speakingKey === waitingFor) setWaitingFor(null);
  }, [voice.speakingKey, waitingFor]);

  useEffect(() => {
    if (!waitingFor || voice.speakingKey !== null) return;
    const timer = window.setTimeout(() => setWaitingFor(null), START_GRACE_MS);
    return () => window.clearTimeout(timer);
  }, [waitingFor, voice.speakingKey]);

  return {
    /** Asking right now, or about to. */
    speaking: voice.speakingKey !== null || waitingFor !== null,
    playing: voice.isSpeaking as () => boolean,
    repeat: () => line && voice.speak(line.text, `${line.key}-again-${Date.now()}`),
    stop: voice.stop,
  };
}
