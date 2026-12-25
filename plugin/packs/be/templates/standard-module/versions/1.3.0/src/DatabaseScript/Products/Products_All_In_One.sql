-- Products: tables, table type and stored procedures. One canonical definition per object.
-- Edit this file for every fix; never add a separate fix/patch script.
-- No physical foreign keys: relations are kept by the service and JOINs.
-- Needs SQL Server 2016 SP1+ (CREATE OR ALTER). On an older server write IF OBJECT_ID(...) IS NULL EXEC('CREATE PROCEDURE ...') then ALTER PROCEDURE.
-- A database that already ran an older version is upgraded by the guarded ALTER TABLE blocks below; add one per new column.
-- Needs dbo.fn_API_CheckPermission(@UserId, @Code, @Action 'C'/'R'/'U'/'D') and dbo.SysAccounts (FullName): the repo's own (SLOTS § 2).
-- Error numbers: 51401 = invalid data (service: 400), 51403 = no permission (service: 403). No row returned = not found (404).
-- Status: 1 Draft, 2 Submitted, 3 Approved, 4 Rejected. Drop Status/ChangeNo/history if the feature has no workflow.

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET ARITHABORT ON;
SET NUMERIC_ROUNDABORT OFF;
GO

IF OBJECT_ID(N'[dbo].[Products]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[Products]
    (
        [Id]           UNIQUEIDENTIFIER NOT NULL CONSTRAINT [PK_Products] PRIMARY KEY,
        [Code]         NVARCHAR(50)     NOT NULL,
        [Name]         NVARCHAR(250)    NOT NULL,
        [Price]        DECIMAL(18, 2)   NOT NULL CONSTRAINT [DF_Products_Price] DEFAULT (0),
        [IsActive]     BIT              NOT NULL CONSTRAINT [DF_Products_IsActive] DEFAULT (1),
        [CategoryCode] NVARCHAR(50)     NULL,
        [Description]  NVARCHAR(1000)   NULL,
        [Status]       INT              NOT NULL CONSTRAINT [DF_Products_Status] DEFAULT (1),
        [ChangeNo]     INT              NOT NULL CONSTRAINT [DF_Products_ChangeNo] DEFAULT (0),
        [IsDeleted]    BIT              NOT NULL CONSTRAINT [DF_Products_IsDeleted] DEFAULT (0),
        [CreatedDate]  DATETIME         NOT NULL,
        [UpdatedDate]  DATETIME         NULL,
        [Creator]      NVARCHAR(250)    NULL,
        [Modifier]     NVARCHAR(250)    NULL,
        [CreatedById]  UNIQUEIDENTIFIER NULL,
        [UpdatedById]  UNIQUEIDENTIFIER NULL
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'UX_Products_Code' AND object_id = OBJECT_ID(N'[dbo].[Products]'))
BEGIN
    CREATE UNIQUE INDEX [UX_Products_Code] ON [dbo].[Products] ([Code]) WHERE [IsDeleted] = 0;
END
GO

IF COL_LENGTH(N'dbo.Products', N'CategoryCode') IS NULL ALTER TABLE [dbo].[Products] ADD [CategoryCode] NVARCHAR(50) NULL;
IF COL_LENGTH(N'dbo.Products', N'Status') IS NULL ALTER TABLE [dbo].[Products] ADD [Status] INT NOT NULL CONSTRAINT [DF_Products_Status] DEFAULT (1);
IF COL_LENGTH(N'dbo.Products', N'ChangeNo') IS NULL ALTER TABLE [dbo].[Products] ADD [ChangeNo] INT NOT NULL CONSTRAINT [DF_Products_ChangeNo] DEFAULT (0);
GO

IF OBJECT_ID(N'[dbo].[ProductConfigOptions]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[ProductConfigOptions]
    (
        [Id]          UNIQUEIDENTIFIER NOT NULL CONSTRAINT [PK_ProductConfigOptions] PRIMARY KEY,
        [OptionType]  NVARCHAR(50)     NOT NULL,
        [Code]        NVARCHAR(50)     NOT NULL,
        [Name]        NVARCHAR(250)    NOT NULL,
        [Description] NVARCHAR(1000)   NULL,
        [MappedCodes] NVARCHAR(1000)   NULL,
        [SortOrder]   INT              NOT NULL CONSTRAINT [DF_ProductConfigOptions_SortOrder] DEFAULT (0),
        [Active]      BIT              NOT NULL CONSTRAINT [DF_ProductConfigOptions_Active] DEFAULT (1),
        [IsDeleted]   BIT              NOT NULL CONSTRAINT [DF_ProductConfigOptions_IsDeleted] DEFAULT (0),
        [CreatedDate] DATETIME         NOT NULL,
        [UpdatedDate] DATETIME         NULL,
        [Creator]     NVARCHAR(250)    NULL,
        [Modifier]    NVARCHAR(250)    NULL,
        [CreatedById] UNIQUEIDENTIFIER NULL,
        [UpdatedById] UNIQUEIDENTIFIER NULL
    );
    CREATE UNIQUE INDEX [UX_ProductConfigOptions_Type_Code] ON [dbo].[ProductConfigOptions] ([OptionType], [Code]) WHERE [IsDeleted] = 0;
END
GO

IF OBJECT_ID(N'[dbo].[ProductStatusHistories]', N'U') IS NULL
BEGIN
    CREATE TABLE [dbo].[ProductStatusHistories]
    (
        [Id]           UNIQUEIDENTIFIER NOT NULL CONSTRAINT [PK_ProductStatusHistories] PRIMARY KEY,
        [ProductId]    UNIQUEIDENTIFIER NOT NULL,
        [Action]       NVARCHAR(20)     NOT NULL,
        [FromStatus]   INT              NOT NULL,
        [ToStatus]     INT              NOT NULL,
        [Note]         NVARCHAR(1000)   NULL,
        [ActionById]   UNIQUEIDENTIFIER NOT NULL,
        [ActionByName] NVARCHAR(250)    NULL,
        [ActionDate]   DATETIME         NOT NULL
    );
    CREATE INDEX [IX_ProductStatusHistories_ProductId] ON [dbo].[ProductStatusHistories] ([ProductId], [ActionDate]);
END
GO

IF TYPE_ID(N'dbo.ProductImportTableType') IS NULL
BEGIN
    CREATE TYPE [dbo].[ProductImportTableType] AS TABLE
    (
        [RowNo]        INT             NOT NULL,
        [Code]         NVARCHAR(4000)  NULL,
        [Name]         NVARCHAR(4000)  NULL,
        [Price]        NVARCHAR(4000)  NULL,
        [CategoryCode] NVARCHAR(4000)  NULL,
        [Description]  NVARCHAR(4000)  NULL
    );
END
GO

CREATE OR ALTER PROCEDURE dbo.API_USP_Products_GetList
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

    -- Materialize the filtered rows once so the count and the page use the same rows.
    SELECT Id, Code, Name, Price, IsActive, CategoryCode, Status, ChangeNo, CreatedDate, Creator
    INTO #Products
    FROM dbo.Products WITH (READCOMMITTEDLOCK)
    WHERE IsDeleted = 0
      AND (@Keyword = N'' OR Code LIKE N'%' + @Keyword + N'%' OR Name LIKE N'%' + @Keyword + N'%');

    SELECT @@ROWCOUNT AS TotalCount;

    SELECT Id, Code, Name, Price, IsActive, CategoryCode, Status, ChangeNo, CreatedDate, Creator
    FROM #Products
    ORDER BY CreatedDate DESC, Id DESC
    OFFSET (CONVERT(bigint, @PageIndex) - 1) * @PageSize ROWS FETCH NEXT @PageSize ROWS ONLY;
END;
GO

CREATE OR ALTER PROCEDURE dbo.API_USP_Products_GetDetail
    @Id uniqueidentifier
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SELECT Id, Code, Name, Price, IsActive, CategoryCode, Description, Status, ChangeNo,
           CreatedDate, Creator, UpdatedDate, Modifier
    FROM dbo.Products WITH (READCOMMITTEDLOCK)
    WHERE Id = @Id AND IsDeleted = 0;
END;
GO

-- Options of one type (dropdowns). Same codes the Save and Import procedures validate against.
CREATE OR ALTER PROCEDURE dbo.API_USP_Products_GetOptions
    @OptionType nvarchar(50)
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SELECT Code AS [Value], Name AS [Label]
    FROM dbo.ProductConfigOptions WITH (READCOMMITTEDLOCK)
    WHERE OptionType = @OptionType AND IsDeleted = 0 AND Active = 1
    ORDER BY SortOrder, Name, Code;
END;
GO

-- Create (@Id NULL) or update. Validation first, then permission, locks and writes in one transaction.
CREATE OR ALTER PROCEDURE dbo.API_USP_Products_Save
    @CurrentUserId uniqueidentifier,
    @Id uniqueidentifier,
    @Code nvarchar(max),
    @Name nvarchar(max),
    @Price decimal(18, 2),
    @IsActive bit,
    @CategoryCode nvarchar(max),
    @Description nvarchar(max)
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SET @Code = LTRIM(RTRIM(@Code));
    SET @Name = LTRIM(RTRIM(@Name));
    SET @CategoryCode = NULLIF(LTRIM(RTRIM(@CategoryCode)), N'');
    SET @Description = NULLIF(LTRIM(RTRIM(@Description)), N'');
    IF NULLIF(@Code, N'') IS NULL OR LEN(@Code) > 50
        THROW 51401, N'Product code is required and has at most 50 characters.', 1;
    IF NULLIF(@Name, N'') IS NULL OR LEN(@Name) > 250
        THROW 51401, N'Product name is required and has at most 250 characters.', 1;
    IF @Price IS NULL OR @Price < 0
        THROW 51401, N'Price cannot be negative.', 1;
    IF @IsActive IS NULL
        THROW 51401, N'Choose the active state.', 1;
    IF LEN(@CategoryCode) > 50 OR LEN(@Description) > 1000
        THROW 51401, N'A value is too long.', 1;

    DECLARE @Action varchar(1) = CASE WHEN @Id IS NULL THEN 'C' ELSE 'U' END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId, 'product-management', @Action), 0) <> 1
        THROW 51403, N'You do not have permission to save products.', 1;

    DECLARE @AuditName nvarchar(255);
    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    IF @CategoryCode IS NOT NULL AND NOT EXISTS
        (SELECT 1 FROM dbo.ProductConfigOptions WITH (HOLDLOCK)
         WHERE OptionType = N'Category' AND Code = @CategoryCode AND Active = 1 AND IsDeleted = 0)
        THROW 51401, N'Category does not exist.', 1;

    IF @Id IS NOT NULL AND NOT EXISTS
        (SELECT 1 FROM dbo.Products WITH (UPDLOCK, HOLDLOCK) WHERE Id = @Id AND IsDeleted = 0)
    BEGIN
        COMMIT TRANSACTION;
        RETURN;
    END;

    IF EXISTS (SELECT 1 FROM dbo.Products WITH (UPDLOCK, HOLDLOCK)
               WHERE Code = @Code AND IsDeleted = 0 AND (@Id IS NULL OR Id <> @Id))
        THROW 51401, N'Product code already exists.', 1;

    DECLARE @Now datetime = GETDATE();
    IF @Action = 'C'
    BEGIN
        SET @Id = NEWID();
        INSERT dbo.Products (Id, Code, Name, Price, IsActive, CategoryCode, Description, Status, ChangeNo,
                             IsDeleted, CreatedDate, CreatedById, Creator)
        VALUES (@Id, @Code, @Name, @Price, @IsActive, @CategoryCode, @Description, 1, 0,
                0, @Now, @CurrentUserId, @AuditName);
    END
    ELSE
        UPDATE dbo.Products
        SET Code = @Code, Name = @Name, Price = @Price, IsActive = @IsActive, CategoryCode = @CategoryCode,
            Description = @Description, ChangeNo = ChangeNo + 1,
            UpdatedDate = @Now, UpdatedById = @CurrentUserId, Modifier = @AuditName
        WHERE Id = @Id AND IsDeleted = 0;

    COMMIT TRANSACTION;
    SELECT @Id AS Id;
END;
GO

CREATE OR ALTER PROCEDURE dbo.API_USP_Products_Delete
    @CurrentUserId uniqueidentifier,
    @Id uniqueidentifier
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId, 'product-management', 'D'), 0) <> 1
        THROW 51403, N'You do not have permission to delete products.', 1;

    DECLARE @AuditName nvarchar(255);
    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    UPDATE dbo.Products
    SET IsDeleted = 1, IsActive = 0, UpdatedDate = GETDATE(), UpdatedById = @CurrentUserId, Modifier = @AuditName
    WHERE Id = @Id AND IsDeleted = 0;
    DECLARE @Affected int = @@ROWCOUNT;

    COMMIT TRANSACTION;
    IF @Affected = 1 SELECT @Id AS Id;
END;
GO

-- Import: every row is validated inside the transaction; all rows are inserted or none.
-- Result sets: Imported, then Errors (RowNo, Message). A rejected file is a result, not an exception.
CREATE OR ALTER PROCEDURE dbo.API_USP_Products_Import
    @CurrentUserId uniqueidentifier,
    @Rows dbo.ProductImportTableType READONLY
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    DECLARE @Errors TABLE (RowNo int NOT NULL, [Message] nvarchar(500) NOT NULL);
    DECLARE @Imported int = 0;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId, 'product-management', 'C'), 0) <> 1
        THROW 51403, N'You do not have permission to import products.', 1;

    DECLARE @AuditName nvarchar(255);
    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    INSERT @Errors (RowNo, [Message])
    SELECT RowNo, N'Code is required.' FROM @Rows WHERE NULLIF(LTRIM(RTRIM(Code)), N'') IS NULL
    UNION ALL
    SELECT RowNo, N'Code is too long.' FROM @Rows WHERE LEN(LTRIM(RTRIM(Code))) > 50
    UNION ALL
    SELECT RowNo, N'Name is required.' FROM @Rows WHERE NULLIF(LTRIM(RTRIM(Name)), N'') IS NULL
    UNION ALL
    SELECT RowNo, N'Name is too long.' FROM @Rows WHERE LEN(LTRIM(RTRIM(Name))) > 250
    UNION ALL
    SELECT RowNo, N'Description is too long.' FROM @Rows WHERE LEN(LTRIM(RTRIM(Description))) > 1000
    UNION ALL
    SELECT RowNo, N'Price must be a number that is not negative.' FROM @Rows
    WHERE TRY_CONVERT(decimal(18, 2), LTRIM(RTRIM(Price))) IS NULL
       OR TRY_CONVERT(decimal(18, 2), LTRIM(RTRIM(Price))) < 0
    UNION ALL
    SELECT r.RowNo, N'Code is repeated in the file.' FROM @Rows r
    WHERE NULLIF(LTRIM(RTRIM(r.Code)), N'') IS NOT NULL
      AND (SELECT COUNT(1) FROM @Rows x WHERE LTRIM(RTRIM(x.Code)) = LTRIM(RTRIM(r.Code))) > 1
    UNION ALL
    SELECT r.RowNo, N'Code already exists.' FROM @Rows r
    WHERE EXISTS (SELECT 1 FROM dbo.Products p WITH (UPDLOCK, HOLDLOCK)
                  WHERE p.IsDeleted = 0 AND p.Code = LTRIM(RTRIM(r.Code)))
    UNION ALL
    SELECT r.RowNo, N'Category does not exist.' FROM @Rows r
    WHERE NULLIF(LTRIM(RTRIM(r.CategoryCode)), N'') IS NOT NULL
      AND NOT EXISTS (SELECT 1 FROM dbo.ProductConfigOptions o WITH (HOLDLOCK)
                      WHERE o.IsDeleted = 0 AND o.Active = 1 AND o.OptionType = N'Category'
                        AND o.Code = LTRIM(RTRIM(r.CategoryCode)));

    IF NOT EXISTS (SELECT 1 FROM @Errors)
    BEGIN
        INSERT dbo.Products (Id, Code, Name, Price, IsActive, CategoryCode, Description, Status, ChangeNo,
                             IsDeleted, CreatedDate, CreatedById, Creator)
        SELECT NEWID(), LTRIM(RTRIM(Code)), LTRIM(RTRIM(Name)), TRY_CONVERT(decimal(18, 2), LTRIM(RTRIM(Price))), 1,
               NULLIF(LTRIM(RTRIM(CategoryCode)), N''), NULLIF(LTRIM(RTRIM(Description)), N''), 1, 0,
               0, GETDATE(), @CurrentUserId, @AuditName
        FROM @Rows;
        SET @Imported = @@ROWCOUNT;
    END;

    COMMIT TRANSACTION;
    SELECT @Imported AS Imported;
    SELECT RowNo, [Message] FROM @Errors ORDER BY RowNo, [Message];
END;
GO

-- Workflow: Draft/Rejected -> Submitted -> Approved or Rejected. The row is locked, the status and the
-- caller's ChangeNo are checked, then status, ChangeNo and history change in one transaction.
CREATE OR ALTER PROCEDURE dbo.API_USP_Products_ChangeStatus
    @CurrentUserId uniqueidentifier,
    @Id uniqueidentifier,
    @Action nvarchar(20),
    @ExpectedChangeNo int,
    @Note nvarchar(1000)
AS
BEGIN
    SET XACT_ABORT ON;
    SET NOCOUNT ON;
    SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

    SET @Action = LOWER(LTRIM(RTRIM(@Action)));
    IF @Action IS NULL OR @Action NOT IN (N'submit', N'approve', N'reject')
        THROW 51401, N'The action must be submit, approve or reject.', 1;
    IF LEN(@Note) > 1000
        THROW 51401, N'The note is too long.', 1;

    DECLARE @Status int, @ChangeNo int, @NewStatus int, @Now datetime = GETDATE();
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    BEGIN TRANSACTION;

    IF ISNULL(dbo.fn_API_CheckPermission(@CurrentUserId,
           CASE WHEN @Action = N'submit' THEN 'product-management' ELSE 'product-approve' END, 'U'), 0) <> 1
        THROW 51403, N'You do not have permission to do this action.', 1;

    DECLARE @AuditName nvarchar(255);
    SELECT @AuditName = NULLIF(LTRIM(RTRIM(a.FullName)), N'')
    FROM dbo.SysAccounts a
    WHERE a.Id = @CurrentUserId AND a.IsDeleted = 0;
    IF @AuditName IS NULL
        THROW 51403, N'The acting account cannot be identified.', 1;

    SELECT @Status = Status, @ChangeNo = ChangeNo
    FROM dbo.Products WITH (UPDLOCK, HOLDLOCK)
    WHERE Id = @Id AND IsDeleted = 0;

    IF @Status IS NULL
    BEGIN
        COMMIT TRANSACTION;
        RETURN;
    END;
    IF @ExpectedChangeNo IS NOT NULL AND @ExpectedChangeNo <> @ChangeNo
        THROW 51401, N'The product changed. Reload and try again.', 1;

    SET @NewStatus = CASE
        WHEN @Action = N'submit' AND @Status IN (1, 4) THEN 2
        WHEN @Action = N'approve' AND @Status = 2 THEN 3
        WHEN @Action = N'reject' AND @Status = 2 THEN 4
    END;
    IF @NewStatus IS NULL
        THROW 51401, N'This action is not allowed in the current status.', 1;

    UPDATE dbo.Products
    SET Status = @NewStatus, ChangeNo = ChangeNo + 1,
        UpdatedDate = @Now, UpdatedById = @CurrentUserId, Modifier = @AuditName
    WHERE Id = @Id;

    INSERT dbo.ProductStatusHistories (Id, ProductId, [Action], FromStatus, ToStatus, Note, ActionById, ActionByName, ActionDate)
    VALUES (NEWID(), @Id, @Action, @Status, @NewStatus, @Note, @CurrentUserId, @AuditName, @Now);

    COMMIT TRANSACTION;
    SELECT @Id AS Id, @NewStatus AS Status, @ChangeNo + 1 AS ChangeNo;
END;
GO
