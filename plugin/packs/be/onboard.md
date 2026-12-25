# be: onboard a project

Creates the kit that tells canon how this repo maps to the standard feature. Writes only the kit, in canon's local data folder. Never writes into the repo, never changes git state, never reads or prints secrets (`appsettings*.json` connection strings and keys, `.env*`, key stores, user secrets; example/template files are fine).

Kit format, field by field: `kit-format.md` beside this file (read it before step 4).

## 1. Identify the repo
- Root: `git rev-parse --show-toplevel` (else the current folder). `<repo>` = the root folder name; if `kits/be/<repo>` already belongs to a different remote, use `<owner>-<repo>` from the remote.
- Remote: `git remote get-url origin`; strip any user/password/token before using or showing it.
- Existing kit: `<canon data>/kits/be/*/meta.json` whose `match.gitRemote` equals the remote, else (only when the repo or that kit has no remote) whose `match.folder` equals the root folder name. Found → this is an update of that kit.
- Several hosts: list the ASP.NET Core API projects (`.csproj` with `Microsoft.NET.Sdk.Web`); the kit gets one section per host.

## 2. Scan (read-only)
- Repo instructions: `README*`, `CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, any `skill.md` / `code-review.md` / `docs/` (skim; they are the team's standard).
- Solution and project files: target framework, packages and versions (EF Core, auth, logging, jobs), project references; the build/test commands (`dotnet build <sln>`; test projects, if any).
- Tree to depth 3 (skip `bin`, `obj`, `.git`).
- Base types: base controller, base service, unit of work (stored-procedure calls), exception types, error/JWT middleware, permission service and constants, DbContext, service registration, the helper that reads stored-procedure result sets.
- SQL: where scripts live and how they are named (all-in-one vs migrations), the SQL Server version if documented.
- 1-2 complete features of the CRUD kind, to see how far they are from the standard (file split, size, list style, error mapping, route style).

## 3. Map to the standard
Read `<canon root>/packs/be/templates/standard-module/CURRENT` and that version's `SLOTS.md`, `CONTRACT.md` § 0.
- Every slot → the real type, namespace and file, or `none` (with the closest equivalent if one exists).
- Where new features go (controllers, interfaces, implementations, DTOs, SQL), and where the permission codes and DI registrations live. SQL objects the SPs rely on (permission function, account table).
- Overrides: only where this repo must differ from the standard, each with its reason (e.g. lists return the envelope from the service; the middleware maps permission errors differently, new endpoints in `Repository<T>()` modules must be SP-first). Never override the top directive.
- Deviations: features or files that differ from the standard and must not be copied (oversized partials, LINQ lists, cache use, fix scripts).
- Core files the repo forbids editing (read from its standard).
- `scaffold.json` (format in `kit-format.md`): folders and namespaces of the controller, interface, service, request, response and SQL, plus the namespaces of `IUserService` and the base controller, when they differ from the sample. Check each against real files.

## 4. Preview and wait
Show, in the user's language: the detected stack and hosts, the slot table, register files, commands, overrides with reasons, deviations, and for an update the diff against the current kit. List the exact files to write. Stop until the user approves.

## 5. Write (after approval only)
Do not use Write or Edit on the plugin data folder (Claude Code blocks it). Write one JSON file to a temp folder outside the repo, `{"rules.md": "...", "deviations.md": "...", "meta.json": {...}, "scaffold.json": {...}}`, then save the whole kit:
```bash
python3 "<canon root>/core/skills/setup/kit.py" --data "<canon data>" save be <repo> <temp file>
```
- Idempotent: same repo → same folder; for an update, read the current files first and keep the user's manual edits unless the source changed; never duplicate sections. Set `createdAt` only on creation, `updatedAt` on every update.
- No secrets, connection strings, real server URLs or copied code blocks in the kit.

When the kit has a `scaffold.json`, prove it: run `scaffold.py` with a two-field spec and `--config` into an empty temp folder outside the repo, and check each mapped namespace and base type exists in the repo.

## 6. Report
Kit path, what changed, and how to check it: start a new session in the repo and confirm the context header shows `kit: be/<repo>`.
