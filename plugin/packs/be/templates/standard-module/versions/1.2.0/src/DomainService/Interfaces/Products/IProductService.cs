using Microsoft.AspNetCore.Http;
using Model.RequestModel.Products;
using Model.ResponseModel.Products;

namespace DomainService.Interfaces.Products;

public interface IProductService
{
    Task<(List<ProductListResponse> Data, int Total)> GetList(Guid userId, string? keyword, int pageIndex,
        int pageSize, CancellationToken cancellationToken);
    Task<ProductDetailResponse> GetDetail(Guid userId, Guid id, CancellationToken cancellationToken);
    Task<List<ProductOptionResponse>> GetOptions(Guid userId, string optionType, CancellationToken cancellationToken);
    Task<Guid> Create(Guid userId, ProductRequest request, CancellationToken cancellationToken);
    Task<Guid> Update(Guid userId, Guid id, ProductRequest request, CancellationToken cancellationToken);
    Task<bool> Delete(Guid userId, Guid id, CancellationToken cancellationToken);
    Task<ProductWorkflowResponse> ChangeStatus(Guid userId, Guid id, ProductWorkflowRequest request,
        CancellationToken cancellationToken);
    Task<Stream> Export(Guid userId, string? keyword, CancellationToken cancellationToken);
    Task<ProductImportResponse> Import(Guid userId, IFormFile file, CancellationToken cancellationToken);
}
