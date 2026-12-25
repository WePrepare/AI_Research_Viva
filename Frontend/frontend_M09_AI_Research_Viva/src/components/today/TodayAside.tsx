/**
 * The Today in AI aside: `TalkingPoints`, the week's reading, and how the ten
 * were picked. The funnel is there so a student, or a faculty member, can see
 * the list is filtered and checked, not scraped (ui §1).
 */

import { useTalkingPoints } from "../../api";
import { addDays, capitalise, countWord, istDateOf, istToday, practisedWords, shortDay } from "../../lib/format";
import { paths } from "../../lib/paths";
import { Chip, Panel, PanelList, PanelRow, Small, TextLink } from "../../ui/kit";
import type { FunnelStep, TalkingPoint } from "../../types";

/** Saved cards with how often each was practised. M06 does not read them yet (FR-9.13), so nothing here says it does. */
export function TalkingPoints() {
  const points = useTalkingPoints();
  const list = points.data ?? [];
  const today = istToday();
  const practisable = list.filter((p) => !p.withdrawn);

  return (
    <Panel title="Your talking points" sub="What you've saved to bring up in an interview">
      {points.isPending ? (
        <p className="mt-3 text-[14px] text-ink-faint">Loading your saved cards…</p>
      ) : points.isError ? (
        <p className="mt-3 text-[14px] text-ink-faint">Your saved cards can't be loaded right now.</p>
      ) : list.length === 0 ? (
        <p className="mt-3 text-[14px] leading-[1.55] text-ink-soft">
          Nothing saved yet. Save a card you'd like to bring up, and practise saying it from here.
        </p>
      ) : (
        <>
          <PanelList>
            {list.map((point) => (
              <PointRow key={point.item_id} point={point} today={today} />
            ))}
          </PanelList>
          {practisable.length > 0 && (
            <TextLink to={paths.talk(practisable.find((p) => p.practised === 0)?.item_id ?? practisable[0]!.item_id, "points")} className="mt-3">
              {practisable.length === 1 ? "Practise it" : `Practise all ${countWord(practisable.length)}`}
            </TextLink>
          )}
        </>
      )}
    </Panel>
  );
}

function PointRow({ point, today }: { point: TalkingPoint; today: string }) {
  const day = istDateOf(point.saved_at);
  const isToday = day === today;
  const when = isToday ? "Today" : shortDay(day);
  const fresh = isToday && point.practised === 0;
  return (
    <PanelRow
      side={
        point.withdrawn ? null : fresh ? (
          <Chip tone="brand">New</Chip>
        ) : (
          <span className="text-ink-faint tabular-nums">{point.practised}×</span>
        )
      }
    >
      <span className={point.withdrawn ? "text-ink-faint" : ""}>{point.headline}</span>
      <Small>
        {point.withdrawn
          ? `${when} · withdrawn by the source`
          : `${when} · ${point.practised === 0 && isToday ? "not practised yet" : practisedWords(point.practised)}`}
      </Small>
    </PanelRow>
  );
}

const LETTERS = ["M", "T", "W", "T", "F", "S", "S"];
const NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

/** A seven-day strip of days read, Monday first, today outlined. */
export function ThisWeek({ days }: { days: string[] }) {
  const today = istToday();
  const weekday = (new Date(`${today}T00:00:00Z`).getUTCDay() + 6) % 7;
  const monday = addDays(today, -weekday);
  const week = LETTERS.map((_, i) => addDays(monday, i));
  const read = new Set(days);
  const soFar = week.slice(0, weekday + 1);
  const n = soFar.filter((d) => read.has(d)).length;
  const sub =
    soFar.length === 1
      ? read.has(today)
        ? "You've read today's"
        : "A new week"
      : `You've read ${n} of the last ${soFar.length} days`;

  return (
    <Panel title="This week" sub={sub}>
      <ol className="mt-3.5 flex list-none gap-1.5 p-0" aria-label="Days read this week">
        {week.map((date, i) => {
          const on = read.has(date);
          const isToday = date === today;
          return (
            <li
              key={date}
              aria-label={`${NAMES[i]}${isToday ? " (today)" : ""}: ${on ? "read" : date > today ? "to come" : "not read"}`}
              className={`grid h-[30px] flex-1 place-items-center rounded-[7px] border text-[11.5px] ${
                on ? "border-brand-line bg-brand-soft text-brand" : "border-line bg-surface-sunken text-ink-faint"
              } ${isToday ? "outline-[1.5px] outline-offset-1 outline-brand outline-solid" : ""}`}
            >
              <span aria-hidden>{LETTERS[i]}</span>
            </li>
          );
        })}
      </ol>
    </Panel>
  );
}

export function HowPicked({ funnel, count }: { funnel: FunnelStep[]; count: number }) {
  const sources = funnel.slice(0, -1);
  const picked = funnel[funnel.length - 1];
  return (
    <Panel title={`How ${count === 10 ? "these ten were" : count === 1 ? "this one was" : `these ${countWord(count)} were`} picked`}>
      <dl className="mt-3 grid gap-[7px] text-[13.5px] text-ink-soft">
        {sources.map((step) => (
          <div key={step.label} className="grid grid-cols-[minmax(0,1fr)_auto]">
            <dt>{step.label}</dt>
            <dd className="font-medium text-ink tabular-nums">{step.count}</dd>
          </div>
        ))}
        {picked && (
          <div className="mt-0.5 grid grid-cols-[minmax(0,1fr)_auto] border-t border-line pt-2">
            <dt>{capitalise(picked.label)}</dt>
            <dd className="font-medium text-ink tabular-nums">{picked.count}</dd>
          </div>
        )}
      </dl>
      <p className="mt-3 text-xs text-ink-faint">
        Every card is checked against its source: no number or name the source doesn't give.
      </p>
    </Panel>
  );
}
