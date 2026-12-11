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
| `evidence.py` (a critique must cite a span) | the rule only; Appendix A's detectors are not ported |
| `talk.py` (Talk about it: accuracy, clarity, view) | built, with deterministic checks; M13 is not the scorer yet |
| Saved points, reads, takedown, erase, Rovix opt-in, weight re-fit with review | built |
| The viva room (`/sessions`), the report | **not built**: needs the reviewed bank and M06 |

`POST /v1/ai-research/sessions` answers 409 ("the viva needs reviewed questions") instead of starting a room that could not ask anything real.

## Identity

`identity.py` reads the platform's dev headers (`X-Role`, `X-Candidate-Id`), the same as `ai_core.guard`. A student reaches only their own rows; staff routes (load, takedown, weight review, observations, the M06 hand-off) need `staff`, `admin` or `reviewer`. Moving onto Platform_Core's `candidate_guard()` replaces two functions and no route.
