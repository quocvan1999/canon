# review (uncommitted changes, or a branch against its base)

Read-only. Never edit files and never change git state: use only `git status`, `git diff`, `git ls-files`, `git rev-parse`. Never print secret values (write "secret at file:line").

## Current changes
Run `git status --porcelain`, then `git diff <range> --stat`:
- no base given: `<range>` = `HEAD` (staged + unstaged), plus untracked files;
- `review <base>` or "review the branch": check the base with `git rev-parse --verify <base>` (none named: `git rev-parse --abbrev-ref origin/HEAD`, say which; that fails → ask); `<range>` = `<base>...HEAD`, commits only. Name any uncommitted files as not reviewed, also when the branch has no commits of its own.

## Rules
1. For each stack with changed files (header `stacks:`), read `${CLAUDE_PLUGIN_ROOT}/packs/<stack>/review.md` and follow it. In that file `<canon root>` = `${CLAUDE_PLUGIN_ROOT}` and `<canon data>` = `${CLAUDE_PLUGIN_DATA}`.
2. A stack without a `review.md`: review against the core rules and sibling files, and say there is no standard for it.
3. No changes → say so and stop; when nothing is uncommitted, name `/canon:check review <base>` for a branch.
4. Re-review after fixes: check the reverse case of each fix too (a timeout made longer, a filter loosened, a null now allowed).

## Findings (adds to the pack's report)
- A wrong behaviour also states: how to reproduce, the wrong result and its impact, how to verify the fix. A rule or style finding stays one line.
- End with a table only of what was not verified: case, place, why. Nothing open → no table.
