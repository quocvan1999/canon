using System.Collections;
using System.Drawing;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using Common.Utils;
using Model.ResponseModel.Products;
using OfficeOpenXml;
using OfficeOpenXml.Style;

namespace Infrastructure.Implements.Products;

public partial class ProductService
{
    private const string ExportDateFormat = "yyyy-MM-dd HH:mm";
    private const int MinColumnWidth = 15;
    private static readonly Color HeaderColor = Color.FromArgb(0, 120, 212);

    public async Task<Stream> Export(Guid userId, string? keyword, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Read);

        var parameters = new Hashtable
        {
            ["@Keyword"] = keyword,
            ["@PageIndex"] = 1,
            ["@PageSize"] = int.MaxValue
        };

        var ds = _unitOfWork.ExecuteStoreProcedureGetMultiTables("API_USP_Products_GetList", parameters)
            ?.ToDataSetSimpleRead();
        var data = ds?.TryRead<ProductListResponse>()?.ToList() ?? new List<ProductListResponse>();

        ExcelPackage.LicenseContext = LicenseContext.NonCommercial;
        var ms = new MemoryStream();
        using var package = new ExcelPackage(ms);
        var ws = package.Workbook.Worksheets.Add("Products");

        string[] headers = { "No.", "Code", "Name", "Price", "Category", "Active", "Created" };
        for (int i = 0; i < headers.Length; i++)
        {
            ws.Cells[1, i + 1].Value = headers[i];
        }

        using var headerRange = ws.Cells[1, 1, 1, headers.Length];
        headerRange.Style.Font.Bold = true;
        headerRange.Style.HorizontalAlignment = ExcelHorizontalAlignment.Center;
        headerRange.Style.Fill.PatternType = ExcelFillStyle.Solid;
        headerRange.Style.Fill.BackgroundColor.SetColor(HeaderColor);
        headerRange.Style.Font.Color.SetColor(Color.White);

        for (int i = 0; i < data.Count; i++)
        {
            var row = i + 2;
            ws.Cells[row, 1].Value = i + 1;
            ws.Cells[row, 2].Value = data[i].Code;
            ws.Cells[row, 3].Value = data[i].Name;
            ws.Cells[row, 4].Value = data[i].Price;
            ws.Cells[row, 5].Value = data[i].CategoryCode;
            ws.Cells[row, 6].Value = data[i].IsActive ? "Yes" : "No";
            ws.Cells[row, 7].Value = data[i].CreatedDate.ToString(ExportDateFormat);
        }

        using (var border = ws.Cells[1, 1, data.Count + 1, headers.Length])
        {
            border.Style.Border.Top.Style = ExcelBorderStyle.Thin;
            border.Style.Border.Bottom.Style = ExcelBorderStyle.Thin;
            border.Style.Border.Left.Style = ExcelBorderStyle.Thin;
            border.Style.Border.Right.Style = ExcelBorderStyle.Thin;
        }

        for (int col = 1; col <= headers.Length; col++)
        {
            ws.Column(col).AutoFit();
            if (ws.Column(col).Width < MinColumnWidth)
                ws.Column(col).Width = MinColumnWidth;
        }

        await package.SaveAsync(cancellationToken);
        ms.Position = 0;
        return ms;
    }
}
