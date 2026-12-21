---
name: report
description: Reports about canon: usage (tokens, cost, Codex quota, whether canon works) and feedback (turn a correction into a sanitized block for the canon maintainer).
disable-model-invocation: true
argument-hint: "[usage [--all] [--days N] | feedback [stack] <what went wrong>]"
allowed-tools: Read, Bash(python3 *usage.py*), Bash(python3 *codex.py* report*), Bash(git status *), Bash(git diff *), Bash(git rev-parse *)
---

# canon report

Input: $ARGUMENTS

First word = mode; none → `usage`. Read only that file:
- `usage [flags]`: `${CLAUDE_PLUGIN_ROOT}/core/skills/report/usage.md`.
- `feedback ...`: `${CLAUDE_PLUGIN_ROOT}/core/skills/report/feedback.md`.
