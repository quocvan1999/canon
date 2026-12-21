---
name: feature
description: Build a new screen, module, endpoint or API function in any stack (auto-detected) by copying its canon standard, with the minimum code; also the AI assistant of a .NET backend. Use to add a feature, page or CRUD list.
argument-hint: "[what to build]"
---

# canon feature

Build: $ARGUMENTS

Goal: the new code looks like the stack's standard, placed where the repo's team would put it, with nothing extra.

0. **Assistant:** the task is about the AI assistant of a .NET repo (agent tools, the assistant library, chat failures, assistant tests) → read `${CLAUDE_PLUGIN_ROOT}/core/skills/feature/assistant.md` and follow it instead of steps 2-3.
1. **Stack:** the context header lists `stacks:`. Take the one whose files this request touches; unclear → ask once.
2. **Pack:** read `${CLAUDE_PLUGIN_ROOT}/packs/<stack>/feature.md` and follow it. In that file `<canon root>` = `${CLAUDE_PLUGIN_ROOT}` and `<canon data>` = `${CLAUDE_PLUGIN_DATA}`.
3. **No pack file:** the stack has no standard yet. Say so, then copy the nearest sibling in the repo, list the files first and wait for approval.
