# `Frontend/`: M09 AI Research Viva

The six screens of [the UI design](../plan_in_depth/ui_ai_research.md), built: Today in AI, Talk about it, Talk feedback, Viva home, the viva room and the report. Plus the archive, which the design lists as not drawn yet and which is built only from parts the drawn screens already use.

Vite + React 19 + TypeScript, Tailwind v4, TanStack Query, `@ai/core` (pinned by tag, `v0.43.2`), as an npm workspace, like M15 and M20.

On Windows, `start.bat` in the repo root does all of this (installs on the first run, then `dev:fixtures` on :5209). By hand:

```bash
npm install                 # one install for the workspace
npm run dev:fixtures        # :5209 on sample data, no backend needed
npm run dev                 # :5209 against the M09 backend on :8109 (and M11 on :8111)
npm run build
npm run typecheck
python tests/smoke.py --flow   # needs dev:fixtures running; see below
```

## The backend, and the sample data

The backend now exists in [`../Backend`](../Backend/README.md) (Today in AI, Talk about it, labs and plans, takedown, erase). The viva room and the report are not built, so `POST /sessions` answers 409. `npm run dev` runs these screens against it. The screens were first built against `fixtures/`: a Vite dev-server plugin that answers every route below over real HTTP from the design's own sample content (Halden Labs, Kaveri AI and the rest, invented on purpose, as the design explains). The components can't tell it from a backend, and it never reaches a build: `dist/` contains none of it.

Under `dev:fixtures` every page carries a "Sample data" line, so a screenshot can't pass for the real thing. The fixtures score nothing: the Halden card always gets the drawn verdict, other cards get the "all three good" state, and a short answer gets "say a little more".

## The routes the screens call

§10 of the spec lists most of these. The rest are what the screens needed and §10 doesn't have; they are marked **addition**, so the backend can be built to match or the screens changed to suit it. Shapes are in `src/types.ts`.

| Route | | Returns |
|---|---|---|
| `GET /v1/ai-daily/today` | §10 | `Edition` (with `funnel`, `previous`, `is_latest`, `late`) |
| `GET /v1/ai-daily/editions/{date}` | §10 | `Edition` |
| `GET /v1/ai-daily/search?q=&kind=` | §10 | `{ hits: ArchiveHit[], editions: string[] }` |
| `GET` / `POST` / `DELETE /v1/ai-daily/points` | §10 | `TalkingPoint[]` (with the card's `headline`, `withdrawn`) |
| `GET /v1/ai-daily/cards/{item_id}` | **addition** | `DailyCard`: the card a Talk page is about |
| `GET` / `POST /v1/ai-daily/reads` | **addition** | `{ days }`: the week strip; opening an edition counts as reading it (AC-9.8) |
| `POST /v1/ai-daily/talk` | §10 | `TalkAttempt`, not a bare M06 session id: the page needs the interviewer and the opening line |
| `GET /v1/ai-daily/talk/{id}` | **addition** | `TalkAttempt` |
| `POST /v1/ai-daily/talk/{id}/answer` | **addition** | `TalkAttempt`: the follow-up, then `done` |
| `GET /v1/ai-daily/talk/{id}/feedback` | **addition** | `TalkFeedback`: checks, the compare, the one fix, counts |
| `GET /v1/ai-research/labs` | §10 | `Lab[]` (`few_sources`, `featured`) |
| `GET /v1/ai-research/plan?lab_id=&minutes=` | **addition** | `SessionPlan`: the rounds shown before starting |
| `GET /v1/ai-research/questions` | **addition** | `{approved}`: how many reviewed questions the viva may ask today; 0 shows "isn't open yet" before planning |
| `GET /v1/ai-research/standing` | **addition** | `Standing`: "Where you stand", from M04 |
| `GET /v1/ai-research/sessions?status=live` | **addition** | `LiveSessionSummary[]`: "Continue · 12 min left" |
| `POST /v1/ai-research/sessions` | §10 | `{ id }` |
| `GET /v1/ai-research/sessions/{id}` | §10 | `RoomState` |
| `POST /v1/ai-research/sessions/{id}/answer`, `/working`, `/hint`, `/pause`, `/resume`, `/end` | **addition** | `RoomState` |
| `GET /v1/ai-research/sessions/{id}/report` | §10 | `Report` |

The talk and room routes are M09's own nouns, even though §6.7 and §7 say the conversation runs on M06. A module frontend may not import another module, and the screens need things M06's routes don't carry (the card, the working pane, the checked results). So the plan is for M09's backend to drive the M06 session and M13's scoring behind these routes. If you'd rather the screens talk to M06 directly, the change is confined to `api.ts` and the two pages that call it.

## Layout

```
frontend_M09_AI_Research_Viva/
  src/routes.tsx           the seven routes, all under /ai-research (the shell mounts this)
  src/index.ts             the public surface: m09Routes, isM09Room, m09Paths, useEdition
  src/api.ts, types.ts     every route above, as hooks; the shapes
  src/components/today/    TodayPage, DailyList and DailyCard, the aside, ArchivePage
  src/components/talk/     TalkPage (TalkPanel), FeedbackPage (TalkVerdict)
  src/components/viva/     VivaHome (LabPicker, SessionPlan), VivaRoom (RoomBar, MaterialPane,
                           EstimateWorkings, Dock), ReportPage (AIReport)
  src/lib/useSpokenAnswer  one spoken answer from first word to "Done talking", on Core's turn-taking
  src/lib/useInterviewer   the interviewer's voice, and when they've finished asking
  src/ui/kit.tsx           page head, panels, pills, tabs, chips, states
  src/ui/theme.css         standalone only (see below)
  fixtures/                the sample backend, dev only
tests/                     smoke.py, voice_smoke.py, fake_m11.py
```

Component names match §11 of the plan and the design's component table.

## Rules the code keeps, and why

- **Only tokens the shell defines.** Platform_Shell imports no module's `theme.css`, so inside the shell M09 is styled only by utilities on the shell's tokens. `ui/theme.css` mirrors the shell's dec-10 values so the standalone app looks the same; it adds no colour. Warn is the shell's `reported` amber, good is `confirmed`, the weak bar is `mastery-weak`. The design kit's `--field-line` became `border-ink-faint/75`, which is 3:1 or more in both themes.
- **No `text-[11px]`…`text-[13px]`.** The shell rewrites those classes to bigger sizes (its 2026-12-10 type round). 13 px is `text-xs`, 15 px is `text-sm`.
- **Calm.** No transitions, no skeleton shimmer, no spinner. Loading is one line of text. The only things that move are the level meter while the student speaks and the clock.
- **Typing is a full mode.** With no microphone, or neither M11's recogniser nor the browser's, both voice screens open in typed mode with one line saying why.

## How voice works here

The interviewer speaks each new line through Core's `useInterviewerVoice` (M11's cast voice, or the browser's), and the mic stays shut until they finish. The student's words come from M11's recogniser through Core's `useTurnTaking`; the live caption is the browser's own recognition where it has one, else M11's rolling caption, as in M20's room. Unlike M20, a pause doesn't end the answer: turns are joined until the student presses "Done talking" or "I'm done with this one", or the talk reaches 1:30. Where M11 is down but the browser can recognise speech, its words are used, so voice works on a laptop with no M11.

## Tests

`tests/smoke.py` (with `dev:fixtures` running) opens every screen in light and dark at 1440 px. It checks each has one `h1` and no console errors apart from M11's, and writes screenshots to `tests/out/` to compare with `plan_in_depth/ui_ai_research/screens/`. With `--flow` it then, in typed mode:

- talks about a card through to the verdict;
- tries a too-short answer;
- saves a card;
- runs a 15-minute viva: answers by Ctrl+Enter, shows working and gets it checked, takes a hint, pauses and resumes, and ends early into the report.

`tests/voice_smoke.py` checks the spoken path headless: Chrome's fake microphone playing a recording (`FAKE_AUDIO=some.wav`), with `tests/fake_m11.py` standing in for the recogniser on :8111. It covers the mic opening, the clock starting at the first sound, the caption, "Done talking", the follow-up and the verdict, then the same in the room.

## Mounting it in the shell (Platform_Shell, not this repo)

1. `vite.config.ts`: `"@ai/m09": sibling("AI_Research_Viva/Frontend/frontend_M09_AI_Research_Viva/src/index.ts")` in `MODULE_SRC`; `m09: 8109` in `API`; `"ai-research": "m09"` and `"ai-daily": "m09"` in `OWNER`; `"ai-research": "m09"` in `SCREEN_OWNER`.
2. `tsconfig.json` `paths`: `@ai/m09` the same way.
3. `src/theme.css`: `@source "../../AI_Research_Viva/Frontend/frontend_M09_AI_Research_Viva/src";` (the shell refuses to start without it).
4. `src/main.tsx`: `{m09Routes}` in the routes; in `useInRoom`, `if (isM09Room(location.pathname)) return true;` so the room is full-window; a nav item `{ to: "/ai-research/today", label: "AI research", icon: "sparkles" }` in place of the registry's "ML / Research Viva" placeholder.
5. Platform_Core's `modules.ts`: M09's name "AI Research Viva", `path: "/ai-research"`, `live: true` once the shell mounts it.

## Where the build differs from the drawing

- The date reads "Friday, 11 December". The drawing says Thursday, but 11 December 2026 is a Friday, and the week strip in the same drawing already marks Friday as today.
- The archive is built (FR-9.11) from the same rows and tabs as screen 1, though it isn't drawn.
- "Read the two-minute explanation" opens the explanation in place under the item rather than on a page of its own, because there is no explanation page to go to yet.
- "Download PDF" uses the browser's own print-to-PDF until the backend sends a `pdf_url`.
- LaTeX in the working pane is sent as written between `$` signs. There's no live preview yet: that needs a renderer such as KaTeX, which §11 asks for and nothing here installs.
