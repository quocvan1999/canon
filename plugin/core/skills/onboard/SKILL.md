---
name: onboard
description: Scan this repo and create or update its local canon kit (slot map, register files, commands, deviations). Previews before writing.
disable-model-invocation: true
argument-hint: "[stack]"
allowed-tools: Bash(python3 *kit.py*), Bash(git rev-parse *), Bash(git remote *)
---

# canon onboard

Input: $ARGUMENTS

1. **Stack:** from the input, else the context header `stacks:`; several → ask which.
2. Read `${CLAUDE_PLUGIN_ROOT}/packs/<stack>/onboard.md` and follow it. In that file `<canon root>` = `${CLAUDE_PLUGIN_ROOT}` and `<canon data>` = `${CLAUDE_PLUGIN_DATA}`.
3. No `onboard.md`: the stack has no standard yet, so there is nothing to map. Say so and stop.
