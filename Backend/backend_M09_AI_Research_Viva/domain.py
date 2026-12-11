"""M09: the vocabulary shared by every part of the module (spec §5.2, §6.3)."""

from __future__ import annotations

from typing import Literal

DomainKey = Literal["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "other"]
DailyKind = Literal["paper", "release", "open_source", "policy", "industry", "india"]
RoundKey = Literal["P", "F", "D", "R", "C", "L"]

#: Letter -> (name, the short topic a student sees on a card).
DOMAINS: dict[str, tuple[str, str]] = {
    "A": ("Foundations of deep learning", "Foundations"),
    "B": ("Architectures", "Architectures"),
    "C": ("Large language models: training and inference", "LLMs"),
    "D": ("Post-training and alignment", "Post-training"),
    "E": ("Generative models", "Generative models"),
    "F": ("Reinforcement learning", "Reinforcement learning"),
    "G": ("Agents and AI systems", "Agents"),
    "H": ("Vision and multimodal", "Vision"),
    "I": ("Trustworthy, robust and responsible AI", "Trustworthy AI"),
    "J": ("Efficient AI and deployment", "Efficient AI"),
    "K": ("Research method", "Research method"),
    "L": ("Indian-language and sovereign AI", "Indian-language AI"),
    "other": ("Other", "Other"),
}


def topic_of(domain: str) -> str:
    return DOMAINS.get(domain, DOMAINS["other"])[1]


#: A card older than this is "dated": shown in the archive with its age, never
#: offered as a talking point (FR-9.4).
DATED_AFTER_DAYS = 30

#: One card is about 35 seconds of reading (ui §1).
SECONDS_PER_CARD = 35

#: The edition's date is an IST date (spec §6.3: 02:00 UTC is 07:30 IST).
IST_OFFSET_HOURS = 5.5
