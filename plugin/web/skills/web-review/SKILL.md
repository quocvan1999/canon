---
name: web-review
description: Review the uncommitted React/TypeScript changes (staged + unstaged) against the canon web standard. Read-only.
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash(git status *), Bash(git diff *), Bash(git ls-files *), Bash(git rev-parse *), Bash(find *), Bash(sort *), Bash(wc *), Bash(xargs wc *), Bash(grep *)
---

# Web review (uncommitted changes only)

Read-only. Never edit files and never change git state: use only `git status`, `git diff`, `git ls-files`, `git rev-parse`. Never print secret values (write "secret at file:line").

## Current changes
!`git status --porcelain`

!`git diff HEAD --stat`

## 1. Scope
- Review = staged + unstaged changes against `HEAD` (`git diff HEAD -- <file>`), plus untracked files from the status above (read them whole).
- Web sources only (`*.ts`, `*.tsx`, `*.js`, `*.jsx`, styles). Skip lockfiles, `dist/`, `build/`, generated files, assets. Other stacks: say they were skipped.
- No changes → say so and stop. More than 60 files → review the riskiest first and list what was skipped.

## 2. Load rules
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, nested ones in touched folders).
2. canon rules: compact core and web rules are in context (else `${CLAUDE_PLUGIN_ROOT}/web/rules/web.md`); read `${CLAUDE_PLUGIN_ROOT}/web/rules/web-detail.md` too.
3. Standard module `STD` = `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/versions/<CURRENT>/` (`CURRENT` file beside `versions/`): `CONTRACT.md`, `BLOCKLIST.md`.
4. Kit `${CLAUDE_PLUGIN_DATA}/kits/web/<repo>/`: `rules.md` (slots, register files, commands, overrides) and `deviations.md` (known drift: never a licence to copy). Kit and repo instructions win on paths and names.

## 3. Structure first
For each touched module: new list/dialog module → compare with `STD/src/modules/products/`; other code → 1-2 siblings of the same kind. Compare tree, file split, naming, export style, query keys, layer ownership, and sizes (`find <module> -type f | sort | xargs wc -l` vs `CONTRACT.md` § 0). Each deviation: `file — what differs — what the standard does`.

## 4. Checks
Confirm every hit by reading the line in the diff.
- `BLOCKLIST.md` § 1 (A for every new module, B for CRUD lists); the § 2 greps run in step 5.
- Shared files in the diff (shared components, HTTP client, layouts, shared hooks/utils): only opt-in additions with the old default; check every consumer.
- Scope creep: files the task did not need → "can be removed".
- Over-engineering: code the standard lacks → "delete". Never ask for defensive code or tests the standard lacks.
- Correctness against the request; hook deps; no hard-coded hosts (`git diff HEAD | grep -nE 'https?://'`); no secrets; no debug logs, commented-out code or unused imports.
- Legacy module edited in its own style: fine; flag only mixed styles.
- No sample for it (delete, empty state, getDetail, tests): "no sample, needs the user's OK" — not a block.

## 5. Final step: BLOCKLIST checks (mandatory)
Run every read-only grep and size command in `STD/BLOCKLIST.md` § 2 on each touched module (`M=<module dir>`), after the diff review. Confirm each hit by reading the line and list confirmed ones as findings. Also, if the kit names them, run its typecheck and lint without `--fix` for the touched app and report the real output. Never install anything.

## 6. Report (user's language)
- Scope: files reviewed / skipped, kit loaded or "no kit".
- **Blocker** / **Should fix** / **Nit**: `file:line — rule — minimal fix`.
- **Passed**: one line per checked area.
- Check results (or why they could not run).
- One-line verdict: ready / ready after fixes / needs rework.
No praise, no restating the diff.
