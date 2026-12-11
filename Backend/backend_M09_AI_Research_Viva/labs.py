"""Lab profiles: who we prepare students for (spec §4, FR-9.1).

A profile is a weighting, not a script. It says which domains a lab's published
work leans on, and which rounds its process has. Each fact carries an evidence
grade (spec §4.2):

    A  the lab's own page, posting or published research  -> domains the lab works on
    B  several independent candidate reports, 18 months    -> round formats
    C  one report, or older                                -> a hint; never raises a weight alone

The student never sees "Bosch asks X". `public()` returns only the lab's own
public research areas and a link; weights, rounds and evidence stay server-side
(GET /labs/{id} is the public part, spec §10).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .domain import DOMAINS

#: Where the interview-format claims come from: the spec's source list (§19).
SPEC_SOURCES = "plan_in_depth/M09_AI_Research_Viva.md#19-sources"
SEEN_ON = date(2026, 12, 11)


@dataclass(frozen=True)
class Evidence:
    claim: str
    source_url: str
    grade: str  # A | B | C
    seen_on: date = SEEN_ON


@dataclass(frozen=True)
class LabProfile:
    id: str
    name: str
    kind_label: str
    areas: str
    link: tuple[str, str] | None
    featured: bool
    #: research | engineer | applied | indic | general (the session plan of spec §7.8)
    plan: str
    #: Domain letters, high to low: the lab's weighting (spec §4.1).
    domains: tuple[str, ...]
    evidence: tuple[Evidence, ...] = field(default_factory=tuple)

    @property
    def few_sources(self) -> bool:
        """True when the profile rests on grade-C evidence only (spec §4.2)."""
        return bool(self.evidence) and all(e.grade == "C" for e in self.evidence)

    def weights(self) -> dict[str, float]:
        """Domain weights, normalised to 1. The top domain counts most."""
        if self.id == "general":
            letters = ["A", "B", "C", "D", "E", "F", "G", "K"]
            return {d: round(1 / len(letters), 4) for d in letters}
        raw = {d: 1.0 / (rank + 1.5) for rank, d in enumerate(self.domains)}
        total = sum(raw.values())
        return {d: round(v / total, 4) for d, v in raw.items()}


def _ev(claim: str, url: str, grade: str) -> Evidence:
    return Evidence(claim, url, grade)


LABS: tuple[LabProfile, ...] = (
    LabProfile(
        "ibm-research-india",
        "IBM Research India",
        "Research lab · Bengaluru, Gurgaon",
        "Trustworthy AI, conversational AI, AI for code, Indic and multimodal models, agentic systems",
        ("Their research", "https://research.ibm.com/labs/india/"),
        True,
        "research",
        ("E", "C", "I", "G", "L"),
        (
            _ev("Trustworthy AI, conversational AI, AI for code, Indic models, agentic systems", "https://research.ibm.com/labs/india/", "A"),
            _ev("Research-intern rounds are shortlisted from the resume; fundamentals and a coding task", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "bosch-cai",
        "Bosch Center for AI",
        "Research lab · Bengaluru",
        "Safe, robust, secure and explainable AI for connected and autonomous products",
        ("Their research", "https://bosch-ai.com"),
        True,
        "applied",
        ("I", "H", "A", "B", "G", "J"),
        (
            _ev("Safe, robust, secure and explainable AI for connected and autonomous products", "https://bosch-ai.com", "A"),
            _ev("Deep discussion of past projects, then a short technical presentation", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "cognizant-ai-lab",
        "Cognizant AI Lab",
        "AI lab and AI roles · Bengaluru",
        "Multi-agent systems, AI decisioning, responsible AI; GenAI engineering roles",
        ("Their research", "https://cognizant.com/us/en/ai-lab"),
        True,
        "engineer",
        ("G", "C", "I", "K"),
        (
            _ev("Multi-agent systems, agentic AI, LLMs, AI governance", "https://cognizant.com/us/en/ai-lab", "A"),
            _ev("Agent building, RAG pipelines and their evaluation; second rounds on ML, NLP, GenAI", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "msr-india",
        "Microsoft Research India",
        "Research fellow · Bengaluru",
        "Broad research; fellows join a project team for one to two years",
        ("The programme", "https://microsoft.com/en-us/research/academic-program/research-fellows-program-at-microsoft-research-india"),
        True,
        "research",
        ("A", "K", "B"),
        (
            _ev(
                "Broad research across ML, systems, theory and societal impact",
                "https://microsoft.com/en-us/research/academic-program/research-fellows-program-at-microsoft-research-india",
                "A",
            ),
            _ev("A coding round, basic ML, and a final round on past research", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "indic-ai",
        "Indian-language AI",
        "Sarvam · BharatGen · AI4Bharat",
        "Foundation models and speech for Indian languages",
        ("Their work", "https://www.sarvam.ai/indias-sovereign-large-language-model"),
        True,
        "indic",
        ("L", "C", "D"),
        (
            _ev("Sovereign multilingual language models and speech", "https://www.sarvam.ai/indias-sovereign-large-language-model", "A"),
            _ev("Research roles expect publications or open-source work", SPEC_SOURCES, "C"),
        ),
    ),
    LabProfile(
        "general",
        "Any AI research role",
        "No lab in mind",
        "An even spread across the twelve topics, with research method in every round",
        None,
        True,
        "general",
        ("A", "B", "C", "D", "E", "F", "G", "K"),
        (),
    ),
    LabProfile(
        "google-research-india",
        "Google Research India",
        "Pre-doctoral researcher · Bengaluru",
        "Broad research; pre-doctoral roles of two years before a PhD",
        ("Their research", "https://research.google/"),
        False,
        "research",
        ("A", "B", "C", "K"),
        (
            _ev("Broad research; the pre-doctoral role is 24 months before a PhD", "https://research.google/", "A"),
            _ev("Mostly research experience and projects, an oral ML fundamentals round", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "samsung-rd",
        "Samsung R&D",
        "Research institute · Bengaluru",
        "On-device AI, vision, speech and language",
        ("Their research", "https://research.samsung.com/"),
        False,
        "applied",
        ("B", "J", "A", "H"),
        (_ev("A coding test, then a research interview on projects, CNNs, RNNs and the transformer", SPEC_SOURCES, "C"),),
    ),
    LabProfile(
        "adobe-research",
        "Adobe Research",
        "Research lab · Bengaluru, Noida",
        "Creative and document AI, generative models, vision",
        ("Their research", "https://research.adobe.com/"),
        False,
        "research",
        ("E", "H", "K"),
        (
            _ev("Creative and document AI, generative models, vision", "https://research.adobe.com/", "A"),
            _ev("A 30-minute deep dive into one project; present recent work", SPEC_SOURCES, "B"),
        ),
    ),
    LabProfile(
        "campus-lab",
        "A campus lab",
        "Campus research centre or AI club",
        "Attention, safe reinforcement learning, learning from limited data",
        ("An example", "https://www.iitm.ac.in/research/institute-research-centres/robert-bosch-centre-for-data-science-and-artificial-intelligence"),
        False,
        "general",
        ("B", "F", "A", "K"),
        (
            _ev(
                "Attention mechanisms, safe RL, learning from limited data",
                "https://www.iitm.ac.in/research/institute-research-centres/robert-bosch-centre-for-data-science-and-artificial-intelligence",
                "C",
            ),
        ),
    ),
)

_BY_ID = {lab.id: lab for lab in LABS}


def get_lab(lab_id: str) -> LabProfile | None:
    return _BY_ID.get(lab_id)


def public(lab: LabProfile) -> dict:
    """What a student may see: the lab's own public work and a link (spec §4.2)."""
    return {
        "id": lab.id,
        "name": lab.name,
        "kind_label": lab.kind_label,
        "areas": lab.areas,
        "link": {"label": lab.link[0], "url": lab.link[1]} if lab.link else None,
        "few_sources": lab.few_sources,
        "featured": lab.featured,
    }


def top_domain_names(lab: LabProfile, n: int = 2) -> list[str]:
    return [DOMAINS[d][1] for d in lab.domains[:n]]
