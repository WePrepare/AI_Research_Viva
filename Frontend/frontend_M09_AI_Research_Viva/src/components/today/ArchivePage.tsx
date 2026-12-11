/**
 * The archive and search (FR-9.11). Not drawn yet (ui "Not drawn yet"), so it
 * is built from the same parts as screen 1 and nothing new: a title block, a
 * search field, the kinds as tabs, and hairline rows with the 148 px meta
 * column. A dated item shows its age and is never offered as a talking point
 * (FR-9.4).
 */

import { useState } from "react";
import { Link } from "react-router-dom";

import { Icon } from "@ai/core";

import { useArchiveSearch } from "../../api";
import { KIND_LABEL, KIND_TABS, longDay, shortDay } from "../../lib/format";
import { paths } from "../../lib/paths";
import { BackLink, FIELD, Failed, Loading, OutLink, PageHead, SampleDataLine, Tabs } from "../../ui/kit";
import type { DailyKind } from "../../types";

export function ArchivePage() {
  const [text, setText] = useState("");
  const [q, setQ] = useState("");
  const [kind, setKind] = useState<"" | DailyKind>("");
  const search = useArchiveSearch(q, kind);

  return (
    <div>
      <SampleDataLine />
      <div className="mb-[18px]">
        <BackLink to={paths.today()}>Today in AI</BackLink>
      </div>
      <PageHead
        eyebrow="Today in AI"
        title="Archive"
        lead="Every edition, and a search across them. Older items keep their date, so you know how current they are."
      />

      <form
        role="search"
        className="mt-7 flex max-w-[44rem] gap-2.5"
        onSubmit={(e) => {
          e.preventDefault();
          setQ(text.trim());
        }}
      >
        <label className="sr-only" htmlFor="archive-q">
          Search past editions
        </label>
        <input
          id="archive-q"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Search past editions: “DPO”, “speech”, “agents”"
          className={`${FIELD} h-11`}
        />
        <button type="submit" className="inline-flex h-11 cursor-pointer items-center gap-2 rounded-full border border-line-strong bg-surface px-[18px] text-[14.5px] font-[550] text-ink hover:bg-surface-sunken">
          <Icon name="search" size={16} />
          Search
        </button>
      </form>

      <Tabs<"" | DailyKind>
        label="Kinds of news"
        className="mt-6"
        value={kind}
        onChange={setKind}
        items={[{ value: "", label: "All" }, ...KIND_TABS.map((t) => ({ value: t.kind, label: t.label }))]}
      />

      {search.isPending ? (
        <Loading label="Searching the archive" />
      ) : search.isError ? (
        <Failed what="The archive can't be searched right now." onRetry={() => search.refetch()} />
      ) : (
        <>
          {search.data.hits.length === 0 ? (
            <p className="py-8 text-ink-soft">Nothing in the archive matches that.</p>
          ) : (
            <ol className="m-0 list-none p-0">
              {search.data.hits.map(({ date, card }) => (
                <li key={`${date}-${card.item_id}`} className="grid grid-cols-[148px_minmax(0,1fr)] gap-x-7 border-b border-line py-[22px]">
                  <div className="grid content-start gap-1 pt-0.5">
                    <Link to={paths.today(date)} className="text-[15px] text-brand tabular-nums no-underline hover:underline">
                      {shortDay(date)}
                    </Link>
                    <span className="text-xs text-ink-soft">{card.category ? `${KIND_LABEL[card.kind]} · ${card.category}` : KIND_LABEL[card.kind]}</span>
                    <span className="text-[12.5px] text-ink-faint">{card.topic}</span>
                  </div>
                  <div className="min-w-0">
                    <h3 className={`text-[17px] leading-[1.4] font-[450] ${card.withdrawn ? "text-ink-faint" : "text-ink"}`}>{card.headline}</h3>
                    {card.withdrawn ? (
                      <p className="mt-1 text-[14px] text-ink-faint">Withdrawn: {card.withdrawn.reason}</p>
                    ) : (
                      card.why && <p className="mt-1 max-w-[46rem] text-[14.5px] text-ink-soft">{card.why}</p>
                    )}
                    <div className="mt-2.5 flex flex-wrap items-center gap-3.5">
                      {card.dated && <span className="text-xs text-ink-faint">Dated: from {longDay(date)}</span>}
                      <OutLink href={card.url}>{card.publisher}</OutLink>
                    </div>
                  </div>
                </li>
              ))}
            </ol>
          )}
          <div className="mt-8">
            <h2 className="text-[17px] font-[550] text-ink">Editions</h2>
            <ul className="mt-3 flex list-none flex-wrap gap-2 p-0">
              {search.data.editions.map((d) => (
                <li key={d}>
                  <Link
                    to={paths.today(d)}
                    className="inline-flex h-8 items-center rounded-full border border-line-strong px-3 text-[13.5px] text-ink-soft no-underline hover:text-ink"
                  >
                    {shortDay(d)}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}
