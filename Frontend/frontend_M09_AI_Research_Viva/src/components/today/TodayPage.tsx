/**
 * Screen 1 — Today in AI (ui §1; spec §6.6, FR-9.11).
 *
 * For the student with five minutes before class and an AI interview next
 * week: they should leave with one thing they can say out loud.
 *
 * States, as the design lists them:
 * - before 07:00 IST the newest edition is yesterday's, and says so;
 * - fewer than ten passed the check: the number that passed, never padded;
 * - a withdrawn card stays in place, greyed, with when and why (FR-9.15);
 * - the pipeline failed: the last edition, with one hairline notice above it;
 * - a card whose summary failed: headline and link only (EC-9.14).
 */

import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { useEdition, useMarkRead, useReads, useTalkingPoints } from "../../api";
import { KIND_TABS, capitalise, countWord, istToday, longDay, previousLabel } from "../../lib/format";
import { paths } from "../../lib/paths";
import { Failed, Loading, Notice, PageHead, SampleDataLine, Tabs, WithAside, pillClass } from "../../ui/kit";
import { Icon } from "@ai/core";
import type { DailyKind, Edition } from "../../types";
import { DailyList } from "./DailyList";
import { HowPicked, ThisWeek, TalkingPoints } from "./TodayAside";

type Filter = "all" | DailyKind;

export function TodayPage() {
  const [params] = useSearchParams();
  const date = params.get("date");
  const edition = useEdition(date);

  if (edition.isPending) return <Loading label="Loading today's ten" />;
  if (edition.isError) return <Failed what="Today in AI can't be loaded." onRetry={() => edition.refetch()} />;
  if (!edition.data) return <Notice>The first AI briefing has not been published yet. Check back later.</Notice>;
  return <EditionView edition={edition.data} asked={date} />;
}

function EditionView({ edition, asked }: { edition: Edition; asked: string | null }) {
  const reads = useReads();
  const markRead = useMarkRead();
  const points = useTalkingPoints();
  const [filter, setFilter] = useState<Filter>("all");
  const firstOpen = edition.cards.find((c) => !c.withdrawn && c.why !== null)?.item_id ?? null;
  const [open, setOpen] = useState<string | null>(firstOpen);

  // Opening an edition counts as reading it (the week strip, AC-9.8). Once per edition.
  const marked = useRef<string | null>(null);
  useEffect(() => {
    if (marked.current === edition.date) return;
    marked.current = edition.date;
    markRead.mutate(edition.date);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [edition.date]);

  useEffect(() => {
    setFilter("all");
    setOpen(firstOpen);
  }, [edition.date, firstOpen]);

  const saved = useMemo(() => new Set((points.data ?? []).map((p) => p.item_id)), [points.data]);
  const counts = useMemo(() => {
    const c = new Map<DailyKind, number>();
    for (const card of edition.cards) c.set(card.kind, (c.get(card.kind) ?? 0) + 1);
    return c;
  }, [edition.cards]);
  const shown = filter === "all" ? edition.cards : edition.cards.filter((c) => c.kind === filter);

  const n = edition.cards.length;
  const today = istToday();
  const isPast = asked !== null && asked !== today;
  const thingsWord = n === 10 ? "Ten" : capitalise(countWord(n));

  const reading = `about ${edition.reading_minutes} minute${edition.reading_minutes === 1 ? "" : "s"} to read`;
  // A past edition has its date as the h1 already.
  let meta = isPast ? capitalise(reading) : `${longDay(edition.date)} · ${reading}`;
  if (!isPast && !edition.is_latest && !edition.late) {
    meta = `${previousLabel(today, edition.date, false)}'s ${n === 10 ? "ten" : countWord(n)}. Today's arrive at 7:00`;
  }
  if (n < 10 && n > 0) meta += ` · a quiet day: ${countWord(n)} passed the check`;

  return (
    <div>
      <SampleDataLine />
      <PageHead
        eyebrow={isPast ? "Today in AI · an earlier edition" : "AI research"}
        title={isPast ? longDay(edition.date) : "Today in AI"}
        lead={
          n === 0
            ? "Nothing passed the check for this day, so there is nothing to show. A list is never padded."
            : `${thingsWord} thing${n === 1 ? "" : "s"} worth knowing before your next AI interview, and what they might ask about each.`
        }
        meta={meta}
        actions={
          <>
            {edition.previous && (
              <Link to={paths.today(edition.previous)} className={pillClass("line", "sm")}>
                <Icon name="arrowLeft" size={16} />
                {previousLabel(edition.date, edition.previous, isPast)}
              </Link>
            )}
            {isPast && (
              <Link to={paths.today()} className={pillClass("line", "sm")}>
                Today
              </Link>
            )}
            <Link to={paths.archive} className={pillClass("line", "sm")}>
              <Icon name="calendar" size={16} />
              Archive
            </Link>
          </>
        }
      />

      <WithAside
        aside={
          <>
            <TalkingPoints />
            <ThisWeek days={reads.data?.days ?? []} />
            {edition.funnel.length > 0 && <HowPicked funnel={edition.funnel} count={n} />}
          </>
        }
      >
        {edition.late && (
          <Notice icon="clock">Today's edition is late, so these are yesterday's. It will appear here when it is ready.</Notice>
        )}
        {n > 0 && (
          <Tabs<Filter>
            label="Kinds of news"
            className="mt-1.5"
            value={filter}
            onChange={setFilter}
            items={[
              { value: "all", label: "All", count: n },
              ...KIND_TABS.map((tab) => ({
                value: tab.kind as Filter,
                label: tab.label,
                count: counts.get(tab.kind) ?? 0,
                disabled: !counts.get(tab.kind),
              })),
            ]}
          />
        )}
        <DailyList cards={shown} open={open} onOpen={setOpen} saved={saved} />
      </WithAside>
    </div>
  );
}
