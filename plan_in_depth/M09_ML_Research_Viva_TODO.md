# M09 — TODO · ML / Research Viva & Project Interrogation

> **Completion: 0%** — 0 of 13 functional requirements met. **No repository.** The spec is written and, for several modules, reviewed; nothing is built. The requirement count is the spec's own, so this is a measure of scope ahead rather than of progress behind.
>
> _Method: `(met + ½ × partial) ÷ total`, counted from the spec, 2026-08-28. One measure applied the same way to all nineteen modules so they compare; it counts requirements, not screens or gates._

Task list for taking **M9 — ML / Research Viva & Project Interrogation** to 100% of [M09_ML_Research_Viva.md](M09_ML_Research_Viva.md).

> **This is the branch that holds the plan.** The `todo` branch carries the
> spec and this list and nothing else, so the module's own history stays
> about its code. Sync it here when something lands.

> **Read this first when starting a session on M09.** It is the running state of
> the module: what is done, what is next, and what is deliberately deferred.
> Update it as things land — a stale list is worse than no list, because the
> next session trusts it.

- **Repo:** `ML_Research_Viva`

Legend: ✅ done · 🟡 partly done · ⬜ not started

---

## 0. Ideas and scouting

Things worth building that did not come from the spec — usually from reading
somebody else's implementation. **New ideas go at the top of this section.**

The rule we keep arriving at: borrow a **technique**, not a **component**. The
platform's contracts — character offsets, per-fact provenance, permanent
evidence — are more demanding than general-purpose tools assume, so integration
usually costs more than reimplementing the one idea we actually wanted.

_Nothing scouted for this module yet._

---

## 1. Where the module stands

| | |
|---|---|
| Status | **Not started.** No code exists — no backend, no frontend, no tests. |
| Spec | Written, and the source of every row below. |
| Scope | 13 functional requirements (9 of them P0), 8 acceptance metrics (3 release-blocking), 12 edge cases. |

Everything below is ⬜ because nothing is built. That is the honest state and
it is worth writing down rather than leaving three sections saying
_To fill in._ — the point of this list is that the next session can start from
it instead of re-reading a six-hundred-line spec.

---

## 2. Functional requirements

Spec §4, verbatim. This is the authoritative list.

| FR | | Priority |
|---|---|---|
| FR-9.1 | ⬜ Work from repo alone; report/slides are optional enrichment | P0 |
| FR-9.2 | ⬜ Extract the ML pipeline: data load → preprocess → split → model → train → eval → save | P0 |
| FR-9.3 | ⬜ Detect methodological issues deterministically from code | P0 |
| FR-9.4 | ⬜ Extract results tables from a report with a confirmation step | P1 |
| FR-9.5 | ⬜ Generate probes across 7 families (derivation, design, hyperparameter, data, metric, table-reading, limitations) | P0 |
| FR-9.6 | ⬜ Scale difficulty to project sophistication and candidate θ | P0 |
| FR-9.7 | ⬜ Scratchpad supporting LaTeX and freehand for derivations | P1 |
| FR-9.8 | ⬜ Verify-then-score for mathematical claims | P0 |
| FR-9.9 | ⬜ Every critique cites a verifiable code or report span | P0 |
| FR-9.10 | ⬜ `teach_on_fail` explanation for every probe | P0 |
| FR-9.11 | ⬜ Produce a methodology report usable outside interview prep | P1 |
| FR-9.12 | ⬜ Support non-ML projects with a general interrogation path | P1 |
| FR-9.13 | ⬜ Never assert a methodological flaw without evidence | P0 |

---

## 3. Acceptance gates

Spec §13. A **[GATE]** is release-blocking; the rest are tracked.

| AC | | Target |
|---|---|---|
| AC-9.1 **[GATE]** | ⬜ Every methodological claim cites a resolvable span | 100% |
| AC-9.2 **[GATE]** | ⬜ Valid-but-unusual derivations not marked wrong | 5/5 on the test set |
| AC-9.3 **[GATE]** | ⬜ Table-referencing questions only after confirmation | 100% |
| AC-9.4 | ⬜ Detector recall on the seeded-flaw project | ≥ 5/6 |
| AC-9.5 | ⬜ Faculty rating of question quality | ≥ 4.0/5 |
| AC-9.6 | ⬜ Hallucinated critique on manual review of 20 projects | 0 |
| AC-9.7 | ⬜ Students who fix something in their real project after this | ≥ 40% (survey) |
| AC-9.8 | ⬜ Round completion rate | ≥ 75% |

---

## 4. Edge cases

Spec §12. Listed in full, because several are one afternoon each and are the
difference between a demo and a product.

| EC | | Expected behaviour |
|---|---|---|
| EC-9.1 | ⬜ No report, only a repo | Full round; table questions replaced by code-derived ones |
| EC-9.2 | ⬜ Non-ML project | General interrogation path: architecture, trade-offs, testing, failure handling |
| EC-9.3 | ⬜ Notebook-only project | Cell-order analysis; "did you run these in order?" is a real and revealing question |
| EC-9.4 | ⬜ Project is a fine-tune of a pretrained model | Probes shift: "what did you freeze? why? what's the base model's licence?" |
| EC-9.5 | ⬜ Table extraction fails | Ask verbally: "what were your headline numbers?" — works fine |
| EC-9.6 | ⬜ Student can't do any derivation | Round pivots away from maths after one attempt; no repeated failure |
| EC-9.7 | ⬜ Detector fires but student explains why it's fine | Finding marked `refuted_by_candidate` and **removed from the report** — they were right |
| EC-9.8 | ⬜ Research-tier student | Escalate to limitations, statistical significance, related-work positioning |
| EC-9.9 | ⬜ Project uses a dataset we know is leaky/deprecated | Corpus of known dataset caveats → an informed probe |
| EC-9.10 | ⬜ Student's numbers are impossible (99.9% on a hard task) | Probe gently and specifically; never accuse |
| EC-9.11 | ⬜ Scratchpad unavailable (no stylus, no keyboard) | Verbal derivation accepted; scored with looser step-matching |
| EC-9.12 | ⬜ Two projects submitted | Pick the higher-sophistication one; offer the other as a second round |

---

## 5. Data model

Spec §5 declares 6 types. None exist.

| Type | | |
|---|---|---|
| `MLPipeline` | ⬜ | Not written |
| `SplitInfo` | ⬜ | Not written |
| `EvalInfo` | ⬜ | Not written |
| `MethodologyFinding` | ⬜ | Not written |
| `DerivationProbe` | ⬜ | Not written |
| `ResultsTable` | ⬜ | Not written |

---

## 6. Deferred — inter-module

Not gaps in this module. Each needs a module that is not built or not wired
yet, and each is listed so it is not mistaken for an oversight.

The spec names **M13, M19**. Until those are wired, anything
depending on them is blocked rather than unstarted, and the distinction
matters: one is work waiting to be done and the other is work that cannot
begin.

---

## 7. First moves

When work begins, the order that has worked on M01 and M02:

1. **The manifest and the ports.** `module.json` with `depends_on` declaring
   every upstream as OPTIONAL, each with an `on_missing` sentence a student
   can act on. Rule 2: a missing dependency narrows scope, never quality, and
   never silently.
2. **Identity before endpoints.** Router-level `enforce_access` on
   `ai_core.identity`, so no route can be written without it. A per-route
   check is the one somebody omits on the sixteenth endpoint, and the
   sixteenth endpoint is the one that leaks.
3. **The P0 that carries the module's name**, not the easiest one.
4. **Contract gates from the first commit** — every route has a client, every
   hook has a screen, every response field is declared on the frontend. M01
   shipped ten routes nobody could reach before these existed.
5. **A golden corpus before the third extraction fix**, not after. On M02 it
   found four real bugs within an hour of existing.

