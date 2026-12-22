# flutter: onboard a project

Creates the kit that maps this repo to the standard module. Writes only the kit, in canon's local data folder. Never writes into the repo, never changes git state, never reads or prints secrets (`.env*`, key stores, signing and service-account files; `.env.example` is fine).

Kit format: `kit-format.md` beside this file (read before step 4).

## 1. Identify the repo
- Root: `git rev-parse --show-toplevel`; `<repo>` = its folder name (`<owner>-<repo>` if that kit belongs to another remote).
- Remote: `git remote get-url origin`, credentials stripped.
- Existing kit: `<canon data>/kits/flutter/*/meta.json` matched by remote, else by folder when either has no remote → update it.

## 2. Scan (read-only)
Repo instructions; `pubspec.yaml` (package name, state, HTTP, router libraries); `lib/` tree; HTTP client and interceptors; endpoints, router, menu, permission helpers; theme and shared widgets; `analysis_options.yaml`, `test/`; 1-2 recent complete CRUD modules (`git log`).
If the app does not use GetX, say so and stop: this standard does not fit it.

## 3. Map to the standard
Read `CURRENT`, then that version's `SLOTS.md` and `CONTRACT.md` § 0.
- Every slot → real import and name, or `none` with the closest.
- Module folder; where routes, endpoints, permission codes and menu entries go; envelope and list params of the real API.
- Overrides only where the repo must differ, each with its reason. Deviations: modules not to copy.
- `scaffold.json`: package, modules folder, differing imports and names, UI strings in the app's language. Check each real export.

## 4. Preview and wait
In the user's language: slot table, register files, commands, overrides, deviations, the update diff, files to write. Stop until approved.

## 5. Write (after approval only)
Do not use Write or Edit on the plugin data folder. Write `{"rules.md": "...", "deviations.md": "...", "meta.json": {...}, "scaffold.json": {...}}` to a temp file outside the repo, then:
```bash
python3 "<canon root>/core/skills/setup/kit.py" --data "<canon data>" save flutter <repo> <temp file>
```
Updates keep the user's manual edits. Then run `scaffold.py` with a two-field spec and `--config` into an empty temp folder and check each mapped import exists in the repo.

## 6. Report
Kit path, what changed, and: new session shows `kit: flutter/<repo>`.
