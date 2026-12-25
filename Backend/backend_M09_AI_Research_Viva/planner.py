"""Select viva round types by lab profile and session length (spec §7.8, FR-9.5)."""

from __future__ import annotations

from .domain import RoundKey
from .labs import LabProfile, get_lab, top_domain_names

#: 30-minute plans by profile (spec §7.8).
PLANS: dict[str, list[tuple[RoundKey, int]]] = {
    "research": [("P", 10), ("F", 8), ("R", 8), ("L", 4)],
    "engineer": [("F", 8), ("D", 12), ("C", 6), ("L", 4)],
    "applied": [("P", 10), ("F", 8), ("D", 12)],
    "indic": [("P", 8), ("F", 10), ("R", 8), ("C", 4)],
    "general": [("F", 12), ("C", 6), ("P", 12)],
}

SESSION_LENGTHS = (15, 30, 45)


def _scale(rounds: list[tuple[RoundKey, int]], minutes: int) -> list[tuple[RoundKey, int]]:
    """Fit a 30-minute plan to 15 or 45 minutes, summing exactly to `minutes`."""
    if minutes == 30:
        return list(rounds)
    if minutes == 15:
        # The two rounds that matter most for the profile (spec §7.8 lists them in order).
        rounds = rounds[:2]
    total = sum(m for _, m in rounds)
    scaled = [(key, max(1, round(m * minutes / total))) for key, m in rounds]
    drift = minutes - sum(m for _, m in scaled)
    last_key, last_m = scaled[-1]
    scaled[-1] = (last_key, last_m + drift)
    return scaled


def _round_text(key: RoundKey, lab: LabProfile) -> tuple[str, str]:
    leaning = " and ".join(top_domain_names(lab))
    if key == "P":
        return "Your project", "The project you described: what's new in it, how you evaluated it, what you'd change."
    if key == "F":
        if lab.id == "general":
            return "Fundamentals", "An even spread of topics."
        return "Fundamentals", f"{leaning} first, where {lab.name}'s published work leans."
    if key == "D":
        return "Design an AI system", "One open problem and how you'd know it works."
    if key == "R":
        return "A paper", "How you'd read a research paper: what it claims, how it was tested, and what you'd doubt."
    if key == "C":
        return "Current AI", "What's happened in AI lately, and what you make of it."
    return "Why this lab", "Which of their published work interests you, and why."


def plan(lab_id: str, minutes: int, *, has_project: bool = True) -> dict | None:
    """The plan for a lab and a session length, or None when the lab is unknown."""
    lab = get_lab(lab_id)
    if lab is None or minutes not in SESSION_LENGTHS:
        return None
    rounds = []
    for key, mins in _scale(PLANS[lab.plan], minutes):
        title, detail = _round_text(key, lab)
        entry: dict = {"key": key, "title": title, "detail": detail, "minutes": mins}
        if key == "P" and not has_project:
            entry.update(
                title="A project you describe",
                detail="Tell us about a project of yours in a few lines, and this round is about it.",
                needs_project=True,
            )
        rounds.append(entry)
    return {"lab_id": lab.id, "lab_name": lab.name, "minutes": minutes, "rounds": rounds}
