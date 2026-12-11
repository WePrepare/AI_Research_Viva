"""Writing a card's four parts (spec §6.3 "write cards").

The writer is an interface: any callable from a candidate to `CardText`. The
production writer is a model on the platform's extraction tier, given the title
and abstract only (TODO Day 5; it needs the platform's model key, see
required_keys.txt). Whatever writes the card, `check_card` runs on the result
and drops anything that says more than the source does.

`ExtractiveWriter` needs no model and no key. It builds each part from the
source's own sentences, so it cannot invent a fact; it is what runs when the
model is down, and what the tests run. Its cards read plainer than a model's.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from .models import Candidate, CardText

Writer = Callable[[Candidate], CardText | None]

_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def sentences(text: str, limit: int = 3) -> list[str]:
    parts = [p.strip() for p in _SENTENCE.split(text.strip()) if p.strip()]
    return parts[:limit]


def _trim(sentence: str, words: int = 38) -> str:
    tokens = sentence.split()
    if len(tokens) <= words:
        return sentence if sentence.endswith((".", "!", "?")) else sentence + "."
    return " ".join(tokens[:words]).rstrip(",;:") + "."


class ExtractiveWriter:
    """Headline, why, ask and say, all from the source's own words."""

    def __call__(self, cand: Candidate) -> CardText | None:
        body = sentences(cand.abstract, 3)
        if not body:
            # A source with a title and nothing else: the card says only the title.
            title = cand.title.rstrip(".")
            return CardText(
                headline=title,
                why=f"{title}.",
                ask="What would you want to know before you relied on this?",
                say=f"I read the title, {title}, and I would want the details before I said more.",
            )
        first = _trim(body[0])
        second = _trim(body[1]) if len(body) > 1 else ""
        why = f"{first} {second}".strip()
        ask = "What is the main idea here, and what would make you doubt it?"
        say = f"{first} {second + ' ' if second else ''}I think the interesting part is what this lets people try next, and I would want to see how well it holds up."
        return CardText(headline=cand.title.rstrip("."), why=why, ask=ask, say=say)
