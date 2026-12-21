# be: build a feature

Goal: the new code looks like the standard feature, placed where the repo's team would put it, with nothing extra.

## 1. Load context
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, `skill.md`-style standards, nested ones in the target folder). The compact canon rules are already in context (else read `<canon root>/packs/be/rules.md` and `<canon root>/core/rules/core.md`); read `<canon root>/packs/be/rules-detail.md` once before planning.
2. Standard module: read `<canon root>/packs/be/templates/standard-module/CURRENT`, then use `<canon root>/packs/be/templates/standard-module/versions/<CURRENT>/` (call it `STD`). Read `STD/CONTRACT.md` § 0–1 once.
3. Kit: `<canon data>/kits/be/<repo>/` (`rules.md`, `deviations.md`), matched by git remote then folder name; usually injected at session start. It maps the `STD/SLOTS.md` slots to real types and names the register files and commands. No kit → find the same things in the repo yourself and suggest `/canon:setup onboard` at the end.
4. Solution with several hosts: pick the target host project first; never reference across hosts unless the repo already shares that code.

## 2. Pick the source to copy
- **New CRUD list:** generate it with `STD/scaffold.py` (step 4), then add only the recipes the feature needs (`STD/CONTRACT.md` § 1b) by copying their sample files.
- **Anything else the sample shows** (export, import, workflow, options): `STD/src/`, file by file.
- **Special feature** (PDF, upload, per-user approval, job): the tree comes from the repo's nearest sibling of the same kind; `CONTRACT.md` § 1 still applies.
- **Assistant tool or assistant library:** follow `core/skills/feature/assistant.md` instead (`${CLAUDE_PLUGIN_ROOT}` = `<canon root>`).
- **Small change inside a legacy feature:** keep its style. Never copy a feature listed in the kit's `deviations.md`.
- Something the sample does not show (`CONTRACT.md` § 5): stop and ask.

## 3. File plan — wait for approval
If the user is not a backend developer, first ask only what you cannot find in the repo, in plain words, one short list: the feature name and what one record is; its fields (name, text/number/date/yes-no, required, unique, searched); who may view, create, edit, delete (and approve); whether it needs Excel export, Excel import, or an approval status; its place in the menu or API. Turn the answers into the spec and the plan; never ask about table or class names.
Show, in the user's language:
- the files to create, each with its one-line job and the sample file it mirrors;
- the real fields, endpoints and SP names (ask if unknown; never invent columns, codes or routes);
- the permission code (must exist in the permission system and in the SPs), the DI line and the SQL script, with the real register files from the kit;
- shared helpers reused (from the kit's slot map);
- the acceptance checklist: one checkable line per requirement (filters, paging, validation, duplicate rule, permission, states), used later by the builders, the review and the final report.
Stop until the user approves, unless the request already names the files or comes with a spec: then show the plan in one line and go on.

## 4. Write
New CRUD list: after approval write the spec to a temp file and run `python3 <canon root>/packs/be/templates/standard-module/versions/<CURRENT>/scaffold.py <solution root> <spec file>` (`--config <kit>/scaffold.json` when it exists; spec format in the script's docstring), then do the registration and add the recipes. The steps below are for everything else.

1. Order: SQL script → request/response DTOs → interface → service `Base` → `Crud` → controller → registration (`STD/registration/`).
2. Before each file, open its sample counterpart. Rename with the order in `STD/README.md`; replace the fields in DTOs, service, table and SPs together; keep SP parameters, result-set order and aliases identical to the DTO.
3. Keep each file within ~1.5× of its counterpart and under 300 lines. Delete what the feature does not need (e.g. the options action).
4. Touch only the files in the approved plan. Never run a SQL script, never touch `appsettings*.json`.

## 5. Final step: canon checks
canon's Stop hook runs `STD/check_module.py` on the folders you edited and sends back any finding, so do not run greps by hand or claim the check result. Fix what it reports; say why a line must stay. Still read the feature once for what no script sees: the list shares source and filter with detail/options; the SP, DTO and aliases match; permission and registration exist; nothing recomputes what the SP owns.

## 6. Verify and report
Run the kit's build (and tests when the repo has them) with `python3 <canon root>/core/hooks/verify "<cmd>" ...` (failing lines go back to the builder, see `lanes.md`). Report in the user's language: files created, the build results (real output), what was not run (SQL, API calls), open questions. Never claim it works without running the checks.
