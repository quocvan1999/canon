using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;

namespace Api.Controllers.Products;

public partial class ProductController
{
    /// <summary>Export the filtered list to Excel (product-management, R).</summary>
    [HttpGet("export-excel-product")]
    public async Task<IActionResult> ExportExcel(string? keyword)
    {
        var stream = await _service.Export(userId, keyword, HttpContext.RequestAborted);
        var fileName = $"Products_{DateTime.Now:yyyyMMdd_HHmmss}.xlsx";
        return File(stream, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", fileName);
    }

    /// <summary>Import from Excel, all rows or none (product-management, C).</summary>
    [HttpPost("import-product")]
    public async Task<IActionResult> Import(IFormFile file)
    {
        var result = await _service.Import(userId, file, HttpContext.RequestAborted);
        return Ok(result);
    }
}
