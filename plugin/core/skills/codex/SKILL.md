---
name: codex
description: Run a task with Codex as a background worker and review its result, or show Codex jobs and quota. Same as putting `/codex` in a request; `test` goes to /canon:check test.
disable-model-invocation: true
argument-hint: "[what to build | status | jobs | report | review | prompt <what>] (empty = the plan agreed in chat)"
allowed-tools: Read, Grep, Glob, Bash(python3 *codex.py*), Bash(git status *), Bash(git diff *), Bash(git ls-files *), Bash(git rev-parse *), Write, Edit, Bash(python3 *verify *), Bash(python3 *check_module.py *)
---

# canon codex

Input: $ARGUMENTS

Codex works in the user's repo and does not have canon. Never stage, commit or push, never sign in for the user. Files you write go in the docs dir `codex` task folder (core rule; naming: `${CLAUDE_PLUGIN_ROOT}/core/rules/core-detail.md`, Docs dir), never in source; no docs dir path → `<scratch folder>/canon-codex`. No secrets, tokens or `.env` values in any file.

Tool: `python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/codex/codex.py" [--task <task folder>] <status|start|wait|jobs|report>`. Pass `--task` on every `start`, `wait` and `jobs`. It runs `codex exec` detached with the canon limits added, keeps a job log, and reads quota from Codex's own session files.

- `status`, `jobs`, `report`: run it and show the output.
- `test ...`: tell the user to use `/canon:check test ... /codex`.

## Run a task (default; empty input = the plan and checklist agreed in this chat, do not re-ask)
1. `status`. Not ready → say why in one line and offer `canon:builder` instead; stop there.
2. Find the stack's `rules.md` (`${CLAUDE_PLUGIN_ROOT}/packs/<stack>/`), the kit and 1-2 sibling paths from the context header and a file listing; do not read them for the brief, Codex does. Write the checklist, one checkable line per requirement.
3. Brief file `<task folder>/codex-<job>.md`, English: Goal; Files (the minimum list; any other file: stop and report); Sibling paths to copy; the stack's few top rules (copy the sibling, minimum code, reuse shared components, no new libraries); Checklist; Verify (the kit's commands, fix until they pass); Report (files, real output, lines not done). No pasted rule sets: Codex reads the repo.
4. `start --id <job> --cwd <repo> --prompt-file <brief>` (add `--sandbox read-only` for search or review jobs, `--no-git` when the folder is not a git repo), then `wait --id <job>`. Independent modules: one job each, started together; never two jobs on one file.
5. Review as below. A fix goes to the same session: `start --id <job>-fix --resume <thread> --cwd <repo> --prompt-file <short fix brief>` (thread from `jobs`), max 2 rounds, then tell the user what is left.

## `review`
1. `git status --porcelain` and `git diff HEAD` are the only truth; not Codex's report. A job whose `jobs` line shows WARNING (staged files) or files outside the brief is a finding.
2. `python3 ${CLAUDE_PLUGIN_ROOT}/core/hooks/verify "<lint>" "<typecheck>" "<tests>"` with the kit's commands.
3. Tick each checklist line with evidence (file:line or output); apply the stack's `review.md`. Risky changes (SQL, permissions, migrations, shared components): also `canon:code-reviewer`, plus `canon:security-reviewer` for auth, SQL or user input.
4. Report ticks, findings (Blocker, Should fix, Nit), real command results, then `report` (Codex tokens, quota, reset). No checklist in chat: review the diff against the core rules and say so.

## `prompt <what>`
Only when the user wants to paste it into the Codex app themselves: write the same brief, save it to the task folder, and give the path (they open the file, never a `pbcopy` line).
