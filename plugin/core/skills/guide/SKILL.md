---
name: guide
description: Short overview of what canon does and its commands, with a pointer to the full guide.
disable-model-invocation: true
---

# canon guide

Give the user this overview in chat, in their language, in under 25 lines. Read nothing else.

## What canon does
- **Always on:** at session start canon detects the stack and injects the compact core rules, the rules of that stack (today: web) and the repo's kit if one exists. Detail files are read only when a task touches them. Even when no skill is used, these injected rules apply.
- **Guard hook:** blocks reading secret files (`.env*`, key stores) and asks before destructive git or `rm -rf` commands.
- **Standard module (web):** a typechecked sample module that new screens copy and reviews compare against: `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/versions/<CURRENT>/` (`README.md`, `CONTRACT.md`, `BLOCKLIST.md`, `SLOTS.md`; `CURRENT` names the version).

## Commands
Every stack follows the same pattern: `/canon:<stack>-feature`, `/canon:<stack>-review`, `/canon:<stack>-onboard-project`. Today only `web` has them; `be`, `flutter` and `android` use the core rules and the guard only.

Mark each item **auto** (Claude may pick it by itself) or **manual** (runs only when the user types it):
- `/canon:web-feature <what>` (auto): build a screen or module from the standard, with a file plan first. Not guaranteed to be picked: to be sure, type it.
- `/canon:debug-systematically` (auto): root-cause debugging on errors, failing tests or a fix that did not work. Type it to force it.
- `/canon:web-review` (manual): review the uncommitted changes against the standard (read-only).
- `/canon:web-onboard-project` (manual): scan the repo and create or update its kit, preview first.
- `/canon:feedback [stack] <what went wrong>` (manual): one sanitized block to send to the maintainer; works for every stack and core; the stack can be omitted.
- `/canon:safe-git-commit` (manual): commit only the task's files with a clean message; never push. Canon does not commit unless asked.
- `/canon:guide` (manual): this overview.

## Subagents (Claude may use them on its own)
`canon:code-reviewer`, `canon:verifier`, `canon:security-reviewer` (read-only) and `canon:qa-tester`. To call one, name it in the request, e.g. "use canon:verifier to check this".

## Full guide
https://quocvan1999.github.io/canon/ (Vietnamese; the same order as this overview).
