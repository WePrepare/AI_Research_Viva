/**
 * Every address in the module, in one place (routes.tsx mounts them). Kept
 * apart from routes.tsx so a screen can link to another without importing
 * the route table that imports it.
 */

export const paths = {
  home: "/ai-research",
  today: (date?: string) => (date ? `/ai-research/today?date=${date}` : "/ai-research/today"),
  archive: "/ai-research/today/archive",
  talk: (itemId: string, from?: "points" | null) =>
    `/ai-research/today/${encodeURIComponent(itemId)}/talk${from ? `?from=${from}` : ""}`,
  feedback: (itemId: string, attemptId: string, from?: string | null) =>
    `/ai-research/today/${encodeURIComponent(itemId)}/talk/${attemptId}${from ? `?from=${from}` : ""}`,
  room: (sessionId: string) => `/ai-research/session/${sessionId}`,
  report: (sessionId: string) => `/ai-research/session/${sessionId}/report`,
};

/**
 * The viva room takes the whole window (ui §5): no rail, no top bar. The
 * shell's `useInRoom` (Platform_Shell src/main.tsx) can call this to put its
 * frame in focus mode, as it does for M20's room.
 */
export function isM09Room(pathname: string): boolean {
  return /^\/ai-research\/session\/[^/]+\/?$/.test(pathname);
}
