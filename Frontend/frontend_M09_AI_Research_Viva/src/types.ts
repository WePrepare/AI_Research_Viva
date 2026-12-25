/**
 * M09 — the shapes the screens read.
 *
 * Spec: plan_in_depth/M09_AI_Research_Viva.md §9 (data contracts) and §10
 * (API). Where §9 describes what is STORED, these describe what a route
 * RETURNS to a screen, so a few carry fields §9 leaves to the server to work
 * out (the funnel counts, a talk attempt's verdict, the report's rows). Each
 * such field says where it comes from. All datetimes are timezone-aware UTC
 * ISO strings (§9: Core issue #11).
 *
 * The routes these come from are listed in Frontend/README.md, with the ones
 * the screens needed beyond §10 marked as additions.
 */

// ── Today in AI (§6) ─────────────────────────────────────────────────────────

export type DailyKind = "paper" | "release" | "open_source" | "policy" | "industry" | "india";

/** The twelve domains of §5.2, by letter, plus "other" (§6.3 classify). */
export type Domain = "A" | "B" | "C" | "D" | "E" | "F" | "G" | "H" | "I" | "J" | "K" | "L" | "other";

/** One of the day's cards (§9 `DailyItem` + `DailyCard`, as a student sees it). */
export interface DailyCard {
  item_id: string;
  /** 1-based, in the edition's order. */
  rank: number;
  kind: DailyKind;
  /** e.g. "cs.CL" for an arXiv paper; shown after the kind. */
  category: string | null;
  domain: Domain;
  /** The domain in words, short: "LLMs", "Post-training". */
  topic: string;
  /** The source's own title. */
  title: string;
  /** Our headline for the row (what happened, one line). Falls back to `title`. */
  headline: string;
  url: string;
  /** Where the link goes, in words: "Halden Labs blog", "arXiv". */
  publisher: string;
  /** "code available", when the item links code or weights (§6.4). */
  code_available: boolean;
  published_at: string;
  /** What happened and why it matters: two or three sentences. Null when the
   *  card writer was down or failed the check (EC-9.14: "summary unavailable"). */
  why: string | null;
  /** "They might ask": one question. */
  ask: string | null;
  /** "Say it in 30 seconds": first person, three sentences. */
  say: string | null;
  /** FR-9.15: withdrawn from every edition, with the date and the reason. */
  withdrawn: { on: string; reason: string } | null;
  /** FR-9.4: shown in the archive with its age, never offered as a talking point. */
  dated: boolean;
}

export interface FunnelStep {
  label: string;
  count: number;
}

export interface Edition {
  /** The edition's date, IST (YYYY-MM-DD). */
  date: string;
  /** Until the morning's is published the newest edition is an earlier day's (ui §1, states). */
  is_latest: boolean;
  /** The pipeline did not publish today; this is the last edition that did. */
  late: boolean;
  /** Cards in rank order: at most ten, fewer on a quiet day (EC-9.1). */
  cards: DailyCard[];
  /** Read time, in minutes (one card ≈ 35 s). */
  reading_minutes: number;
  /** "How these ten were picked": counts per source, then "Picked for today". */
  funnel: FunnelStep[];
  /** The date of the previous edition, for "Yesterday". */
  previous: string | null;
}

/** A card the student saved (§9 `TalkingPoint`, with the card's headline). */
export interface TalkingPoint {
  item_id: string;
  headline: string;
  saved_at: string;
  practised: number;
  withdrawn: boolean;
}

/** The student's own side of the briefing: saved points and days read. */
export interface DailyMe {
  points: TalkingPoint[];
  /** Days with an edition opened, IST dates, the last 7 days at least. */
  days_read: string[];
}

export interface ArchiveHit {
  date: string;
  card: DailyCard;
}

// ── Talk about it (§6.7) ─────────────────────────────────────────────────────

export interface Interviewer {
  /** M11 persona id: the photo and the cast voice. */
  id: string;
  name: string;
  role: string;
  voice_id: string | null;
}

export interface TalkTurn {
  kind: "opening" | "follow_up";
  text: string;
}

export type TalkStatus = "open" | "follow_up" | "scoring" | "done";

export interface TalkAttempt {
  id: string;
  item_id: string;
  interviewer: Interviewer;
  /** The interviewer's questions so far: the opening, then the follow-up. */
  turns: TalkTurn[];
  status: TalkStatus;
  /** 1 for a first try on this card, 2 for the second… */
  attempt_no: number;
}

/** A stretch of quoted words, with how it is marked. */
export interface Segment {
  text: string;
  /** flag: the words that went past the source · match: the source's matching
   *  words · said: the words changed in the fix. */
  mark?: "flag" | "match" | "said";
}

export type CheckKey = "accuracy" | "clarity" | "view";

export interface TalkCheck {
  key: CheckKey;
  /** good · warn (one thing to fix) · unverified: a claim about something the
   *  source doesn't cover (FR-9.17), shown neutral, never as wrong. */
  status: "good" | "warn" | "unverified";
  heading: string;
  reason: string;
  compare: { said: Segment[]; source: Segment[] } | null;
}

export interface TalkFeedback {
  attempt_id: string;
  item_id: string;
  headline: string;
  status: "scoring" | "done";
  /** Under 15 s or under 30 words: no checks (ui §3, states). */
  too_short: boolean;
  /** The h1: the verdict in words. */
  verdict: string;
  duration_s: number;
  answered_follow_up: boolean;
  checks: TalkCheck[];
  /** The student's own answer with only the wrong claim replaced; null when
   *  every check is good. */
  fixed: Segment[] | null;
  /** 0–3 per check: counts, never an overall score. */
  score: Record<CheckKey, number> | null;
  attempt_no: number;
  /** The ontology topics this practice adds evidence to (M04). */
  counts_toward: { topic: string; detail: string }[];
  saved: boolean;
}

// ── The viva (§4, §7) ────────────────────────────────────────────────────────

export interface Lab {
  id: string;
  name: string;
  /** "Research lab · Bengaluru, Gurgaon" */
  kind_label: string;
  /** Grade-A research areas, as our paraphrase. */
  areas: string;
  link: { label: string; url: string } | null;
  /** True when the profile rests on grade-C evidence only (§4.2). */
  few_sources: boolean;
  /** Shown first; the rest sit behind "N more". */
  featured: boolean;
}

export type RoundKey = "P" | "F" | "D" | "R" | "C" | "L";

export interface PlannedRound {
  key: RoundKey;
  title: string;
  /** Names the student's own material and the weighting. */
  detail: string;
  minutes: number;
  /** Round P with no resume project (M01): ask for a short description. */
  needs_project?: boolean;
}

export interface SessionPlan {
  lab_id: string;
  lab_name: string;
  minutes: 15 | 30 | 45;
  rounds: PlannedRound[];
}

export type Band = "solid" | "getting_there" | "not_yet" | "untested";

export interface StandRow {
  domain: Domain;
  label: string;
  band: Band;
  /** 0–1, drawn as the bar's length and never printed. */
  fill: number;
  /** The report's reason ("sized the cache"); the home shows the band word. */
  note?: string;
}

export interface Standing {
  rows: StandRow[];
  /** No viva yet: every domain untested (ui §4, states). */
  first: boolean;
}

export interface LiveSessionSummary {
  id: string;
  lab_name: string;
  seconds_left: number;
}

export interface WorkingLine {
  text: string;
  /** What the system checked, appended in brand: "≈ 128 KiB" (FR-9.6). */
  checked?: string;
  /** A comment after it, faint: "per sequence". */
  note?: string;
}

export interface MaterialPaper {
  title: string;
  authors: string;
  abstract: string;
  figure: string | null;
  url: string;
}

export interface MaterialProject {
  title: string;
  entry: string;
  files: { path: string; note: string }[];
}

export interface RoomState {
  id: string;
  lab_name: string;
  status: "live" | "paused" | "ended";
  seconds_left: number;
  interviewer: Interviewer;
  round: { key: RoundKey; title: string; index: number; count: number };
  question: {
    id: string;
    number: number;
    of: number;
    /** The whole turn, as spoken. */
    text: string;
    /** The part that is the question, underlined when the turn has a lead-in. */
    ask: string | null;
    /** The hint, once used: one per question. */
    hint: string | null;
    /** Whether this question still has a hint to give. The button is shown only then. */
    hint_available: boolean;
    /** Estimate and derive items get the working pane first. */
    kind: "explain" | "compare" | "derive" | "estimate" | "design" | "paper" | "current" | "lab";
  };
  working: WorkingLine[];
  paper: MaterialPaper | null;
  project: MaterialProject | null;
}

export type ItemMark = "good" | "warn" | "miss" | "recorded";

export interface ReportItem {
  mark: ItemMark;
  title: string;
  body: string;
  /** "Read the two-minute explanation": the item's teach_on_fail (§5.3),
   *  opened in place under the item rather than on a page of its own. */
  explain?: { label: string; text: string };
}

export interface ReportSection {
  key: "stand" | "defended" | "missed" | "push" | "project" | "current";
  label: string;
  /** Scoring still running for this row (M13): "Being checked, about a minute". */
  ready: boolean;
  items: ReportItem[];
  bars?: StandRow[];
}

export interface Report {
  session_id: string;
  finding: string;
  lead: string;
  ended_early: boolean;
  sections: ReportSection[];
  one_thing: { step: string; why: string } | null;
  actions: { label: string; to: string; main?: boolean }[];
  rounds: { title: string; detail: string; chip: string; tone: "brand" | "warn" | "neutral" }[];
  since_last: string | null;
  pdf_url: string | null;
}
