/**
 * The sample data `npm run dev:fixtures` serves: the design's own content
 * (plan_in_depth/ui_ai_research/), so the built screens can be compared with
 * the drawn ones line for line.
 *
 * The news uses invented organisations (Halden Labs, Kaveri AI, Meridian AI,
 * Tessel Systems, the Northgate Policy Institute) on purpose, as the design
 * does: a Today in AI card may only say what its source says (FR-9.9), so
 * sample data must not put made-up claims in the mouths of real labs. Real
 * labs appear only in the lab picker, with their public research areas and a
 * link to their own pages (spec §4, §18.6).
 *
 * Dev only. Nothing here is imported by src/.
 */

import type {
  DailyCard,
  Interviewer,
  Lab,
  MaterialPaper,
  MaterialProject,
  PlannedRound,
  Report,
  RoomState,
  RoundKey,
  StandRow,
  TalkFeedback,
} from "../src/types";

const HOUR = 3_600_000;

/** Today in IST, as YYYY-MM-DD. */
export function istDate(offsetDays = 0, now = Date.now()): string {
  const ist = new Date(now + 5.5 * HOUR + offsetDays * 24 * HOUR);
  return ist.toISOString().slice(0, 10);
}

const ago = (hours: number) => new Date(Date.now() - hours * HOUR).toISOString();

type CardSeed = Omit<DailyCard, "rank" | "published_at" | "withdrawn" | "dated" | "headline"> & {
  hours: number;
  headline?: string;
  /** What the interviewer opens with in Talk about it. */
  opening: string;
};

export const TODAY_SEEDS: CardSeed[] = [
  {
    item_id: "halden-30b-reasoning",
    kind: "release",
    category: null,
    domain: "C",
    topic: "LLMs",
    title: "Halden-30B-R: open weights for reasoning",
    headline: "Halden Labs releases a 30B open-weights reasoning model",
    url: "https://example.org/halden-labs/blog/halden-30b-r",
    publisher: "Halden Labs blog",
    code_available: true,
    hours: 6,
    why: "Its report claims maths and coding scores close to models several times its size, at a fraction of the serving cost. The gains are credited to reinforcement learning on checkable answers, not more pretraining.",
    ask: "Where do you think the gains come from: the data, the reinforcement learning, or the size?",
    say: "Halden released a 30-billion-parameter open-weights model trained for reasoning. Their report says it comes close to much larger models on maths and code, not across the board. What I find interesting is that they credit reinforcement learning on checkable answers, the same direction as GRPO-style training. If that holds up, strong reasoning gets much cheaper to serve.",
    opening: "I saw Halden's reasoning model this morning. What do you make of it?",
  },
  {
    item_id: "arxiv:2612.04411",
    kind: "paper",
    category: "cs.CL",
    domain: "B",
    topic: "Architectures",
    title: "Block-sparse attention with exact recall at a million tokens",
    headline: "Sparse attention that keeps exact recall at a million tokens",
    url: "https://arxiv.org/abs/2612.04411",
    publisher: "arXiv",
    code_available: true,
    hours: 9,
    why: "Long-context methods usually trade recall for speed. This claims both, on a single GPU, by choosing which past blocks each query attends to.",
    ask: "How would you test whether it really keeps exact recall?",
    say: "This paper picks, for each query, which past blocks of the context to attend to, so it can run a million tokens on one GPU. The claim is that recall stays exact, which most long-context tricks give up. I'd want to see it on adversarial needle tests before I believed it everywhere.",
    opening: "There's a paper claiming exact recall at a million tokens with sparse attention. What do you think?",
  },
  {
    item_id: "arxiv:2612.03987",
    kind: "paper",
    category: "cs.LG",
    domain: "D",
    topic: "Post-training",
    title: "Reference-free preference optimisation",
    headline: "Preference optimisation without a reference model",
    url: "https://arxiv.org/abs/2612.03987",
    publisher: "arXiv",
    code_available: false,
    hours: 11,
    why: "Drops the frozen reference copy that DPO keeps in memory, so training needs one model instead of two.",
    ask: "What does the reference model do in DPO, and what do you lose without it?",
    say: "DPO keeps a frozen copy of the starting model as a reference, and this paper drops it, so you train one model instead of two. That halves the memory. The question I'd ask is what keeps the policy from drifting once the reference is gone.",
    opening: "Someone's dropped the reference model from DPO. Is that a good idea?",
  },
  {
    item_id: "kaveri-speech-14",
    kind: "india",
    category: null,
    domain: "L",
    topic: "Indic AI",
    title: "Kaveri Speech-14: a benchmark for 14 Indian languages",
    headline: "Kaveri AI opens a speech benchmark for 14 Indian languages",
    url: "https://example.org/kaveri-ai/speech-14",
    publisher: "Kaveri AI",
    code_available: true,
    hours: 14,
    why: "Most speech benchmarks are English. This one is recorded across regional accents and includes code-mixed speech, which is how many people actually talk.",
    ask: "Why does code-mixing make speech recognition harder?",
    say: "Kaveri AI released a speech benchmark across 14 Indian languages, with regional accents and code-mixed speech. That matters because most benchmarks are English, and people here switch languages mid-sentence. I think code-mixing is where current recognisers will look weakest.",
    opening: "Kaveri AI put out a speech benchmark for Indian languages. Why does that matter?",
  },
  {
    item_id: "github:pocketllm-4bit",
    kind: "open_source",
    category: null,
    domain: "J",
    topic: "Efficient AI",
    title: "pocket-infer 2.0: 4-bit inference for phones",
    headline: "A 4-bit inference engine runs 8B models on mid-range phones",
    url: "https://example.org/pocket-infer/releases/2.0",
    publisher: "GitHub release",
    code_available: true,
    hours: 15,
    why: "On-device assistants without a server round-trip. The release notes put the limit on memory bandwidth, not compute.",
    ask: "What limits speed on a phone: compute or memory bandwidth? Why?",
    say: "A new open-source engine runs 8-billion-parameter models at 4 bits on mid-range phones. Its notes say the bottleneck is memory bandwidth rather than compute. That fits what I know about decoding: every token reads all the weights once.",
    opening: "An open-source engine runs 8B models on a phone now. What makes that possible?",
  },
  {
    item_id: "meridian-agent-eval",
    kind: "release",
    category: null,
    domain: "G",
    topic: "Agents",
    title: "Meridian StepBench: evaluating tool-using agents step by step",
    headline: "Meridian AI publishes an evaluation suite for tool-using agents",
    url: "https://example.org/meridian-ai/research/stepbench",
    publisher: "Meridian AI research",
    code_available: true,
    hours: 18,
    why: "Scores each step an agent takes, not only its final answer, and reports cost and failure types alongside success.",
    ask: "Why isn't final-answer accuracy enough to evaluate an agent?",
    say: "Meridian AI published an evaluation suite that scores every step a tool-using agent takes, plus its cost and how it failed. Final-answer accuracy hides an agent that got lucky or spent ten times too much. I'd use step scores to find where a pipeline breaks.",
    opening: "Meridian put out an agent benchmark that scores every step. Why would you want that?",
  },
  {
    item_id: "arxiv:2612.05120",
    kind: "paper",
    category: "cs.CV",
    domain: "E",
    topic: "Generative models",
    title: "Few-step diffusion training with consistency targets",
    headline: "Diffusion models that train in a quarter of the steps",
    url: "https://arxiv.org/abs/2612.05120",
    publisher: "arXiv",
    code_available: false,
    hours: 20,
    why: "Uses consistency targets during training so image quality is reached in a quarter of the usual steps, on the paper's two benchmarks.",
    ask: "What is a diffusion model trained to predict, and why does that take so many steps?",
    say: "This paper trains diffusion models with consistency targets and reaches the usual image quality in a quarter of the training steps, on its two benchmarks. The idea is to teach the model to jump further along the denoising path. I'd want to know if it holds on larger datasets.",
    opening: "A paper says diffusion can train in a quarter of the steps. What do you make of it?",
  },
  {
    item_id: "northgate-eval-code",
    kind: "policy",
    category: null,
    domain: "I",
    topic: "Responsible AI",
    title: "Draft code of practice: safety evaluations before release",
    headline: "A draft code asks model providers to publish safety evaluations before release",
    url: "https://example.org/northgate/draft-code",
    publisher: "Northgate Policy Institute",
    code_available: false,
    hours: 22,
    why: "The draft would have providers of large models publish what they tested and how, before a model goes public. It is open for comment for 60 days.",
    ask: "What should a pre-release safety evaluation include?",
    say: "A policy institute has a draft code asking large-model providers to publish their safety evaluations before release, open for comment for 60 days. I think the useful part is publishing how things were tested, not just a pass mark.",
    opening: "There's a draft rule on publishing safety evaluations. Is that workable?",
  },
  {
    item_id: "tessel-router",
    kind: "industry",
    category: null,
    domain: "G",
    topic: "AI systems",
    title: "Why we moved our support assistant to a router of small models",
    headline: "Tessel Systems replaces one large model with a router of small ones",
    url: "https://example.org/tessel/engineering/router",
    publisher: "Tessel Systems engineering blog",
    code_available: false,
    hours: 30,
    why: "The post says a router sends most questions to small models and only the hard ones to a large one, which cut their serving cost while keeping resolution rates.",
    ask: "How would you decide which questions go to the large model?",
    say: "Tessel Systems wrote that they route most support questions to small models and only the hard ones to a large model, and that this cut serving cost. The hard part is the router itself: a wrong call is either expensive or wrong.",
    opening: "Tessel moved to a router of small models. Would you do the same?",
  },
  {
    item_id: "arxiv:2612.04870",
    kind: "paper",
    category: "stat.ML",
    domain: "K",
    topic: "Research method",
    title: "LLM judges agree with each other more than with people",
    headline: "When LLM judges agree with each other but not with people",
    url: "https://arxiv.org/abs/2612.04870",
    publisher: "arXiv",
    code_available: true,
    hours: 33,
    why: "Across four tasks, model judges agreed with one another more often than with human raters, so judge agreement alone can't stand in for a human check.",
    ask: "How would you check that an LLM judge is measuring what you think?",
    say: "This paper finds that LLM judges agree with each other more than with human raters, across four tasks. So high agreement between judges doesn't show they are right. I'd always keep a small human-rated set to check the judge against.",
    opening: "A paper says LLM judges agree with each other but not with people. Does that worry you?",
  },
];

/** Cards from earlier editions that a saved talking point points at. */
export const OLDER_SEEDS: (CardSeed & { date: string })[] = [
  {
    date: istDate(-2),
    item_id: "arxiv:2612.02210",
    kind: "paper",
    category: "cs.LG",
    domain: "C",
    topic: "LLMs",
    title: "Router collapse in mixture-of-experts training",
    headline: "Mixture-of-experts router collapse",
    url: "https://arxiv.org/abs/2612.02210",
    publisher: "arXiv",
    code_available: false,
    hours: 50,
    why: "Shows how a mixture-of-experts router can send almost every token to a few experts, and an auxiliary loss that keeps the load balanced.",
    ask: "What happens to a mixture of experts when the router collapses?",
    say: "This paper looks at router collapse in mixture-of-experts models, where most tokens go to a few experts. It proposes an auxiliary loss to keep the load balanced.",
    opening: "Router collapse in mixture of experts: have you come across it?",
  },
  {
    date: istDate(-3),
    item_id: "spec-decoding-engine",
    kind: "open_source",
    category: null,
    domain: "J",
    topic: "Efficient AI",
    title: "Speculative decoding lands in a serving engine",
    headline: "Speculative decoding in a serving engine",
    url: "https://example.org/serving-engine/releases/speculative",
    publisher: "GitHub release",
    code_available: true,
    hours: 74,
    why: "A serving engine adds speculative decoding: a small draft model proposes tokens and the large one checks them in one pass.",
    ask: "Why does speculative decoding not change the output distribution?",
    say: "A serving engine added speculative decoding, where a small model drafts tokens and the large model verifies them in one pass.",
    opening: "Speculative decoding is in a serving engine now. How does it work?",
  },
  {
    date: istDate(-6),
    item_id: "hindi-rc-set",
    kind: "india",
    category: null,
    domain: "L",
    topic: "Indic AI",
    title: "A Hindi reading-comprehension set",
    headline: "A Hindi reading-comprehension set",
    url: "https://example.org/kaveri-ai/hindi-rc",
    publisher: "Kaveri AI",
    code_available: true,
    hours: 146,
    why: "A reading-comprehension dataset written in Hindi rather than translated from English.",
    ask: "Why does it matter that the set wasn't translated from English?",
    say: "A Hindi reading-comprehension set, written in Hindi rather than translated. Translated sets carry English phrasing that native text does not have.",
    opening: "There's a new Hindi reading-comprehension set. Why does it matter that it was written in Hindi?",
  },
];

export function cardFrom(seed: CardSeed, rank: number): DailyCard {
  const { hours, opening: _opening, ...rest } = seed;
  void _opening;
  return {
    ...rest,
    headline: seed.headline ?? seed.title,
    rank,
    published_at: ago(hours),
    withdrawn: null,
    dated: false,
  };
}

export const FUNNEL = [
  { label: "arXiv papers read", count: 412 },
  { label: "Hugging Face daily papers", count: 38 },
  { label: "Lab and research blogs", count: 7 },
  { label: "Developer news stories", count: 30 },
  { label: "India sources", count: 5 },
];

export const INTERVIEWER: Interviewer = {
  id: "m09-arjun-rao",
  name: "Arjun Rao",
  role: "Research scientist",
  voice_id: null,
};

/** The drawn verdict (03-talk-feedback.html), for the Halden card. */
export function haldenFeedback(attemptId: string, attemptNo: number, durationS: number, saved: boolean): TalkFeedback {
  return {
    attempt_id: attemptId,
    item_id: "halden-30b-reasoning",
    headline: "Halden Labs' 30B reasoning model",
    status: "done",
    too_short: false,
    verdict: "A clear answer, with one claim too far",
    duration_s: durationS,
    answered_follow_up: true,
    checks: [
      {
        key: "accuracy",
        status: "warn",
        heading: "One claim goes past the source",
        reason: "Everything else matches what Halden reported. This one sentence would be the first thing a researcher picks up.",
        compare: {
          said: [{ text: "…and it " }, { text: "beats every larger model", mark: "flag" }, { text: " on reasoning." }],
          source: [{ text: "…" }, { text: "close to models several times its size", mark: "match" }, { text: " on maths and code." }],
        },
      },
      {
        key: "clarity",
        status: "good",
        heading: "Easy to follow",
        reason: "You said what it is in your first sentence, then why it matters. One idea per sentence.",
        compare: null,
      },
      {
        key: "view",
        status: "good",
        heading: "A view, and a reason for it",
        reason: "“If RL on checkable answers is doing the work, reasoning gets cheaper to serve.” That is the kind of opinion interviewers want: specific, and falsifiable.",
        compare: null,
      },
    ],
    fixed: [
      { text: "Halden released a 30-billion-parameter open-weights reasoning model. Their report says it comes " },
      { text: "close to models several times its size on maths and code", mark: "said" },
      { text: ", and credits reinforcement learning on checkable answers. If that holds up, strong reasoning gets much cheaper to serve. I'd want to see it on tasks without a checkable answer." },
    ],
    score: { accuracy: 2, clarity: 3, view: 3 },
    attempt_no: attemptNo,
    counts_toward: [
      { topic: "Post-training & alignment", detail: "RL with verifiable rewards" },
      { topic: "Talking about current AI", detail: "8 practised this month" },
    ],
    saved,
  };
}

// ── The viva ─────────────────────────────────────────────────────────────────

export const LABS: (Lab & { plan: "research" | "engineer" | "applied" | "indic" | "general" })[] = [
  {
    id: "ibm-research-india",
    name: "IBM Research India",
    kind_label: "Research lab · Bengaluru, Gurgaon",
    areas: "Trustworthy AI, conversational AI, AI for code, Indic and multimodal models, agentic systems",
    link: { label: "Their research", url: "https://research.ibm.com/labs/india/" },
    few_sources: false,
    featured: true,
    plan: "research",
  },
  {
    id: "bosch-cai",
    name: "Bosch Center for AI",
    kind_label: "Research lab · Bengaluru",
    areas: "Safe, robust, secure and explainable AI for connected and autonomous products",
    link: { label: "Their research", url: "https://bosch-ai.com" },
    few_sources: false,
    featured: true,
    plan: "applied",
  },
  {
    id: "cognizant-ai-lab",
    name: "Cognizant AI Lab",
    kind_label: "AI lab and AI roles · Bengaluru",
    areas: "Multi-agent systems, AI decisioning, responsible AI; GenAI engineering roles",
    link: { label: "Their research", url: "https://cognizant.com/us/en/ai-lab" },
    few_sources: false,
    featured: true,
    plan: "engineer",
  },
  {
    id: "msr-india",
    name: "Microsoft Research India",
    kind_label: "Research fellow · Bengaluru",
    areas: "Broad research; fellows join a project team for one to two years",
    link: {
      label: "The programme",
      url: "https://microsoft.com/en-us/research/academic-program/research-fellows-program-at-microsoft-research-india",
    },
    few_sources: false,
    featured: true,
    plan: "research",
  },
  {
    id: "indic-ai",
    name: "Indian-language AI",
    kind_label: "Sarvam · BharatGen · AI4Bharat",
    areas: "Foundation models and speech for Indian languages",
    link: { label: "Their work", url: "https://www.sarvam.ai/indias-sovereign-large-language-model" },
    few_sources: false,
    featured: true,
    plan: "indic",
  },
  {
    id: "general",
    name: "Any AI research role",
    kind_label: "No lab in mind",
    areas: "An even spread across the twelve topics, with research method in every round",
    link: null,
    few_sources: false,
    featured: true,
    plan: "general",
  },
  {
    id: "google-research-india",
    name: "Google Research India",
    kind_label: "Pre-doctoral researcher · Bengaluru",
    areas: "Broad research; pre-doctoral roles of two years before a PhD",
    link: { label: "Their research", url: "https://research.google/" },
    few_sources: false,
    featured: false,
    plan: "research",
  },
  {
    id: "samsung-rd",
    name: "Samsung R&D",
    kind_label: "Research institute · Bengaluru",
    areas: "On-device AI, vision, speech and language",
    link: { label: "Their research", url: "https://research.samsung.com/" },
    few_sources: true,
    featured: false,
    plan: "applied",
  },
  {
    id: "adobe-research",
    name: "Adobe Research",
    kind_label: "Research lab · Bengaluru, Noida",
    areas: "Creative and document AI, generative models, vision",
    link: { label: "Their research", url: "https://research.adobe.com/" },
    few_sources: false,
    featured: false,
    plan: "research",
  },
  {
    id: "campus-lab",
    name: "A campus lab",
    kind_label: "Campus research centre or AI club",
    areas: "Attention, safe reinforcement learning, learning from limited data",
    link: {
      label: "An example",
      url: "https://www.iitm.ac.in/research/institute-research-centres/robert-bosch-centre-for-data-science-and-artificial-intelligence",
    },
    few_sources: true,
    featured: false,
    plan: "general",
  },
];

const ROUND_TEXT: Record<RoundKey, (lab: string) => { title: string; detail: string }> = {
  P: () => ({
    title: "Your project",
    detail: "Your resume's “Indic news summariser”: what's new in it, how you evaluated it, what you'd change.",
  }),
  F: (lab) => ({
    title: "Fundamentals",
    detail:
      lab === "IBM Research India"
        ? "Generative models and LLMs first, where IBM's work leans; your weakest topic gets one question."
        : `Weighted to ${lab === "Any AI research role" ? "an even spread of topics" : `${lab}'s published work`}; your weakest topic gets one question.`,
  }),
  D: () => ({ title: "Design an AI system", detail: "One open problem and how you'd know it works." }),
  R: () => ({
    title: "A paper",
    detail: "Pick one of three recent papers from Today in AI, read the abstract, then discuss it.",
  }),
  C: () => ({ title: "Current AI", detail: "What's happened in AI this week, starting from your saved talking points." }),
  L: () => ({ title: "Why this lab", detail: "Which of their published work interests you, and why." }),
};

const PLANS: Record<(typeof LABS)[number]["plan"], [RoundKey, number][]> = {
  research: [["P", 10], ["F", 8], ["R", 8], ["L", 4]],
  engineer: [["F", 8], ["D", 12], ["C", 6], ["L", 4]],
  applied: [["P", 10], ["F", 8], ["D", 12]],
  indic: [["P", 8], ["F", 10], ["R", 8], ["C", 4]],
  general: [["F", 12], ["C", 6], ["P", 12]],
};

export function planFor(labId: string, minutes: 15 | 30 | 45, hasProject: boolean): PlannedRound[] {
  const lab = LABS.find((l) => l.id === labId) ?? LABS.find((l) => l.id === "general")!;
  let rounds = PLANS[lab.plan];
  if (minutes === 15) {
    // The two rounds that matter most for this profile, squeezed to 15.
    rounds = rounds.slice(0, 2);
    const total = rounds.reduce((n, [, m]) => n + m, 0);
    rounds = rounds.map(([k, m], i) => [k, i === rounds.length - 1 ? 15 - Math.round((rounds[0]![1] * 15) / total) : Math.round((m * 15) / total)]);
  } else if (minutes === 45) {
    rounds = rounds.map(([k, m]) => [k, Math.round(m * 1.5)]);
    const total = rounds.reduce((n, [, m]) => n + m, 0);
    rounds[rounds.length - 1] = [rounds[rounds.length - 1]![0], rounds[rounds.length - 1]![1] + 45 - total];
  }
  return rounds.map(([key, m]) => {
    const text = ROUND_TEXT[key](lab.name);
    if (key === "P" && !hasProject) {
      return {
        key,
        minutes: m,
        title: "A project you describe",
        detail: "There's no project on your resume yet, so tell us about one in a few lines.",
        needs_project: true,
      };
    }
    return { key, minutes: m, ...text };
  });
}

export const STANDING: StandRow[] = [
  { domain: "A", label: "Foundations", band: "solid", fill: 0.78 },
  { domain: "B", label: "Architectures", band: "solid", fill: 0.7 },
  { domain: "C", label: "LLM training & inference", band: "getting_there", fill: 0.52 },
  { domain: "D", label: "Post-training & alignment", band: "not_yet", fill: 0.34 },
  { domain: "E", label: "Generative models", band: "not_yet", fill: 0.18 },
  { domain: "G", label: "Agents & AI systems", band: "getting_there", fill: 0.46 },
  { domain: "K", label: "Research method", band: "getting_there", fill: 0.4 },
  { domain: "F", label: "Reinforcement learning", band: "untested", fill: 0 },
  { domain: "H", label: "Vision & multimodal", band: "untested", fill: 0 },
  { domain: "I", label: "Trustworthy AI", band: "untested", fill: 0 },
  { domain: "J", label: "Efficient AI", band: "untested", fill: 0 },
  { domain: "L", label: "Indian-language AI", band: "untested", fill: 0 },
];

export interface ScriptQuestion {
  round: RoundKey;
  kind: RoomState["question"]["kind"];
  text: string;
  ask: string | null;
  hint: string;
}

/** Eleven questions over four rounds: the IBM plan the report describes. */
export const SCRIPT: ScriptQuestion[] = [
  {
    round: "P",
    kind: "explain",
    text: "Your resume says the Indic news summariser beats a baseline. What was the baseline, and how did you evaluate it?",
    ask: null,
    hint: "Name the baseline first, then the metric, then the test set.",
  },
  {
    round: "P",
    kind: "explain",
    text: "Summarisers for Indian languages exist already. What is new in yours, and how is it better?",
    ask: null,
    hint: "One sentence on what others do, one on what you do differently.",
  },
  {
    round: "P",
    kind: "design",
    text: "If you had another month on it, what would you change first, and why that?",
    ask: null,
    hint: "Think about what your evaluation can't tell you yet.",
  },
  {
    round: "F",
    kind: "derive",
    text: "Why does scaled dot-product attention divide by the square root of d_k?",
    ask: null,
    hint: "What is the variance of a dot product of two vectors with unit-variance entries?",
  },
  {
    round: "F",
    kind: "estimate",
    text: "You said the cache grows with the context. Say a 32-layer model, 8 key-value heads of size 128, stored in fp16. For a 32K-token context, how much memory is that per sequence?",
    ask: "For a 32K-token context, how much memory is that per sequence?",
    hint: "Start with one token: keys and values, for every layer and every key-value head.",
  },
  {
    round: "F",
    kind: "explain",
    text: "Why does DPO not need a separate reward model?",
    ask: null,
    hint: "Write the optimal policy of the KL-constrained objective, then solve it for the reward.",
  },
  {
    round: "F",
    kind: "explain",
    text: "A model card says 1.8 billion active parameters out of 14 billion. What does “active” mean in a mixture of experts?",
    ask: "What does “active” mean in a mixture of experts?",
    hint: "How many experts does one token pass through?",
  },
  {
    round: "F",
    kind: "compare",
    text: "Contrast a standard autoencoder with a variational one. What does the variational one give you?",
    ask: null,
    hint: "What does each encoder output for one input?",
  },
  {
    round: "D",
    kind: "design",
    text: "Design a multi-agent system that answers insurance claims, and tell me how you would know it works.",
    ask: "How would you know it works?",
    hint: "Start from what a wrong answer costs, then work back to the evaluation.",
  },
  {
    round: "C",
    kind: "current",
    text: "What's happened in AI this week that matters?",
    ask: null,
    hint: "Start from one of your saved talking points.",
  },
  {
    round: "C",
    kind: "current",
    text: "What would make you doubt it?",
    ask: null,
    hint: "What did the source not test?",
  },
  {
    round: "R",
    kind: "paper",
    text: "Of the three papers, you picked the sparse-attention one. What is its key idea, in one sentence?",
    ask: null,
    hint: "What decides which blocks a query looks at?",
  },
  {
    round: "R",
    kind: "paper",
    text: "What is one real limitation of it, and how would you test for it?",
    ask: null,
    hint: "Where might exact recall break?",
  },
  {
    round: "L",
    kind: "lab",
    text: "Which of IBM Research India's published work interests you, and why?",
    ask: null,
    hint: "Pick one area from their research page and say what you'd add to it.",
  },
];

export const ROUND_TITLE: Record<RoundKey, string> = {
  P: "Your project",
  F: "Fundamentals",
  D: "Design",
  R: "A paper",
  C: "Current AI",
  L: "Why this lab",
};

export const PAPER: MaterialPaper = {
  title: "Block-sparse attention with exact recall at a million tokens",
  authors: "Sample paper for the design · arXiv cs.CL",
  abstract:
    "Long-context attention methods usually trade recall for speed. We select, for each query, the past blocks of the context it attends to, using a cheap summary of each block. On a single GPU the method runs at one million tokens and keeps exact recall on our needle-retrieval tests, while matching dense attention on language-modelling perplexity.",
  figure: "Figure 2: recall against context length, dense and block-sparse attention.",
  url: "https://arxiv.org/abs/2612.04411",
};

export const PROJECT: MaterialProject = {
  title: "Indic news summariser",
  entry:
    "Fine-tuned a 1B multilingual model to summarise Hindi and Tamil news articles; retrieval of related articles before summarising; evaluated with ROUGE.",
  files: [
    { path: "data/train.jsonl", note: "the fine-tuning set, 4,200 articles" },
    { path: "data/test.jsonl", note: "the test set, 20 articles" },
    { path: "eval.py:42", note: "where ROUGE is computed" },
  ],
};

export const SAMPLE_REPORT = (sessionId: string, endedEarly: boolean, reached: number): Report => ({
  session_id: sessionId,
  finding: "Strong on transformers; post-training is the gap",
  lead: `IBM Research India · 30 minutes · ${longDate(istDate())}. Four rounds, eleven questions.`,
  ended_early: endedEarly,
  sections: [
    {
      key: "stand",
      label: "Where you stand",
      ready: true,
      items: [],
      bars: [
        { domain: "B", label: "Transformers & attention", band: "solid", fill: 0.8, note: "sized the cache" },
        { domain: "C", label: "LLM training & inference", band: "getting_there", fill: 0.62, note: "solid on decoding" },
        { domain: "D", label: "Post-training & alignment", band: "not_yet", fill: 0.3, note: "named DPO, not why" },
        { domain: "K", label: "Research method", band: "getting_there", fill: 0.55, note: "good ablation idea" },
      ],
    },
    {
      key: "defended",
      label: "What you defended",
      ready: true,
      items: [
        {
          mark: "good",
          title: "Why attention divides by √d_k",
          body: "You said the dot product's variance grows with d_k and saturates the softmax. Exactly right.",
        },
        {
          mark: "good",
          title: "The KV cache for a 32K context",
          body: "4 GiB per sequence, with the working shown. You then said why grouped-query attention shrinks it.",
        },
        {
          mark: "good",
          title: "An ablation for your summariser",
          body: "Removing the retrieval step to see what it adds is the right first ablation.",
        },
      ],
    },
    {
      key: "missed",
      label: "What you couldn't defend",
      ready: true,
      items: [
        {
          mark: "miss",
          title: "Why DPO needs no reward model",
          body: "The optimal policy of the KL-constrained objective writes the reward as a log-ratio to the reference model, so the reward model drops out of the loss.",
          explain: {
            label: "Read the two-minute explanation",
            text: "RLHF maximises reward minus a KL penalty to the reference model. That objective has a closed-form best policy: the reference policy reweighted by exp(reward / β). Turn it around and the reward is β times the log-ratio of the policy to the reference, plus a term that depends only on the prompt. Put that into the Bradley–Terry model of which answer people prefer, and the prompt term cancels between the two answers. What is left is a loss on the policy's own log-ratios: no reward model to train, but the reference model is still in it, which is why DPO keeps a frozen copy.",
          },
        },
        {
          mark: "miss",
          title: "What “active parameters” means in a mixture of experts",
          body: "Each token goes to a few experts, so the compute per token follows the active parameters, not the total.",
          explain: {
            label: "Read the two-minute explanation",
            text: "A mixture-of-experts layer has many feed-forward blocks, the experts, and a router that sends each token to a few of them, often two. All experts must be held in memory, so memory follows the total parameters. But one token only passes through the shared layers and its chosen experts, so the work per token, and the speed, follows the active parameters. That is how a 14B model can cost about as much per token as a 2B one.",
          },
        },
      ],
    },
    {
      key: "project",
      label: "Your project",
      ready: !endedEarly || reached > 2,
      items: [
        {
          mark: "warn",
          title: "The summariser was evaluated on its training prompts",
          body: "Twelve of the twenty test articles are also in `data/train.jsonl`, so the ROUGE scores from `eval.py:42` are optimistic.",
        },
      ],
    },
    {
      key: "current",
      label: "Current AI",
      ready: reached > 9,
      items: [
        {
          mark: "good",
          title: "You discussed the sparse-attention paper well",
          body: "Method in one sentence, the evidence, and a real limitation (recall on adversarial needles).",
        },
        {
          mark: "warn",
          title: "One claim went past its source",
          body: "You said Halden's model “beats every larger model”. Its report says close to them, on maths and code.",
        },
      ],
    },
  ],
  one_thing: {
    step: "Derive the DPO loss from the KL-constrained reward objective once, on paper.",
    why: "It is the most-asked post-training question for research roles, and you are one step away: you already know the Bradley–Terry model.",
  },
  actions: [
    { label: "Practise the two you missed", to: "/ai-research", main: true },
    { label: "Fix the evaluation split", to: "/ai-research" },
  ],
  rounds: [
    { title: "Your project", detail: "3 questions · 10 min", chip: "1 to fix", tone: "warn" },
    { title: "Fundamentals", detail: "5 questions · 8 min", chip: "3 of 5", tone: "brand" },
    endedEarly && reached <= 8
      ? { title: "A paper", detail: "Not reached", chip: "Not reached", tone: "neutral" }
      : { title: "A paper", detail: "Sparse attention · 8 min", chip: "Strong", tone: "brand" },
    endedEarly && reached <= 10
      ? { title: "Why this lab", detail: "Not reached", chip: "Not reached", tone: "neutral" }
      : { title: "Why this lab", detail: "4 min", chip: "Specific", tone: "neutral" },
  ],
  since_last: "Architectures moved up a band. Post-training has not been asked since 2 December.",
  pdf_url: null,
});

function longDate(iso: string): string {
  const d = new Date(`${iso}T00:00:00Z`);
  const weekday = d.toLocaleDateString("en-GB", { weekday: "long", timeZone: "UTC" });
  return `${weekday}, ${d.toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" })}`;
}
