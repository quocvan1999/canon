# canon be details

Extends `rules.md`. Sections are by topic.

## Structure
- Service `partial` by responsibility: `Base` (ctor, error numbers, `EnsurePermission`), `Crud`, then the business area (`Export`, `Import`, `Workflow`). Block bodies `{ }` only; LINQ lambdas may use `=>`.
- Depend on `I<Entity>Service`, never `new XService()`. Inject only what the file uses; remove unused usings and fields after a change.
- Request/response DTOs and store-read shapes live in `Model/`, never as private classes or tuples inside a service; no empty subclasses. Shared enums go where the repo keeps them.
- Settings via `IOptions<T>` with the class in the settings project; no hard-coded hosts, keys or connection strings.

## Controllers and API
- Before adding a route, reuse or extend an existing one (query parameter, request DTO).
- Status (`IsActive`) is a field of `update`. Options: one canonical `options` endpoint per contract (`optionType` when kinds share it), values from a SP or config table.
- Never read user identity from the request body or client flags; use the base controller's `userId`. The SP resolves the audit name from it.

## Errors and permissions
- `AppException` → 400, `KeyNotFoundException` → 404, `UnauthorizedAccessException` for missing permission (check how the repo's middleware maps it and say so).
- Check the module's own permission code per action (`Read/Create/Update/Delete`) in the service and again in each write SP; never widen it with `OR` over another module's code. Permission constants are `<NAME>_MANAGEMENT = "<name>-management"` (see `registration/`).
- A worker or tool writes its failure status with `CancellationToken.None`.

## Concurrency and secrets
- Release a semaphore in `finally`. An in-process lock does not cover other instances: prevent duplicate writes in the database.
- Never return an entity or DTO with password, salt or token fields; never log secrets, mask them.

## SQL and data
- Match SP parameters, defaults (`= NULL`), result-set order and column aliases to the C# DTO exactly. Rename an object everywhere: SQL callers, C#, docs.
- List, detail, summary, options and export of one screen share the same source and filter; the total is after the filter and before paging.
- Soft-deleted rows are excluded everywhere; unique natural keys are indexed `WHERE IsDeleted = 0`.
- A GET never changes state: no snapshot, status change or approval as a side effect; only the approve/close action writes a snapshot.
- No fallback between filters of different meaning, or from missing data to another source: return empty, null or an error, as the contract says.
- A join neither duplicates nor drops source rows: compare the row counts before and after. Say whether a summary follows the filter or the whole period.
- Never infer a business rule from a label or field name, or a column from a DTO: read the schema, or ask.
- Change an SP's parameters and its C# caller in the same change.
- Check the SQL Server version and the database's compatibility level before using `OPENJSON`, `STRING_SPLIT`, `STRING_AGG`, `CREATE OR ALTER`.
- Date filters are half-open: `>= @From AND < DATEADD(DAY, 1, @To)`.
- Writes inside an SP check state and change it in one transaction: `READ UNCOMMITTED` first (the standard's three lines), `READ COMMITTED` right before `BEGIN TRANSACTION`, `UPDLOCK, HOLDLOCK` on what is checked. Reads stay `READ UNCOMMITTED`.
- Upgrade an existing database inside the same script with `IF COL_LENGTH(...) IS NULL ALTER TABLE ... ADD`; never a separate fix script (one-off data corrections: `CONTRACT.md` § 1 item 8). Scripts run in the maintainer's own tool; `BLOCKLIST.md` § 1B lists what breaks there.
- Do not tune by guess: no index per WHERE column; measure or say "not benchmarked".

## Scope
- Older features in the repo use `Repository<T>()` for detail/create/update/delete; they are legacy. A new endpoint inside such a module keeps that module's style; a new module is SP-first. The kit's Overrides may decide otherwise.
- Never mix styles in one module or migrate unasked. Fix-everything means the same defect across list/detail/options/export, not one example.
- No sample for it (PDF, upload, per-user approval, jobs, new permission code, new shared helper, change to a shared class): stop, propose the smallest option, ask.
- FE notes for a changed API (route, permission, body, response sample, paging) go in the repo's docs folder, with placeholders for tokens and personal data.

## Capabilities (sample recipes; rules in `CONTRACT.md` § 1b)
- Export, import, workflow and options each copy one sample file set. Export uses the list's source and filter; import writes all rows or none; a status change checks status + `ChangeNo` inside the SP's transaction.
- Multi-value filters and batch writes use a table-valued parameter + `DataTable`, never JSON/CSV; column order, type and nullability match the DB type.
- No sample (PDF, upload, per-user approval, jobs, option-table maintenance, template download): show the plan and ask.

## Workflow and files
- State the rule for several approvers (any or all) and for a batch (all or nothing, or partial). Finishing one item does not finish the whole step.
- Report success, and send email or notifications, only after the commit. A sent email does not prove the data was saved.
- Undo or cancel restores the exact quantity, owner and history; try a partial transfer and a repeated request.
- Upload: cover keep, delete, replace, and delete old + add new; a failed database write must not lose the old file.

## Verify
Run the kit's build (and test, if the repo has tests) for the touched solution, and the standard module's `check_module.py <folder>` on every touched layer folder; report the real output. SQL is checked by reading it against the DTO unless the maintainer runs it.
Handover: the scripts to run in order, the files to deploy, and static check, build, API, UI and database tests listed separately as done or not done.
