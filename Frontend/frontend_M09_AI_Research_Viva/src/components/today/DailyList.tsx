/**
 * `DailyList` and `DailyCard` (ui §1, components): the day's cards as hairline
 * rows with a 148 px meta column, one open at a time.
 *
 * A news grid makes students scroll and skim; ten ranked rows with one
 * question each make them stop on one. The open row adds the 30-second
 * version, because the hardest part of "what's new in AI?" is the first
 * sentence.
 */

import { useNavigate } from "react-router-dom";

import { Icon } from "@ai/core";

import { useSavePoint } from "../../api";
import { KIND_LABEL, ageOf, shortDay } from "../../lib/format";
import { paths } from "../../lib/paths";
import { OutLink, Pill } from "../../ui/kit";
import type { DailyCard as Card } from "../../types";

export function DailyList({
  cards,
  open,
  onOpen,
  saved,
}: {
  cards: Card[];
  open: string | null;
  onOpen: (itemId: string | null) => void;
  saved: Set<string>;
}) {
  return (
    <ol className="m-0 list-none p-0">
      {cards.map((card) => (
        <DailyCard
          key={card.item_id}
          card={card}
          open={open === card.item_id}
          onToggle={() => onOpen(open === card.item_id ? null : card.item_id)}
          saved={saved.has(card.item_id)}
        />
      ))}
    </ol>
  );
}

function sourceLabel(card: Card): string {
  return card.code_available && card.kind === "paper" ? `${card.publisher} · code available` : card.publisher;
}

export function DailyCard({
  card,
  open,
  onToggle,
  saved,
}: {
  card: Card;
  open: boolean;
  onToggle: () => void;
  saved: boolean;
}) {
  const navigate = useNavigate();
  const save = useSavePoint();
  const pendingSave = save.isPending ? save.variables?.save : undefined;
  const isSaved = pendingSave ?? saved;
  const kind = card.category ? `${KIND_LABEL[card.kind]} · ${card.category}` : KIND_LABEL[card.kind];
  const bodyId = `card-${card.rank}`;

  if (card.withdrawn) {
    return (
      <li className="grid grid-cols-[148px_minmax(0,1fr)] gap-x-7 gap-y-1 border-b border-line py-[26px] text-ink-faint max-[700px]:grid-cols-1">
        <Meta rank={card.rank} kind={kind} when={`${card.topic} · ${ageOf(card.published_at)}`} muted />
        <div>
          <h3 className="text-[19px] leading-[1.35] font-[450] tracking-[-0.012em] text-balance text-ink-faint">{card.headline}</h3>
          <p className="mt-1.5 flex items-center gap-2 text-[14px]">
            <Icon name="slash" size={16} />
            Withdrawn on {shortDay(card.withdrawn.on)}: {card.withdrawn.reason}
          </p>
        </div>
      </li>
    );
  }

  const unavailable = card.why === null;

  return (
    <li className="grid grid-cols-[148px_minmax(0,1fr)] gap-x-7 gap-y-1 border-b border-line py-[26px] max-[700px]:grid-cols-1">
      <Meta rank={card.rank} kind={kind} when={`${card.topic} · ${ageOf(card.published_at)}`} />
      <div className="min-w-0">
        <h3 className="text-[19px] leading-[1.35] font-[450] tracking-[-0.012em] text-balance text-ink">
          {unavailable ? (
            card.headline
          ) : (
            <button
              type="button"
              onClick={onToggle}
              aria-expanded={open}
              aria-controls={bodyId}
              className="cursor-pointer text-left text-balance hover:text-brand focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
            >
              {card.headline}
            </button>
          )}
        </h3>
        {unavailable ? (
          <p className="mt-1.5 text-ink-faint">Summary unavailable today. The headline and link are the source's own.</p>
        ) : (
          <>
            <p className="mt-1.5 max-w-[46rem] text-pretty text-ink-soft">{card.why}</p>
            {card.ask && (
              <div className="mt-3.5 grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-2.5">
                <span className="text-xs whitespace-nowrap text-ink-faint">They might ask</span>
                <p className="font-voice text-[17px] leading-[1.5] tracking-[-0.003em] text-ink">“{card.ask}”</p>
              </div>
            )}
            {open && card.say && (
              <div id={bodyId} className="mt-[18px] rounded-[14px] border border-line bg-surface-sunken px-[22px] pt-[18px] pb-5">
                <span className="flex items-center gap-2 text-xs text-ink-faint">
                  <Icon name="mic" size={14} />
                  Say it in 30 seconds
                </span>
                <p className="mt-2 font-voice text-[18px] leading-[1.55] text-ink">“{card.say}”</p>
              </div>
            )}
          </>
        )}
        <div className="mt-[18px] flex flex-wrap items-center gap-3.5">
          {!unavailable && !card.dated && (
            <>
              <Pill
                variant={open ? "main" : "line"}
                size="sm"
                icon="mic"
                onClick={() => navigate(paths.talk(card.item_id))}
              >
                {open ? "Talk about it · 2 min" : "Talk about it"}
              </Pill>
              <Pill
                variant="ghost"
                size="sm"
                icon="star"
                aria-pressed={isSaved}
                onClick={() => save.mutate({ itemId: card.item_id, save: !isSaved })}
                className={isSaved ? "text-ink [&>svg]:fill-current [&>svg]:text-brand" : ""}
              >
                {isSaved ? "Saved" : "Save"}
              </Pill>
            </>
          )}
          {card.dated && <span className="text-xs text-ink-faint">Dated: from {ageOf(card.published_at)}</span>}
          <OutLink href={card.url} className="ml-auto">
            {sourceLabel(card)}
          </OutLink>
        </div>
      </div>
    </li>
  );
}

function Meta({ rank, kind, when, muted = false }: { rank: number; kind: string; when: string; muted?: boolean }) {
  return (
    <div className="grid content-start gap-1 pt-0.5">
      <span className={`text-[15px] tabular-nums ${muted ? "text-ink-faint" : "text-brand"}`}>{rank}</span>
      <span className="text-xs text-ink-soft">{kind}</span>
      <span className="text-[12.5px] text-ink-faint">{when}</span>
    </div>
  );
}
