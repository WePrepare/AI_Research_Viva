/**
 * M09 — AI Research Viva · routes.
 *
 * Spec: plan_in_depth/ui_ai_research.md (the six screens, with the routes it
 * proposed). Everything sits under /ai-research, a first segment no other
 * module's screens use, so the shell can mount these as they are. The
 * addresses themselves are in lib/paths.ts.
 *
 * `archive` is a static segment and outranks `:itemId` (React Router ranks
 * static above dynamic), so a card can never be called "archive".
 */

import { Route } from "react-router-dom";

import { ArchivePage } from "./components/today/ArchivePage";
import { TodayPage } from "./components/today/TodayPage";
import { FeedbackPage } from "./components/talk/FeedbackPage";
import { TalkPage } from "./components/talk/TalkPage";
import { ReportPage } from "./components/viva/ReportPage";
import { VivaHome } from "./components/viva/VivaHome";
import { VivaRoom } from "./components/viva/VivaRoom";

export { isM09Room, paths } from "./lib/paths";

export const m09Routes = (
  <Route key="m09">
    <Route path="/ai-research" element={<VivaHome />} />
    <Route path="/ai-research/today" element={<TodayPage />} />
    <Route path="/ai-research/today/archive" element={<ArchivePage />} />
    <Route path="/ai-research/today/:itemId/talk" element={<TalkPage />} />
    <Route path="/ai-research/today/:itemId/talk/:attemptId" element={<FeedbackPage />} />
    <Route path="/ai-research/session/:sessionId" element={<VivaRoom />} />
    <Route path="/ai-research/session/:sessionId/report" element={<ReportPage />} />
  </Route>
);
