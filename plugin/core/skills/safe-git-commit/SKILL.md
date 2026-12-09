---
name: safe-git-commit
description: Stage and commit only the task's changes with a clean message, when the user asks to commit.
disable-model-invocation: true
---

# Safe git commit

1. `git status` and `git branch --show-current`. On `main`, `master`, `develop` or another protected branch, ask before committing; suggest a feature branch.
2. Read `git diff`; stage only files that belong to the task (`git add <paths>`), never a blind `git add -A` when unrelated changes exist.
3. Check `git diff --cached` for secrets, `.env*`, credentials, large binaries, build output and debug code. Stop and report if found.
4. Run the repo's quick checks for the touched area (lint, typecheck, tests) when reasonable.
5. Commit with the repo's convention (`git log --oneline -10`); default Conventional Commits `type(scope): summary`, at most 72 characters, imperative; the body says why when it is not obvious.
6. Split unrelated changes into separate commits.

Never without the user's explicit OK: pushing at all, `push --force`, `reset --hard`, `clean`, `rebase` or `commit --amend` on pushed commits, deleting branches, `--no-verify`.

Report: branch, commit hash and message, files included, anything left unstaged on purpose.
