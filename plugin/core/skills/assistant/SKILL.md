---
name: assistant
description: Build or change the AI assistant of a .NET backend (agent tools, the shared assistant library, chat failures, answer-quality tests). Not for ordinary CRUD features.
---

# canon assistant

Only for a .NET repo that has an assistant (an `IAgentTool` or assistant library). Otherwise say so and stop.

`<canon root>` = `${CLAUDE_PLUGIN_ROOT}`.

1. Read `<canon root>/packs/be/assistant/rules.md`, then `<canon root>/packs/be/rules.md` (the common backend rules still apply), repo instructions and the kit.
2. Read the repo's library, its registration and the nearest existing tool.
3. Name the task: a test run (follow `<canon root>/packs/be/assistant/test.md` instead of steps 4-7), a new tool, a library change, or a chat failure (for a failure also use `canon:debug-systematically`).
4. Plan: files, checklist, what the model may see and do. Wait for the user's OK.
5. Write. A new tool mirrors `<canon root>/packs/be/assistant/src/` and `registration/`; its business data comes from the feature's service.
6. Check: build, then `python3 <canon root>/packs/be/templates/standard-module/versions/<CURRENT>/check_module.py <touched folders>` (`CURRENT` beside `versions/`); it does not recurse, so name each folder.
7. Run `canon:code-reviewer` and `canon:security-reviewer`; report what was not verified. When the model's behaviour changed, offer a test run (`test.md`).
