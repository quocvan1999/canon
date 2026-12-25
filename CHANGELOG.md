# Changelog

## 3.3.0 — 2026-12-25
- `/canon:check review <base>` reviews a whole branch against its base; a wrong behaviour now comes with how to reproduce it and how to verify the fix.
- .NET standard module 1.3.0: the check script also catches blocking async calls, swallowed exceptions, SQL built from strings, `SELECT *` and unsafe data-fix scripts, with fewer false alarms.
- .NET assistant: an internal timeout or malformed arguments no longer break the chat turn; new rules for runtime config, prompts and background work.
- .NET rules added for data filters, joins, workflow, uploads, one-off data fixes and handover; a new endpoint in an older repository-style module keeps that style unless the kit says otherwise.

## 3.2.0 — 2026-12-22
- The docs folder now keeps files only for /canon:check test and Codex work, under <repo>/<test|codex>/<yyyy>/<mm>/<yyyy-mm-dd>/<HHmm>_<task>/; other plans and notes stay in chat.
- Outside /canon:check test, the assistant test keeps no cases or reports when a docs folder is set.

## 3.1.0 — 2026-12-22
- New Flutter (GetX) pack: rules, standard CRUD module with check and scaffold scripts, feature, review and onboard flows.
- Fixed the kit script path shown at session start when no docs folder is set.

## 3.0.0 — 2026-12-21
- Commands regrouped from 12 to 8: feature (any stack, includes the assistant), check (review, test, debug), commit, setup (onboard, kit, codex), report (usage, feedback), codex, guide, panel.
- Add /codex to a request to run the work in Codex in the background (jobs, tokens and quota tracked; falls back to builders when Codex is missing, signed out or near its limit). /canon:report usage shows Codex quota.
- Deep test with /codex: API runner plus Codex judging and root-cause search; evidence required for every case.
- New Stop hook asks for a code review when risky files (SQL, permissions, auth, migrations) were edited without one; guard now catches secret paths hidden in shell variables.
- New rules: no secrets in tracked files, no git writes by agents, ask once for a branch name.
- UI test with /codex: Codex writes the cases, canon runs them in headless Chrome and keeps a screenshot, the visible text and failed requests for each case; `/canon:setup ui` installs the runner.

## 2.10.1 — 2026-12-21
- /canon:codex test now has Codex drive the web UI in its own browser, visible to you, instead of calling the API

## 2.10.0 — 2026-12-20
- Working files (plans, cases, reports, prompts) are saved to a user-set docs dir: /canon:kit docs <path>
- The codex, test and assistant test flows save their files there instead of the repo or /tmp

## 2.9.0 — 2026-12-20
- `/canon:codex test <what>` prepares approved test cases as a prompt for the Codex app; `/canon:codex test review` checks its report and finds the cause of failures.
- User guide: how to use the test, Codex and assistant commands, and how a feature is built step by step.

## 2.8.0 — 2026-12-20
- New /canon:test skill: tests a running web screen, API, iOS or Android app against its docs; asks for what is missing, waits for case approval and reports pass/fail.

## 2.7.0 — 2026-12-19
- Web UI test step in the flow: after the checks pass, the checklist is run in the browser, failures are fixed and each case is reported.
- /canon:assistant can test an assistant's answer quality with a fixed question set and a runner script, with a report after every run.

## 2.6.0 — 2026-12-19
- New `be` stack for .NET APIs: stored-procedure-first standard, sample module, CRUD scaffold and checks.
- New `/canon:assistant` command for a .NET AI assistant: rules, sample tool and checks.
- `verify` can run `dotnet build` and `dotnet test`.

## 2.5.0 — 2026-12-18
- New /canon:codex skill: writes a self-contained prompt for Codex from the plan agreed in chat, then reviews Codex's uncommitted result against the same checklist and writes a fix prompt if needed.
- Working lanes: no file is changed and no builder starts until the user gives a go-ahead; questions and ideas are discussion first.

## 2.4.0 — 2026-12-18
- Role-based flow: Claude analyzes and plans with you, then builders write, a verify script runs lint, typecheck and tests, a reviewer checks, and each checklist line is reported.
- New verify script runs the repo's own check commands and returns only the failing lines; it is allowed without a prompt and refuses anything but known project tools.
- Independent modules are written by parallel builders; Claude registers the shared files itself.
- Panel: light cream and brown theme, cow avatars for main and sub agents, model badges, token counts, duration bars, a background section and warnings for slow or repeated agents.
- /canon:usage adds REVIEW_SKIPPED and VERIFY_UNUSED signals; bench records tools and agents and adds a seeded-fix task.

## 2.3.4 — 2026-12-17
- Panel: the main session has its own row showing what it is doing; sub agents are marked as such.
- Panel: a slash command shows its name instead of "Waiting for a prompt".

## 2.3.3 — 2026-12-17
- Panel: never scrolls; it is exactly the pane's height, with the frame color to the last row.

## 2.3.2 — 2026-12-17
- Panel: line icons, a two-column session block and a separate guard, checks and lessons block.
- Panel: the frame fills the pane better, with square outer corners.
- Panel: the cow fades over when its state changes.

## 2.3.1 — 2026-12-17
- Panel: a missing or old quota fills in when another session has a newer reading.
- Panel: edited files, reviews and canon skills are read back from a resumed session.

## 2.3.0 — 2026-12-17
- /canon:panel redesigned: opens with every session and fits the pane, with a dairy cow that shows the working state.
- The panel follows each agent (model, task, current call, time) and the running tool call.
- It shows 5h and 7d quota, context use, and the rules, skills and reviews canon applied in the session.
- Turn and canon counters survive a restart; a quota read in an earlier session is marked with ~.

## 2.2.0 — 2026-12-17
- New /canon:panel: a live panel for canon in the session.
- Code review runs on Haiku and is now required after a risky change; it opens every changed file and checks each requirement.
- All agents have a fixed model; the builder reports real command output.

## 2.1.2 — 2026-12-17
- web: table layout must match the standard sample; compare the table files before reporting done

## 2.1.1 — 2026-12-16
- New logo: guide page, README and plugin listing icon.

## 2.1.0 — 2026-12-13
- New `canon:scout` agent (Haiku) for broad searches and long build or test logs.
- `canon:builder` now runs on Haiku, retries on Sonnet, and never writes risky changes on Haiku.
- Lanes: security and code review on Opus for risky changes; accept worker output only after checks and a diff read.
- `/canon:usage` adds a canon effect report you can send back to improve the plugin.
- Shorter user guide: first run, daily work, checking results.

## 2.0.0 — 2026-12-13
- Stacks moved to packs/; commands web-feature, web-review, web-onboard-project are now feature, review, onboard. Agent verifier merged into code-reviewer.
- New: builder agent and working lanes, /canon:kit (export/import, lessons), /canon:usage, automatic module checks, local lessons.
- Standard module 1.2.0: check_module.py and scaffold.py (CRUD module from a short spec, adapted to the repo by scaffold.json in the kit).
- Guard: asks before push, publish, deploy and database writes; sees nested shell commands and more secret reads; no longer blocks catch-all search globs.
- Web stack is detected only when package.json has react-dom.

## 1.0.1 — 2026-12-09
- Guide skill lists every skill and subagent with auto/manual marks and matches the published guide

## 1.0.0 — 2026-12-09
- First release: core rules, secret-file and destructive-command guard, session-start context injection, kit matching.
- Subagents `code-reviewer`, `verifier`, `security-reviewer`, `qa-tester`.
- Web stack: compact and detail rules, standard module 1.1.1 (sample `products`, CONTRACT, BLOCKLIST, SLOTS), skills `web-feature`, `web-review`, `web-onboard-project`.
- Skills `feedback`, `guide`, `debug-systematically`, `safe-git-commit`.
- Backend, Flutter and Android: placeholders only; session start reports "no rules yet".
