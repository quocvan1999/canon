# flutter: build a feature

Goal: the new code looks like the standard module, placed where the repo's team would put it, with nothing extra.

## 1. Load context
1. Repo instructions (`CLAUDE.md`, `AGENTS.md`, their linked guides for the touched area). Read `<canon root>/packs/flutter/rules-detail.md` once before planning.
2. Standard module: `<canon root>/packs/flutter/templates/standard-module/versions/<CURRENT>/` (`STD`; `CURRENT` sits beside `versions/`). Read `STD/CONTRACT.md` once.
3. Kit: `<canon data>/kits/flutter/<repo>/`, usually injected. It maps `STD/SLOTS.md` and names register files and commands. No kit → find them in the repo and suggest `/canon:setup onboard` at the end.

## 2. Pick the source to copy
- **List / detail / form:** `STD/src/lib/feature/products/`.
- **Other screen** (dashboard, calendar, chat): the tree comes from the repo's nearest sibling; the rules still apply.
- **Small change in a legacy module:** keep its style. Never copy a module in the kit's `deviations.md`.

## 3. File plan — wait for approval
In the user's language: the tree with each file's job and sample; real fields and endpoints (ask, never invent); permission code, routes, menu entry and their register files; shared code reused; one checkable acceptance line per requirement. Stop until approved, unless the request already names the files or brings a spec.

## 4. Write
New CRUD module: run `STD/scaffold.py` (spec in its docstring; `--config <kit>/scaffold.json` when present), then register and add only what the spec cannot express. Otherwise follow `STD/CONTRACT.md` § 1, opening each sample counterpart first. Touch only the planned files.

## 5. Verify and report
canon's Stop hook runs `STD/check_module.py` on edited modules. Run `python3 <canon root>/core/hooks/verify "<format check>" "flutter analyze" "<tests>"` with the kit's commands. Report files, real output, open points, and what needs a device or simulator. Never claim it works without running the checks.
