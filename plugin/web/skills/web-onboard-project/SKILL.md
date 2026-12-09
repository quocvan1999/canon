---
name: web-onboard-project
description: Scan a React/TypeScript repo and create or update its canon web kit (slot map, register files, commands, deviations). Previews before writing.
disable-model-invocation: true
---

# Web onboard project

Creates the kit that tells canon how this repo maps to the standard module. Writes only under `${CLAUDE_PLUGIN_DATA}/kits/web/<repo>/`. Never writes into the repo, never changes git state, never reads or prints secrets (`.env*`, key stores, auth or token files; `.env.example` is fine).

Kit format, field by field: `${CLAUDE_SKILL_DIR}/kit-format.md` (read it before step 4).

## 1. Identify the repo
- Root: `git rev-parse --show-toplevel` (else the current folder). `<repo>` = the root folder name.
- Remote: `git remote get-url origin`; strip any user/password/token before using or showing it.
- Existing kit: `${CLAUDE_PLUGIN_DATA}/kits/web/*/meta.json` whose `match.gitRemote` equals the remote, else whose `match.folder` equals `<repo>`. Found → this is an update of that kit.
- Monorepo: list the React apps (each `package.json` with `react`); the kit gets one section per app.

## 2. Scan (read-only)
- Repo instructions: `README*`, `CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `docs/` (skim).
- `package.json`: React, router, antd, TanStack Query, React Hook Form, Zod, `use-query-params`, versions; the `lint`, `format`, `typecheck`, `build` scripts.
- Tree to depth 3 (skip `node_modules`, `dist`, `build`, `.git`).
- The HTTP client and its interceptors (registration order matters: axios runs request interceptors last-registered-first): what converts case, checks status, shows messages, strips fields.
- Router, menu config, permission codes and permission hook, layout/page frame, shared table/form/dialog/URL-param controls, i18n, path aliases (`tsconfig`, `vite.config`).
- 1-2 complete modules of the list/dialog kind, to see how far they are from the standard.

## 3. Map to the standard
Read `${CLAUDE_PLUGIN_ROOT}/web/templates/standard-module/CURRENT` and that version's `SLOTS.md`, `CONTRACT.md` § 0.
- Every slot → the real import path and name, or `none` (with the closest equivalent if one exists).
- Where new modules go, and where routes, menu leaves and permission codes are registered.
- Overrides: only where this repo must differ from the standard, each with its reason (e.g. the client has no status interceptor). Never override the top directive.
- Deviations: modules or files that differ from the standard and must not be copied.

## 4. Preview and wait
Show, in the user's language: the detected stack and apps, the slot table, register files, commands, overrides with reasons, deviations, and for an update the diff against the current kit. List the exact files to write. Stop until the user approves.

## 5. Write (after approval only)
- `rules.md`, `deviations.md`, `meta.json` in `${CLAUDE_PLUGIN_DATA}/kits/web/<repo>/`, exactly in the kit format.
- Idempotent: same repo → same folder; update in place, keep the user's manual edits unless the source changed, never duplicate sections. Set `createdAt` only on creation; set `updatedAt` on every update.
- No secrets, env values, real server URLs or copied code blocks in the kit.

## 6. Report
Kit path, what changed, and how to check it: start a new session in the repo and confirm the context header shows `kit: web/<repo>`.
