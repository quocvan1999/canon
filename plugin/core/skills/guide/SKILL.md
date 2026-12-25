---
name: guide
description: Short overview of what canon does and its commands, with a pointer to the full guide.
disable-model-invocation: true
---

# canon guide

Give the user this overview in chat, in their language, in under 25 lines. Read nothing else.

## What canon does
- **Always on:** at session start canon detects the stack and injects the compact core rules, the working lanes, the stack's rules (today: web, be, flutter), the repo's kit and your saved lessons. Detail files are read only when a task needs them.
- **Check hook (web, be, flutter):** when Claude finishes, the standard-module checks run on the modules it edited; findings are sent back once.
- **Guard hook:** blocks reading secret files (`.env*`, key stores); asks before any push, publish, deploy, database write, destructive git or `rm -rf`.
- **Flow:** you talk to Claude; it analyzes and asks, then shows the plan and a checklist (your one OK), `canon:builder` writes (Haiku, in parallel per module), a verify script runs lint, typecheck and tests, failures go back to the builder, `canon:code-reviewer` reviews, and Claude reports each checklist line. Small changes skip the flow; risky ones use Sonnet builders and a security review; long logs go to `canon:scout`.
- **Lessons:** a correction that holds for other projects is saved on this machine and loaded in later sessions.

## Commands
Eight commands; the work type picks one. **auto** = Claude may pick it itself, **manual** = runs only when typed:
- `/canon:feature <what>` (auto): build in any stack (detected), from its standard, file plan first; also the AI assistant of a .NET backend.
- `/canon:check [review [base] | test <what> [doc] | debug <what>]` (auto): review the uncommitted changes, or a branch against its base (read-only), test a running web screen, API or mobile app against its docs, or find the root cause of an error.
- `/canon:commit` (manual): commit only the task's files; never push.
- `/canon:setup [onboard | kit | codex | ui]` (manual): create the repo's kit; list, export, import kits and lessons, set the docs dir (`kit docs <path>`); check Codex; install the UI test runner.
- `/canon:report [usage | feedback]` (manual): tokens, cost and Codex quota with a report to send back; or a sanitized feedback block, filed as a GitHub Issue only after you approve.
- `/canon:codex [what | status | jobs | report | review]` (manual): run a task in Codex in the background and review it.
- `/canon:panel [open|close]` (manual): live panel; it opens with every session.
- `/canon:guide` (manual): this overview.

## Codex (optional)
Add `/codex` to any request (`build the products module /codex`, `/canon:check test the assistant /codex`) and canon gives the work to Codex in the background, reviews the result from `git diff` and reports Codex tokens and quota. Without `/codex` nothing changes. Not installed, not signed in or near its quota limit: canon says so and works as usual. Sign in yourself with `codex login`; `/canon:setup codex` checks it.

`web`, `be` and `flutter` have a standard; `android` uses the core rules and the guard.

## Subagents
`canon:builder`, `canon:scout` (cheap search and log reading), `canon:code-reviewer` (review and real checks), `canon:security-reviewer`, `canon:qa-tester`. To call one, name it in the request.

## Full guide
https://quocvan1999.github.io/canon/ (Vietnamese: first run, daily work, checking results).
