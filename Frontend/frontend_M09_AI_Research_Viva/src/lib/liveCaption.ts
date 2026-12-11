/**
 * What the student is saying, shown while they say it.
 *
 * The browser's own recognition (Chrome, Edge, Safari): free, and live word by
 * word. M20's room and M06's do the same (M20 src/liveCaption.ts, which this
 * follows); a module may not import another module, so it is repeated here.
 *
 * `said` is what the recogniser has settled on (ink); `heard` is the words
 * still being heard (soft ink, with a caret), the split the design draws.
 * Where the browser has none, or it fails (blocked, offline), `working` turns
 * false and the caller asks M11 for its rolling caption instead.
 */
import { useEffect, useRef, useState } from "react";

interface RecognitionResult {
  readonly isFinal: boolean;
  readonly 0: { readonly transcript: string };
}

interface RecognitionEvent {
  readonly resultIndex: number;
  readonly results: ArrayLike<RecognitionResult>;
}

interface Recognition {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  start(): void;
  stop(): void;
  abort(): void;
  onresult: ((event: RecognitionEvent) => void) | null;
  onend: (() => void) | null;
  onerror: ((event: { error: string }) => void) | null;
}

type RecognitionCtor = new () => Recognition;

function recognitionCtor(): RecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as {
    SpeechRecognition?: RecognitionCtor;
    webkitSpeechRecognition?: RecognitionCtor;
  };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

/** Indian English, as M06's and M20's rooms use: most laptops here report en-US. */
const LANG = "en-IN";

/** Errors after which this browser's recognition is not tried again. */
const FATAL = new Set(["not-allowed", "service-not-allowed", "network", "audio-capture", "language-not-supported"]);

export interface LiveCaption {
  working: boolean;
  said: string;
  heard: string;
  /** Everything so far, settled and not. */
  text: string;
}

/** The caption of the answer being spoken. `on` while the mic is open; a new
 *  `turn` starts a fresh caption. */
export function useLiveCaption(on: boolean, turn: unknown): LiveCaption {
  const [working, setWorking] = useState(() => recognitionCtor() !== null);
  const [said, setSaid] = useState("");
  const [heard, setHeard] = useState("");
  const recognition = useRef<Recognition | null>(null);
  const wanted = useRef(on);
  wanted.current = on && working;

  useEffect(() => {
    setSaid("");
    setHeard("");
  }, [turn]);

  useEffect(() => {
    const Ctor = recognitionCtor();
    if (!on || !working || !Ctor) return;
    let stopped = false;
    const begin = () => {
      const r = new Ctor();
      r.lang = LANG;
      r.continuous = true;
      r.interimResults = true;
      r.onresult = (event) => {
        let interim = "";
        let final = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i]!;
          if (result.isFinal) final += `${result[0].transcript.trim()} `;
          else interim += result[0].transcript;
        }
        if (final) setSaid((before) => `${before}${final}`);
        setHeard(interim);
      };
      r.onerror = (event) => {
        if (FATAL.has(event.error)) {
          stopped = true;
          setWorking(false);
        }
      };
      r.onend = () => {
        setHeard("");
        // Browsers end a "continuous" session after a pause; while the mic
        // is still open for this answer, carry on.
        if (!stopped && wanted.current) {
          try {
            begin();
          } catch {
            setWorking(false);
          }
        }
      };
      recognition.current = r;
      try {
        r.start();
      } catch {
        setWorking(false);
      }
    };
    begin();
    return () => {
      stopped = true;
      recognition.current?.abort();
      recognition.current = null;
      setHeard("");
    };
  }, [on, working]);

  return { working, said: said.trim(), heard: heard.trim(), text: `${said}${heard}`.trim() };
}
