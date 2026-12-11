/**
 * Screen 3 — Talk feedback (`TalkVerdict`; ui §3; spec §6.7, FR-9.9, FR-9.17).
 *
 * Knowing, in ten seconds, whether the answer was good and what to change.
 * One fix, not a list of ten, because the next try should change one thing;
 * the comparison puts the exact words side by side, so the gap is seen
 * without being told to read the source.
 *
 * States: scoring still running (one line, no spinner); too short (no checks,
 * "say a little more"); all three good (the h1 says what made it good and
 * there is no fix); a claim the source doesn't cover is "not in the source",
 * neutral grey, never warn (FR-9.17).
 */

import { useNavigate, useParams, useSearchParams } from "react-router-dom";

import { Icon, type IconName } from "@ai/core";

import { useEdition, useSavePoint, useTalkFeedback, useTalkingPoints } from "../../api";
import { countWord, plural } from "../../lib/format";
import { paths } from "../../lib/paths";
import { BackLink, Chip, Failed, Loading, PageHead, Panel, PanelList, PanelRow, Pill, SampleDataLine, Small, WithAside } from "../../ui/kit";
import type { CheckKey, Segment, TalkCheck, TalkFeedback } from "../../types";

const CHECK_LABEL: Record<CheckKey, string> = { accuracy: "Accuracy", clarity: "Clarity", view: "Your view" };

export function FeedbackPage() {
  const { attemptId = "" } = useParams();
  const [params] = useSearchParams();
  const feedback = useTalkFeedback(attemptId);

  if (feedback.isPending) return <Loading label="Opening your feedback" />;
  if (feedback.isError) return <Failed what="This feedback can't be loaded." onRetry={() => feedback.refetch()} />;
  return <Verdict feedback={feedback.data} from={params.get("from")} />;
}

function Verdict({ feedback, from }: { feedback: TalkFeedback; from: string | null }) {
  const navigate = useNavigate();
  const next = useNextCard(feedback.item_id, from);
  const save = useSavePoint();
  const saved = save.isPending ? !!save.variables?.save : feedback.saved;

  const tryAgain = () => navigate(paths.talk(feedback.item_id, from === "points" ? "points" : null));

  if (feedback.status === "scoring") {
    return (
      <div>
        <SampleDataLine />
        <div className="mb-[18px]">
          <BackLink to={paths.today()}>Today in AI</BackLink>
        </div>
        <PageHead eyebrow="Talk about it" title="Being checked" lead={`${feedback.headline} · your answer is being checked against the source, which takes about a minute.`} />
      </div>
    );
  }

  const spoke = feedback.duration_s > 0 ? `you spoke for ${plural(feedback.duration_s, "second")}` : "you typed your answer";
  const lead = feedback.too_short
    ? "Say a little more: at least what it is and why it matters. There is nothing to check in an answer this short."
    : `${feedback.headline} · ${spoke}${feedback.answered_follow_up ? " and answered the follow-up" : ""}.`;

  return (
    <div>
      <SampleDataLine />
      <div className="mb-[18px]">
        <BackLink to={paths.today()}>Today in AI</BackLink>
      </div>
      <PageHead eyebrow="Talk about it" title={feedback.verdict} lead={lead} />

      <WithAside
        aside={
          feedback.too_short ? null : (
            <>
              {feedback.score && (
                <Panel title="This try">
                  <div className="mt-3.5 grid grid-cols-3 overflow-hidden rounded-[14px] border border-line">
                    {(["accuracy", "clarity", "view"] as CheckKey[]).map((key, i) => (
                      <div key={key} className={`bg-surface px-3.5 pt-3.5 pb-3 ${i > 0 ? "border-l border-line" : ""}`}>
                        <b className="block text-[22px] font-[380] tracking-[-0.02em] text-ink">{feedback.score![key]} of 3</b>
                        <span className="text-[12.5px] text-ink-faint">{CHECK_LABEL[key]}</span>
                      </div>
                    ))}
                  </div>
                  <p className="mt-3 text-xs text-ink-faint">
                    {feedback.attempt_no === 1
                      ? "First try on this card. Your second try usually scores higher: say it again while it's fresh."
                      : `Try ${countWord(feedback.attempt_no)} on this card.`}
                  </p>
                </Panel>
              )}
              {feedback.counts_toward.length > 0 && (
                <Panel title="Counts toward">
                  <PanelList>
                    {feedback.counts_toward.map((c) => (
                      <PanelRow key={c.topic} side={<Chip tone="brand">+1</Chip>}>
                        {c.topic}
                        <Small>{c.detail}</Small>
                      </PanelRow>
                    ))}
                  </PanelList>
                </Panel>
              )}
            </>
          )
        }
      >
        {!feedback.too_short && (
          <div className="mt-2.5">
            {feedback.checks.map((check) => (
              <CheckRow key={check.key} check={check} />
            ))}
          </div>
        )}

        {feedback.fixed && (
          <div className="mt-[26px] rounded-2xl border border-line bg-surface-sunken px-6 pt-5 pb-[22px]">
            <span className="flex items-center gap-2 text-xs text-ink-faint">
              <Icon name="mic" size={14} />
              The same answer, one fix
            </span>
            <p className="mt-2 font-voice text-[18px] leading-[1.6] text-ink">
              “<Segments parts={feedback.fixed} />”
            </p>
          </div>
        )}

        <div className="mt-7 flex flex-wrap items-center gap-2.5">
          <Pill variant="main" icon="refresh" onClick={tryAgain}>
            Try again
          </Pill>
          {!feedback.too_short && (
            <Pill
              variant="line"
              icon="star"
              aria-pressed={saved}
              onClick={() => save.mutate({ itemId: feedback.item_id, save: !saved })}
              className={saved ? "[&>svg]:fill-current [&>svg]:text-brand" : ""}
            >
              {saved ? "Saved to talking points" : "Save to talking points"}
            </Pill>
          )}
          {next && (
            <Pill variant="ghost" iconAfter="arrowRight" onClick={() => navigate(next)}>
              Next card
            </Pill>
          )}
        </div>
      </WithAside>
    </div>
  );
}

const STATUS_ICON: Record<TalkCheck["status"], { icon: IconName; className: string; word: string }> = {
  good: { icon: "checkCircle", className: "text-confirmed", word: "Good" },
  warn: { icon: "alert", className: "text-reported", word: "To fix" },
  unverified: { icon: "info", className: "text-ink-faint", word: "Not checked" },
};

function CheckRow({ check }: { check: TalkCheck }) {
  const status = STATUS_ICON[check.status];
  return (
    <div className="grid grid-cols-[148px_minmax(0,1fr)] gap-x-7 gap-y-1 border-b border-line py-6 max-[700px]:grid-cols-1">
      <span className="pt-0.5 text-[15px] text-brand">{CHECK_LABEL[check.key]}</span>
      <div className="min-w-0">
        <h3 className={`flex items-center gap-2.5 text-[19px] font-[450] tracking-[-0.012em] ${check.status === "unverified" ? "text-ink-soft" : "text-ink"}`}>
          <Icon name={status.icon} size={20} className={status.className} title={status.word} />
          {check.heading}
        </h3>
        <p className="mt-1.5 max-w-[44rem] text-ink-soft">{check.reason}</p>
        {check.compare && (
          <div className="mt-4 grid overflow-hidden rounded-[14px] border border-line bg-surface sm:grid-cols-2">
            <div className="px-[18px] py-4">
              <span className="text-[12.5px] text-ink-faint">You said</span>
              <p className="mt-1.5 font-voice text-[17px] leading-[1.5] text-ink">
                “<Segments parts={check.compare.said} />”
              </p>
            </div>
            <div className="border-line px-[18px] py-4 max-sm:border-t sm:border-l">
              <span className="text-[12.5px] text-ink-faint">The source says</span>
              <p className="mt-1.5 font-voice text-[17px] leading-[1.5] text-ink">
                “<Segments parts={check.compare.source} />”
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/** Quoted words with their marks: flag (went too far), match (the source's words), said (the fix). */
function Segments({ parts }: { parts: Segment[] }) {
  return (
    <>
      {parts.map((part, i) =>
        part.mark === "flag" ? (
          <mark key={i} className="rounded-[2px] bg-reported-soft px-[0.15em] text-inherit shadow-[inset_0_-2px_0_var(--color-reported-line)]">
            {part.text}
          </mark>
        ) : part.mark === "match" ? (
          <span key={i} className="shadow-[inset_0_-2px_0_var(--color-brand-line)]">
            {part.text}
          </span>
        ) : part.mark === "said" ? (
          <mark key={i} className="said">
            {part.text}
          </mark>
        ) : (
          <span key={i}>{part.text}</span>
        ),
      )}
    </>
  );
}

/** Next card: the next saved point when practising them, else the next card of today's ten. */
function useNextCard(itemId: string, from: string | null): string | null {
  const points = useTalkingPoints();
  const edition = useEdition(null);
  if (from === "points") {
    const rest = (points.data ?? []).filter((p) => !p.withdrawn && p.item_id !== itemId);
    const pick = rest.find((p) => p.practised === 0) ?? rest[0];
    return pick ? paths.talk(pick.item_id, "points") : null;
  }
  const cards = (edition.data?.cards ?? []).filter((c) => !c.withdrawn && c.why !== null && !c.dated);
  const at = cards.findIndex((c) => c.item_id === itemId);
  const pick = at >= 0 ? cards[at + 1] : cards[0];
  return pick ? paths.talk(pick.item_id) : null;
}
