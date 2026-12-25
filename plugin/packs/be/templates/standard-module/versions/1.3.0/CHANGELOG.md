# Changelog — standard module

## 1.3.0
- `check_module.py` also flags blocking on async calls, `async void`, `Thread.Sleep`, `Console.Write`, empty catches, disabled TLS checks, SQL built from strings, errors classified by message text, an assistant tool that lets every cancellation escape, `SELECT *`, `:r`/`:setvar`, non-ASCII text without `N'...'`, a procedure defined twice and a data-fix script without a preview. Comments are ignored.
- The soft-delete check looks only at repositories, contexts and `DbSet`: `Remove(key)` on a collection is fine.
- Assistant tools and background workers may catch other exceptions when they log and return or store a code.
- One-off data corrections have their own script form (`CONTRACT.md` § 1 item 8).

## 1.2.0
- CRUD shape rebuilt on the team's newest shipped module (the older review document was out of date; export, import, workflow and options follow the standard's rules and other shipped features): every read and write is a stored procedure; no entity, `DbSet` or `Repository<T>()` in a new service.
- Errors: SPs `THROW 51401` (invalid data) and `51403` (no permission); the service maps `SqlException.Number` to `AppException` / `UnauthorizedAccessException`; no row = 404. The workflow result set with `StatusCode` is gone.
- Writes: three `SET` lines (`READ UNCOMMITTED` third), then `READ COMMITTED` right before `BEGIN TRANSACTION`, permission via `fn_API_CheckPermission`, audit name from the account, `UPDLOCK, HOLDLOCK`. Audit name and user come from the token, never the request.
- Shape: file-scoped namespaces, `CancellationToken`, `userId` only, one `Save` SP for create and update, `ProductListResponse` / `ProductDetailResponse`, controller `<Entity>Controller` with `api/[controller]` and `get-list-<kebab>` style routes.
- `scaffold.py` writes the 7 SP-first files; `check_module.py` bans `Repository<T>()` / EF and unmapped `catch (SqlException`, checks the isolation pattern per procedure, the permission check and `ALTER PROCEDURE`.
- Permission constants `<NAME>_MANAGEMENT` (kebab-case code, no prefix).
- No hard-coded business values; technical values are named constants.
- `check_module.py`: checks for assistant tools and library (rules and sample: `packs/be/assistant/`).

## 1.1.0
- Recipes in the sample: options by `OptionType`, Excel export, Excel import with a table-valued parameter, status workflow with lock + `ChangeNo` + history.
- `scaffold.py` generates the CRUD part from a JSON spec; `--config` takes the repo's folders and namespaces.
- `check_module.py`: write procedures use `READ COMMITTED`; more C# rules (`=>` on any member or its own line, EF chains split over lines, nested classes, `Task.CompletedTask`); `ALTER PROCEDURE` is checked too; a read-only SP must use `READ UNCOMMITTED`.
- Sample: permission constants `ACTIVITY_*`, config-option entity, length and category checks, `update` bumps `ChangeNo`, import validates inside its transaction, `OFFSET` cannot overflow, no size literal.

## 1.0.0
- First release for the backend (.NET) stack: sample feature `products` (controller, service split Base/Query/Crud, entity, DTOs, SQL script), contract, block list, slot map, registration snippets and `check_module.py`.
