---
name: usage
description: Show token use and estimated cost per model and session, from the local Claude Code logs.
disable-model-invocation: true
argument-hint: "[--all] [--days N]"
allowed-tools: Bash(python3 *usage.py*)
---

# canon usage

Run this once, adding only the flags the user asked for (`--all`, `--days N`, `--sessions N`, `--project DIR`):

```bash
python3 "${CLAUDE_SKILL_DIR}/usage.py" $ARGUMENTS
```

Show both tables as printed, then at most 3 lines in the user's language: which model costs most, and the share of subagent rows. The script only reads local logs and sends nothing; do not open the log files yourself.
