# M09 AI Research Viva: UI design

Six screens for the module planned in [M09_AI_Research_Viva.md](M09_AI_Research_Viva.md) (Revision 2). This file says what each screen is for, what is on it, which states it has, and the rules behind it. The screens are HTML in [ui_ai_research/](ui_ai_research/), drawn with the shell's own tokens, fonts and icons. The PNGs in [ui_ai_research/screens/](ui_ai_research/screens/) are rendered from that HTML at 1440 px wide and 2x density, in light and dark.

| # | Screen | Route (proposed) | Plan |
|---|---|---|---|
| 1 | Today in AI | `/ai-research/today` | §6.6, FR-9.11 |
| 2 | Talk about it | `/ai-research/today/:item/talk` | §6.7, FR-9.12 |
| 3 | Talk feedback | `/ai-research/today/:item/talk/:attempt` | §6.7, FR-9.9, FR-9.17 |
| 4 | Viva home | `/ai-research` | §4, §7, FR-9.1, FR-9.5 |
| 5 | Viva room | `/ai-research/session/:id` | §7, FR-9.6 |
| 6 | Report | `/ai-research/session/:id/report` | §2.4, FR-9.18 |

To open a screen, double-click its HTML file (no server or build). To render the PNGs again, run `python render.py` in `ui_ai_research/`, or `python render.py 04-viva-home` for one screen. It needs Playwright for Python and Microsoft Edge.

The sample content uses invented organisations (Halden Labs, Kaveri AI, Meridian AI) on purpose. A Today in AI card may only state what its source says (FR-9.9), so a design should not put made-up claims in the mouths of real labs. Screen 4 names real labs, but only with their public research areas and a link to their own pages.

---

## The rules these screens follow

They are the app's dec-10 rules, which come from the website.

1. **Calm.** Nothing moves on its own: no ambient loops, no page transitions, no skeleton shimmer. The only change on screen is something the student did, or the interviewer speaking.
2. **Hairline rows, not card grids.** Lists are rows split by 1 px lines, with a fixed meta column on the left (148 px on lists, 180 px on reports) so titles always start at the same x. Rounded panels (20 px radius) are kept for the aside column only.
3. **One title style.** Every page has an eyebrow (13 px, faint), one `h1` (Albert Sans 36 px, weight 380, −0.02 em), and one lead (17 px, soft ink, at most two lines). Section heads are 17 px, weight 500.
4. **Two faces, two jobs.** Albert Sans for everything the app says. Newsreader (serif) only for words that are spoken: the interviewer's question, "They might ask", the student's 30-second version, and quotes of what the student said. If a line is in Newsreader, someone says it out loud.
5. **Pills for actions.** One filled pill (brand) per view for the main action; outlined pills for the second; ghost text buttons for the rest. Icons are the Core set (`ui_ai_research/assets/icons.js` is copied from Platform_Core `Icon.tsx`), 1.6 px stroke.
6. **Fields have a visible edge.** Inputs use `--field-line`, which is at least 3:1 against the page in both themes.
7. **Sentence case and plain words.** "Talk about it", not "Practice Mode". Buttons say what happens ("Start the viva · 30 min", "Show the interviewer"). No exclamation marks and no praise words; feedback says what was right and why.
8. **Desktop first.** Drawn at 1440, checked at 1280. Phone comes later, per the platform rule.
9. **Honest numbers only.** Counts and minutes, never an overall score. Bands ("solid", "getting there", "not yet", "untested") stand in for percentages, because the evidence behind a percentage is too thin to show.

---

## 1. Today in AI

![Today in AI, light](ui_ai_research/screens/01-today-in-ai-light.png)

Dark: [01-today-in-ai-dark.png](ui_ai_research/screens/01-today-in-ai-dark.png)

**For:** the student who has five minutes before class and an AI interview next week. They should leave with one thing they can say out loud.

**On it**
- Title block: "Today in AI", a one-line lead, the date and reading time. Yesterday and Archive on the right.
- Tabs by kind, each with a count: All, Papers, Lab releases, Open source, India, Policy, Industry. The counts always add up to ten.
- Ten rows. The meta column has the rank, kind, topic and age. The body has the headline (17 px, weight 500) and two or three sentences on what happened, then **They might ask** with one question in Newsreader.
- The open row (one at a time, first by default) adds **Say it in 30 seconds**: a sunken panel with a ready answer in the student's voice, in Newsreader. Under it: **Talk about it · 2 min** (main pill), **Save** (toggle, shows "Saved"), and a link to the source naming where it goes ("Halden Labs blog").
- Aside, top to bottom:
  - **Your talking points:** what they have saved, how many times each was practised, and "Practise all four".
  - **This week:** a seven-day strip of days read.
  - **How these ten were picked:** the funnel counts for today (collected → deduplicated → on-topic → checked → published) and a link to the method.

**States**
- *Before 07:00 IST:* yesterday's ten, labelled "Yesterday's ten. Today's arrive at 7:00".
- *Fewer than ten passed the check:* show the number that passed ("Seven today"). Never pad the list.
- *Withdrawn item (FR-9.15):* the row stays in place, greyed, reading "Withdrawn on 12 Dec: the source was corrected". No question, no talk.
- *Pipeline failed:* yesterday's list with one hairline notice above it. No error page.
- *Expired item (FR-9.4):* shown in the archive with "Dated: from 3 months ago", and never offered as a talking point.

**Why it looks like this.** A news grid makes students scroll and skim; ten ranked rows with one question each make them stop on one. The 30-second version exists because the hardest part of "what's new in AI?" is the first sentence. The funnel is there so a student, or a faculty member, can see that the list is filtered and checked, not scraped.

---

## 2. Talk about it

![Talk about it, light](ui_ai_research/screens/02-talk-about-it-light.png)

Dark: [02-talk-about-it-dark.png](ui_ai_research/screens/02-talk-about-it-dark.png)

**For:** saying one card out loud, to an interviewer, once, inside two minutes.

**On it**
- Back link to Today in AI, then the card's kind and topic, its headline (24 px) and the source.
- The interviewer: initials avatar, name and role, and the opening question in Newsreader at 26 px. The interviewer's name and voice come from the M11 cast, so they match the mock interview.
- The live caption panel: a level meter labelled "You're speaking", a timer ("0:38 of 1:00") with a thin progress line, and the transcript. Words already final are in ink; the words still being heard are in soft ink, with a caret.
- Actions: **Done talking** (main), **Type instead**, **Start again**, and a note: "One follow-up question comes after this".
- Aside: **A strong answer** (the four things the feedback checks, as a checklist) and **The source, in brief**, with "Read the source".

**States**
- *Waiting:* the panel reads "Press the mic or start talking" with the mic button in the panel; no timer yet.
- *Speaking:* as drawn. At 1:00 the timer turns warn and reads "1:00, finish your sentence". At 1:30 the system stops listening.
- *Follow-up:* the question changes to the follow-up and the caption panel clears. The rest of the page stays the same.
- *No microphone or permission denied:* opens in the typed mode, with the field in place of the caption panel. Typing is a full mode, not a fallback.
- *Voice service down (M11):* typed mode with one line: "Voice isn't available right now; typing works the same."

**Why it looks like this.** The checklist sits beside the answer, not after it, so the student knows the four things it is graded on before they speak. Nothing on the page competes with the question and the caption.

---

## 3. Talk feedback

![Talk feedback, light](ui_ai_research/screens/03-talk-feedback-light.png)

Dark: [03-talk-feedback-dark.png](ui_ai_research/screens/03-talk-feedback-dark.png)

**For:** knowing, in ten seconds, whether the answer was good, and what to change.

**On it**
- The `h1` is the verdict in words ("A clear answer, with one claim too far"). The lead says which card it was, how long they spoke, and whether they answered the follow-up.
- Three rows, one per check: **Accuracy**, **Clarity**, **Your view**. Each has a status icon (good or warn), a one-line heading and a sentence of reason.
- When accuracy fails, the row shows **You said** and **The source says** side by side. The phrase that went too far is marked warn; the source's matching phrase is underlined. Both are quotes, so both are in Newsreader.
- **The same answer, one fix:** the student's own answer with only the wrong claim replaced. The replaced words are highlighted. It is their answer, fixed, not a model answer.
- Actions: **Try again** (main), **Saved to talking points**, **Next card**.
- Aside: **This try** (a 0–3 count for each of the three checks, with a note on second tries) and **Counts toward** (the ontology topics this practice adds evidence to, each with +1).

**States**
- *All three good:* the `h1` says what made it good ("Specific, sourced, and your own view"), and the fix block is not shown.
- *Unknown claim (FR-9.17):* if the student cites something the source doesn't cover, the row is neutral grey, "Not in the source: we can't check this", never warn.
- *Too short (under 15 s or under 30 words):* no checks; "Say a little more: at least what it is and why it matters", with Try again.

**Why it looks like this.** One fix, not a list of ten, because the next try should change one thing. The comparison puts the exact words next to each other, so the student sees the gap without being told to read the source.

---

## 4. Viva home

![Viva home, light](ui_ai_research/screens/04-viva-home-light.png)

Dark: [04-viva-home-dark.png](ui_ai_research/screens/04-viva-home-dark.png)

**For:** choosing who you are preparing for and starting a session in two clicks.

**On it**
- Title block. Lead: "Practise the interviews AI labs run: your project, the fundamentals, a paper, and what's happening in AI." A **Today in AI · 10 new** pill on the right.
- **Preparing for:** a single-choice list of lab profiles (FR-9.1). Each row has the lab, its type and city, its public research areas, and a link to its own research page. The selected row has a brand-soft wash. Under the head, the note that matters: "Topics are weighted to each lab's published research. Their interview questions aren't public, and nothing here claims to know them." Profiles past the first six sit behind "4 more: …".
- **Your session:** a 15 / 30 / 45 minute segment, then the planned rounds as numbered rows with minutes (FR-9.5). Round text names the student's own material ("Your resume's 'Indic news summariser'") and the weighting ("Generative models and LLMs first, where IBM's work leans").
- **Start the viva · 30 min** (main pill), with "Voice or typing · notes after every round".
- Aside: **Where you stand** (twelve domains as thin bars with a band word, seven shown, "5 more topics") and **Today in AI** (the top three, with "All ten").

**States**
- *No resume project (M01):* round 1 becomes "A project you describe", with a field for a short description and a link to add a resume.
- *Lab profile with grade C evidence (§4):* a small "Based on few sources" tag after the lab's type.
- *First session:* Where you stand shows every domain as "untested", with one line: "Your first viva sets these".
- *Session in progress:* a "Continue · 12 min left" row above Preparing for.

**Why it looks like this.** The lab is the first choice because it changes everything after it: the topic weights, the paper pool and the closing round. The disclaimer is on the page, not in a tooltip, because the module is only honest if students know the questions are modelled, not leaked.

---

## 5. Viva room

![Viva room, light](ui_ai_research/screens/05-viva-room-light.png)

Dark: [05-viva-room-dark.png](ui_ai_research/screens/05-viva-room-dark.png)

**For:** one question at a time, with somewhere to work. No app chrome: the room takes the whole window.

**On it**
- **Room bar:** module and lab on the left; the round and question ("Fundamentals · question 2 of 5") with one step bar per question in the middle; the time left and **End** on the right.
- **Speaker column (left):** the interviewer and their current turn in Newsreader at 28 px. When a turn has a lead-in, the part that is the actual question is underlined, so a long turn still shows what to answer. At the bottom: the level meter, "Listening", and the live caption of the student.
- **Material pane (right):** tabs **Working**, **Paper**, **Your project** (the `MaterialPane` of §11).
  - *Working:* numbered lines in monospace. Results the system has checked are in brand (FR-9.6: verify, then score). Below, the entry field ("numbers and units are fine") and **Show the interviewer**, with a line saying that `^` and `_` work and that LaTeX is available.
  - *Paper:* the abstract and one figure, for round R.
  - *Your project:* the resume entry and repository files cited in round P.
- **Dock:** mic button, **Type instead**, then **Hint**, **Pause** and **I'm done with this one** (main) on the right.

**States**
- *Interviewer speaking:* the caption area reads the interviewer's words as they are spoken; the mic is muted until they finish (Smart Turn decides the hand-off, as in M06).
- *Hint used:* a hint line appears under the question in soft ink, and the report notes it. One hint per question.
- *Estimate off by more than 2x:* the interviewer asks which step is off, rather than giving the answer.
- *Paused:* the pane dims and one centred line reads "Paused · 18:20 left", with Resume. The timer stops.
- *Connection lost:* the room bar shows "Reconnecting…" in warn; nothing already said is lost.

**Why it looks like this.** Research interviews are spoken *and* worked: the student talks through a derivation while writing it. Side by side means neither hides the other. The working is read with the speech, so a right number said aloud and a wrong one written down is caught.

---

## 6. Report

![Report, light](ui_ai_research/screens/06-report-light.png)

Dark: [06-report-dark.png](ui_ai_research/screens/06-report-dark.png)

**For:** the student, ten minutes after the viva, and their mentor later. It also appears under Your reports.

**On it**
- The `h1` is the finding in one line ("Strong on transformers; post-training is the gap"). The lead gives the lab, length, date, rounds and question count. **Download PDF** on the right.
- Rows, each with the 180 px label column:
  - **Where you stand:** the domains this session touched, as bars with a short note on why ("sized the cache").
  - **What you defended:** good items, each with what they said and why it was right.
  - **What you couldn't defend:** each with the right answer in two sentences and "Read the two-minute explanation".
  - **Your project:** the critique with its evidence span, as file references (Appendix A's evidence rule, FR-9.7).
  - **Current AI:** how the paper and Today in AI rounds went, including any claim that went past its source.
- **The one thing:** a brand-soft box with the single next step, why it's that one, and how close they are.
- Actions: **Practise the two you missed** (main), **Fix the evaluation split**.
- Aside: **The session** (one row per round, with a count or a word, never a score) and **Since your last viva**.

**States**
- *Session ended early:* rounds not reached are listed as "Not reached", and the one thing comes only from what was asked.
- *Scoring still running (M13):* the rows that are ready show; the rest read "Being checked, about a minute". No spinner.
- *Nothing missed:* "What you couldn't defend" is replaced by "Where to push next", with a harder item from their strongest domain.

**Why it looks like this.** A report is read once, top to bottom, so it opens on the finding and ends on one action. The labels on the left let a mentor scan it in seconds.

---

## Components

The names match §11 of the plan.

| Component | Screens | Notes |
|---|---|---|
| `DailyList` | 1 | Ten rows, the 148 px meta column, one open at a time |
| `DailyCard` | 1 | What happened, They might ask, Say it in 30 seconds, actions |
| `TalkingPoints` | 1, 3 | Saved items with practice counts; feeds M06 for AI roles (FR-9.13) |
| `TalkPanel` | 2 | Interviewer turn, live caption, timer; typed mode in the same box |
| `TalkVerdict` | 3 | Three check rows, the said-vs-source comparison, one fix |
| `LabPicker` | 4 | Single-choice rows, research areas, links, evidence tag |
| `SessionPlan` | 4 | Length segment, then the rounds with minutes |
| `StandBars` | 4, 6 | Thin bars with a band word, never a percentage |
| `RoomBar`, `Dock` | 5 | Shared with the M06 room, so the two feel like one product |
| `MaterialPane` | 5 | Working, Paper and Your project tabs |
| `EstimateWorkings` | 5 | Numbered lines; checked results in brand |
| `AIReport` | 6 | Label rows, the one thing, the session aside |

## Tokens and type

Everything is in [ui_ai_research/assets/kit.css](ui_ai_research/assets/kit.css), copied from the shell's `theme.css`. No new colours were added for this module.

- **Ink:** `--ink`, `--ink-soft`, `--ink-faint`. **Surfaces:** `--page`, `--surface`, `--sunken`. **Lines:** `--line` for hairlines, `--field-line` for inputs.
- **Brand:** `--brand`, `--brand-soft` (the selected lab, the one thing), `--brand-line`.
- **Status:** `--good`, `--warn`. A warn colour is used for one thing that needs fixing, never for decoration.
- **Highlights:** `--said` marks the words changed in the fix. `.flag` (a warn-soft wash with a warn underline) marks a claim that went too far.
- **Type:**
  - Albert Sans: 36 / 380 for `h1`, 24 / 400 for sub-page titles, 17 / 500 for headings, 15–15.5 for body, 13–13.5 for meta.
  - Newsreader: 18–28 for spoken words.
  - A monospace face for working and file paths.
- **Space:** main padding 44 / 56 px, rows 24–28 px, aside 320 px with a 56 px gap.

## Accessibility

- Every card is real text in the DOM: no text inside images, no canvas.
- The page works without voice: typing is a full mode on screens 2 and 5.
- Links name where they go ("Halden Labs blog", "Their research"), not "click here".
- Status is never colour alone: each good or warn row has an icon and a word.
- Contrast is AA for body text in both themes. Fields have a 3:1 edge.
- The room has keyboard shortcuts: Space for the mic, Enter to show the working, and Ctrl+Enter for "I'm done with this one". They are listed under Help.

## Not drawn yet

- The archive and search (FR-9.11), the Rovix morning notification (FR-9.14), and the takedown admin view (FR-9.15).
- The Today card on the platform's Today page: one row, the day's top item, with "Ten more in AI research".
- Phone layouts.
