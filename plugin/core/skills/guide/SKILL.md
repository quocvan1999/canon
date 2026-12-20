---
name: guide
description: Short overview of what canon does and its commands, with a pointer to the full guide.
disable-model-invocation: true
---

# canon guide

Give the user this overview in chat, in their language, in under 25 lines. Read nothing else.

## What canon does
- **Always on:** at session start canon detects the stack and injects the compact core rules, the working lanes, the stack's rules (today: web, be), the repo's kit and your saved lessons. Detail files are read only when a task needs them.
- **Check hook (web, be):** when Claude finishes, the standard-module checks run on the modules it edited; findings are sent back once.
- **Guard hook:** blocks reading secret files (`.env*`, key stores); asks before any push, publish, deploy, database write, destructive git or `rm -rf`.
- **Flow:** you talk to Claude; it analyzes and asks, then shows the plan and a checklist (your one OK), `canon:builder` writes (Haiku, in parallel per module), a verify script runs lint, typecheck and tests, failures go back to the builder, `canon:code-reviewer` reviews, and Claude reports each checklist line. Small changes skip the flow; risky ones use Sonnet builders and a security review; long logs go to `canon:scout`.
- **Lessons:** a correction that holds for other projects is saved on this machine and loaded in later sessions.

## Commands
Mark each item **auto** (Claude may pick it by itself) or **manual** (runs only when the user types it):
- `/canon:feature <what>` (auto): build from the stack's standard, with a file plan first. To be sure it is used, type it.
- `/canon:debug-systematically` (auto): root-cause debugging for errors, failing tests or a fix that did not work.
- `/canon:assistant <what>` (auto): the AI assistant of a .NET backend (tools, library, chat failures).
- `/canon:test [what] [doc]` (auto): test a running web screen, API or iOS/Android app against its docs; asks for what is missing, cases approved first.
- `/canon:review` (manual): review the uncommitted changes (read-only).
- `/canon:onboard` (manual): create or update the repo's kit, preview first.
- `/canon:kit [list|export|import|lessons|forget|docs]` (manual): local kits and lessons; moving to a new machine; `docs <path>` sets where plans, cases, reports and prompts are saved (`docs off` to stop).
- `/canon:feedback [stack] <what went wrong>` (manual): sanitized block; filed as a GitHub Issue only after you approve.
- `/canon:usage [--all] [--days N]` (manual): tokens, cost and a canon effect report you can send back to improve the plugin.
- `/canon:codex <what>|review|test <what>|test review` (manual): write a prompt for Codex to do the work or run the test cases, then review its result.
- `/canon:panel [open|close]` (manual): live panel; it opens with every session.
- `/canon:safe-git-commit` (manual): commit only the task's files; never push.
- `/canon:guide` (manual): this overview.

Only `web` and `be` have a standard so far; `flutter` and `android` use the core rules and the guard.

## Subagents
`canon:builder`, `canon:scout` (cheap search and log reading), `canon:code-reviewer` (review and real checks), `canon:security-reviewer`, `canon:qa-tester`. To call one, name it in the request.

## Full guide
https://quocvan1999.github.io/canon/ (Vietnamese: first run, daily work, checking results).
