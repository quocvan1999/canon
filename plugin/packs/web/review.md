# web: review rules

## 1. Scope
- Review = staged + unstaged changes against `HEAD` (`git diff HEAD -- <file>`), plus untracked files from the status above (read them whole).
- Web sources only (`*.ts`, `*.tsx`, `*.js`, `*.jsx`, styles). Skip lockfiles, `dist/`, `build/`, generated files, assets. Other stacks: say they were skipped.
- No changes → say so and stop. More than 60 files → review the riskiest first and list what was skipped.

## 2. Load rules
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, nested ones in touched folders).
2. canon rules: compact core and web rules are in context (else `<canon root>/packs/web/rules.md`); read `<canon root>/packs/web/rules-detail.md` too.
3. Standard module `STD` = `<canon root>/packs/web/templates/standard-module/versions/<CURRENT>/` (`CURRENT` file beside `versions/`): `CONTRACT.md`, `BLOCKLIST.md`.
4. Kit `<canon data>/kits/web/<repo>/`: `rules.md` (slots, register files, commands, overrides) and `deviations.md` (known drift: never a licence to copy). Kit and repo instructions win on paths and names.

## 3. Structure first
For each touched module: new list/dialog module → compare with `STD/src/modules/products/`; other code → 1-2 siblings of the same kind. Compare tree, file split, naming, export style, query keys, layer ownership (sizes come from step 5). Each deviation: `file — what differs — what the standard does`.

## 4. Checks
Confirm every hit by reading the line in the diff.
- `BLOCKLIST.md` § 1 (A for every new module, B for CRUD lists); the § 2 script runs in step 5.
- Shared files in the diff (shared components, HTTP client, layouts, shared hooks/utils): only opt-in additions with the old default; check every consumer.
- Scope creep: files the task did not need → "can be removed".
- Over-engineering: code the standard lacks → "delete". Never ask for defensive code or tests the standard lacks.
- Correctness against the request; hook deps; no hard-coded hosts (`git diff HEAD | grep -nE 'https?://'`); no secrets; no debug logs, commented-out code or unused imports.
- Legacy module edited in its own style: fine; flag only mixed styles.
- No sample for it (delete, empty state, getDetail, tests): "no sample, needs the user's OK" — not a block.

## 5. Final step: checks (mandatory)
Run `python3 "<STD>/check_module.py" <module dir> ...` on the touched modules, after the diff review. List each finding on a changed line, and each `note:` without a reason, as findings. Then do the reading checks in `BLOCKLIST.md` § 2. Also, if the kit names them, run its typecheck and lint without `--fix` for the touched app and report the real output. Never install anything.

## 6. Report (user's language)
- Scope: files reviewed / skipped, kit loaded or "no kit".
- **Blocker** / **Should fix** / **Nit**: `file:line — rule — minimal fix`.
- **Passed**: one line per checked area.
- Check results (or why they could not run).
- One-line verdict: ready / ready after fixes / needs rework.
No praise, no restating the diff.
