/**
 * The pieces every M09 screen is built from, drawn to the design's rules
 * (plan_in_depth/ui_ai_research.md, "The rules these screens follow").
 *
 * Utilities only, on tokens Platform_Shell defines: inside the shell this
 * module's theme.css is not loaded (ui/theme.css says why). Two more rules
 * that are easy to break by accident:
 *
 * - No `text-[10px]`…`text-[13px]`, `text-[0.75rem]` or `text-[0.8125rem]`:
 *   the shell rewrites those classes to bigger sizes (its theme.css, the
 *   2026-12-10 type round). 13 px is `text-xs`, 15 px is `text-sm`.
 * - Nothing moves on its own: no transitions on layout, no shimmer, no spinner.
 */

import { Fragment } from "react";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import { Link } from "react-router-dom";

import { Icon, type IconName } from "@ai/core";

import { isSampleData } from "../lib/sample";

// ── Page structure ───────────────────────────────────────────────────────────

/** Eyebrow, one h1, one lead: the one title style (rule 3). */
export function PageHead({
  eyebrow,
  title,
  lead,
  meta,
  actions,
}: {
  eyebrow?: ReactNode;
  title: ReactNode;
  lead?: ReactNode;
  meta?: ReactNode;
  actions?: ReactNode;
}) {
  return (
    <header className="flex flex-wrap items-end gap-x-8 gap-y-4 border-b border-line pb-7">
      <div className="min-w-0 flex-1">
        {eyebrow && <p className="mb-1.5 text-[13.5px] text-ink-faint">{eyebrow}</p>}
        <h1 className="text-[36px] leading-[1.15] font-[380] tracking-[-0.02em] text-balance text-ink">{title}</h1>
        {lead && <p className="mt-2.5 max-w-[44rem] text-[17px] leading-[1.6] text-pretty text-ink-soft">{lead}</p>}
        {meta && <p className="mt-2.5 text-xs text-ink-faint">{meta}</p>}
      </div>
      {actions && <div className="flex flex-none items-center gap-2.5">{actions}</div>}
    </header>
  );
}

/** The main column and the 320 px aside, 56 px apart; one column below 1100 px. */
export function WithAside({ children, aside, asideTop = "pt-[22px]" }: { children: ReactNode; aside: ReactNode; asideTop?: string }) {
  return (
    <div className="mt-2 grid gap-14 min-[1100px]:grid-cols-[minmax(0,1fr)_320px]">
      <section className="min-w-0">{children}</section>
      <aside className={`grid content-start gap-7 ${asideTop}`}>{aside}</aside>
    </div>
  );
}

/** A rounded panel: kept for the aside column only (rule 2). */
export function Panel({ title, sub, children }: { title: ReactNode; sub?: ReactNode; children?: ReactNode }) {
  return (
    <section className="rounded-[18px] border border-line bg-surface px-5 pt-5 pb-[18px]">
      <h2 className="text-[15.5px] font-[550] tracking-[-0.01em] text-ink">{title}</h2>
      {sub && <p className="mt-0.5 text-xs text-ink-faint">{sub}</p>}
      {children}
    </section>
  );
}

/** A list inside a panel: rows split by hairlines. */
export function PanelList({ children }: { children: ReactNode }) {
  return <ul className="mt-3 border-t border-line [&>li:last-child]:border-b-0">{children}</ul>;
}

export function PanelRow({ children, side }: { children: ReactNode; side?: ReactNode }) {
  return (
    <li className="grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2.5 border-b border-line py-[11px] text-[14px]">
      <span className="min-w-0">{children}</span>
      {side !== undefined && <span>{side}</span>}
    </li>
  );
}

export function Small({ children }: { children: ReactNode }) {
  return <small className="block text-[12.5px] text-ink-faint">{children}</small>;
}

/** Section head inside the main column: 17 px, weight 500 (rule 3). */
export function SectionHead({ title, sub }: { title: ReactNode; sub?: ReactNode }) {
  return (
    <div className="grid gap-1">
      <h2 className="text-[17px] font-[550] tracking-[-0.01em] whitespace-nowrap text-ink">{title}</h2>
      {sub && <p className="text-[13.5px] text-ink-faint">{sub}</p>}
    </div>
  );
}

// ── Actions: pills (rule 5) ──────────────────────────────────────────────────

type PillVariant = "main" | "line" | "ghost";
type PillSize = "sm" | "md" | "lg";

const PILL_BASE =
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-full border font-[550] no-underline cursor-pointer disabled:cursor-not-allowed disabled:opacity-55 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand";
const PILL_VARIANT: Record<PillVariant, string> = {
  main: "border-transparent bg-brand text-on-brand hover:bg-brand-hover",
  line: "border-line-strong bg-surface text-ink hover:bg-surface-sunken",
  ghost: "border-transparent text-ink-soft hover:text-ink",
};
const PILL_SIZE: Record<PillSize, string> = {
  sm: "h-[34px] px-3.5 text-[13.5px]",
  md: "h-10 px-[18px] text-[14.5px]",
  lg: "h-[46px] px-6 text-[15px]",
};
const ICON_SIZE: Record<PillSize, number> = { sm: 16, md: 16, lg: 16 };

export function pillClass(variant: PillVariant, size: PillSize = "md", extra = ""): string {
  const ghostPad = variant === "ghost" ? "px-2.5" : "";
  return `${PILL_BASE} ${PILL_VARIANT[variant]} ${PILL_SIZE[size]} ${ghostPad} ${extra}`;
}

export function Pill({
  variant = "line",
  size = "md",
  icon,
  iconAfter,
  className = "",
  children,
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: PillVariant;
  size?: PillSize;
  icon?: IconName;
  iconAfter?: IconName;
}) {
  return (
    <button type="button" className={pillClass(variant, size, className)} {...rest}>
      {icon && <Icon name={icon} size={ICON_SIZE[size]} />}
      {children}
      {iconAfter && <Icon name={iconAfter} size={ICON_SIZE[size]} />}
    </button>
  );
}

export function PillLink({
  to,
  variant = "line",
  size = "md",
  icon,
  iconAfter,
  className = "",
  children,
}: {
  to: string;
  variant?: PillVariant;
  size?: PillSize;
  icon?: IconName;
  iconAfter?: IconName;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Link to={to} className={pillClass(variant, size, className)}>
      {icon && <Icon name={icon} size={ICON_SIZE[size]} />}
      {children}
      {iconAfter && <Icon name={iconAfter} size={ICON_SIZE[size]} />}
    </Link>
  );
}

const TEXT_LINK =
  "inline-flex items-center gap-1 text-[14px] text-brand underline decoration-current/40 decoration-1 underline-offset-[0.28em] hover:decoration-current";

/** An in-app link in the brand colour, underlined. */
export function TextLink({ to, children, className = "" }: { to: string; children: ReactNode; className?: string }) {
  return (
    <Link to={to} className={`${TEXT_LINK} ${className}`}>
      {children}
    </Link>
  );
}

export function TextButton({
  children,
  className = "",
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" className={`${TEXT_LINK} cursor-pointer ${className}`} {...rest}>
      {children}
    </button>
  );
}

/** A link that leaves the app, named for where it goes (never "click here"). */
export function OutLink({
  href,
  children,
  tone = "faint",
  className = "",
}: {
  href: string;
  children: ReactNode;
  tone?: "faint" | "brand";
  className?: string;
}) {
  const look =
    tone === "brand"
      ? TEXT_LINK
      : "inline-flex items-center gap-1.5 text-xs text-ink-faint hover:text-ink-soft hover:underline underline-offset-[0.28em]";
  return (
    <a href={href} target="_blank" rel="noopener noreferrer" className={`${look} ${className}`}>
      <Icon name="externalLink" size={14} />
      {children}
    </a>
  );
}

/** Back to the page this one came from. */
export function BackLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link to={to} className="inline-flex items-center gap-1.5 text-[14px] text-ink-soft no-underline hover:text-ink">
      <Icon name="arrowLeft" size={16} />
      {children}
    </Link>
  );
}

// ── Small marks ──────────────────────────────────────────────────────────────

type Tone = "neutral" | "brand" | "warn";

const CHIP: Record<Tone, string> = {
  neutral: "border-line bg-surface text-ink-soft",
  brand: "border-brand-line bg-brand-soft text-brand",
  warn: "border-reported-line bg-reported-soft text-reported",
};

export function Chip({ tone = "neutral", children }: { tone?: Tone; children: ReactNode }) {
  return (
    <span className={`inline-flex h-6 items-center gap-1.5 rounded-full border px-2.5 text-[12.5px] whitespace-nowrap ${CHIP[tone]}`}>
      {children}
    </span>
  );
}

/** Tabs over a list, each with a count (Today in AI's kinds, the room's pane). */
export function Tabs<T extends string>({
  items,
  value,
  onChange,
  label,
  className = "",
}: {
  items: { value: T; label: string; count?: number; disabled?: boolean }[];
  value: T;
  onChange: (value: T) => void;
  label: string;
  className?: string;
}) {
  return (
    <div role="tablist" aria-label={label} className={`flex flex-wrap gap-x-6 border-b border-line ${className}`}>
      {items.map((item) => {
        const on = item.value === value;
        return (
          <button
            key={item.value}
            type="button"
            role="tab"
            aria-selected={on}
            disabled={item.disabled}
            onClick={() => onChange(item.value)}
            className={`-mb-px cursor-pointer border-b-2 pt-3.5 pb-3 text-[14.5px] disabled:cursor-default disabled:opacity-50 ${
              on ? "border-ink font-medium text-ink" : "border-transparent text-ink-soft hover:text-ink"
            }`}
          >
            {item.label}
            {item.count !== undefined && <span className="ml-1.5 text-ink-faint tabular-nums">{item.count}</span>}
          </button>
        );
      })}
    </div>
  );
}

/** A single choice between a few pills (the session's length). */
export function Segmented<T extends string | number>({
  items,
  value,
  onChange,
  label,
}: {
  items: { value: T; label: string }[];
  value: T;
  onChange: (value: T) => void;
  label: string;
}) {
  return (
    <div role="radiogroup" aria-label={label} className="inline-flex gap-1.5">
      {items.map((item) => {
        const on = item.value === value;
        return (
          <button
            key={String(item.value)}
            type="button"
            role="radio"
            aria-checked={on}
            onClick={() => onChange(item.value)}
            className={`inline-flex h-[34px] cursor-pointer items-center rounded-full border px-3.5 text-[13.5px] ${
              on ? "border-brand bg-brand-soft font-medium text-ink" : "border-line-strong text-ink-soft hover:text-ink"
            }`}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}

/** A field with a visible edge (rule 6): ink-faint at 75% is 3:1 or more on surface in both themes. */
export const FIELD =
  "w-full rounded-xl border border-ink-faint/75 bg-surface px-3.5 text-sm text-ink placeholder:text-ink-faint focus:border-brand focus:outline-2 focus:outline-offset-1 focus:outline-brand/40";

// ── States ───────────────────────────────────────────────────────────────────

/** Loading, as one calm line: no spinner and no shimmer (rule 1). */
export function Loading({ label }: { label: string }) {
  return (
    <p role="status" className="py-10 text-sm text-ink-faint">
      {label}…
    </p>
  );
}

/** One hairline notice above a list: a late edition, a voice that is down. */
export function Notice({ icon = "info", children, tone = "neutral" }: { icon?: IconName; children: ReactNode; tone?: "neutral" | "warn" }) {
  return (
    <p
      role="status"
      className={`flex items-center gap-2 border-b border-line py-3 text-[14px] ${tone === "warn" ? "text-reported" : "text-ink-soft"}`}
    >
      <Icon name={icon} size={16} className="flex-none" />
      <span>{children}</span>
    </p>
  );
}

/** A route that could not load: what failed, in words, and a way to try again. */
export function Failed({ what, onRetry }: { what: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="mt-8 max-w-[40rem] border-y border-line py-6">
      <p className="flex items-center gap-2 text-[15px] font-medium text-ink">
        <Icon name="alert" size={18} className="text-reported" />
        {what}
      </p>
      <p className="mt-1.5 text-[14px] text-ink-soft">
        The AI research service isn't answering. Start it on port 8109, or run <code className="font-mono text-[13.5px]">npm run dev:fixtures</code> to see the screens with sample data.
      </p>
      {onRetry && (
        <TextButton className="mt-3" onClick={onRetry}>
          Try again
        </TextButton>
      )}
    </div>
  );
}

/** Shown on every page under `npm run dev:fixtures`, so a screenshot cannot pass for the real thing. */
export function SampleDataLine() {
  if (!isSampleData()) return null;
  return (
    <div className="mb-6">
      <p className="inline-flex items-center gap-2 rounded-full border border-reported-line bg-reported-soft px-3 py-1 text-[12.5px] text-reported">
        <Icon name="info" size={14} />
        Sample data · no backend is running, and nothing you say is scored
      </p>
    </div>
  );
}

// ── Text ─────────────────────────────────────────────────────────────────────

/**
 * Text with the three marks the reports and the working use: `code` (file
 * paths), x_k / x_{ij} (subscript) and x^2 (superscript). Anything else is
 * plain text: no HTML is ever read from data.
 */
export function Rich({ text }: { text: string }) {
  const parts: ReactNode[] = [];
  const pattern = /`([^`]+)`|_\{([^}]+)\}|_([A-Za-z0-9]+)|\^\{([^}]+)\}|\^([A-Za-z0-9]+)/g;
  let last = 0;
  let match: RegExpExecArray | null;
  let key = 0;
  while ((match = pattern.exec(text))) {
    if (match.index > last) parts.push(text.slice(last, match.index));
    if (match[1] !== undefined) {
      parts.push(
        <code key={key++} className="rounded-md border border-line bg-surface-sunken px-1.5 py-px font-mono text-[12.8px] text-ink">
          {match[1]}
        </code>,
      );
    } else if (match[2] !== undefined || match[3] !== undefined) {
      parts.push(<sub key={key++}>{match[2] ?? match[3]}</sub>);
    } else {
      parts.push(<sup key={key++}>{match[4] ?? match[5]}</sup>);
    }
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return <Fragment>{parts}</Fragment>;
}

/** A spoken line, in the voice face, between curly quotes (rule 4). */
export function Spoken({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <p className={`font-voice text-ink ${className}`}>“{children}”</p>;
}
