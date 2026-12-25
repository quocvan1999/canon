# BLOCKLIST — standard module (.NET CRUD API) · 1.3.0

Use in review, in delegation specs (name this file instead of restating rules) and for self-check. A legacy feature edited in its own style is NOT a block (flag only mixing styles inside one feature). Details: `CONTRACT.md`. The mechanical rules are checked by `check_module.py` (§ 2).

## 1. Review must BLOCK
**A. C#**
- any `Repository<T>()`, EF/LINQ on a table or `SaveChangesAsync` in a new service (list, detail, create, update, delete, duplicate check): all go through stored procedures; a `TotalCountResponse`-style class; a total computed in C#
- validation, duplicate or option checks done in C# for an SP-driven module (the SP owns them); `[Required]`, `[MaxLength]`, validator classes
- a public service method with no `EnsurePermission` or no `CancellationToken`; a permission code not defined in `PermissionConstant`; a write SP with no `fn_API_CheckPermission`
- a `catch` that is not `catch (SqlException ex) when (ex.Number == ...)` mapping to `AppException`/`UnauthorizedAccessException` (exempt: assistant tools and background workers that log and return or store a code); an error classified by its message text; custom exception types; an edit to `AppException`, `ErrorHandlerMiddleware`, `JwtMiddleware` or `BaseService`; try/catch in a controller
- `{id:guid}`; a second endpoint for the same action; a `toggle-active` endpoint; an alias route; a controller that validates, maps or catches
- `IMemoryCache` or any cache; `Task.FromResult`/`Task.Run` to fake async; `.Result`/`.Wait()`/`GetAwaiter().GetResult()` on async work, `async void`, `Thread.Sleep`; a hand-opened `SqlConnection`; SQL built by interpolation or concatenation
- a swallowed exception; `Console.Write*`; a disabled TLS certificate check; a password, salt, token or secret returned in a response or written unmasked to a log
- expression-bodied members (`=>`); a file over 300 lines or a service that is not `partial` by responsibility; private DTO classes inside a service
- business rules, labels, thresholds or option lists hard-coded in C# when the SP/config table owns them; a fallback that invents data for a missing source
- hard-coded hosts, keys, connection strings, upload limits, role names or permission keys (use `PermissionConstant`; import headers, date formats, colors and scales come from the config table or template file when one exists, else a named `const`); a secret read or printed
- an export that uses a different filter or source than the list; an import that validates in C#, writes part of the file, or reports errors without the row number
- a status change that does not check status and `ChangeNo` inside the transaction, widens permission with `OR`, or takes the user from the request body (the user is always `userId` from the token)
- NOT a block: PDF export, upload, anonymous routes, per-user approval, background job, history tables, tests added → flag "no sample, needs the user's OK".

**B. SQL**
- `SELECT *` from a table or view; a query per row (N+1, from C# or a cursor); an object defined twice or before what it depends on, or a missing `GO` between objects; non-ASCII text without `N'...'`; `:r`/`:setvar`; `GO` inside dynamic SQL
- a data-fix script without `@IsPreview` on by default, the affected count and records, and a transaction; a child-row update not filtered by parent id and child id
- a procedure that does not start with the 3 `SET` lines in order (`READ UNCOMMITTED` third); a procedure that writes without `SET TRANSACTION ISOLATION LEVEL READ COMMITTED; BEGIN TRANSACTION;` and locks on what it checks; a read-only procedure at `READ COMMITTED`; a list SP without the 2 result sets, a total taken before the filter, unchecked page parameters or paging without a unique `ORDER BY` tie-breaker
- a failure that returns a status result set instead of `THROW 51401/51403`; the permission or audit name taken from a parameter instead of `@CurrentUserId`
- physical foreign keys; `DROP`/`DELETE`/`TRUNCATE` in an install script; a new fix/patch/update `.sql` file instead of editing the all-in-one script (a one-off `_DataFix_` for existing rows is allowed)
- `23:59:59` end-of-day filters; SP parameters, result-set order or column aliases that differ from the C# DTO
- a script run against a shared database without the user's explicit OK

## 2. Checks (`F` = a feature folder per layer, e.g. `Implements/<Area>`)
Run the script beside this file; it covers most mechanical rules above (not own-id duplicate checks, hard-coded hosts, a `toggle-active` route, N+1, SQL text split over lines, secrets in responses or logs, or a catch that logs nothing: read for those), so do not grep by hand:
```bash
python3 check_module.py "$F"
```
Every finding is a defect unless the line shows otherwise. A `note:` line (file near 300 lines) needs a split or a reason.

Then read, because no script can judge: list/detail/options/export of one screen use the same source and filter; SP params, result sets and aliases match the DTO; permission code and registration exist; the service never recomputes what the SP owns; the build passes.

## 3. How to report
Per finding: `file:line — rule — minimal fix` (usually "delete", "move into the SP", "inherit it"). No sample → "no sample, needs the user's OK"; do not block and do not invent.
