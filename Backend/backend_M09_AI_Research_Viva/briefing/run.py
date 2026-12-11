"""Run the daily briefing by hand, or from a scheduled job (spec §6.3).

    python -m backend_M09_AI_Research_Viva.briefing.run --out data/editions

Reads every source in `sources.SOURCES` (politely: arXiv at most one request in
three seconds), builds the edition, writes `<out>/YYYY-MM-DD.json`, and prints what
was dropped and why. `--fixtures DIR` reads recorded responses instead of the
network, named `<source id>.txt`, so a failed day can be replayed.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from .pipeline import build_edition, history_titles, publish
from .sources import SOURCES, collect, http_fetch
from .writer import platform_writer


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("data/editions"))
    parser.add_argument("--fixtures", type=Path, default=None)
    parser.add_argument("--require-cards", action="store_true", help="Fail without publishing if no cards pass.")
    parser.add_argument("--model", action="store_true", help="Use Platform_Core's extraction tier when configured.")
    args = parser.parse_args(argv)

    now = datetime.now(UTC)
    if args.fixtures:
        by_url = {s.url: args.fixtures / f"{s.id}.txt" for s in SOURCES}

        def fetch(url: str) -> str:
            return by_url[url].read_text("utf-8")
    else:
        fetch = http_fetch

    candidates, reports = collect(SOURCES, fetch, now)
    for r in reports:
        print(f"{r.source_id:14} {r.count:4} {r.error or ''}")
    writer = platform_writer() if args.model else None
    if args.model and writer is None:
        print("Extraction tier unavailable. Using the extractive writer.")
    edition = build_edition(candidates, now, history_titles=history_titles(args.out, now), reports=reports, writer=writer)
    if args.require_cards and not edition["cards"]:
        parser.exit(1, "No cards passed; no edition published.\n")
    path = publish(edition, args.out)
    print(f"{len(edition['cards'])} cards -> {path}")
    for d in edition["dropped"]:
        print("dropped:", d["title"][:60], "|", "; ".join(d["reasons"])[:120])
    print(json.dumps(edition["funnel"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
