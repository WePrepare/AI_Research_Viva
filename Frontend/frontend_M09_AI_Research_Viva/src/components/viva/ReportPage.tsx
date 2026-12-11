/**
 * Screen 6 — the report (`AIReport`; ui §6; spec §2.4, FR-9.18).
 *
 * For the student ten minutes after the viva, and their mentor later. A report
 * is read once, top to bottom, so it opens on the finding and ends on one
 * action; the 180 px labels let a mentor scan it in seconds. Counts and words,
 * never an overall score (rule 9).
 *
 * States: rows still being checked by M13 say so, and fill in as they are
 * ready (no spinner); a session ended early lists the rounds it didn't reach;
 * "Where to push next" replaces "What you couldn't defend" when nothing was
 * missed (the server sends that section in its place).
 */

import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import { Icon, type IconName } from "@ai/core";

import { useReport } from "../../api";
import { Chip, Failed, Loading, PageHead, Panel, PanelList, PanelRow, Pill, Rich, SampleDataLine, Small, TextButton, WithAside, pillClass } from "../../ui/kit";
import { StandBars } from "../../ui/meters";
import type { ItemMark, Report, ReportItem, ReportSection } from "../../types";

export function ReportPage() {
  const { sessionId = "" } = useParams();
  const report = useReport(sessionId);
  if (report.isPending) return <Loading label="Opening your notes" />;
  if (report.isError) return <Failed what="These notes can't be loaded." onRetry={() => report.refetch()} />;
  return <AIReport report={report.data} />;
}

function AIReport({ report }: { report: Report }) {
  return (
    <div>
      <SampleDataLine />
      <PageHead
        eyebrow="AI research viva · notes"
        title={report.finding}
        lead={report.lead}
        actions={
          report.pdf_url ? (
            <a href={report.pdf_url} className={pillClass("line", "sm")}>
              <Icon name="document" size={16} />
              Download PDF
            </a>
          ) : (
            // No PDF from the server yet: the browser's own "Save as PDF".
            <Pill variant="line" size="sm" icon="document" onClick={() => window.print()}>
              Download PDF
            </Pill>
          )
        }
      />

      <WithAside
        aside={
          <>
            <Panel title="The session">
              <PanelList>
                {report.rounds.map((round) => (
                  <PanelRow key={round.title} side={<Chip tone={round.tone}>{round.chip}</Chip>}>
                    {round.title}
                    <Small>{round.detail}</Small>
                  </PanelRow>
                ))}
              </PanelList>
            </Panel>
            {report.since_last && (
              <Panel title="Since your last viva">
                <p className="mt-2 text-[14px] leading-[1.55] text-ink-soft">{report.since_last}</p>
              </Panel>
            )}
          </>
        }
      >
        {report.ended_early && (
          <p className="mt-6 flex items-center gap-2 text-[14px] text-ink-soft">
            <Icon name="info" size={16} />
            You ended early, so these notes cover only what was asked.
          </p>
        )}
        {report.sections.map((section) => (
          <Section key={section.key} section={section} />
        ))}

        {report.one_thing && (
          <div className="mt-8 grid gap-8 rounded-[20px] border border-brand-line bg-brand-soft px-[30px] pt-[26px] pb-7 min-[800px]:grid-cols-[180px_minmax(0,1fr)]">
            <span className="text-[15px] text-brand">The one thing</span>
            <div>
              <p className="text-[20px] leading-[1.5] font-normal tracking-[-0.012em] text-pretty text-ink">{report.one_thing.step}</p>
              <p className="mt-2.5 text-[14.5px] leading-[1.6] text-ink-soft">{report.one_thing.why}</p>
            </div>
          </div>
        )}

        {report.actions.length > 0 && (
          <div className="mt-7 flex flex-wrap gap-2.5">
            {report.actions.map((a) => (
              <Link key={a.label} to={a.to} className={pillClass(a.main ? "main" : "line", "md")}>
                {a.main && <Icon name="refresh" size={16} />}
                {a.label}
              </Link>
            ))}
          </div>
        )}
      </WithAside>
    </div>
  );
}

function Section({ section }: { section: ReportSection }) {
  return (
    <div className="grid gap-x-8 gap-y-1.5 border-b border-line py-7 min-[800px]:grid-cols-[180px_minmax(0,1fr)]">
      <span className="pt-0.5 text-[15px] text-brand">{section.label}</span>
      {!section.ready ? (
        <p role="status" className="text-[14.5px] text-ink-faint">
          Being checked, about a minute.
        </p>
      ) : section.bars ? (
        <div className="-mt-3">
          <StandBars rows={section.bars} notes wide />
        </div>
      ) : (
        <div className="grid gap-3.5">
          {section.items.map((item) => (
            <Item key={item.title} item={item} />
          ))}
        </div>
      )}
    </div>
  );
}

const MARK: Record<ItemMark, { icon: IconName; className: string; word: string }> = {
  good: { icon: "checkCircle", className: "text-confirmed", word: "Defended" },
  warn: { icon: "alert", className: "text-reported", word: "To fix" },
  miss: { icon: "info", className: "text-ink-faint", word: "Not yet" },
  recorded: { icon: "info", className: "text-ink-faint", word: "Recorded" },
};

function Item({ item }: { item: ReportItem }) {
  const [open, setOpen] = useState(false);
  const mark = MARK[item.mark];
  return (
    <div className="grid grid-cols-[22px_minmax(0,1fr)] gap-2.5">
      <Icon name={mark.icon} size={20} className={`mt-0.5 ${mark.className}`} title={mark.word} />
      <div>
        <b className="block font-medium text-ink">
          <Rich text={item.title} />
        </b>
        <p className="mt-0.5 text-[14.5px] text-ink-soft">
          <Rich text={item.body} />
        </p>
        {item.explain && (
          <>
            <TextButton className="mt-1.5 text-[13.5px]" aria-expanded={open} onClick={() => setOpen((o) => !o)}>
              {open ? "Close the explanation" : item.explain.label}
            </TextButton>
            {open && (
              <p className="mt-2.5 max-w-[44rem] rounded-[14px] border border-line bg-surface-sunken px-5 py-4 text-[14.5px] leading-[1.65] text-ink">
                {item.explain.text}
              </p>
            )}
          </>
        )}
      </div>
    </div>
  );
}
