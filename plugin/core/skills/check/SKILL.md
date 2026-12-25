---
name: check
description: Check work: review the uncommitted changes or a branch against the stack's standard (review), test a running web, API or mobile feature against its docs (test), or find the root cause of an error, failing test or a fix that did not work (debug).
argument-hint: "[review [base] | test <what> [doc] [/codex] | debug <what>]"
allowed-tools: Read, Grep, Glob, Bash(git status *), Bash(git diff *), Bash(git ls-files *), Bash(git rev-parse *), Bash(git log *), Bash(python3 *check_module.py *), Bash(python3 *codex.py*)
---

# canon check

Input: $ARGUMENTS

Take the first word as the mode; none → pick from the request (pending changes to look over → review; a running feature to try → test; an error or failing test → debug); unclear → ask once. Read only that mode's file, `${CLAUDE_PLUGIN_ROOT}` = canon root:
- `review`: `${CLAUDE_PLUGIN_ROOT}/core/skills/check/review.md` (read-only).
- `test`: `${CLAUDE_PLUGIN_ROOT}/core/skills/check/test.md` (a `/codex` in the input adds the Codex deep test in that file).
- `debug`: `${CLAUDE_PLUGIN_ROOT}/core/skills/check/debug.md`.
