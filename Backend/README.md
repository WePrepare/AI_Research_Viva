# `Backend/`: M09 AI Research Viva

FastAPI, on its reserved port **8109** ([PORTS.txt](../PORTS.txt)). The routes are the ones in spec §10, plus the additions the screens needed (listed in [Frontend/README.md](../Frontend/README.md)).

```powershell
cd Backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m uvicorn backend_M09_AI_Research_Viva.app:app --reload --port 8109
```

Then, from `Frontend/`, `npm run dev` serves the screens on :5209 and proxies `/v1` here.

## Today in AI: one run

```powershell
.venv\Scripts\python.exe -m backend_M09_AI_Research_Viva.briefing.run --out data/editions
```

Reads the sources in `briefing/sources.py` (arXiv at most one request in three seconds), picks ten under the diversity rules, writes each card, **checks it against its source**, and writes `data/editions/YYYY-MM-DD.json`. About 35 seconds. The server loads every file in `data/editions` at start-up, re-running the check, or take one with `POST /v1/ai-daily/editions/load` (staff).

The card writer is `ExtractiveWriter`: it builds each part from the source's own sentences, so it cannot invent a fact and needs no model key. A model writer on the platform's extraction tier plugs in as any `Callable[[Candidate], CardText]`; the check runs on whatever it writes.

## What is here, and what is not

| Part | State |
|---|---|
| `briefing/` collect, dedupe, classify, rank, pick, write, **check**, publish | built; live run tested |
| `labs.py`, `planner.py` (profiles, evidence grades, session plans) | built |
| `bank.py` (item contract, shelf life, approval gate) | built; **the bank is empty** (no reviewer named) |
| `verify.py` (estimates with units and tolerance, derivations with sympy) | built |
| `evidence.py` | Selected methodology checks cite exact spans in the student's project description |
| `talk.py` (Talk about it: accuracy, clarity, view) | built, with deterministic checks; M13 is not the scorer yet |
| Saved points, reads, takedown, erase, Rovix opt-in, weight re-fit with review | built |
| The viva room (`/sessions`), the report | M06 runs the conversation. M09 reports round completion, verifies estimates and derivations, and shows evidenced M13 feedback for reviewed questions. |

### Run a viva

Run M06 with its `/v1/ai-vivas` route and set the same `M09_M06_SERVICE_KEY`
on both APIs. Set `M06_BASE_URL` on M09 if M06 listens somewhere other than
`http://127.0.0.1:8106`. The frontend's candidate ID must be the UUID M06 knows.

The 12 drafts in `review/question-bank-draft.json` cover all six rounds and
domains A–L. From `Backend/`, a reviewer can inspect a single draft, check its
sources, key points and verifier targets, then publish the revision they read.

```powershell
python -m backend_M09_AI_Research_Viva.review_bank m09-draft-a-01
python -m backend_M09_AI_Research_Viva.review_bank m09-draft-a-01 --reviewer "<reviewer-name>" --approve-revision "<printed-sha256>"
```

The command publishes to `$M09_DATA_DIR/bank` when configured, or
`Backend/data/bank` by default. Deploy that reviewed bank and restart M09.
Each planned round needs an approved, unexpired question. An item removed
from the deployed bank or changed after a session cannot be scored in that
session's report.

For viva scoring, set `M13_BASE_URL` on M09, `M09_BASE_URL` on M13, and the
same `M09_M13_SERVICE_KEY` on both. M13 needs an evaluator provider. Set
`M04_BASE_URL` on M09 to read existing practice consent at session start.
With that consent, M13 uses its existing M04 observation outbox. Graph
ingestion requires the corresponding concepts in M04. The 89 proposed
concepts and prerequisite edges are in `review/ai-ontology-draft.yaml` for
faculty review before import.

For model-assisted briefing cards, install the shared Platform_Core Python
package, configure its extraction provider, and pass `--model` to the briefing
CLI. It falls back to the extractive writer when the provider is unavailable or
the model's card fails the source check.

## Identity

`identity.py` reads the platform's dev headers (`X-Role`, `X-Candidate-Id`), the same as `ai_core.guard`. A student reaches only their own rows; staff routes (load, takedown, weight review, observations, the M06 hand-off) need `staff`, `admin` or `reviewer`. Moving onto Platform_Core's `candidate_guard()` replaces two functions and no route.

## Scheduled editions

The `Publish Today in AI` workflow is asked for four times a night (01:43 to 07:43 IST),
because GitHub starts scheduled runs hours late. The first run writes
`ai-daily/YYYY-MM-DD.json` on the `ai-daily-data` branch; the rest find it and stop. The repository is
public, so M09 needs no credential: it checks the branch on startup and every
30 minutes. With `M09_EDITION_READ_TOKEN` (Contents read access to
`WePrepare/AI_Research_Viva`) in its environment it checks every five minutes.
`M09_EDITION_SYNC=off` turns this off. It validates new editions, and keeps
serving the last valid edition if GitHub is unavailable. The briefing page and
Shell Today card refresh the latest edition every minute while open.

For offline use, `M09_EDITIONS_DIR` can point to a local editions directory
that loads at startup. SQLite and the reviewed bank live under `M09_DATA_DIR`
(by default `Backend/data`). Edition sync does not read or update the bank.

Set `M21_BASE_URL` and the shared platform `SERVICE_SECRET` on M09 to enable
Rovix delivery. The worker sends the current day's edition from 08:00 IST,
only to opted-in students. Retries use the same daily key in Rovix and
successful deliveries are recorded locally.
