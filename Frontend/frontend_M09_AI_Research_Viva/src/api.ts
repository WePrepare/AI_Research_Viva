/**
 * M09 — the backend, as hooks. One place for every route the screens call.
 *
 * Nouns `ai-daily` (the briefing) and `ai-research` (the viva), as §10 sets
 * them: unique, and not a prefix of any other module's noun, so the shell's
 * proxy table can route them (Platform_Shell vite.config.ts `OWNER`).
 *
 * The routes §10 did not list, but these screens need, are marked "addition"
 * here and in Frontend/README.md, so the backend can be built to match.
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api, candidateIdOf } from "@ai/core";

import type {
  ArchiveHit,
  DailyCard,
  Edition,
  Lab,
  LiveSessionSummary,
  Report,
  RoomState,
  SessionPlan,
  Standing,
  TalkAttempt,
  TalkFeedback,
  TalkingPoint,
} from "./types";

const DAILY = "/v1/ai-daily";
const VIVA = "/v1/ai-research";

export const keys = {
  edition: (date: string | null) => ["m09", "edition", date ?? "today"] as const,
  card: (id: string) => ["m09", "card", id] as const,
  points: ["m09", "points"] as const,
  reads: ["m09", "reads"] as const,
  search: (q: string, kind: string) => ["m09", "search", q, kind] as const,
  talk: (id: string) => ["m09", "talk", id] as const,
  feedback: (id: string) => ["m09", "feedback", id] as const,
  labs: ["m09", "labs"] as const,
  plan: (lab: string, minutes: number) => ["m09", "plan", lab, minutes] as const,
  questions: ["m09", "questions"] as const,
  standing: ["m09", "standing"] as const,
  live: ["m09", "live-sessions"] as const,
  room: (id: string) => ["m09", "room", id] as const,
  report: (id: string) => ["m09", "report", id] as const,
};

// ── Today in AI ──────────────────────────────────────────────────────────────

/** Today's edition, or the one for `date` (YYYY-MM-DD). */
export function useEdition(date: string | null) {
  return useQuery({
    queryKey: keys.edition(date),
    queryFn: () => api.get<Edition | null>(date ? `${DAILY}/editions/${date}` : `${DAILY}/today?allow_empty=true`),
    refetchInterval: date === null ? 60_000 : false,
    refetchOnWindowFocus: date === null,
  });
}

/** One card, wherever it was published. Addition: `GET /v1/ai-daily/cards/{item_id}`. */
export function useCard(itemId: string) {
  return useQuery({
    queryKey: keys.card(itemId),
    queryFn: () => api.get<DailyCard>(`${DAILY}/cards/${encodeURIComponent(itemId)}`),
    enabled: !!itemId,
  });
}

export function useTalkingPoints() {
  return useQuery({
    queryKey: keys.points,
    queryFn: () => api.get<TalkingPoint[]>(`${DAILY}/points`),
  });
}

/** Save or unsave a card as a talking point. */
export function useSavePoint() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async ({ itemId, save }: { itemId: string; save: boolean }): Promise<void> => {
      if (save) await api.post<TalkingPoint>(`${DAILY}/points`, { item_id: itemId });
      else await api.del<void>(`${DAILY}/points/${encodeURIComponent(itemId)}`);
    },
    onSettled: () => {
      void client.invalidateQueries({ queryKey: keys.points });
      void client.invalidateQueries({ queryKey: ["m09", "feedback"] });
    },
  });
}

/** Days an edition was opened. Addition: `GET /v1/ai-daily/reads`. */
export function useReads() {
  return useQuery({
    queryKey: keys.reads,
    queryFn: () => api.get<{ days: string[] }>(`${DAILY}/reads`),
  });
}

/** Opening an edition counts as reading it (AC-9.8). Addition: `POST /v1/ai-daily/reads`. */
export function useMarkRead() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (date: string) => api.post<{ days: string[] }>(`${DAILY}/reads`, { date }),
    onSuccess: (data) => client.setQueryData(keys.reads, data),
  });
}

export function useArchiveSearch(q: string, kind: string) {
  return useQuery({
    queryKey: keys.search(q, kind),
    queryFn: () => {
      const params = new URLSearchParams();
      if (q) params.set("q", q);
      if (kind) params.set("kind", kind);
      return api.get<{ hits: ArchiveHit[]; editions: string[] }>(`${DAILY}/search?${params}`);
    },
  });
}

// ── Talk about it ────────────────────────────────────────────────────────────

/** §10 `POST /v1/ai-daily/talk {item_id}`: starts the single-turn M06 session. */
export function useStartTalk() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (itemId: string) => api.post<TalkAttempt>(`${DAILY}/talk`, { item_id: itemId }),
    onSuccess: (attempt) => client.setQueryData(keys.talk(attempt.id), attempt),
  });
}

/** Addition: `GET /v1/ai-daily/talk/{attempt_id}`. */
export function useTalk(attemptId: string | null) {
  return useQuery({
    queryKey: keys.talk(attemptId ?? ""),
    queryFn: () => api.get<TalkAttempt>(`${DAILY}/talk/${attemptId}`),
    enabled: !!attemptId,
  });
}

export interface AnswerBody {
  text: string;
  spoken: boolean;
  duration_ms: number;
}

/** Addition: `POST /v1/ai-daily/talk/{attempt_id}/answer`. */
export function useTalkAnswer(attemptId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (body: AnswerBody) => api.post<TalkAttempt>(`${DAILY}/talk/${attemptId}/answer`, body),
    onSuccess: (attempt) => client.setQueryData(keys.talk(attempt.id), attempt),
  });
}

/** Addition: `GET /v1/ai-daily/talk/{attempt_id}/feedback`. Asks again while
 *  M13 is still scoring it. */
export function useTalkFeedback(attemptId: string) {
  return useQuery({
    queryKey: keys.feedback(attemptId),
    queryFn: () => api.get<TalkFeedback>(`${DAILY}/talk/${attemptId}/feedback`),
    refetchInterval: (query) => (query.state.data?.status === "scoring" ? 4000 : false),
  });
}

// ── The viva ─────────────────────────────────────────────────────────────────

export function useLabs() {
  return useQuery({ queryKey: keys.labs, queryFn: () => api.get<Lab[]>(`${VIVA}/labs`) });
}

/** The session a lab and a length would give, before it starts (§7.8).
 *  Addition: `GET /v1/ai-research/plan?lab_id=&minutes=`. */
export function usePlan(labId: string | null, minutes: number) {
  return useQuery({
    queryKey: keys.plan(labId ?? "", minutes),
    queryFn: () => api.get<SessionPlan>(`${VIVA}/plan?lab_id=${encodeURIComponent(labId ?? "")}&minutes=${minutes}`),
    enabled: !!labId,
    placeholderData: (previous) => previous,
  });
}

/** How many reviewed questions the viva may ask today. Addition: `GET /v1/ai-research/questions`. */
export function useQuestionsReady() {
  return useQuery({
    queryKey: keys.questions,
    queryFn: () => api.get<{ approved: number }>(`${VIVA}/questions`),
  });
}

/** Where the student stands per domain, from M04. Addition: `GET /v1/ai-research/standing`. */
export function useStanding() {
  return useQuery({ queryKey: keys.standing, queryFn: () => api.get<Standing>(`${VIVA}/standing`) });
}

/** A viva still running. Addition: `GET /v1/ai-research/sessions?status=live`. */
export function useLiveSessions() {
  return useQuery({
    queryKey: keys.live,
    queryFn: () => api.get<LiveSessionSummary[]>(`${VIVA}/sessions?status=live`),
  });
}

export function useStartViva() {
  return useMutation({
    mutationFn: (body: { lab_id: string; minutes: number; project_description?: string }) =>
      api.post<{ id: string }>(`${VIVA}/sessions`, { candidate_id: candidateIdOf(), ...body }),
  });
}

/** §10 `GET /v1/ai-research/sessions/{id}`: the room's state. */
export function useRoom(sessionId: string) {
  return useQuery({
    queryKey: keys.room(sessionId),
    queryFn: () => api.get<RoomState>(`${VIVA}/sessions/${sessionId}`),
    refetchOnWindowFocus: false,
  });
}

type RoomAction =
  | { kind: "answer"; body: AnswerBody & { question_turn_id: string } }
  | { kind: "working"; lines: string[] }
  | { kind: "hint" }
  | { kind: "pause" }
  | { kind: "resume" }
  | { kind: "end" };

/** Everything the room sends. Additions: `POST /v1/ai-research/sessions/{id}/`
 *  `answer`, `working`, `hint`, `pause`, `resume`, `end`. Each returns the room. */
export function useRoomAction(sessionId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (action: RoomAction) => {
      const base = `${VIVA}/sessions/${sessionId}`;
      switch (action.kind) {
        case "answer":
          return api.post<RoomState>(`${base}/answer`, action.body);
        case "working":
          return api.post<RoomState>(`${base}/working`, { lines: action.lines });
        default:
          return api.post<RoomState>(`${base}/${action.kind}`);
      }
    },
    onSuccess: (room) => {
      client.setQueryData(keys.room(sessionId), room);
      if (room.status === "ended") void client.invalidateQueries({ queryKey: keys.live });
    },
  });
}

/** §10 `GET /v1/ai-research/sessions/{id}/report`. Asks again while rows are still being checked. */
export function useReport(sessionId: string) {
  return useQuery({
    queryKey: keys.report(sessionId),
    queryFn: () => api.get<Report>(`${VIVA}/sessions/${sessionId}/report`),
    refetchInterval: (query) => (query.state.data?.sections.some((s) => !s.ready) ? 15_000 : false),
  });
}
