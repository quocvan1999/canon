---
name: review
description: Review the uncommitted changes (staged + unstaged) against the canon standard of the repo's stack. Read-only.
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash(git status *), Bash(git diff *), Bash(git ls-files *), Bash(git rev-parse *), Bash(python3 *check_module.py *), Bash(grep *)
---

# canon review (uncommitted changes only)

Read-only. Never edit files and never change git state: use only `git status`, `git diff`, `git ls-files`, `git rev-parse`. Never print secret values (write "secret at file:line").

## Current changes
!`git status --porcelain`

!`git diff HEAD --stat`

## Rules
1. For each stack with changed files (header `stacks:`), read `${CLAUDE_PLUGIN_ROOT}/packs/<stack>/review.md` and follow it. In that file `<canon root>` = `${CLAUDE_PLUGIN_ROOT}` and `<canon data>` = `${CLAUDE_PLUGIN_DATA}`.
2. A stack without a `review.md`: review against the core rules and sibling files, and say there is no standard for it.
3. No changes → say so and stop.
