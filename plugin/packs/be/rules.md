# canon be (.NET API)

**Top directive:** copy the standard feature and write the minimum code. Real, compiled code: `packs/be/templates/standard-module/versions/<CURRENT>/src/`; open each sample file first. The kit maps names and register files, never overriding this.

- **New CRUD: generate it.** Write the spec to a temp file, run `python3 <canon root>/packs/be/templates/standard-module/versions/<CURRENT>/scaffold.py <solution root> <spec file>` (spec in its docstring; `--config <file>` if the header lists one), register, then copy only the recipes needed (export, import, workflow, options).
- **Every read and write is a stored procedure:** `EnsurePermission` first, `Hashtable` params, `ExecuteStoreProcedureAsync<T>` / `...GetMultiTables(...)?.ToDataSetSimpleRead()`, `CancellationToken`. No `Repository<T>()`, EF/LINQ, `SaveChangesAsync`, entity or `DbSet`.
- **Errors:** the SP `THROW`s 51401 (invalid data) or 51403 (no permission); the service maps `catch (SqlException ex) when (ex.Number == ...)` to `AppException` / `UnauthorizedAccessException`; no row = `KeyNotFoundException`. Validation, duplicates and audit live in the SP.
- **SP:** `SET XACT_ABORT ON; SET NOCOUNT ON; SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;`; a write sets `READ COMMITTED` right before `BEGIN TRANSACTION`, checks `fn_API_CheckPermission`, locks `UPDLOCK, HOLDLOCK`. List: 2 result sets (TotalCount, page with unique `ORDER BY`). No foreign keys. Fixes edit the all-in-one script; never run SQL on a shared DB.
- **Layout:** `<Entity>Controller` (`partial`, only `return Ok(...)`, `{id}` never `{id:guid}`), `I<Entity>Service`, service `Base`+`Crud`, DTOs, one SQL script, then register (DI, permission code). Each file <=1.5x its sample, <=300 lines.
- **Bans:** `=>` members, caching, `Task.FromResult`, `[Required]`/`[MaxLength]`, custom exceptions, edits to `AppException`, `ErrorHandlerMiddleware`, `JwtMiddleware`, `BaseService`, new packages, hard-coded permissions, roles, options, statuses, thresholds, hosts or keys (technical values: named `const`), reading `appsettings*.json`.
- Assistant/AI work: `/canon:assistant`. No sample (PDF, upload, anonymous route, job) → ask; legacy → keep its style.

Details by topic: `packs/be/rules-detail.md`.
