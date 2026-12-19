using System.Data;
using System.Globalization;
using Common.Authorization;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using Common.Utils;
using Microsoft.AspNetCore.Http;
using Microsoft.Data.SqlClient;
using Model.ResponseModel.Products;
using OfficeOpenXml;

namespace Infrastructure.Implements.Products;

public partial class ProductService
{
    private const int MaxCellLength = 4000; // the table type's column size

    public async Task<ProductImportResponse> Import(Guid userId, IFormFile file, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Create);

        if (file == null || file.Length == 0)
            throw new AppException("The import file is empty.");
        if (!string.Equals(Path.GetExtension(file.FileName), ".xlsx", StringComparison.OrdinalIgnoreCase))
            throw new AppException("Only .xlsx files are accepted.");

        var rows = new DataTable();
        rows.Columns.Add("RowNo", typeof(int));
        foreach (var name in new[] { "Code", "Name", "Price", "CategoryCode", "Description" })
        {
            rows.Columns.Add(name, typeof(string));
        }

        ExcelPackage.LicenseContext = LicenseContext.NonCommercial;
        using (var stream = file.OpenReadStream())
        using (var package = new ExcelPackage(stream))
        {
            var ws = package.Workbook.Worksheets.FirstOrDefault()
                ?? throw new AppException("The workbook has no sheet.");
            if (ws.Dimension == null || ws.Dimension.End.Row < 2)
                throw new AppException("The sheet has no data rows.");

            for (int row = 2; row <= ws.Dimension.End.Row; row++)
            {
                rows.Rows.Add(row, ReadCell(ws, row, 1), ReadCell(ws, row, 2), ReadCell(ws, row, 3),
                    ReadCell(ws, row, 4), ReadCell(ws, row, 5));
            }
        }

        try
        {
            var ds = _unitOfWork.ExecuteStoreProcedureGetMultiTables("API_USP_Products_Import", new SqlParameter[]
            {
                new("@CurrentUserId", SqlDbType.UniqueIdentifier) { Value = userId },
                new("@Rows", SqlDbType.Structured) { TypeName = "dbo.ProductImportTableType", Value = rows }
            })?.ToDataSetSimpleRead();

            return new ProductImportResponse
            {
                Imported = ds?.TryRead<int>()?.FirstOrDefault() ?? 0,
                Errors = ds?.TryRead<ProductImportError>()?.ToList() ?? new List<ProductImportError>()
            };
        }
        catch (SqlException ex) when (ex.Number == PermissionError)
        {
            throw new UnauthorizedAccessException(ex.Message);
        }
    }

    private static string ReadCell(ExcelWorksheet ws, int row, int col)
    {
        var text = Convert.ToString(ws.Cells[row, col].Value, CultureInfo.InvariantCulture)?.Trim() ?? string.Empty;
        if (text.Length > MaxCellLength)
        {
            throw new AppException($"Row {row}: a cell is too long.");
        }
        return text;
    }
}
