/**
 * Words for dates, ages, kinds and counts, in the app's plain register
 * ("6 h ago", "Friday, 11 December", "practised twice"). The briefing runs on
 * Indian time (§6.3: 07:30 IST), so "today" is IST wherever the browser is.
 */

import type { Band, DailyKind } from "../types";

const IST_MS = 5.5 * 3_600_000;

/** Today's date in IST, YYYY-MM-DD. */
export function istToday(now = Date.now()): string {
  return new Date(now + IST_MS).toISOString().slice(0, 10);
}

/** A YYYY-MM-DD date `days` away from `date`. */
export function addDays(date: string, days: number): string {
  const d = new Date(`${date}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

/** "Friday, 11 December" (en-GB drops the comma, so it is put together here). */
export function longDay(date: string): string {
  const d = new Date(`${date}T00:00:00Z`);
  const weekday = d.toLocaleDateString("en-GB", { weekday: "long", timeZone: "UTC" });
  const dayMonth = d.toLocaleDateString("en-GB", { day: "numeric", month: "long", timeZone: "UTC" });
  return `${weekday}, ${dayMonth}`;
}

/** "9 Dec" */
export function shortDay(date: string): string {
  return new Date(`${date.slice(0, 10)}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  });
}

/** The IST date of a UTC timestamp. */
export function istDateOf(iso: string): string {
  return new Date(Date.parse(iso) + IST_MS).toISOString().slice(0, 10);
}

/** "6 h ago", "35 min ago", "2 days ago" */
export function ageOf(iso: string, now = Date.now()): string {
  const minutes = Math.max(0, Math.round((now - Date.parse(iso)) / 60_000));
  if (minutes < 60) return `${Math.max(1, minutes)} min ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 48) return `${hours} h ago`;
  return `${Math.round(hours / 24)} days ago`;
}

/** "18:20" from seconds. */
export function clock(seconds: number): string {
  const s = Math.max(0, Math.round(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

export const KIND_LABEL: Record<DailyKind, string> = {
  paper: "Paper",
  release: "Lab release",
  open_source: "Open source",
  india: "India",
  policy: "Policy",
  industry: "Industry",
};

/** The tabs, in the design's order, with their plural names. */
export const KIND_TABS: { kind: DailyKind; label: string }[] = [
  { kind: "paper", label: "Papers" },
  { kind: "release", label: "Lab releases" },
  { kind: "open_source", label: "Open source" },
  { kind: "india", label: "India" },
  { kind: "policy", label: "Policy" },
  { kind: "industry", label: "Industry" },
];

export const BAND_LABEL: Record<Band, string> = {
  solid: "solid",
  getting_there: "getting there",
  not_yet: "not yet",
  untested: "untested",
};

const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];

/** "four", for counts a person would say; digits past ten. */
export function countWord(n: number): string {
  return WORDS[n] ?? String(n);
}

export function capitalise(text: string): string {
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function plural(n: number, one: string, many = `${one}s`): string {
  return `${n} ${n === 1 ? one : many}`;
}

/** "not practised", "practised once", "practised twice", "practised 4 times" */
export function practisedWords(n: number): string {
  if (n === 0) return "not practised";
  if (n === 1) return "practised once";
  if (n === 2) return "practised twice";
  return `practised ${n} times`;
}

/**
 * The button back to the edition before `date`. "Yesterday" only when it IS the day before: there is
 * no weekend edition, and on a Monday "Yesterday" opened Friday (21 Dec live run, #45).
 */
export function previousLabel(date: string, previous: string, past: boolean): string {
  const before = new Date(`${date}T00:00:00Z`);
  before.setUTCDate(before.getUTCDate() - 1);
  if (before.toISOString().slice(0, 10) === previous) return past ? "Day before" : "Yesterday";
  const d = new Date(`${previous}T00:00:00Z`);
  return d.toLocaleDateString("en-GB", { weekday: "long", timeZone: "UTC" });
}
