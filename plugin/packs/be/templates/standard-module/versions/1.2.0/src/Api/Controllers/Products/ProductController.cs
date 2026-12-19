using DomainService.Interfaces.Products;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Model.RequestModel.Products;

namespace Api.Controllers.Products;

[ApiController]
[Route("api/[controller]")]
public partial class ProductController : BaseController
{
    private readonly IProductService _service;

    public ProductController(IHttpContextAccessor accessor, IProductService service) : base(accessor)
    {
        _service = service;
    }

    /// <summary>Paged list by keyword (product-management, R).</summary>
    [HttpGet("get-list-product")]
    public async Task<IActionResult> GetList(string? keyword, int pageIndex = 1, int pageSize = 10)
    {
        var result = await _service.GetList(userId, keyword, pageIndex, pageSize, HttpContext.RequestAborted);
        return Ok(result.Data, result.Total);
    }

    /// <summary>Detail (product-management, R).</summary>
    [HttpGet("get-detail-product/{id}")]
    public async Task<IActionResult> GetDetail(Guid id)
    {
        var result = await _service.GetDetail(userId, id, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Options of one type for dropdowns (product-management, R).</summary>
    [HttpGet("get-options-product")]
    public async Task<IActionResult> GetOptions(string optionType)
    {
        var result = await _service.GetOptions(userId, optionType, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Create (product-management, C).</summary>
    [HttpPost("create-product")]
    public async Task<IActionResult> Create([FromBody] ProductRequest request)
    {
        var result = await _service.Create(userId, request, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Update (product-management, U).</summary>
    [HttpPut("update-product/{id}")]
    public async Task<IActionResult> Update(Guid id, [FromBody] ProductRequest request)
    {
        var result = await _service.Update(userId, id, request, HttpContext.RequestAborted);
        return Ok(result);
    }

    /// <summary>Soft delete (product-management, D).</summary>
    [HttpDelete("delete-product/{id}")]
    public async Task<IActionResult> Delete(Guid id)
    {
        var result = await _service.Delete(userId, id, HttpContext.RequestAborted);
        return Ok(result);
    }
}
