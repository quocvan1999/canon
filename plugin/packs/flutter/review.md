# flutter: review rules

## 1. Scope
- `git diff <range>` (`<range>` from the review skill), plus, without a base, untracked files (read them whole). Read-only git.
- `lib/`, `test/`, `pubspec.yaml`. Skip lockfiles, `build/`, generated files (`*.g.dart`), assets. Native folders: review only hand edits.
- No changes → say so and stop. More than 60 files → riskiest first, list the rest.

## 2. Load rules
Repo instructions; the pack's `rules.md` and `rules-detail.md`; `STD` = `<canon root>/packs/flutter/templates/standard-module/versions/<CURRENT>/` (`CONTRACT.md`, `BLOCKLIST.md`); the kit's `rules.md` and `deviations.md` (kit and repo win on paths and names).

## 3. Structure first
Each touched module: new CRUD → compare with the sample; other code → 1-2 siblings. Compare tree, file split, naming, layer ownership. `file — what differs — what the standard does`.

## 4. Checks
Confirm every hit in the diff.
- `BLOCKLIST.md` § 1.
- Shared widgets, client, router, base classes: only opt-in changes with the old default; check every caller.
- `pubspec.yaml`, permissions in manifests/plists: each addition justified by the request.
- Scope creep and over-engineering → "delete". Never ask for code or tests the standard lacks.
- Correctness against the request; no secrets, debug logs or commented-out code.

## 5. Final step (mandatory)
`python3 "<STD>/check_module.py" <module dir> ...`; list each finding on a changed line. Run `flutter analyze` and the kit's tests; report the real output. Never install anything.

## 6. Report (user's language)
Scope and kit · **Blocker** / **Should fix** / **Nit** as `file:line — rule — minimal fix` · **Passed** per area · check results · verdict: ready / ready after fixes / needs rework. No praise, no restating the diff.
