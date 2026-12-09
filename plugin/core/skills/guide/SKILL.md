---
name: guide
description: Short overview of what canon does and its commands, with a pointer to the full guide.
disable-model-invocation: true
---

# canon guide

Give the user this overview in chat, in their language, in under 25 lines. Read nothing else.

## What canon does
- **Always on:** a compact core rule set plus the rules of the stack it detects (today: web) are injected at session start, together with the repo's kit if one exists. Detail files are read only when a task touches them.
- **Guard hook:** blocks reading secret files (`.env*`, key stores) and asks before destructive git or `rm -rf` commands.
- **Subagents:** `canon:code-reviewer`, `canon:verifier`, `canon:security-reviewer`, `canon:qa-tester`. Claude uses them on its own; the first three are read-only.
- **Standard module (web):** a typechecked sample module that new screens copy and reviews compare against. Docs inside the plugin: `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/versions/<CURRENT>/` (`README.md`, `CONTRACT.md`, `BLOCKLIST.md`, `SLOTS.md`; `CURRENT` names the version).

## Commands
- `/canon:web-feature <what>`: build a screen or module from the standard, with a file plan first.
- `/canon:web-review`: review the uncommitted changes against the standard (read-only).
- `/canon:web-onboard-project`: scan the repo and create its kit (slot map, register files, commands, deviations).
- `/canon:feedback`: turn a correction into one sanitized block to send to the maintainer.
- `/canon:debug-systematically`: root-cause debugging workflow.
- `/canon:safe-git-commit`: stage and commit only the task's changes.
- `/canon:guide`: this overview.

## Stacks
Only `web` has rules, skills and a standard module today. For `be`, `flutter` and `android` the core rules and the guard apply; knowledge for those stacks is built on the developer side and onboarding is not available yet.

## Full guide
https://quocvan1999.github.io/canon/
