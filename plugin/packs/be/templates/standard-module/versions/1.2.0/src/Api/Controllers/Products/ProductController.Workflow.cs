using Microsoft.AspNetCore.Mvc;
using Model.RequestModel.Products;

namespace Api.Controllers.Products;

public partial class ProductController
{
    /// <summary>Submit, approve or reject (product-management, U; approve and reject: product-approve, U).</summary>
    [HttpPost("change-status-product/{id}")]
    public async Task<IActionResult> ChangeStatus(Guid id, [FromBody] ProductWorkflowRequest request)
    {
        var result = await _service.ChangeStatus(userId, id, request, HttpContext.RequestAborted);
        return Ok(result);
    }
}
