# M09 — AI Research Viva

WePrepare's module for AI research labs and AI roles: a viva over the deep-learning and modern-AI core, how AI labs interview, the student's own AI project, and **Today in AI**, a daily briefing of the ten things in AI worth knowing, each turned into something a student can say in an interview.

The plan is in [plan_in_depth/](plan_in_depth/): start with the TODO, then section 0 of the spec. The frontend's six screens are built in [Frontend/](Frontend/README.md) and run on sample data (`npm run dev:fixtures`) until the backend exists.

## Try it

On Windows, with Node.js 20 or newer and this repo cloned next to the others: double-click **`start.bat`** (or run `start.bat research` for this module only), then open **http://localhost:5209/ai-research/today**. The first run installs the frontend's packages, which takes a minute or two. The control tab, last in the window, closes everything.

Until the backend exists the app runs on sample data, and every page says so. With `Voice_Engine` (M11) checked out next door, `start.bat` starts it too, and the interviewer speaks in its cast voice. Without it you can still answer aloud in Chrome or Edge, which recognise speech themselves; elsewhere, answers are typed.

Elsewhere: `cd Frontend && npm install && npm run dev:fixtures`.

Ports: API 8109, web 5209 ([PORTS.txt](PORTS.txt)).
