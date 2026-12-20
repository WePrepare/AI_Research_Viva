/**
 * Screen 4 — Viva home (`LabPicker`, `SessionPlan`; ui §4; spec §4, §7,
 * FR-9.1, FR-9.5).
 *
 * Choosing who you are preparing for and starting a session in two clicks.
 * The lab is the first choice because it changes everything after it: the
 * topic weights, the paper pool and the closing round. The disclaimer is on
 * the page, not in a tooltip, because the module is only honest if students
 * know the questions are modelled, not leaked (spec §3.1 Trap 8, §18.6).
 *
 * States: no resume project (round 1 asks for a description); a profile built
 * on grade-C evidence ("Based on few sources"); a first session (every domain
 * "untested"); a viva in progress ("Continue · 12 min left").
 */

import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { ApiError, Icon } from "@ai/core";

import { useEdition, useLabs, useLiveSessions, usePlan, useQuestionsReady, useStanding, useStartViva } from "../../api";
import { countWord } from "../../lib/format";
import { vivaConflictMessage } from "../../lib/vivaConflict";
import { paths } from "../../lib/paths";
import {
  Chip,
  FIELD,
  Failed,
  Loading,
  PageHead,
  Panel,
  Pill,
  PillLink,
  SampleDataLine,
  SectionHead,
  Segmented,
  TextButton,
  TextLink,
  WithAside,
  pillClass,
} from "../../ui/kit";
import { StandBars } from "../../ui/meters";
import type { Lab, StandRow } from "../../types";

const LAB_KEY = "m09.lab";
const MINUTES_KEY = "m09.minutes";
type Minutes = 15 | 30 | 45;

function read<T>(key: string, ok: (v: string) => boolean, parse: (v: string) => T): T | null {
  try {
    const v = localStorage.getItem(key);
    return v !== null && ok(v) ? parse(v) : null;
  } catch {
    return null;
  }
}

function keep(key: string, value: string): void {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* private mode: this visit only */
  }
}

export function VivaHome() {
  const labs = useLabs();
  if (labs.isPending) return <Loading label="Loading the lab profiles" />;
  if (labs.isError) return <Failed what="The AI research viva can't be loaded." onRetry={() => labs.refetch()} />;
  return <Home labs={labs.data} />;
}

function Home({ labs }: { labs: Lab[] }) {
  const navigate = useNavigate();
  const [labId, setLabId] = useState<string>(
    () => read(LAB_KEY, (v) => labs.some((l) => l.id === v), (v) => v) ?? labs[0]?.id ?? "general",
  );
  const [minutes, setMinutes] = useState<Minutes>(
    () => read(MINUTES_KEY, (v) => ["15", "30", "45"].includes(v), (v) => Number(v) as Minutes) ?? 30,
  );
  const [project, setProject] = useState("");
  const plan = usePlan(labId, minutes);
  const start = useStartViva();
  const live = useLiveSessions();
  const edition = useEdition(null);
  // A server whose bank is not reviewed yet says so before the student plans
  // a session, not after (e2e 2026-12-20, finding 33). Unknown counts as open:
  // the start itself still refuses with the same words.
  const questions = useQuestionsReady();
  const closed = questions.data?.approved === 0;

  useEffect(() => keep(LAB_KEY, labId), [labId]);
  useEffect(() => keep(MINUTES_KEY, String(minutes)), [minutes]);

  const lab = labs.find((l) => l.id === labId);
  const needsProject = plan.data?.rounds.some((r) => r.needs_project) ?? false;
  const todayCount = edition.data?.is_latest ? edition.data.cards.length : 0;

  const begin = () =>
    start.mutate(
      { lab_id: labId, minutes, ...(needsProject && project.trim() ? { project_description: project.trim() } : {}) },
      { onSuccess: ({ id }) => navigate(paths.room(id)) },
    );

  return (
    <div>
      <SampleDataLine />
      <PageHead
        eyebrow="AI research"
        title="AI research viva"
        lead="Practise the interviews AI labs run: your project, the fundamentals, a paper, and what's happening in AI."
        actions={
          <PillLink to={paths.today()} size="sm" icon="sparkles">
            {todayCount ? `Today in AI · ${todayCount} new` : "Today in AI"}
          </PillLink>
        }
      />

      <WithAside asideTop="pt-7" aside={<HomeAside />}>
        {closed && (
          <div role="status" className="mt-7 flex items-start gap-4 border-y border-line py-4">
            <Icon name="clock" size={18} className="mt-0.5 text-brand" />
            <p className="min-w-0 flex-1 text-[15px] text-ink">
              The viva isn't open yet: its questions are still being reviewed.
              <span className="text-ink-soft"> You can look at the labs and the rounds now; Today in AI works already.</span>
            </p>
          </div>
        )}
        {live.data && live.data.length > 0 && (
          <div className="mt-7 flex items-center gap-4 border-y border-line py-4">
            <Icon name="clock" size={18} className="text-brand" />
            <p className="min-w-0 flex-1 text-[15px] text-ink">
              Your viva with {live.data[0]!.lab_name} is still open
              <span className="text-ink-faint"> · {Math.max(1, Math.round(live.data[0]!.seconds_left / 60))} min left</span>
            </p>
            <Link to={paths.room(live.data[0]!.id)} className={pillClass("main", "sm")}>
              Continue · {Math.max(1, Math.round(live.data[0]!.seconds_left / 60))} min left
            </Link>
          </div>
        )}

        <div className="mt-7">
          <SectionHead
            title="Preparing for"
            sub="Topics are weighted to each lab's published research. Their interview questions aren't public, and nothing here claims to know them."
          />
          <LabPicker labs={labs} value={labId} onChange={setLabId} />
        </div>

        <div className="mt-[34px]">
          <SectionHead title="Your session" sub={lab ? `Planned for ${lab.name}` : undefined} />
          <div className="mt-3.5">
            <Segmented<Minutes>
              label="Length"
              value={minutes}
              onChange={setMinutes}
              items={[
                { value: 15, label: "15 min" },
                { value: 30, label: "30 min" },
                { value: 45, label: "45 min" },
              ]}
            />
          </div>
          {plan.isError ? (
            <p className="mt-4 text-[14px] text-ink-soft">The plan for this lab can't be loaded right now.</p>
          ) : !plan.data ? (
            <p className="mt-4 text-[14px] text-ink-faint">Planning the rounds…</p>
          ) : (
            <ol className="mt-3.5 list-none border-t border-line p-0">
              {plan.data.rounds.map((round, i) => (
                <li key={`${round.key}-${i}`} className="grid grid-cols-[36px_minmax(0,1fr)_64px] items-baseline gap-3.5 border-b border-line py-[15px]">
                  <span className="text-[15px] text-brand tabular-nums">{i + 1}</span>
                  <div>
                    <b className="text-[15.5px] font-medium text-ink">{round.title}</b>
                    <p className="mt-0.5 text-[14px] text-ink-soft">{round.detail}</p>
                    {round.needs_project && (
                      <div className="mt-3 max-w-[38rem]">
                        <label htmlFor="project-description" className="sr-only">
                          Your project, in a few lines
                        </label>
                        <textarea
                          id="project-description"
                          rows={3}
                          value={project}
                          onChange={(e) => setProject(e.target.value)}
                          placeholder="What you built, what data it used, and how you checked it works."
                          className={`${FIELD} resize-y py-2.5 leading-[1.55]`}
                        />
                        <TextLink to="/resume" className="mt-2">
                          Add your resume instead
                        </TextLink>
                      </div>
                    )}
                  </div>
                  <span className="text-right text-[14px] text-ink-soft tabular-nums">{round.minutes} min</span>
                </li>
              ))}
            </ol>
          )}
          <div className="mt-6 flex flex-wrap items-center gap-4">
            <Pill variant="main" size="lg" icon="mic" disabled={!plan.data || start.isPending || closed} onClick={begin}>
              {start.isPending ? "Starting…" : `Start the viva · ${minutes} min`}
            </Pill>
            <span className="text-[13.5px] text-ink-faint">
              {closed ? "Opens once its questions are reviewed" : "Voice or typing · notes after every round"}
            </span>
          </div>
          {start.isError && (
            <p role="alert" className="mt-3 text-[14px] text-reported">
              {start.error instanceof ApiError && start.error.status === 409
                ? vivaConflictMessage(start.error.detail)
                : "The viva couldn't be started. Try again later."}
            </p>
          )}
        </div>
      </WithAside>
    </div>
  );
}

/** Single choice, one row per profile, with its public research areas and a link to its own page. */
function LabPicker({ labs, value, onChange }: { labs: Lab[]; value: string; onChange: (id: string) => void }) {
  const chosenIsHidden = !labs.find((l) => l.id === value)?.featured;
  const [all, setAll] = useState(chosenIsHidden);
  const featured = labs.filter((l) => l.featured);
  const more = labs.filter((l) => !l.featured);
  const shown = all ? labs : featured;

  return (
    <>
      <div role="radiogroup" aria-label="Preparing for" className="mt-3.5 border-t border-line">
        {shown.map((lab) => {
          const on = lab.id === value;
          return (
            <label
              key={lab.id}
              className={`grid cursor-pointer grid-cols-[20px_216px_minmax(0,1fr)_124px] items-start gap-4 border-b border-line py-4 pr-3 max-[860px]:grid-cols-[20px_minmax(0,1fr)] ${
                on ? "bg-[linear-gradient(90deg,var(--color-brand-soft),transparent_70%)]" : "hover:bg-surface-sunken/60"
              }`}
            >
              <input type="radio" name="lab" value={lab.id} checked={on} onChange={() => onChange(lab.id)} className="peer sr-only" />
              <span
                aria-hidden
                className={`mt-[3px] h-[18px] w-[18px] rounded-full peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-brand ${
                  on ? "border-[5px] border-brand" : "border-[1.5px] border-ink-faint/75"
                }`}
              />
              <span>
                <b className="block text-[15.5px] font-medium text-ink">{lab.name}</b>
                <small className="text-[12.5px] text-ink-faint">{lab.kind_label}</small>
                {lab.few_sources && (
                  <span className="mt-1 block">
                    <Chip>Based on few sources</Chip>
                  </span>
                )}
              </span>
              <span className="text-[14px] leading-[1.55] text-ink-soft max-[860px]:col-start-2">{lab.areas}</span>
              {lab.link ? (
                <a
                  href={lab.link.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  onClick={(e) => e.stopPropagation()}
                  className="inline-flex items-center gap-1 justify-self-end pt-0.5 text-xs whitespace-nowrap text-ink-faint hover:text-ink-soft hover:underline max-[860px]:col-start-2 max-[860px]:justify-self-start"
                >
                  <Icon name="externalLink" size={14} />
                  {lab.link.label}
                </a>
              ) : (
                <span />
              )}
            </label>
          );
        })}
      </div>
      {more.length > 0 && (
        <TextButton className="mt-3" onClick={() => setAll((a) => !a)} aria-expanded={all}>
          {all
            ? "Fewer"
            : `${countWord(more.length)} more: ${more.map((l) => l.name).join(", ")}`.replace(/^./, (c) => c.toUpperCase())}
        </TextButton>
      )}
    </>
  );
}

function HomeAside() {
  const standing = useStanding();
  const edition = useEdition(null);
  const [allTopics, setAllTopics] = useState(false);

  let rows: StandRow[] = standing.data?.rows ?? [];
  const tested = rows.filter((r) => r.band !== "untested");
  const untested = rows.filter((r) => r.band === "untested");
  if (!allTopics && standing.data && !standing.data.first && untested.length > 0) {
    rows = [
      ...tested,
      { domain: "other", label: `${countWord(untested.length).replace(/^./, (c) => c.toUpperCase())} more topics`, band: "untested", fill: 0 },
    ];
  } else if (!allTopics && standing.data?.first) {
    rows = rows.slice(0, 7);
  }
  const top = (edition.data?.cards ?? []).filter((c) => !c.withdrawn).slice(0, 3);

  return (
    <>
      <Panel title="Where you stand" sub={standing.data?.first ? "Your first viva sets these" : "From your answers so far"}>
        {standing.isPending ? (
          <p className="mt-3 text-[14px] text-ink-faint">Loading…</p>
        ) : standing.isError ? (
          <p className="mt-3 text-[14px] text-ink-faint">Your skill graph can't be reached right now, so every topic starts at the core band.</p>
        ) : (
          <>
            <StandBars rows={rows} />
            {untested.length > 0 && (
              <TextButton className="mt-3" onClick={() => setAllTopics((a) => !a)} aria-expanded={allTopics}>
                {allTopics ? "Fewer topics" : "All twelve topics"}
              </TextButton>
            )}
          </>
        )}
      </Panel>
      {top.length > 0 && (
        <Panel title="Today in AI">
          <ol className="mt-3 list-none border-t border-line p-0">
            {top.map((card) => (
              <li key={card.item_id} className="grid grid-cols-[22px_minmax(0,1fr)] items-baseline gap-2.5 border-b border-line py-[11px] text-[14px] last:border-b-0">
                <span className="text-brand tabular-nums">{card.rank}</span>
                <Link to={paths.today()} className="text-ink no-underline hover:text-brand">
                  {card.headline}
                </Link>
              </li>
            ))}
          </ol>
          <TextLink to={paths.today()} className="mt-2.5">
            {edition.data && edition.data.cards.length === 10 ? "All ten" : "All of today's"}
          </TextLink>
        </Panel>
      )}
    </>
  );
}
