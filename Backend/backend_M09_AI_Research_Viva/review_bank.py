"""Inspect and publish one human-reviewed question from an operator shell."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from math import isfinite
from pathlib import Path

from .bank import AIItem, is_expired, load_bank, revision, today_ist

ROOT = Path(__file__).resolve().parent.parent


def publish(item: AIItem, directory: Path, reviewer: str, reviewed_revision: str) -> Path:
    reviewer = reviewer.strip()
    if not reviewer or item.approved_by is not None or revision(item) != reviewed_revision:
        raise ValueError("A reviewer and the exact draft revision are required")
    if not item.stem.strip() or not item.key_points or any(not point.text.strip() for point in item.key_points):
        raise ValueError("A published item needs a question and substantive key points")
    if any(not isfinite(point.weight) or point.weight <= 0 for point in item.key_points):
        raise ValueError("Key-point weights must be finite and positive")
    if is_expired(item, today_ist()):
        raise ValueError("The question has expired")
    if not item.id or not all(c.isascii() and (c.isalnum() or c in "-_") for c in item.id):
        raise ValueError("The item ID must contain only ASCII letters, digits, hyphens and underscores")
    if any(existing.id == item.id for existing in load_bank(directory)):
        raise ValueError("The bank already contains this item ID")
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"published-{item.id}.json"
    approved = item.model_copy(update={"approved_by": reviewer})
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory, suffix=".tmp", delete=False) as output:
        temp = Path(output.name)
        try:
            output.write(json.dumps([approved.model_dump(mode="json")], ensure_ascii=False, indent=2) + "\n")
            output.close()
            if os.name == "nt":
                temp.rename(path)
            else:
                os.link(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item_id")
    parser.add_argument("--draft", type=Path, default=ROOT / "review" / "question-bank-draft.json")
    parser.add_argument("--bank", type=Path, default=Path(os.environ.get("M09_DATA_DIR") or ROOT / "data") / "bank")
    parser.add_argument("--reviewer")
    parser.add_argument("--approve-revision")
    args = parser.parse_args()
    try:
        items = json.loads(args.draft.read_text("utf-8"))
        matches = [raw for raw in items if raw.get("id") == args.item_id]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one draft with ID {args.item_id!r}, found {len(matches)}")
        item = AIItem.model_validate(matches[0])
        if args.approve_revision is not None:
            print(publish(item, args.bank, args.reviewer or "", args.approve_revision))
        else:
            print(item.model_dump_json(indent=2))
            print(f"Revision: {revision(item)}")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
