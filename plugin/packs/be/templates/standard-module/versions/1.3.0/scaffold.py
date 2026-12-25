#!/usr/bin/env python3
"""Generate a CRUD feature in the sample's shape: every read and write is a stored procedure.

  scaffold.py <solution root> <spec.json> [--config <scaffold.json>]

Spec: {"area":"Orders","entity":"Order","permission":"ORDER_MANAGEMENT","permissionCode":"order-management","active":true,
       "fields":[{"name":"Code","type":"string","required":true,"unique":true,"max":50,"search":true},
                 {"name":"Amount","type":"decimal"}]}
  permission = constant name (e.g. ORDER_MANAGEMENT); permissionCode = the code the permission system knows.
Types: string text int decimal bool date guid. `active` adds a bool IsActive (default true).
Config (kit): {"dirs": {...}, "namespaces": {...}} overrides DIRS / NAMESPACES below; unknown keys are ignored.
Writes only new files (never overwrites) and prints the register lines (DI, permission constant, SQL).
Export, import, workflow and options are not generated: copy their sample files.
"""
import json
import os
import re
import sys

DIRS = {
    "controller": "Api/Controllers/{Area}", "interface": "DomainService/Interfaces/{Area}",
    "service": "Infrastructure/Implements/{Area}", "request": "Model/Model/RequestModel/{Area}",
    "response": "Model/Model/ResponseModel/{Area}", "sql": "DatabaseScript/{Area}",
}
NAMESPACES = {
    "controller": "Api.Controllers", "interface": "DomainService.Interfaces", "service": "Infrastructure.Implements",
    "request": "Model.RequestModel", "response": "Model.ResponseModel",
    "userService": "DomainService.Interfaces.Users", "baseController": "Api.Controllers",
}
TYPES = {  # spec type -> (C#, SQL parameter/column)
    "string": ("string", "nvarchar(%d)"), "text": ("string", "nvarchar(%d)"), "int": ("int", "int"),
    "decimal": ("decimal", "decimal(18, 2)"), "bool": ("bool", "bit"), "date": ("DateTime", "datetime"),
    "guid": ("Guid", "uniqueidentifier"),
}


def fill(text, values):
    for key, value in values.items():
        text = text.replace("@@%s@@" % key, value)
    return text


def kebab(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


def field_info(field):
    kind = field.get("type", "string")
    if kind not in TYPES:
        sys.exit("unknown field type: %s" % kind)
    cs, sql = TYPES[kind]
    text = cs == "string"
    size = int(field.get("max", 1000 if kind == "text" else 250))
    required = bool(field.get("required")) or bool(field.get("unique")) or kind == "bool"
    return {
        "name": field["name"], "text": text, "required": required, "unique": bool(field.get("unique")),
        "max": size, "search": bool(field.get("search")) and text, "cs": cs,
        "csNull": cs + ("?" if not required and cs != "bool" else ""), "sql": sql % size if text else sql,
        "sqlParam": "nvarchar(max)" if text else sql,
        "sqlCol": (sql % size if text else sql) + (" NOT NULL" if required else " NULL"),
    }


def build(spec, config):
    area, entity = spec["area"], spec["entity"]
    fields = [field_info(f) for f in spec["fields"]]
    if spec.get("active", True) and not any(f["name"] == "IsActive" for f in fields):
        fields.append(field_info({"name": "IsActive", "type": "bool"}))
    dirs = dict(DIRS, **config.get("dirs", {}))
    ns = dict(NAMESPACES, **config.get("namespaces", {}))
    strings = [f for f in fields if f["text"]]
    searchable = [f for f in strings if f["search"]] or strings[:2]
    unique = next((f for f in fields if f["unique"]), None)
    code = spec.get("permissionCode") or sys.exit("spec needs permissionCode (the code the permission system knows)")
    where = " OR ".join("%s LIKE N'%%' + @Keyword + N'%%'" % f["name"] for f in searchable) or "1 = 0"
    names = [f["name"] for f in fields]
    checks = []
    for f in fields:
        if f["text"]:
            checks.append("    SET @%s = NULLIF(LTRIM(RTRIM(@%s)), N'');" % (f["name"], f["name"]))
    for f in fields:
        if f["text"] and f["required"]:
            checks.append("    IF @%s IS NULL OR LEN(@%s) > %d\n        THROW 51401, N'%s %s is required and has at most %d characters.', 1;" % (f["name"], f["name"], f["max"], entity, f["name"], f["max"]))
        elif f["text"]:
            checks.append("    IF LEN(@%s) > %d\n        THROW 51401, N'%s %s has at most %d characters.', 1;" % (f["name"], f["max"], entity, f["name"], f["max"]))
        elif f["required"]:
            checks.append("    IF @%s IS NULL\n        THROW 51401, N'%s %s is required.', 1;" % (f["name"], entity, f["name"]))
    dup = ""
    if unique:
        dup = ("    IF EXISTS (SELECT 1 FROM dbo.@@Area@@ WITH (UPDLOCK, HOLDLOCK)\n"
               "               WHERE %s = @%s AND IsDeleted = 0 AND (@Id IS NULL OR Id <> @Id))\n"
               "        THROW 51401, N'%s %s already exists.', 1;\n" % (unique["name"], unique["name"], entity, unique["name"]))
    v = {
        "Area": area, "Entity": entity, "kebab": kebab(entity), "PERMISSION": spec["permission"], "permissionCode": code,
        "NS_request": ns["request"], "NS_response": ns["response"], "NS_interface": ns["interface"],
        "NS_service": ns["service"], "NS_controller": ns["controller"], "NS_user": ns["userService"],
        "baseUsing": "using %s;\n" % ns["baseController"] if ns["baseController"] != ns["controller"] else "",
        "requestProps": "\n".join("    public %s? %s { get; set; }" % (f["cs"], f["name"]) for f in fields),
        "responseProps": "\n".join("    public %s %s { get; set; }%s" % (f["csNull"], f["name"], " = string.Empty;" if f["text"] and f["required"] else "") for f in fields),
        "cols": ", ".join(names), "where": where,
        "sqlCols": ",\n".join("        %s %s" % (f["name"], f["sqlCol"]) for f in fields),
        "sqlParams": ",\n".join("    @%s %s" % (f["name"], f["sqlParam"]) for f in fields),
        "checks": "\n".join(checks), "dup": dup,
        "setParams": "\n".join('            ["@%s"] = request.%s%s' % (f["name"], f["name"], "," if i < len(fields) - 1 else "") for i, f in enumerate(fields)),
        "insertCols": ", ".join(names), "insertVals": ", ".join("@" + n for n in names),
        "updateSet": ", ".join("%s = @%s" % (n, n) for n in names),
        "uniqueIdx": ("\nIF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id = OBJECT_ID(N'dbo.@@Area@@') AND name = N'UX_@@Area@@_%s')\n    CREATE UNIQUE INDEX UX_@@Area@@_%s ON dbo.@@Area@@(%s) WHERE IsDeleted = 0;\nGO\n" % (unique["name"], unique["name"], unique["name"])) if unique else "",
    }
    for key in ("uniqueIdx", "dup"):
        v[key] = fill(v[key], v)
    return v, dirs


def files(v, dirs):
    e = v["Entity"]
    def path(kind, name):
        return os.path.join(dirs[kind].format(Area=v["Area"]), name)
    return {
        path("request", e + "Request.cs"): REQUEST, path("response", e + "Response.cs"): RESPONSE,
        path("interface", "I%sService.cs" % e): INTERFACE, path("service", "%sService.Base.cs" % e): SERVICE_BASE,
        path("service", "%sService.Crud.cs" % e): SERVICE_CRUD, path("controller", "%sController.cs" % e): CONTROLLER,
        path("sql", "%s_All_In_One.sql" % v["Area"]): SQL,
    }


REQUEST = """namespace @@NS_request@@.@@Area@@;

public class @@Entity@@Request
{
@@requestProps@@
}
"""
RESPONSE = """namespace @@NS_response@@.@@Area@@;

public class @@Entity@@ListResponse
{
    public Guid Id { get; set; }
@@responseProps@@
    public DateTime CreatedDate { get; set; }
    public string? Creator { get; set; }
}

public class @@Entity@@DetailResponse : @@Entity@@ListResponse
{
    public DateTime? UpdatedDate { get; set; }
    public string? Modifier { get; set; }
}
"""
INTERFACE = """using @@NS_request@@.@@Area@@;
using @@NS_response@@.@@Area@@;

namespace @@NS_interface@@.@@Area@@;

public interface I@@Entity@@Service
{
    Task<(List<@@Entity@@ListResponse> Data, int Total)> GetList(Guid userId, string? keyword, int pageIndex,
        int pageSize, CancellationToken cancellationToken);
    Task<@@Entity@@DetailResponse> GetDetail(Guid userId, Guid id, CancellationToken cancellationToken);
    Task<Guid> Create(Guid userId, @@Entity@@Request request, CancellationToken cancellationToken);
    Task<Guid> Update(Guid userId, Guid id, @@Entity@@Request request, CancellationToken cancellationToken);
    Task<bool> Delete(Guid userId, Guid id, CancellationToken cancellationToken);
}
"""
SERVICE_BASE = """using Common.Authorization;
using Common.Constant;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using @@NS_interface@@.@@Area@@;
using @@NS_user@@;
using Microsoft.Extensions.Caching.Memory;

namespace @@NS_service@@.@@Area@@;

public partial class @@Entity@@Service : BaseService, I@@Entity@@Service
{
    // Error numbers the stored procedures THROW; the service turns them into exceptions.
    private const int ValidationError = 51401;
    private const int PermissionError = 51403;
    private const string NotFound = "@@Entity@@ not found.";

    private readonly IUserService _userService;

    public @@Entity@@Service(IUnitOfWork unitOfWork, IMemoryCache memoryCache, IUserService userService)
        : base(unitOfWork, memoryCache)
    {
        _userService = userService;
    }

    private void EnsurePermission(Guid userId, ActivityPermissionType activity,
        string permissionCode = PermissionConstant.@@PERMISSION@@)
    {
        if (userId == Guid.Empty)
        {
            throw new MsUnAuthorException("Invalid session.");
        }
        if (!_userService.GetPermission(userId, permissionCode, activity))
        {
            throw new UnauthorizedAccessException("You do not have permission to do this.");
        }
    }
}
"""
SERVICE_CRUD = """using System.Collections;
using Common.Authorization;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using Common.Utils;
using Microsoft.Data.SqlClient;
using @@NS_request@@.@@Area@@;
using @@NS_response@@.@@Area@@;

namespace @@NS_service@@.@@Area@@;

public partial class @@Entity@@Service
{
    public async Task<(List<@@Entity@@ListResponse> Data, int Total)> GetList(Guid userId, string? keyword,
        int pageIndex, int pageSize, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Read);
        cancellationToken.ThrowIfCancellationRequested();
        var parameters = new Hashtable
        {
            ["@Keyword"] = keyword,
            ["@PageIndex"] = pageIndex,
            ["@PageSize"] = pageSize
        };
        try
        {
            var ds = _unitOfWork.ExecuteStoreProcedureGetMultiTables("API_USP_@@Area@@_GetList", parameters)
                ?.ToDataSetSimpleRead();
            var total = ds?.TryRead<int>()?.FirstOrDefault() ?? 0;
            var data = ds?.TryRead<@@Entity@@ListResponse>()?.ToList() ?? new List<@@Entity@@ListResponse>();
            return (data, total);
        }
        catch (SqlException ex) when (ex.Number == ValidationError)
        {
            throw new AppException(ex.Message);
        }
    }

    public async Task<@@Entity@@DetailResponse> GetDetail(Guid userId, Guid id, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Read);
        var rows = await _unitOfWork.ExecuteStoreProcedureAsync<@@Entity@@DetailResponse>(
            "API_USP_@@Area@@_GetDetail", new Hashtable { ["@Id"] = id }, cancellationToken);
        return rows.FirstOrDefault() ?? throw new KeyNotFoundException(NotFound);
    }

    public async Task<Guid> Create(Guid userId, @@Entity@@Request request, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Create);
        return await Save(userId, null, request, cancellationToken);
    }

    public async Task<Guid> Update(Guid userId, Guid id, @@Entity@@Request request, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Update);
        return await Save(userId, id, request, cancellationToken);
    }

    private async Task<Guid> Save(Guid userId, Guid? id, @@Entity@@Request request, CancellationToken cancellationToken)
    {
        var parameters = new Hashtable
        {
            ["@CurrentUserId"] = userId,
            ["@Id"] = id,
@@setParams@@
        };
        try
        {
            var rows = await _unitOfWork.ExecuteStoreProcedureAsync<Guid>("API_USP_@@Area@@_Save", parameters,
                cancellationToken);
            if (rows.Count == 0)
            {
                throw new KeyNotFoundException(NotFound);
            }
            return rows[0];
        }
        catch (SqlException ex) when (ex.Number == ValidationError)
        {
            throw new AppException(ex.Message);
        }
        catch (SqlException ex) when (ex.Number == PermissionError)
        {
            throw new UnauthorizedAccessException(ex.Message);
        }
    }

    public async Task<bool> Delete(Guid userId, Guid id, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Delete);
        var parameters = new Hashtable
        {
            ["@CurrentUserId"] = userId,
            ["@Id"] = id
        };
        try
        {
            var rows = await _unitOfWork.ExecuteStoreProcedureAsync<Guid>("API_USP_@@Area@@_Delete", parameters,
                cancellationToken);
            if (rows.Count == 0)
            {
                throw new KeyNotFoundException(NotFound);
            }
            return true;
        }
        catch (SqlException ex) when (ex.Number == PermissionError)
        {
            throw new UnauthorizedAccessException(ex.Message);
        }
    }
}
"""
CONTROLLER = """@@baseUsing@@using @@NS_interface@@.@@Area@@;
using @@NS_request@@.@@Area@@;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;

namespace @@NS_controller@@.@@Area@@;

[ApiController]
[Route("api/[controller]")]
public partial class @@Entity@@Controller : BaseController
{
    private readonly I@@Entity@@Service _service;

    public @@Entity@@Controller(IHttpContextAccessor accessor, I@@Entity@@Service service) : base(accessor)
    {
        _service = service;
    }

    /// <summary>Paged list by keyword (@@permissionCode@@, R).</summary>
    [HttpGet("get-list-@@kebab@@")]
    public async Task<IActionResult> GetList(string? keyword, int pageIndex = 1, int pageSize = 10)
    {
        var result = await _service.GetList(userId, keyword, pageIndex, pageSize, HttpContext.RequestAborted);
        return Ok(result.Data, result.Total);
    }

    /// <summary>Detail (@@permissionCode@@, R).</summary>
    [HttpGet("get-detail-@@kebab@@/{id}")]
    public async Task<IActionResult> GetDetail(Guid id)
    {
        var result = await _service.GetDetail(userId, id, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Create (@@permissionCode@@, C).</summary>
    [HttpPost("create-@@kebab@@")]
    public async Task<IActionResult> Create([FromBody] @@Entity@@Request request)
    {
        var result = await _service.Create(userId, request, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Update (@@permissionCode@@, U).</summary>
    [HttpPut("update-@@kebab@@/{id}")]
    public async Task<IActionResult> Update(Guid id, [FromBody] @@Entity@@Request request)
    {
        var result = await _service.Update(userId, id, request, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Soft delete (@@permissionCode@@, D).</summary>
    [HttpDelete("delete-@@kebab@@/{id}")]
    public async Task<IActionResult> Delete(Guid id)
    {
        var result = await _service.Delete(userId, id, HttpContext.RequestAborted);
        return Ok(result);
    }
}
"""
SQL = """-- @@Area@@: table and stored procedures. One canonical definition per object.
-- Edit this file for every fix; never add a separate fix/patch script. Upgrade an existing database with
-- IF COL_LENGTH(...) IS NULL ALTER TABLE ... ADD blocks in this same file.
-- No physical foreign keys. SQL Server 2016 SP1+ (CREATE OR ALTER).
-- Needs dbo.fn_API_CheckPermission(@UserId, @Code, @Action 'C'/'R'/'U'/'D') and dbo.SysAccounts (FullName).
-- Error numbers: 51401 = invalid data (service: 400), 51403 = no permission (403). No row returned = not found (404).

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET ARITHABORT ON;
SET NUMERIC_ROUNDABORT OFF;
GO

IF OBJECT_ID(N'dbo.@@Area@@', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.@@Area@@
    (
        Id uniqueidentifier NOT NULL CONSTRAINT PK_@@Area@@ PRIMARY KEY,
@@sqlCols@@,
        IsDeleted bit NOT NULL CONSTRAINT DF_@@Area@@_IsDeleted DEFAULT (0),
        CreatedDate datetime NOT NULL,
        UpdatedDate datetime NULL,
        Creator nvarchar(250) NULL,
        Modifier nvarchar(250) NULL,
        CreatedById uniqueidentifier NULL,
        UpdatedById uniqueidentifier NULL
    );
END;
GO
@@uniqueIdx@@
CREATE OR ALTER PROCEDURE dbo.API_USP_@@Area@@_GetList
    @Keyword nvarchar(255) = NULL,
    @PageIndex int = 1,
    @PageSize int = 10
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    IF ISNULL(@PageIndex, 0) < 1 OR ISNULL(@PageSize, 0) < 1
        THROW 51401, N'PageIndex and PageSize must be greater than 0.', 1;

    SET @Keyword = LTRIM(RTRIM(ISNULL(@Keyword, N'')));
    IF LEN(@Keyword) > 250
        THROW 51401, N'The keyword is too long.', 1;

    SELECT Id, @@cols@@, CreatedDate, Creator
    INTO #Rows
    FROM dbo.@@Area@@ WITH (READCOMMITTEDLOCK)
    WHERE IsDeleted = 0 AND (@Keyword = N'' OR @@where@@);

    SELECT @@ROWCOUNT AS TotalCount;

    SELECT Id, @@cols@@, CreatedDate, Creator
    FROM #Rows
    ORDER BY CreatedDate DESC, Id DESC
    OFFSET (CONVERT(bigint, @PageIndex) - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY;
END;
GO

CREATE OR ALTER PROCEDURE dbo.API_USP_@@Area@@_GetDetail
    @Id uniqueidentifier
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SELECT Id, @@cols@@, CreatedDate, Creator, UpdatedDate, Modifier
    FROM dbo.@@Area@@ WITH (READCOMMITTEDLOCK)
    WHERE Id = @Id AND IsDeleted = 0;
END;
GO

-- Create (@Id NULL) or update. Validation first, then permission, locks and writes in one transaction.
CREATE OR ALTER PROCEDURE dbo.API_USP_@@Area@@_Save
    @CurrentUserId uniqueidentifier,
    @Id uniqueidentifier,
@@sqlParams@@
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

@@checks@@

    DECLARE @Action varchar(1) = CASE WHEN @Id IS NULL THEN 'C' ELSE 'U' END, @AuditName nvarchar(255), @Now datetime = GETDATE();
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId, '@@permissionCode@@', @Action), 0) <> 1
        THROW 51403, N'You do not have permission to save.', 1;

    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    IF @Id IS NOT NULL AND NOT EXISTS
        (SELECT 1 FROM dbo.@@Area@@ WITH (UPDLOCK, HOLDLOCK) WHERE Id = @Id AND IsDeleted = 0)
    BEGIN
        COMMIT TRANSACTION;
        RETURN;
    END;
@@dup@@
    IF @Action = 'C'
    BEGIN
        SET @Id = NEWID();
        INSERT dbo.@@Area@@ (Id, @@insertCols@@, IsDeleted, CreatedDate, CreatedById, Creator)
        VALUES (@Id, @@insertVals@@, 0, @Now, @CurrentUserId, @AuditName);
    END
    ELSE
        UPDATE dbo.@@Area@@
        SET @@updateSet@@, UpdatedDate = @Now, UpdatedById = @CurrentUserId, Modifier = @AuditName
        WHERE Id = @Id AND IsDeleted = 0;

    COMMIT TRANSACTION;
    SELECT @Id AS Id;
END;
GO

CREATE OR ALTER PROCEDURE dbo.API_USP_@@Area@@_Delete
    @CurrentUserId uniqueidentifier,
    @Id uniqueidentifier
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId, '@@permissionCode@@', 'D'), 0) <> 1
        THROW 51403, N'You do not have permission to delete.', 1;

    DECLARE @AuditName nvarchar(255);
    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    UPDATE dbo.@@Area@@
    SET IsDeleted = 1, UpdatedDate = GETDATE(), UpdatedById = @CurrentUserId, Modifier = @AuditName
    WHERE Id = @Id AND IsDeleted = 0;
    DECLARE @Affected int = @@ROWCOUNT;

    COMMIT TRANSACTION;
    IF @Affected = 1 SELECT @Id AS Id;
END;
GO
"""


def main():
    args = sys.argv[1:]
    config = {}
    if "--config" in args:
        at = args.index("--config")
        with open(args[at + 1], encoding="utf-8") as f:
            config = json.load(f)
        del args[at:at + 2]
    if len(args) != 2 or not os.path.isdir(args[0]):
        sys.exit(__doc__)
    root = args[0]
    with open(args[1], encoding="utf-8") as f:
        spec = json.load(f)
    values, dirs = build(spec, config)
    plan = {os.path.join(root, rel): fill(template, values) for rel, template in files(values, dirs).items()}
    clash = [p for p in plan if os.path.exists(p)]
    if clash:
        sys.exit("refusing to overwrite:\n  " + "\n  ".join(clash))
    for path, text in plan.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote " + os.path.relpath(path, root))
    print("\nRegister (edit these files yourself):")
    print("  PermissionConstant: public const string %(PERMISSION)s = \"%(permissionCode)s\";" % values)
    print("  DI:                 services.AddTransient<I%(Entity)sService, %(Entity)sService>();" % values)
    print("  SQL:                run DatabaseScript/%(Area)s/%(Area)s_All_In_One.sql (maintainer, not an agent)" % values)


if __name__ == "__main__":
    main()
