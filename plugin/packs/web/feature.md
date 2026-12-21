# web: build a feature

Goal: the new code looks like the standard module, placed where the repo's team would put it, with nothing extra.

## 1. Load context
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, nested ones in the target folder). The compact canon rules are already in context (else read `<canon root>/packs/web/rules.md` and `<canon root>/core/rules/core.md`); read `<canon root>/packs/web/rules-detail.md` once before planning.
2. Standard module: read `<canon root>/packs/web/templates/standard-module/CURRENT`, then use `<canon root>/packs/web/templates/standard-module/versions/<CURRENT>/` (call it `STD`). Read `STD/CONTRACT.md` § 0–1 once.
3. Kit: `<canon data>/kits/web/<repo>/` (`rules.md`, `deviations.md`), matched by git remote then folder name; it is usually injected at session start. It maps the `STD/SLOTS.md` slots to real files and names the register files and commands. No kit → find the same things in the repo yourself and suggest `/canon:setup onboard` at the end.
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
- shared components reused (from the kit's slot map);
- the acceptance checklist: one checkable line per requirement (filters, paging, dialog fields, permission, states), used later by the builders, the review and the final report.
Stop until the user approves, unless the request already names the files or comes with a spec: then show the plan in one line and go on.

## 4. Write
New CRUD list: after approval run `STD/scaffold.py` (spec format in its docstring; `--config <kit>/scaffold.json` when it exists), then do only the registration and what the spec cannot express (business rules in `utils/`, special cells). Steps 1-3 are for everything else.

1. Order: `types` → `schemas` → `constants` → `utils` → `api` → `hooks/queries` → `hooks/mutations` → `use<Entity>Params` → `use<Entity>Permissions` → small components → table → modify → page → module `index.tsx` → registration (`STD/registration/`).
2. Before each file, open its sample counterpart. Rename with the order in `STD/README.md`; replace the fields; import shared code from the kit's real paths.
3. Keep each file within ~1.5× of its counterpart. Delete what the screen does not need (e.g. `utils/` with no business rule, the toggle cell with no toggle).
4. Touch only the files in the approved plan.

## 5. Final step: canon checks
canon's Stop hook runs `STD/check_module.py` on the modules you edited and sends back any finding, so do not run greps by hand or claim the check result. Fix what it reports; say why when a line must stay. Still read the module once for what no script sees: types only from schemas; API sends the payload as-is; no backend label or flag mirrors; one write schema with `__variant`; no error parsers or tests the sample lacks.

## 6. Verify and report
Run the kit's lint, format check and typecheck/build for the touched app with `python3 <canon root>/core/hooks/verify "<cmd>" ...` (the failing lines go back to the builder, see `lanes.md`). Report in the user's language: files created, the build results (real output), open questions. Never claim it works without running the checks.
