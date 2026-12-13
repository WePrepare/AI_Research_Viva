# M09 — TODO · AI Research Viva

> **Implementation progress: 82%** in the current changes. The last merged count was 74%. The deployed viva still needs a human-reviewed bank (AC-9.2).
>
> _Method: `(met + ½ × partial) ÷ total` = (12 + 3.5) ÷ 19, counted from the spec's §8._

Task list for taking **M09 — AI Research Viva** to 100% of [M09_AI_Research_Viva.md](M09_AI_Research_Viva.md). Read the spec's §0 first: it says what changed and why.

**Order.** The briefing first (weeks 1–2): it is useful on its own, needs no other module, and feeds the viva's current-AI and paper rounds. Then the bank, then the rounds.

---

## Decisions needed before building (spec §18)

- [ ] **Who reviews the AI question bank** (a faculty member, a team member, or a paid reviewer). Blocks scoring: AC-9.2 forbids scoring unreviewed items.
- [ ] Briefing for everyone, or only students with an AI goal (recommendation: everyone can open it; the Today card shows only for AI goals).
- [ ] How lab names appear in the product (recommendation: only as the student's own target label, with links to the lab's public pages; no logos; never "this is what they ask").
- [ ] Confirm arXiv's current metadata terms before storing abstracts (spec §6.8).

## Week 1 — Today in AI: the pipeline

- [ ] **Day 1.** Repo skeleton: `Backend/backend_M09_AI_Research_Viva` (FastAPI + SQLModel on Platform_Core, pinned by tag), `Frontend/frontend_M09_AI_Research_Viva`, `module.json`, ports 8109/5209, CI (ruff 0.17.1 + pytest; typecheck + build), `WEPREPARE_READ_TOKEN` secret. Erase route `DELETE /v1/ai-research/candidate/{id}` from day one (FR-9.19). All datetimes timezone-aware UTC.
- [ ] **Day 2.** Source readers with recorded fixtures (no network in tests): arXiv RSS (cs.AI, cs.LG, cs.CL, cs.CV, cs.RO, stat.ML; ≤ 1 request / 3 s), Hugging Face `/api/daily_papers` (best-effort), lab RSS (OpenAI, Google DeepMind, Google Research, Microsoft Research, IBM Research, NVIDIA), Anthropic and Meta AI news pages (once a day), HN Algolia (`tags=front_page` + AI queries), India sources. Source list in a config file with owner and review date.
- [ ] **Day 3.** Normalise (canonical URL, arXiv id), dedupe (id, URL, title similarity > 0.9), classify into domains A–L and kinds (keyword prior; model only for the ambiguous).
- [ ] **Day 4.** Score (spec §6.4) and the diversity rules for the ten (FR-9.10).
- [ ] **Day 5.** Card writing (what / why / ask / say) on the platform's extraction tier, and **the check** (FR-9.9): numbers, proper names and comparatives must be in the source's title or abstract. Reuse M15's checker from `jobs/news.py`. Test: 50 hand-made cards, 20 with one invented fact, all 20 dropped.
- [ ] **Day 6.** Publish `ai-daily/YYYY-MM-DD.json` to the `ai-daily-data` branch from a scheduled GitHub Actions workflow at 02:00 UTC (copy M15's `news.yml`: secrets, read token, `workflow_dispatch`); the loader route (service only); takedown (FR-9.15).

## Week 2 — Today in AI: the student's side

- [ ] **Day 7.** Today in AI page (hairline rows; filters; archive; search) and the Today card in the shell (FR-9.11). The app's calm style: no transitions. *The page, archive and search UI are built (see Done); the Today card and the routes behind them are not.*
- [ ] **Day 8.** Talk about it (FR-9.12): a single-turn M06 session from a card; M13 scores accuracy (claims checked against the source), clarity and opinion; "unverified" for claims about sources we don't hold (FR-9.17). *Both screens are built; the backend routes they call (`/v1/ai-daily/talk/…`, Frontend/README.md) are not.*
- [ ] **Day 9.** Lab profiles (FR-9.1): the nine profiles of spec §4.1 with evidence rows (URL, grade, date); the lab picker.
- [ ] **Day 10.** About 90 AI concepts into M04's ontology with prerequisites, **reviewed before loading** (FR-9.3). The item contract added to M05 (FR-9.2, FR-9.4: `shelf_life`, `expires_on`).

## Week 3 — The viva

- [ ] **Days 11–13.** The bank's first 200 items: foundation + core bands, domains A–D first. Drafted with a model, approved by the reviewer; every key point cites a source. Never copied from books, blogs or interview reports.
- [ ] **Day 14.** Session planner (spec §7.8) on M06; rounds F (fundamentals) and C (current AI) (FR-9.5).
- [ ] **Day 15.** Verify-then-score (FR-9.6): estimates with unit parsing and tolerance bands; derivations with `sympy` and step-matching.
- [ ] **Day 16.** Round R (paper discussion, both modes) and round L (lab fit).
- [ ] **Day 17.** Round D (design) on M13's design rubric.
- [ ] **Day 18.** Round P: port Revision 1's detectors (Appendix A) and add the five LLM-project detectors; every finding cites a span (FR-9.7).
- [ ] **Day 19.** The report (spec §2.4) and M04 observations (FR-9.18); M24's fortnightly line; saved talking points into M06's AI sessions (FR-9.13).
- [ ] **Day 20.** Rovix morning notification, opt-in (FR-9.14); the replay test over 14 recorded days (AC-9.1, AC-9.5).
- [ ] **Day 21.** Researcher review of the questions for 3 profiles (AC-9.6) and fixes.

## Upgrades (proposed 11 Dec 2026)

Ideas from a review of the frontend and the spec, ordered by value. They sit beside the weeks above, not inside them; each is extra to a requirement, so none changes the completion figure until it is built and tested.

**Make the core loop real**

- [ ] **First: the briefing pipeline, with the invented-fact test** (Week 1, Days 2-6). Useful on its own and needs no other module.
- [ ] **A reviewed first bank of 200 items, with verify-then-score on estimates** (Days 11-15). Unit parsing, tolerance bands, `sympy` for derivations. This is what no other interview-prep tool does.
- [ ] **Name the question-bank reviewer** (decision above). Nothing can be scored until then.

**Make Today in AI a habit**

- [ ] Spaced repetition: bring back cards the student answered badly, using `shelf_life` and `expires_on`.
- [ ] Rank the ten by the student's chosen lab and weak topics, not by general importance alone.
- [ ] A short daily digest by email or push (Rovix morning notification, Day 20, is the opt-in hook).
- [ ] A streak that counts a card answered aloud, not only opened.

**Make the viva room feel like an interview**

- [ ] Adaptive follow-ups that probe what the student actually said, not a fixed script.
- [ ] Pressure modes: timed, "stuck" (the interviewer gives hints), hostile panel.
- [ ] Replay: the student's answer beside a model answer, with filler-word and pause stats.
- [ ] The report ends in a 7-day plan that feeds the next briefing and the next viva.

**Trust and safety**

- [ ] Keep every lab claim graded with evidence; never imply insider knowledge of a lab's questions.
- [ ] Erase route `DELETE /v1/ai-research/candidate/{id}` from day one (FR-9.19), and the shell's "Delete everything" entry.
- [ ] Confirm arXiv's metadata terms before storing abstracts.

**Engineering hygiene**

- [ ] GitHub Actions on every push: typecheck and build now; ruff and pytest once the backend exists.
- [ ] Tests beyond `tsc`: component tests for the answer flow (voice, then typed fallback), and `tests/smoke.py` running in CI.
- [ ] Lazy-load each route; the build is one 436 kB chunk (138 kB gzipped).
- [ ] Accessibility pass on the viva room and the "Done talking" control: keyboard and screen reader, typed mode as a full path.

## Later

- [ ] The remaining ~280 items (research band; domains E–L in depth).
- [ ] Monthly re-fit of the ranking weights from saves and talk attempts, with review (FR-9.16).
- [ ] Monthly bank maintenance: expired items, concepts the briefing keeps mentioning that have no items, upheld disputes.

## Platform wiring (outside this repo)

- [ ] Platform_Core `modules_meta.py`: name "AI Research Viva", spec slug `M09_AI_Research_Viva`, noun `ai-research`.
- [ ] Platform_Shell `src/lib/modules.ts` (name, blurb) and the proxy table: `ai-research` and `ai-daily` → m09 (unique nouns, not prefixes).
- [ ] Platform_Shell: mount `m09Routes`, add the `@source` line, and full-window room via `isM09Room` (the five steps are in Frontend/README.md, "Mounting it in the shell").
- [ ] PORTS.txt in every copy: the M09 row's name (ports unchanged).
- [ ] Shell Settings: add M09 to "Delete everything" (`src/lib/erase.ts`).

---

## Done

- **13 Dec 2026 · review and scoring.** FR-9.14 moves to met in code with opted-in Rovix delivery and retry coverage. Local configuration and hosted delivery still need verification.
  - **Partial (7):** FR-9.2 has a revision-bound operator approval workflow and 12 drafts awaiting reviewers. FR-9.3 has 89 mechanically validated concept drafts awaiting faculty review and import. FR-9.5 still needs approved questions for each planned round. FR-9.7 now cites exact spans for selected methodology checks on the project description, with repo and results-table analysis still pending. FR-9.12 still uses local Talk about it scoring. FR-9.13 still needs the general M06 AI-role planner integration. FR-9.18 has M13 scoring and can use M13's M04 outbox with practice consent, pending approved ontology and live ingestion verification.

- **12 Dec 2026 · recount.** Counted against §8 from the merged code (PRs #4 and #5 here; Mock_Interview_Engine #26, Platform_Shell #42 and Platform_Core #15 as reported in `WEPREPARE_HANDOFF.md`, not re-verified from this repo):
  - **Met (11):** FR-9.1, 9.4, 9.6, 9.8, 9.9, 9.10, 9.11, 9.15, 9.16, 9.17, 9.19. Moved up since the 11 Dec count: 9.8 (a scheduled publisher run published a nine-card edition and the server imported it automatically) and 9.11 (the shell's Today card is mounted); 9.19 now erases viva sessions held in M06 too.
  - **Partly met (6, half each):**
    - 9.5: all six round types run through M06, but only with approved questions, and the bank has none.
    - 9.7: the rule that every critique cites a span exists; Appendix A's detectors are not ported.
    - 9.12: Talk about it works end to end, scored by local checks rather than M13.
    - 9.13: saved points reorder M09's own Current AI round; general M06 AI-role interviews are not checked.
    - 9.14: the opt-in and the 08:00 payload exist; Rovix does not send it.
    - 9.18: a transcript-based report and recorded M04 observations; no M13 scoring and no M04 ingestion.
  - **Not started (2):** 9.2 the reviewed bank (12 drafts in `Backend/review/question-bank-draft.json`, all unapproved) and 9.3 the 90 concepts. Both wait on a named human reviewer.
  - **Gate:** AC-9.2 is enforced in `viva.prepare` and rechecked in the report (see the hardening PR for the IST-day expiry fix). A viva start with no approved bank returns 409.
  - **Still open:** unattended scheduled publishing on a hosted environment; M13 wiring; project and paper rounds; M04, Rovix and M06 integrations; the HN source-quality rule.

- **11 Dec 2026 · the backend, without the viva room.** [`Backend/`](../Backend/README.md): 119 tests, ruff clean, run against live arXiv, Hugging Face, lab feeds and Hacker News, and used from the real frontend (a Talk about it that caught an invented "87 percent"). Counted against §8:
  - **Met (9):** FR-9.1 lab profiles with evidence grades; 9.4 shelf life (dated items expire; dated cards leave the talking points); 9.6 verify-then-score for estimates and derivations (student input is vetted before it reaches sympy); 9.9 the check (the 50-card test: 20 with one invented fact, all 20 dropped, none of the 30 true ones lost); 9.10 the diversity rules; 9.15 takedown from every edition; 9.16 monthly re-fit as a proposal a reviewer must approve; 9.17 unverified, never wrong; 9.19 erase.
  - **Partly met (8, half each):** 9.8 the pipeline (every stage runs; the writer is extractive, not a model; no scheduled publish; no Anthropic, Meta, India or GitHub sources yet); 9.11 page, archive and search (the Today card in the shell is not built); 9.12 Talk about it (works end to end; scored by deterministic checks, not M13 and M06); 9.5 the planner (plans are right; no rounds run); 9.7 the evidence rule (the rule is code; Appendix A's detectors are not ported); 9.13 saved points (the route M06 reads exists; M06 does not read it); 9.14 Rovix (opt-in and the 08:00 payload exist; M21 does not send it); 9.18 M04 observations are recorded (no report).
  - **Not started:** 9.2 the reviewed bank and 9.3 the 90 concepts (both wait on naming a reviewer).
  - Known weak spot: Hacker News items carry a title and no abstract, so their cards say little, and a tweet can reach the ten. A source-quality rule is the next fix.

- **11 Dec 2026 · the frontend, UI only.** The six screens of `ui_ai_research.md`, plus the archive, in [`Frontend/frontend_M09_AI_Research_Viva`](../Frontend/README.md): every state the design lists, light and dark, voice and typed. It runs on sample data (`npm run dev:fixtures`) until the backend exists. It needs some routes §10 doesn't list; Frontend/README.md marks them "addition". This moves no requirement to met, because each of FR-9.11, 9.12 and 9.18 also needs its backend, so the completion figure above is unchanged.
  - Still to do on the frontend: the Today card in the shell, the Rovix notification, the takedown admin view, phone layouts (all undrawn), LaTeX preview in the working pane, and the shell wiring below.
