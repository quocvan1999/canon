# SLOTS — what the sample depends on · 1.2.0

The sample uses shared types from the host solution. Each is a **slot**: the behaviour the feature relies on. The repo's canon kit (`rules.md`, "Slots") maps every slot to the repo's real type/namespace/file or says "none". A repo without a slot: reuse its closest equivalent; if there is none, ask before creating a minimal one with the signature below. Never reshape the feature to fit.

## 1. Packages and runtime
ASP.NET Core (`Microsoft.AspNetCore.Mvc`), SQL Server through the repo's Unit of Work (stored procedures only), `Microsoft.Extensions.Caching.Memory` (only to satisfy `BaseService`); `EPPlus` (export/import); `Microsoft.Data.SqlClient` (table-valued parameters). The target framework and package versions are the repo's; never upgrade them.

## 2. Slots
| Slot | Used by | Contract the sample relies on |
| --- | --- | --- |
| `BaseController` (`Api.Controllers`) | controller | ctor `(IHttpContextAccessor)`; protected `userId` (Guid); `Ok(object? value, int totalRecord = 0)` wraps the standard response |
| `BaseService` (`Infrastructure`) | service | ctor `(IUnitOfWork, IMemoryCache)`; protected `_unitOfWork` |
| `IUnitOfWork` (`Common.UnitOfWork.UnitOfWorkPattern`) | service | `ExecuteStoreProcedureAsync<T>(name, Hashtable, CancellationToken)` → `List<T>`; `ExecuteStoreProcedureGetMultiTables(name, Hashtable)` and `(name, SqlParameter[])` (table-valued parameters) |
| `ToDataSetSimpleRead()` / `TryRead<T>()` (`Common.Utils`) | query | split the SP's result sets; `TryRead<int>()` = the total, `TryRead<T>()` = rows mapped by column alias |
| `dbo.fn_API_CheckPermission(@UserId, @Code, @Action)` (SQL) | SPs that write | returns 1 when the user holds the action (`'C'`, `'R'`, `'U'`, `'D'`) on the code |
| `dbo.SysAccounts` (SQL) | SPs that write | the acting account's display name (`FullName`) for the audit columns; the repo's own table and join |
| `AppException` (`Common.Authorization`) | service | maps to HTTP 400 in the error middleware |
| `MsUnAuthorException` (`Common.Authorization`) | service base | an empty user id from the token; mapped to HTTP 401 |
| `KeyNotFoundException` (BCL) | service | mapped to HTTP 404 by the error middleware |
| `IUserService.GetPermission(userId, code, ActivityPermissionType)` | service base | true when the user holds the activity on the code |
| `ActivityPermissionType` (`Common.Enum`) | service | `Read`, `Create`, `Update`, `Delete` |
| `PermissionConstant` (`Common.Constant`) | service base | `const string` permission codes |
| `IFormFile` (`Microsoft.AspNetCore.Http`) | import | the uploaded workbook |
| Service registration (`AddTransient<I…, …>`) | registration | the DI file where services are registered |

## 3. Behaviour the sample depends on (describe the real one in the kit)
- The error middleware turns `AppException` into 400 and `KeyNotFoundException` into 404 and wraps results in the standard response; controllers never catch. How `UnauthorizedAccessException` is mapped is the repo's: read it and say so in the kit.
- `Ok(...)` writes the standard envelope and request log; there is no separate result type.
- SP results are matched to DTOs by column alias; the first result set of a list SP is a single `TotalCount` column. `SqlException.Number` carries the `THROW` number.
- A repo whose list methods return the envelope from the service (`Utils.CreateResponseModel`) rather than a tuple: follow the kit; the SP, permission and soft-delete rules do not change.
