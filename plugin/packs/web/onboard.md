# web: onboard a project

Creates the kit that tells canon how this repo maps to the standard module. Writes only the kit, in canon's local data folder. Never writes into the repo, never changes git state, never reads or prints secrets (`.env*`, key stores, auth or token files; `.env.example` is fine).

Kit format, field by field: `kit-format.md` beside this file (read it before step 4).

## 1. Identify the repo
- Root: `git rev-parse --show-toplevel` (else the current folder). `<repo>` = the root folder name; if `kits/web/<repo>` already belongs to a different remote, use `<owner>-<repo>` from the remote.
- Remote: `git remote get-url origin`; strip any user/password/token before using or showing it.
- Existing kit: `<canon data>/kits/web/*/meta.json` whose `match.gitRemote` equals the remote, else (only when the repo or that kit has no remote) whose `match.folder` equals the root folder name. Found → this is an update of that kit.
- Monorepo: list the React apps (each `package.json` with `react`); the kit gets one section per app.

## 2. Scan (read-only)
- Repo instructions: `README*`, `CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `docs/` (skim).
- `package.json`: React, router, antd, TanStack Query, React Hook Form, Zod, `use-query-params`, versions; the `lint`, `format`, `typecheck`, `build` scripts.
- Tree to depth 3 (skip `node_modules`, `dist`, `build`, `.git`).
- The HTTP client and its interceptors (registration order matters: axios runs request interceptors last-registered-first): what converts case, checks status, shows messages, strips fields.
- Router, menu config, permission codes and permission hook, layout/page frame, shared table/form/dialog/URL-param controls, i18n, path aliases (`tsconfig`, `vite.config`).
- 1-2 complete modules of the list/dialog kind, to see how far they are from the standard.

## 3. Map to the standard
Read `<canon root>/packs/web/templates/standard-module/CURRENT` and that version's `SLOTS.md`, `CONTRACT.md` § 0.
- Every slot → the real import path and name, or `none` (with the closest equivalent if one exists).
- Where new modules go, and where routes, menu leaves and permission codes are registered.
- Overrides: only where this repo must differ from the standard, each with its reason (e.g. the client has no status interceptor). Never override the top directive.
- Deviations: modules or files that differ from the standard and must not be copied.
- `scaffold.json` (format in `kit-format.md`): modules folder, alias, and each slot whose path, export name or default/named kind differs. Check the real export line of each slot file.

## 4. Preview and wait
Show, in the user's language: the detected stack and apps, the slot table, register files, commands, overrides with reasons, deviations, and for an update the diff against the current kit. List the exact files to write. Stop until the user approves.

## 5. Write (after approval only)
Do not use Write or Edit on the plugin data folder (Claude Code blocks it). Write one JSON file to a temp folder outside the repo, `{"rules.md": "...", "deviations.md": "...", "meta.json": {...}, "scaffold.json": {...}}`, then save the whole kit:
```bash
python3 "<canon root>/core/skills/setup/kit.py" --data "<canon data>" save web <repo> <temp file>
```
- Idempotent: same repo → same folder; for an update, read the current files first and keep the user's manual edits unless the source changed; never duplicate sections. Set `createdAt` only on creation, `updatedAt` on every update.
- No secrets, env values, real server URLs or copied code blocks in the kit.

When the kit has a `scaffold.json`, prove it: run `scaffold.py` with a two-field spec and `--config` into an empty temp folder outside the repo, and check that each mapped import names a real export of the repo.

## 6. Report
Kit path, what changed, and how to check it: start a new session in the repo and confirm the context header shows `kit: web/<repo>`.
