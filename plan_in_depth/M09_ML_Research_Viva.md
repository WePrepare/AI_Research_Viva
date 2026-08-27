# M9 — ML / Research Viva & Project Interrogation

> **Master plan reference:** §35 · **Phase:** 2 · **Owner:** E1 · **Depends on:** M1, M3, M5, M13 · **Feeds:** M13, M19
> **This is the round the HOD and the ISRO advisor will judge the project by.**

---

## 1. In one paragraph

An interviewer that can attack your method. The student's own project — repo, report, results table — becomes the material, and the questions are the ones a thesis examiner or a research-team lead would actually ask: derive the loss gradient, justify the baseline, explain the data split, defend the hyperparameter, read your own results table, state what would falsify your claim. Because most student ML projects are a tutorial with a dataset swapped in, this round is the fastest way to find out whether someone *understands* their work or *ran* it. It is also, deliberately, the round that demonstrates our platform is a CSE(AI) capstone rather than a chatbot with a timer.

---

## 2. Reverse-thinking: the user

### 2.1 The three students

| Student | Project | What happens in a real viva | What we must produce |
|---|---|---|---|
| **Tutorial follower** | CNN on PlantVillage, 94% accuracy | Collapses on "what's your baseline?" | A gentle, specific discovery of the gap — not humiliation |
| **Competent implementer** | Real pipeline, sensible eval, no novelty | Does fine until "why this architecture?" | The push into *why*, which is where they grow |
| **Actual researcher** | Own method, ablations, a paper draft | Wants the derivation and the limitation | Questions that are hard enough to be worth their time |

The third student is rare and disproportionately important: they are the one who tells their whole lab about us.

### 2.2 The emotional arc

```
BEFORE   "I got 94%, the project's done."                 (result-as-achievement)
   ↓
DURING   "…what do you mean, what was my baseline?"        (the floor opening)
   ↓
AFTER    "94% is meaningless without the class balance."   (methodological insight)
   ↓
NEXT     Re-runs their eval properly.                       (real learning)
```

That "94% is meaningless without the class balance" moment is the single most valuable thing this module produces, and it costs one well-timed question.

### 2.3 The screen

Split view, because the artifacts *are* the interview:

```
┌───────────────────────────────────────────────────────────────────────┐
│ Dr. Menon · Research Lead        ML viva · 14:02 left                 │
├──────────────────────────┬────────────────────────────────────────────┤
│                          │  YOUR MATERIAL              [report ▾]     │
│ "You report 94% accuracy │                                            │
│  on the test set.        │   Table 3: Results                         │
│                          │   ┌──────────┬────────┬──────┬─────────┐   │
│  Table 3, row 2 — your   │   │ Model    │ Acc    │ F1   │ Params  │   │
│  F1 is 0.71.             │   ├──────────┼────────┼──────┼─────────┤   │
│                          │   │ Baseline │ 0.89   │ 0.44 │ 1.2M    │   │
│  Why the gap?"           │   │ Ours     │ 0.94   │ 0.71 │ 4.8M    │◀  │
│                          │   │ ResNet50 │ 0.95   │ 0.82 │ 25M     │   │
│  ▁▃▅▇ listening          │   └──────────┴────────┴──────┴─────────┘   │
│                          │                                            │
│ [ ✏️ scratchpad ]         │   [ code ] [ report ] [ table ] [ plots ]  │
└──────────────────────────┴────────────────────────────────────────────┘
```

**The highlighted row is generated, not decorative** — the interviewer points at the exact cell it's asking about. That precision is what makes it feel like a viva rather than a quiz.

**The scratchpad** (LaTeX-capable, or freehand on tablet) exists because derivation questions are unanswerable in speech alone. A student asked to derive a gradient needs somewhere to write `∂L/∂w`.

### 2.4 The report — the part that changes behaviour

```
  Your project, examined

  METHODOLOGY
  ⚠ Baseline    You compared against an untrained baseline, not
                a reasonable one. Against ResNet50 (Table 3, row 3)
                your model is worse on F1 with 5× fewer params —
                that's actually your real contribution. Lead with it.
  ⚠ Split       Random split on a dataset with multiple images per
                plant means near-duplicates crossed train/test.
                Your 94% is optimistic. Try a group split by plant ID.
  ✓ Metric      You reported F1 alongside accuracy. Most don't.

  WHAT YOU COULDN'T DEFEND
  · Why 3 conv layers (you said "it worked")
  · What happens on an unseen disease class
  · Why lr=3e-4

  THE ONE THING
  Re-run with a grouped split. If accuracy drops below 85%, that's
  the honest number — and knowing it is worth more than the 94%.

  [ Generate a fix-list for my report ]
```

This is the output that a faculty advisor would sign off on, and it is genuinely useful beyond interviews — students will use it to fix their actual projects. That's a strong retention loop.

---

## 3. Reverse-thinking: the developer

### 3.1 The six traps

**Trap 1 — Letting an LLM grade a derivation from vibes.** Models are unreliable at judging whether an unfamiliar-but-correct derivation is right, and will confidently mark a valid alternative route wrong. *Counter: verify-then-score — extract the mathematical claims, check symbolically with `sympy` where possible or against a reference derivation with step-level credit, and only then apply the rubric (§6.5).*

**Trap 2 — Assuming a paper exists.** Most students have a report, some have slides, many have neither. *Counter: the module must work from the repo alone (M3), with the report as an optional enrichment.*

**Trap 3 — Table extraction that silently mangles numbers.** A results table read wrong produces a question about a number that isn't there, which instantly destroys credibility. *Counter: extract, then **show the student what we read** and let them correct it — same pattern as M1/M8 (§6.3).*

**Trap 4 — Questions that are too hard for the median student.** A round that opens with "derive the backprop equations for your attention layer" makes 90% of students quit in the first minute. *Counter: difficulty is driven by the project's own sophistication (§6.2) and by θ, and the round always opens with a describe-your-work question.*

**Trap 5 — Treating "I don't know" as the end.** In a viva, "I don't know" is where the *teaching* starts. *Counter: every probe has a `teach_on_fail` payload — a two-sentence explanation delivered in the report, and optionally offered in Practice mode immediately.*

**Trap 6 — Hallucinated critique.** Claiming "you have data leakage" when there is none is a serious, credibility-ending error, especially in front of faculty. *Counter: methodological findings come from **deterministic detectors over the code** (§6.4), and any LLM-generated critique must cite a code span or a report span that verifiably contains the thing it claims.*

### 3.2 The non-obvious hard parts

1. **Finding the eval code is harder than it sounds.** It might be in `train.py`, a notebook cell, or nowhere. Absence is itself the finding ("there's no separate evaluation — how did you get this number?").
2. **Symbolic verification only covers a fraction of derivations.** `sympy` can check `d/dw (w²) = 2w`; it cannot check a hand-waved chain rule over a custom layer. Design the credit model to fall back to reference-step matching gracefully.
3. **Domain breadth.** ML is not one field. A CV project, an NLP project, and a time-series project need different detectors and different question banks. Scope Phase 2 to CV + tabular + NLP-classification, which covers ~85% of campus projects.
4. **The report PDF is a mess.** Two-column IEEE format, figures as images, tables as images. Same layout problems as M1, plus formulas.
5. **Not every project is ML.** A web-dev or embedded project needs the same *interrogation* treatment with different detectors. Build the ML detectors first; keep the framework general.

---

## 4. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-9.1 | Work from repo alone; report/slides are optional enrichment | P0 |
| FR-9.2 | Extract the ML pipeline: data load → preprocess → split → model → train → eval → save | P0 |
| FR-9.3 | Detect methodological issues deterministically from code | P0 |
| FR-9.4 | Extract results tables from a report with a confirmation step | P1 |
| FR-9.5 | Generate probes across 7 families (derivation, design, hyperparameter, data, metric, table-reading, limitations) | P0 |
| FR-9.6 | Scale difficulty to project sophistication and candidate θ | P0 |
| FR-9.7 | Scratchpad supporting LaTeX and freehand for derivations | P1 |
| FR-9.8 | Verify-then-score for mathematical claims | P0 |
| FR-9.9 | Every critique cites a verifiable code or report span | P0 |
| FR-9.10 | `teach_on_fail` explanation for every probe | P0 |
| FR-9.11 | Produce a methodology report usable outside interview prep | P1 |
| FR-9.12 | Support non-ML projects with a general interrogation path | P1 |
| FR-9.13 | Never assert a methodological flaw without evidence | P0 |

---

## 5. Data contracts

```python
class MLPipeline(BaseModel):
    dataset_refs: list[DatasetRef]        # path, loader, size if inferable
    split: SplitInfo | None
    preprocessing: list[str]
    model_def: ModelInfo | None
    training: TrainingInfo | None
    evaluation: EvalInfo | None
    artifacts: list[str]                  # saved weights, plots
    missing_stages: list[str]             # THE interesting field

class SplitInfo(BaseModel):
    method: Literal["random","stratified","group","temporal","predefined","unknown"]
    ratios: list[float] | None
    seed: int | None
    grouping_key: str | None
    span: SourceSpan
    leakage_risk: Literal["none","possible","likely"]
    leakage_reason: str | None

class EvalInfo(BaseModel):
    metrics: list[str]
    on_split: Literal["test","val","train","unknown"]
    class_balance_known: bool
    baseline_present: bool
    baseline_kind: Literal["none","trivial","untrained","published","ablation"] | None
    span: SourceSpan | None

class MethodologyFinding(BaseModel):
    rule_id: str
    severity: Literal["critical","significant","minor"]
    statement: str
    evidence: list[SourceSpan]            # MUST be non-empty (FR-9.9)
    probe: str
    teach_on_fail: str
    confidence: float

class DerivationProbe(BaseModel):
    prompt: str                           # "derive ∂L/∂w for your loss"
    reference_steps: list[str]
    symbolic_target: str | None           # sympy-checkable expression, if any
    partial_credit: dict[str, float]      # step -> credit
    common_errors: list[str]              # for targeted feedback

class ResultsTable(BaseModel):
    caption: str
    columns: list[str]
    rows: list[list[str]]
    source_page: int
    confirmed_by_user: bool
    anomalies: list[str]                  # "F1 much lower than accuracy → imbalance"
```

---

## 6. The pipeline in minute detail

### 6.1 Material assembly
```
repo snapshot (M3)  → required
report PDF          → optional; layout parse as M1, plus figure/table extraction
slides              → optional
results table       → from report, or from a CSV/JSON in the repo, or asked verbally
```
If nothing but a repo exists, the round still runs at full strength — the code contains the methodology.

### 6.2 Pipeline extraction & sophistication scoring
AST + import analysis identifies stages. Sophistication (drives difficulty):
```
0.0–0.3  single script, library model, no eval separation      → tutorial tier
0.3–0.6  modular, proper split, metrics beyond accuracy        → competent tier
0.6–0.85 ablations, multiple baselines, tuned, error analysis  → strong tier
0.85+    custom method, statistical testing, reproducibility   → research tier
```
The opening question is the same for everyone ("walk me through what you built"); the *second* question is where the tiers diverge.

### 6.3 Report & table extraction
Tables via `pdfplumber` + a vision fallback for image-tables. Every extracted table is shown to the student:

> *"I read this as your results table — is it right?"* [inline editable]

Confirmation is required before any question references a specific number. Getting a number wrong in a viva question is worse than not asking it.

**Anomaly detection on the table** (this is where good questions come from):
- accuracy ≫ F1 → class imbalance → *"what's your class distribution?"*
- our model beats every baseline by a lot → *"that's a big jump — what's driving it?"*
- no baseline row at all → the highest-value question in the round
- params column shows ours ≫ baseline → *"is the gain from the method or the capacity?"*
- val ≈ test exactly → *"did you tune on the test set?"*

### 6.4 Methodology detectors (deterministic, evidence-required)

| Rule | Detection | Severity |
|---|---|---|
| `no_holdout` | Evaluation reads the same split used for `fit` | critical |
| `random_split_grouped_data` | `train_test_split` without `groups=` on a dataset whose filenames share a prefix pattern (multiple samples per entity) | critical |
| `temporal_leak` | Time-series data with a non-temporal split | critical |
| `preprocess_before_split` | `StandardScaler.fit`/vocabulary build on the full dataset before splitting | significant |
| `tuned_on_test` | Test metrics computed inside a hyperparameter loop | critical |
| `no_baseline` | No comparison model or trivial-baseline computation anywhere | significant |
| `accuracy_only_imbalanced` | Only accuracy reported AND class counts imbalanced > 3:1 | significant |
| `no_seed` | No `random_state`/`torch.manual_seed` → unreproducible | minor |
| `single_run_claim` | One run reported as a result with no variance | minor |
| `augment_on_test` | Augmentation applied to the eval transform | significant |
| `metric_mismatch` | Regression metric on a classification task or vice versa | significant |

Every finding carries the `SourceSpan` that triggered it. **A finding with no span is a bug and is dropped** — that rule is what prevents hallucinated critique in front of faculty.

### 6.5 Probe families & verify-then-score

| Family | Example | Scoring method |
|---|---|---|
| **Derivation** | "Derive the gradient of your loss w.r.t. the output layer" | Symbolic check (`sympy`) where expressible; else step-matching against `reference_steps` with partial credit |
| **Design defence** | "Why 3 conv layers? What did you try?" | Rubric: was there a *process*, or is it arbitrary? Arbitrary is fine **if admitted** — pretending is what's penalised |
| **Hyperparameter** | "lr=3e-4 — did you sweep? What happened at 1e-3?" | Rubric + honesty check |
| **Data** | "How did you split? Any images of the same plant in both sets?" | Cross-checked against `SplitInfo` — we already know the answer |
| **Metric literacy** | "95% accuracy on a 95/5 split — what does that tell me?" | Rubric with a hard key point (the trivial classifier) |
| **Table reading** | "Row 2, F1 is 0.71 while accuracy is 0.94 — explain" | Rubric + anomaly-specific key points |
| **Limitations** | "What's the strongest argument against your conclusion?" | Rubric — the discriminative question for research tier |

**Verify-then-score flow for maths:**
```
1. Extract claims from the answer (equations from scratchpad + spoken statements)
2. Normalise notation (α/alpha, ∂/d, ^/**)
3. sympy.simplify(claim - reference) == 0 ?  → correct
   else: align to reference_steps, award per-step partial credit
4. Only now apply the rubric, with the verification result as context
```
This ordering is what prevents the "marked wrong because it looked unfamiliar" failure.

### 6.6 Difficulty escalation within the round
```
Q1  describe (everyone)
Q2  a design decision (tier-scaled)
Q3  data/methodology — driven by the highest-severity finding
Q4  metric or table reading
Q5  derivation (only if tier ≥ competent AND θ_ml is adequate)
Q6  limitations (everyone — the best question in the round for all tiers)
```
Q6 is universal because "what's wrong with your work?" is answerable at every level and is enormously diagnostic.

### 6.7 `teach_on_fail`
Every probe carries a 2–3 sentence explanation, written at authoring time, delivered:
- **Practice mode:** immediately, conversationally.
- **Mock/Final Boss:** in the report only.

Example: *"A baseline is what you'd get without your method — for imbalanced data, always predicting the majority class. If your model doesn't clearly beat that, the number isn't telling you what you think it is."*

---

## 7. API surface

```
POST /v1/viva/materials                {repo_id, report_file?, slides?}
GET  /v1/viva/{id}/pipeline            extracted MLPipeline + missing stages
GET  /v1/viva/{id}/tables              extracted tables (unconfirmed)
POST /v1/viva/{id}/tables/confirm      {corrected}
GET  /v1/viva/{id}/findings            MethodologyFinding[] (internal)
GET  /v1/viva/{id}/probes              generated ladder
POST /v1/viva/{turn_id}/scratchpad     {latex|strokes|image}
GET  /v1/viva/{id}/methodology-report  the standalone project review
```

---

## 8. UI specification

**Components:** `MaterialSplitView` (tabs: code / report / table / plots) · `TableConfirm` · `Scratchpad` (LaTeX + freehand) · `HighlightedCell` (the interviewer's pointer) · `MethodologyReport` · `TeachCard`

**Scratchpad detail:** three input modes — LaTeX (with a live preview and a small symbol palette), freehand (stylus/touch, stored as strokes + an image), and plain text with `^` and `_` conventions. Converted to a normalised form for verification. **This must not be fiddly**: a student fighting a maths editor under time pressure is a bad experience, so plain text with a forgiving parser is the default.

**Highlighted cell:** when the interviewer references Table 3 row 2, that row highlights and scrolls into view. Small feature, big credibility.

**Accessibility:** all table content in the DOM as a real `<table>`; the scratchpad has a text mode; every plot has an alt description generated at extraction time.

---

## 9. Edge cases

| ID | Case | Behaviour |
|---|---|---|
| EC-9.1 | No report, only a repo | Full round; table questions replaced by code-derived ones |
| EC-9.2 | Non-ML project | General interrogation path: architecture, trade-offs, testing, failure handling |
| EC-9.3 | Notebook-only project | Cell-order analysis; "did you run these in order?" is a real and revealing question |
| EC-9.4 | Project is a fine-tune of a pretrained model | Probes shift: "what did you freeze? why? what's the base model's licence?" |
| EC-9.5 | Table extraction fails | Ask verbally: "what were your headline numbers?" — works fine |
| EC-9.6 | Student can't do any derivation | Round pivots away from maths after one attempt; no repeated failure |
| EC-9.7 | Detector fires but student explains why it's fine | Finding marked `refuted_by_candidate` and **removed from the report** — they were right |
| EC-9.8 | Research-tier student | Escalate to limitations, statistical significance, related-work positioning |
| EC-9.9 | Project uses a dataset we know is leaky/deprecated | Corpus of known dataset caveats → an informed probe |
| EC-9.10 | Student's numbers are impossible (99.9% on a hard task) | Probe gently and specifically; never accuse |
| EC-9.11 | Scratchpad unavailable (no stylus, no keyboard) | Verbal derivation accepted; scored with looser step-matching |
| EC-9.12 | Two projects submitted | Pick the higher-sophistication one; offer the other as a second round |

**EC-9.7 deserves emphasis.** When a student successfully defends against one of our detector findings, we were wrong, and the report must reflect that. Building this in from day one prevents a class of embarrassing feedback and makes the round feel fair.

---

## 10. Failure modes & fallbacks

| Failure | Fallback | User sees |
|---|---|---|
| Pipeline extraction fails | LLM reading of the repo + verbal questions | Fewer code-specific probes |
| Table extraction fails | Verbal elicitation | "Tell me your headline numbers" |
| Symbolic verification errors | Step-matching only | Nothing |
| No findings detected | Fall back to design/limitations probes | Round still strong |
| Report PDF unparseable | Repo-only path | "I couldn't read the report — working from the code" |

---

## 11. Performance & cost budget

| Operation | p95 | Cost |
|---|---|---|
| Pipeline extraction (AST + LLM) | 20 s (async, pre-round) | ₹1.4 |
| Report parse + tables | 25 s (async) | ₹1.8 |
| Detector run | 2 s | — |
| Probe generation (7 families) | 12 s (async) | ₹1.6 |
| Per-turn interviewing (frontier tier — needed here) | 3.8 s | ₹0.22/turn |
| Derivation verification | 1.5 s | ₹0.10 |
| **14-minute round total** | | ≈ ₹7.5 |

The most expensive round we run, and correctly so — this is where model judgement quality matters most.

---

## 12. Test plan

**Unit** — each detector against 3 positive/3 negative repos · symbolic verification on 30 derivations (including 5 valid-but-unusual routes that must **not** be marked wrong) · table anomaly detection.

**Integration** — 20 real student ML projects across all four sophistication tiers; assert: ≥3 evidence-backed findings on tutorial-tier projects, 0 findings without spans, no hallucinated critique on manual review.

**Faculty review [the real gate]** — a faculty member reviews the generated questions for 15 projects and rates each "would I have asked this?" on 1–5. **Target ≥ 4.0 mean.** This is AC-9.5 and it is the metric that matters for this module's credibility.

**Adversarial** — a project with a deliberately correct methodology (must produce ~0 critical findings) · a project with 6 real flaws (must find ≥5) · a report with fabricated tables · a derivation answered correctly in an unusual notation.

**Manual QA** (12 min): run the round on a known-flawed project → verify every finding cites real code → answer one probe correctly and confirm the finding is refuted → check the methodology report reads like something a supervisor would write.

---

## 13. Metrics & acceptance gates

| ID | Metric | Target |
|---|---|---|
| AC-9.1 **[GATE]** | Every methodological claim cites a resolvable span | 100% |
| AC-9.2 **[GATE]** | Valid-but-unusual derivations not marked wrong | 5/5 on the test set |
| AC-9.3 **[GATE]** | Table-referencing questions only after confirmation | 100% |
| AC-9.4 | Detector recall on the seeded-flaw project | ≥ 5/6 |
| AC-9.5 | Faculty rating of question quality | ≥ 4.0/5 |
| AC-9.6 | Hallucinated critique on manual review of 20 projects | 0 |
| AC-9.7 | Students who fix something in their real project after this | ≥ 40% (survey) |
| AC-9.8 | Round completion rate | ≥ 75% |

---

## 14. Build order

| Day | Task |
|---|---|
| 1 | Material assembly + repo pipeline extraction (AST) |
| 2 | `SplitInfo` / `EvalInfo` extraction |
| 3 | Detectors 1–6 with mandatory spans |
| 4 | Detectors 7–11 + severity model |
| 5 | Sophistication scorer |
| 6 | Report parse + table extraction + confirmation UI |
| 7 | Table anomaly detection |
| 8 | Probe generation across 7 families + `teach_on_fail` |
| 9 | Scratchpad (text + LaTeX) |
| 10 | Symbolic verification + step-matching partial credit |
| 11 | Split-view UI + highlighted cells |
| 12 | Methodology report |
| 13 | `refuted_by_candidate` flow |
| 14 | Faculty review round + fixes |

---

## 15. Open decisions

1. **Which domains in Phase 2?** Proposal: CV + tabular ML + NLP classification. Add time-series and RL in Year 2. Say so explicitly rather than degrading silently on an RL project.
2. **Do we let students share the methodology report with their supervisor?** It's genuinely useful and would spread the product through labs. Recommendation: **yes, with a shareable link the student controls** — and it's excellent distribution.
3. **Freehand derivation scoring** needs handwriting recognition for maths, which is hard. Proposal: Phase 2 stores the image and scores the *spoken* derivation; OCR of maths is a Year-2 problem.
4. **Known-leaky-dataset corpus** — worth building? Proposal: yes, ~40 entries (PlantVillage grouping, MNIST triviality, IMDB duplicates, etc.). Two hours of work, and it makes several probes land perfectly.
5. **Should this round be available standalone (not inside a mock)?** Recommendation: **yes** — "get my project examined" is a compelling standalone product for final-year students, and it's the same engine.
