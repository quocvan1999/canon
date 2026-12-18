---
name: codex
description: Write a self-contained prompt for Codex to do a task, then review Codex's uncommitted result against the same checklist. Use to hand work to Codex, or `review` after it finishes.
disable-model-invocation: true
argument-hint: "[what to build | review] (empty = the plan agreed in chat)"
allowed-tools: Read, Grep, Glob, Bash(git status *), Bash(git diff *), Bash(git ls-files *), Bash(git rev-parse *), Bash(python3 *verify *), Bash(python3 *check_module.py *)
---

# canon codex

Input: $ARGUMENTS

Codex works in the user's repo and does not have canon, so the prompt must carry everything. You plan and review; Codex writes. Never edit files, stage, commit or push. Never put secrets, tokens or `.env` values in a prompt.

## Mode 1: handoff (default)
1. **Understand:** no arguments → the task is the plan and checklist the user just agreed in this chat: reuse them, do not re-analyze or re-ask. Otherwise read what the task touches (siblings, register files, the kit in the context header). Ask one short question if anything blocking is unclear; otherwise do not ask.
2. **Stack:** from `stacks:`. Read `${CLAUDE_PLUGIN_ROOT}/packs/<stack>/rules.md` and, when the task is a new module, `feature.md` (`<canon root>` = `${CLAUDE_PLUGIN_ROOT}`). No pack: use the core rules and the nearest sibling.
3. **Checklist:** one checkable line per requirement; this is what review will tick.
4. **Output** one fenced `markdown` block to paste into Codex, in English, with these sections:
   - **Goal:** one or two sentences.
   - **Context:** repo facts Codex needs (stack, paths of 1-2 sibling files to copy, register files to edit, kit paths and aliases).
   - **Files:** the minimum list to create or edit; "any other file: stop and ask".
   - **Rules:** the stack's `rules.md` and the core rules, inlined and shortened to what applies. Always include: copy the sibling, minimum code, reuse shared components, no new libraries, never read `.env*`, never change shared defaults.
   - **Checklist:** from step 3.
   - **Verify:** the kit's lint, typecheck and test commands; run them and fix until they pass.
   - **Limits:** do not commit, push, deploy, touch the database or edit files outside the list.
   - **Report:** files changed, the real command output, and any checklist line not done, with the reason.
5. After the block, say in one line: paste it into Codex, and when it finishes run `/canon:codex review`. Keep the checklist in the chat; review re-reads it from there.

## Mode 2: `review`
1. `git status --porcelain` and `git diff HEAD` are the only source of truth; do not trust Codex's report.
2. Run the verify script with the kit's commands: `python3 ${CLAUDE_PLUGIN_ROOT}/core/hooks/verify "<lint>" "<typecheck>" "<tests>"`.
3. Review the diff against the stack's `review.md` (when present) and the checklist: tick each line with evidence (file:line or command output). Flag extra files, new dependencies, edits to shared code and secrets. For risky changes (SQL, permissions, migrations, shared components) also run `canon:code-reviewer`, plus `canon:security-reviewer` for auth, SQL or user input.
4. Report: checklist ticks, findings by severity (Blocker, Should fix, Nit), real command results.
5. Any Blocker or Should fix: write a second fenced block, a short fix prompt for Codex (only the failing lines, file:line, the expected result, the same Limits). Max 2 rounds, then tell the user what is left.
6. No checklist in the chat: ask the user to paste Codex's task prompt, or review the diff against the core rules alone and say so.
