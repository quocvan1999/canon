# be: review rules

## 1. Scope
- Review = `git diff <range> -- <file>` (`<range>` from the review skill), plus, without a base, untracked files (read them whole).
- Backend sources only (`*.cs`, `*.sql`, project files). Skip `bin/`, `obj/`, migrations, generated files, lockfiles. `appsettings*.json` and other secret files: never read or print. Other stacks: say they were skipped.
- No changes → say so and stop. More than 60 files → review the riskiest first and list what was skipped.

## 2. Load rules
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, `skill.md`/`code-review.md` standards, nested ones in touched folders).
2. canon rules: compact core and be rules are in context (else `<canon root>/packs/be/rules.md`); read `<canon root>/packs/be/rules-detail.md` too.
3. Standard module `STD` = `<canon root>/packs/be/templates/standard-module/versions/<CURRENT>/` (`CURRENT` file beside `versions/`): `CONTRACT.md`, `BLOCKLIST.md`.
4. Kit `<canon data>/kits/be/<repo>/`: `rules.md` (slots, register files, commands, overrides) and `deviations.md` (known drift: never a licence to copy). Kit and repo instructions win on paths and names.

## 3. Structure first
For each touched feature: new CRUD feature → compare with `STD/src/`; other code → 1-2 siblings of the same kind. Compare tree, partial split, naming, registration, layer ownership (sizes come from step 5). Each deviation: `file — what differs — what the standard does`.

## 4. Checks
Confirm every hit by reading the line in the diff.
- `BLOCKLIST.md` § 1 (A for C#, B for SQL); the § 2 script runs in step 5.
- Business meaning: read the ticket/spec in the request; a passing build is not approval and does not prove that an SP, column or config row exists. Missing context → ask only the point that decides the result.
- SP ↔ C#: parameters, result-set order, aliases and nullability match the DTO; list, detail, options and export share one source and filter; total is after the filter and before paging.
- Writes: permission, state check, transaction, soft delete, audit fields; concurrent or repeated requests do not double-apply.
- Data: `rules-detail.md` SQL and workflow sections (GET without side effects, no fallback source, joins keep the row count, success only after commit).
- Boundary cases that apply: page past the end, zero rows, combined filters, overnight or fractional-day dates, two users on one step, a repeated request, a batch with one bad id.
- Changed response fields (for example an id that can now be null): check the clients that read them.
- Shared files in the diff (base classes, middleware, shared helpers, shared SPs): only additive, opt-in changes; core files untouched; check every consumer.
- Scope creep: files the task did not need → "can be removed". Over-engineering: abstractions, wrappers, generic executors, caches or tests the standard lacks → "delete". Never ask for defensive code the standard lacks.
- Secrets and hosts: `git diff <range> | grep -nE 'https?://|password|secret|Server='` on added lines; none in code or SQL.
- Assistant code in the diff: apply `<canon root>/packs/be/assistant/rules.md`.
- Legacy feature edited in its own style: fine; flag only mixed styles.
- No sample for it (export, import, workflow, job): "no sample, needs the user's OK" — not a block.

## 5. Final step: checks (mandatory)
Run `python3 "<STD>/check_module.py" <folder> ...` on every touched layer folder, after the diff review. List each finding on a changed line, and each `note:` without a reason, as findings. Then do the reading checks in `BLOCKLIST.md` § 2. Also, if the kit names them, run its build without installing or upgrading anything and report the real output. SQL is never run by the review.

## 6. Report (user's language)
- Scope: files reviewed / skipped, kit loaded or "no kit".
- **Blocker** / **Should fix** / **Nit**: `file:line — rule — minimal fix`.
- **Passed**: one line per checked area.
- Check results (or why they could not run); what was not verified (SQL, API).
- One-line verdict: ready / ready after fixes / needs rework.
No praise, no restating the diff.
