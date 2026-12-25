/**
 * `npm run dev:fixtures`: the M09 backend's routes, answered from fixtures/data.ts.
 *
 * A Vite dev-server plugin, so it never reaches a build and the components
 * talk to it over real HTTP exactly as they will talk to the backend. State
 * lives in memory and resets when the dev server restarts.
 *
 * It is a stand-in for the contract, not for the judgement: nothing here
 * scores what a student says. The Halden card always gets the drawn verdict;
 * every other card gets the "all three good" state, and a short answer gets
 * "say a little more". The screens say "Sample data" throughout.
 */

import { randomUUID } from "node:crypto";
import type { IncomingMessage, ServerResponse } from "node:http";

import type { Plugin } from "vite";

import type {
  DailyCard,
  Edition,
  RoomState,
  RoundKey,
  TalkAttempt,
  TalkFeedback,
  TalkingPoint,
  WorkingLine,
} from "../src/types";
import {
  FUNNEL,
  INTERVIEWER,
  LABS,
  OLDER_SEEDS,
  PAPER,
  PROJECT,
  ROUND_TITLE,
  SAMPLE_REPORT,
  SCRIPT,
  STANDING,
  TODAY_SEEDS,
  cardFrom,
  haldenFeedback,
  istDate,
  planFor,
  type ScriptQuestion,
} from "./data";

// ── State ────────────────────────────────────────────────────────────────────

const points = new Map<string, { saved_at: string; practised: number }>([
  ["halden-30b-reasoning", { saved_at: new Date().toISOString(), practised: 0 }],
  ["arxiv:2612.02210", { saved_at: `${istDate(-2)}T04:00:00Z`, practised: 2 }],
  ["spec-decoding-engine", { saved_at: `${istDate(-3)}T04:00:00Z`, practised: 1 }],
  ["hindi-rc-set", { saved_at: `${istDate(-6)}T04:00:00Z`, practised: 0 }],
]);
const reads = new Set<string>([istDate(-4), istDate(-3), istDate(-1)]);

interface Talk {
  attempt: TalkAttempt;
  answers: { text: string; duration_ms: number; spoken: boolean }[];
}
const talks = new Map<string, Talk>();
const triesPerItem = new Map<string, number>();

interface Session {
  id: string;
  labId: string;
  minutes: number;
  questions: (ScriptQuestion & { roundIndex: number; roundCount: number; number: number; of: number })[];
  index: number;
  /** Seconds left at `since`. */
  left: number;
  since: number;
  status: "live" | "paused" | "ended";
  working: WorkingLine[];
  hints: Set<number>;
  /** Started by the student (listed under "Continue"), not seeded. */
  listed: boolean;
  endedEarly: boolean;
}
const sessions = new Map<string, Session>();

function buildSession(id: string, labId: string, minutes: 15 | 30 | 45, listed: boolean): Session {
  const lab = LABS.find((l) => l.id === labId) ?? LABS[0]!;
  const plan = planFor(lab.id, minutes, true);
  const questions: Session["questions"] = [];
  plan.forEach((round, roundIndex) => {
    const pool = SCRIPT.filter((q) => q.round === round.key);
    pool.forEach((q, i) =>
      questions.push({
        ...q,
        text: q.text.replace("IBM Research India", lab.id === "general" ? "the lab you're applying to" : lab.name),
        roundIndex,
        roundCount: plan.length,
        number: i + 1,
        of: pool.length,
      }),
    );
  });
  return {
    id,
    labId: lab.id,
    minutes,
    questions,
    index: 0,
    left: minutes * 60,
    since: Date.now(),
    status: "live",
    working: [],
    hints: new Set(),
    listed,
    endedEarly: false,
  };
}

const UNITS = ["B", "KiB", "MiB", "GiB", "TiB"];

/** The sample's "verify": a byte count gets its size in binary units, in brand (FR-9.6). */
function checkWorking(lines: string[]): WorkingLine[] {
  return lines
    .map((line) => line.trim())
    .filter(Boolean)
    .map((text) => {
      const match = /^(.*?([\d][\d,]*(?:\.\d+)?)\s*B\b)(.*)$/.exec(text);
      if (!match || text.includes("×") || text.includes("≈")) return { text };
      const bytes = Number(match[2]!.replace(/,/g, ""));
      if (!Number.isFinite(bytes) || bytes < 1024) return { text };
      let value = bytes;
      let unit = 0;
      while (value >= 1024 && unit < UNITS.length - 1) {
        value /= 1024;
        unit += 1;
      }
      const shown = value >= 10 ? Math.round(value) : Math.round(value * 10) / 10;
      const note = match[3]!.trim();
      return { text: match[1]!, checked: `≈ ${shown} ${UNITS[unit]}`, ...(note ? { note } : {}) };
    });
}

// The drawn room (05-viva-room.html): IBM, Fundamentals question 2 of 5, 18:20 left.
const demo = buildSession("kv-demo", "ibm-research-india", 30, false);
demo.index = demo.questions.findIndex((q) => q.kind === "estimate");
demo.left = 18 * 60 + 20;
demo.working = checkWorking([
  "per token = 2 × 32 × 8 × 128 × 2 B",
  "= 131,072 B",
  "× 32,768 tokens",
  "= 4,294,967,296 B per sequence",
]);
sessions.set(demo.id, demo);

// ── Today in AI ──────────────────────────────────────────────────────────────

function edition(date: string): Edition {
  const today = istDate();
  const daysBack = Math.max(0, Math.round((Date.parse(today) - Date.parse(date)) / 86_400_000));
  const seeds = daysBack === 0 ? TODAY_SEEDS : [...TODAY_SEEDS.slice(3), ...TODAY_SEEDS.slice(0, 3)];
  const cards = seeds.map((seed, i) => {
    const card = cardFrom({ ...seed, hours: seed.hours + daysBack * 24 }, i + 1);
    if (daysBack > 0) card.item_id = `${card.item_id}@${date}`;
    // One withdrawn row in an older edition, so FR-9.15's state can be seen.
    if (daysBack === 1 && i === 2) card.withdrawn = { on: today, reason: "the source was corrected" };
    return card;
  });
  return {
    date,
    is_latest: daysBack === 0,
    late: false,
    cards,
    reading_minutes: Math.max(1, Math.round((cards.length * 35) / 60)),
    funnel: [...FUNNEL, { label: daysBack === 0 ? "Picked for today" : "Picked that day", count: cards.length }],
    previous: istDate(-(daysBack + 1)),
  };
}

function findCard(itemId: string): DailyCard | undefined {
  const [base, date] = itemId.split("@");
  const todayCard = TODAY_SEEDS.findIndex((s) => s.item_id === base);
  if (todayCard >= 0) {
    if (date) return edition(date).cards.find((c) => c.item_id === itemId);
    return cardFrom(TODAY_SEEDS[todayCard]!, todayCard + 1);
  }
  const older = OLDER_SEEDS.find((s) => s.item_id === base);
  return older ? cardFrom(older, 1) : undefined;
}

function openingFor(itemId: string): string {
  const base = itemId.split("@")[0];
  return [...TODAY_SEEDS, ...OLDER_SEEDS].find((s) => s.item_id === base)?.opening ?? "What do you make of it?";
}

function pointList(): TalkingPoint[] {
  return [...points.entries()]
    .map(([item_id, p]) => {
      const card = findCard(item_id);
      return {
        item_id,
        headline: card?.headline ?? item_id,
        saved_at: p.saved_at,
        practised: p.practised,
        withdrawn: Boolean(card?.withdrawn),
      };
    })
    .sort((a, b) => b.saved_at.localeCompare(a.saved_at));
}

function feedback(talk: Talk): TalkFeedback {
  const { attempt, answers } = talk;
  const card = findCard(attempt.item_id);
  const words = answers.map((a) => a.text).join(" ").split(/\s+/).filter(Boolean).length;
  const seconds = Math.round(answers.reduce((n, a) => n + (a.spoken ? a.duration_ms : 0), 0) / 1000);
  const spoken = answers.some((a) => a.spoken);
  const saved = points.has(attempt.item_id);
  const base = {
    attempt_id: attempt.id,
    item_id: attempt.item_id,
    headline: card?.headline ?? attempt.item_id,
    status: "done" as const,
    duration_s: seconds,
    answered_follow_up: answers.length > 1,
    attempt_no: attempt.attempt_no,
    saved,
  };
  // Under 30 words, or under 15 s when spoken (a typed answer has no length in time).
  if (words < 30 || (spoken && seconds < 15)) {
    return {
      ...base,
      too_short: true,
      verdict: "Say a little more",
      checks: [],
      fixed: null,
      score: null,
      counts_toward: [],
    };
  }
  if (attempt.item_id.split("@")[0] === "halden-30b-reasoning") {
    return haldenFeedback(attempt.id, attempt.attempt_no, seconds, saved);
  }
  return {
    ...base,
    too_short: false,
    verdict: "Specific, sourced, and your own view",
    checks: [
      {
        key: "accuracy",
        status: "good",
        heading: "Everything you said is in the source",
        reason: "Each claim you made matches what the source reports.",
        compare: null,
      },
      {
        key: "clarity",
        status: "good",
        heading: "Easy to follow",
        reason: "You said what it is first, then why it matters.",
        compare: null,
      },
      {
        key: "view",
        status: "good",
        heading: "A view, and a reason for it",
        reason: "You said what you'd bet on and why, which is what an interviewer listens for.",
        compare: null,
      },
    ],
    fixed: null,
    score: { accuracy: 3, clarity: 3, view: 3 },
    counts_toward: [
      { topic: card?.topic ?? "Current AI", detail: "this card's topic" },
      { topic: "Talking about current AI", detail: `${[...points.values()].reduce((n, p) => n + p.practised, 0)} practised this month` },
    ],
  };
}

// ── The viva ─────────────────────────────────────────────────────────────────

function secondsLeft(s: Session): number {
  if (s.status !== "live") return Math.max(0, Math.round(s.left));
  return Math.max(0, Math.round(s.left - (Date.now() - s.since) / 1000));
}

function room(s: Session): RoomState {
  const lab = LABS.find((l) => l.id === s.labId)!;
  const q = s.questions[Math.min(s.index, s.questions.length - 1)]!;
  const plan = planFor(s.labId, s.minutes as 15 | 30 | 45, true);
  const roundKey = plan[q.roundIndex]?.key ?? q.round;
  return {
    id: s.id,
    lab_name: lab.name,
    status: s.status,
    seconds_left: secondsLeft(s),
    interviewer: INTERVIEWER,
    round: { key: roundKey as RoundKey, title: ROUND_TITLE[roundKey as RoundKey], index: q.roundIndex + 1, count: q.roundCount },
    question: {
      id: `${s.id}-q${s.index}`,
      number: q.number,
      of: q.of,
      text: q.text,
      ask: q.ask,
      hint: s.hints.has(s.index) ? q.hint : null,
      hint_available: !s.hints.has(s.index),
      kind: q.kind,
    },
    working: s.working,
    paper: PAPER,
    project: PROJECT,
  };
}

// ── HTTP ─────────────────────────────────────────────────────────────────────

async function body(req: IncomingMessage): Promise<Record<string, unknown>> {
  const chunks: Buffer[] = [];
  for await (const chunk of req) chunks.push(chunk as Buffer);
  const raw = Buffer.concat(chunks).toString("utf8");
  if (!raw) return {};
  try {
    return JSON.parse(raw) as Record<string, unknown>;
  } catch {
    return {};
  }
}

function send(res: ServerResponse, status: number, data?: unknown): void {
  res.statusCode = status;
  if (data === undefined) {
    res.end();
    return;
  }
  res.setHeader("Content-Type", "application/json");
  res.end(JSON.stringify(data));
}

const missing = (res: ServerResponse, what: string) => send(res, 404, { detail: `No such ${what}` });

async function handle(req: IncomingMessage, res: ServerResponse): Promise<boolean> {
  const url = new URL(req.url ?? "/", "http://fixtures");
  const path = url.pathname;
  const method = req.method ?? "GET";
  const parts = path.split("/").filter(Boolean).map(decodeURIComponent);

  if (path === "/health") return send(res, 200, { status: "ok", fixtures: true }), true;
  if (parts[0] !== "v1" || (parts[1] !== "ai-daily" && parts[1] !== "ai-research")) return false;

  // Feel like a network: a short, fixed delay, so loading states are seen.
  await new Promise((r) => setTimeout(r, 120));

  const [, noun, a, b, c] = parts;

  if (noun === "ai-daily") {
    if (a === "today" && method === "GET") return send(res, 200, edition(istDate())), true;
    if (a === "editions" && b && method === "GET") return send(res, 200, edition(b)), true;
    if (a === "cards" && b && method === "GET") {
      const card = findCard(b);
      return card ? send(res, 200, card) : missing(res, "card"), true;
    }
    if (a === "points") {
      if (method === "GET") return send(res, 200, pointList()), true;
      if (method === "POST") {
        const id = String((await body(req)).item_id ?? "");
        if (!findCard(id)) return missing(res, "card"), true;
        if (!points.has(id)) points.set(id, { saved_at: new Date().toISOString(), practised: 0 });
        return send(res, 201, pointList().find((p) => p.item_id === id)), true;
      }
      if (method === "DELETE" && b) {
        points.delete(b);
        return send(res, 204), true;
      }
    }
    if (a === "reads") {
      if (method === "POST") reads.add(String((await body(req)).date ?? istDate()));
      return send(res, 200, { days: [...reads].sort() }), true;
    }
    if (a === "search" && method === "GET") {
      const q = (url.searchParams.get("q") ?? "").toLowerCase();
      const kind = url.searchParams.get("kind") ?? "";
      const dates = Array.from({ length: 14 }, (_, i) => istDate(-i));
      const hits = dates
        .slice(0, 3)
        .flatMap((date) => edition(date).cards.map((card) => ({ date, card })))
        .concat(OLDER_SEEDS.map((seed) => ({ date: seed.date, card: { ...cardFrom(seed, 1), dated: seed.date < istDate(-5) } })))
        .filter(({ card }) => !kind || card.kind === kind)
        .filter(({ card }) => !q || `${card.headline} ${card.why ?? ""} ${card.topic}`.toLowerCase().includes(q));
      return send(res, 200, { hits, editions: dates }), true;
    }
    if (a === "talk") {
      if (!b && method === "POST") {
        const itemId = String((await body(req)).item_id ?? "");
        const card = findCard(itemId);
        if (!card) return missing(res, "card"), true;
        if (card.withdrawn) return send(res, 409, { detail: "This card was withdrawn." }), true;
        const tries = (triesPerItem.get(itemId) ?? 0) + 1;
        triesPerItem.set(itemId, tries);
        const attempt: TalkAttempt = {
          id: randomUUID(),
          item_id: itemId,
          interviewer: INTERVIEWER,
          turns: [{ kind: "opening", text: openingFor(itemId) }],
          status: "open",
          attempt_no: tries,
        };
        talks.set(attempt.id, { attempt, answers: [] });
        return send(res, 201, attempt), true;
      }
      const talk = b ? talks.get(b) : undefined;
      if (!talk) return missing(res, "attempt"), true;
      if (!c && method === "GET") return send(res, 200, talk.attempt), true;
      if (c === "answer" && method === "POST") {
        const data = await body(req);
        talk.answers.push({ text: String(data.text ?? ""), duration_ms: Number(data.duration_ms ?? 0), spoken: data.spoken !== false });
        if (talk.attempt.status === "open") {
          const card = findCard(talk.attempt.item_id);
          talk.attempt.turns.push({ kind: "follow_up", text: card?.ask ?? "What would make you doubt it?" });
          talk.attempt.status = "follow_up";
        } else {
          talk.attempt.status = "done";
          // §6.7 step 6: a card talked about is saved to the talking points.
          const point = points.get(talk.attempt.item_id) ?? { saved_at: new Date().toISOString(), practised: 0 };
          point.practised += 1;
          points.set(talk.attempt.item_id, point);
        }
        return send(res, 200, talk.attempt), true;
      }
      if (c === "feedback" && method === "GET") {
        if (talk.attempt.status !== "done") return send(res, 409, { detail: "The answer isn't finished." }), true;
        return send(res, 200, feedback(talk)), true;
      }
    }
    return missing(res, "route"), true;
  }

  // ai-research
  if (a === "labs" && method === "GET") return send(res, 200, LABS.map(({ plan: _p, ...lab }) => lab)), true;
  if (a === "plan" && method === "GET") {
    const labId = url.searchParams.get("lab_id") ?? "general";
    const minutes = Number(url.searchParams.get("minutes") ?? 30) as 15 | 30 | 45;
    const lab = LABS.find((l) => l.id === labId);
    if (!lab) return missing(res, "lab"), true;
    return send(res, 200, { lab_id: lab.id, lab_name: lab.name, minutes, rounds: planFor(lab.id, minutes, true) }), true;
  }
  if (a === "standing" && method === "GET") return send(res, 200, { rows: STANDING, first: false }), true;
  if (a === "sessions") {
    if (!b && method === "GET") {
      const live = [...sessions.values()]
        .filter((s) => s.listed && s.status !== "ended")
        .map((s) => ({ id: s.id, lab_name: LABS.find((l) => l.id === s.labId)!.name, seconds_left: secondsLeft(s) }));
      return send(res, 200, live), true;
    }
    if (!b && method === "POST") {
      const data = await body(req);
      const minutes = [15, 30, 45].includes(Number(data.minutes)) ? (Number(data.minutes) as 15 | 30 | 45) : 30;
      const s = buildSession(randomUUID(), String(data.lab_id ?? "general"), minutes, true);
      sessions.set(s.id, s);
      return send(res, 201, { id: s.id }), true;
    }
    const s = b ? sessions.get(b) : undefined;
    if (!s) return missing(res, "session"), true;
    if (!c && method === "GET") return send(res, 200, room(s)), true;
    if (c === "report" && method === "GET") {
      // A session still open reports as if finished, so the drawn report can be seen.
      const reached = s.status === "ended" ? s.index : s.questions.length;
      return send(res, 200, SAMPLE_REPORT(s.id, s.endedEarly, reached)), true;
    }
    if (method === "POST") {
      const data = c === "answer" || c === "working" ? await body(req) : {};
      if (s.status === "ended") return send(res, 409, { detail: "This viva has ended." }), true;
      switch (c) {
        case "answer":
          s.working = [];
          s.index += 1;
          if (s.index >= s.questions.length) {
            s.index = s.questions.length - 1;
            s.left = secondsLeft(s);
            s.status = "ended";
          }
          break;
        case "working":
          s.working = checkWorking(Array.isArray(data.lines) ? data.lines.map(String) : []);
          break;
        case "hint":
          s.hints.add(s.index);
          break;
        case "pause":
          s.left = secondsLeft(s);
          s.status = "paused";
          break;
        case "resume":
          s.since = Date.now();
          s.status = "live";
          break;
        case "end":
          s.left = secondsLeft(s);
          s.endedEarly = s.index < s.questions.length - 1;
          s.status = "ended";
          break;
        default:
          return missing(res, "route"), true;
      }
      return send(res, 200, room(s)), true;
    }
  }
  return missing(res, "route"), true;
}

export function m09Fixtures(): Plugin {
  return {
    name: "m09-fixtures",
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        handle(req, res)
          .then((handled) => {
            if (!handled) next();
          })
          // Not next(err): Vite would paint its error overlay over the page for
          // what is usually a request the browser aborted by navigating away.
          .catch((err: unknown) => {
            if (!res.headersSent && !res.writableEnded) send(res, 500, { detail: String(err) });
          });
      });
    },
  };
}
