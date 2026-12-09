---
name: web-feature
description: Build a new React screen, module or API function by copying the canon standard module with the minimum code. Use when adding a feature, page or CRUD list in a React/TypeScript repo.
argument-hint: "[what to build]"
---

# Web feature

Build: $ARGUMENTS

Goal: the new code looks like the standard module, placed where the repo's team would put it, with nothing extra.

## 1. Load context
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, nested ones in the target folder). The compact canon rules are already in context (else read `${CLAUDE_PLUGIN_ROOT}/web/rules/web.md` and `core/rules/core.md`); read `${CLAUDE_PLUGIN_ROOT}/web/rules/web-detail.md` once before planning.
2. Standard module: read `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/CURRENT`, then use `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/versions/<CURRENT>/` (call it `STD`). Read `STD/CONTRACT.md` § 0–1 once.
3. Kit: `${CLAUDE_PLUGIN_DATA}/kits/web/<repo>/` (`rules.md`, `deviations.md`), matched by git remote then folder name; it is usually injected at session start. It maps the `STD/SLOTS.md` slots to real files and names the register files and commands. No kit → find the same things in the repo yourself and suggest `/canon:web-onboard-project` at the end.
4. Monorepo: pick the target app first; never import across apps unless the repo already shares that code.

## 2. Pick the source to copy
- **List / filter / dialog screen:** `STD/src/modules/products/`, file by file.
- **Special screen** (calendar, dashboard, report): the tree comes from the repo's nearest sibling of the same kind; `CONTRACT.md` § 1 still applies.
- **Small change inside a legacy module:** keep that module's style. Never copy a module listed in the kit's `deviations.md`.
- Something the sample does not show (`CONTRACT.md` § 7): stop and ask.

## 3. File plan — wait for approval
Show, in the user's language:
- the tree to create, each file with its one-line job and the sample file it mirrors;
- the real backend fields and endpoints (ask if unknown; never invent fields, codes or endpoints);
- the permission code (must exist in the backend), menu leaf and route, with the real register files from the kit;
- shared components reused (from the kit's slot map).
Stop until the user approves.

## 4. Write
1. Order: `types` → `schemas` → `constants` → `utils` → `api` → `hooks/queries` → `hooks/mutations` → `use<Entity>Params` → `use<Entity>Permissions` → small components → table → modify → page → module `index.tsx` → registration (`STD/registration/`).
2. Before each file, open its sample counterpart. Rename with the order in `STD/README.md`; replace the fields; import shared code from the kit's real paths.
3. Keep each file within ~1.5× of its counterpart. Delete what the screen does not need (e.g. `utils/` with no business rule, the toggle cell with no toggle).
4. Touch only the files in the approved plan.

## 5. Final step: BLOCKLIST checks (mandatory)
Before reporting, run every grep command in `STD/BLOCKLIST.md` § 2 on the new or changed module (`M=<module dir>`), including the size check:
```bash
find "$M" -type f | sort | xargs wc -l
```
Fix every hit (confirm each by reading the line), re-run until clean, and compare sizes with `CONTRACT.md` § 0. Then read the module once for what greps miss: types only from schemas; API sends the payload as-is; no backend label or flag mirrors; one write schema with `__variant`; no comments, `memo`, error parsers or tests the sample lacks. Do not finish while a check is failing; list any hit you deliberately keep, with the reason.

## 6. Verify and report
Run the kit's lint, format check and typecheck/build for the touched app. Report in the user's language: files created, the BLOCKLIST and build results (real output), open questions. Never claim it works without running the checks.
