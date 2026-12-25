using Common.Authorization;
using Common.Constant;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using DomainService.Interfaces.Products;
using DomainService.Interfaces.Users;
using Microsoft.Extensions.Caching.Memory;

namespace Infrastructure.Implements.Products;

public partial class ProductService : BaseService, IProductService
{
    // Error numbers the stored procedures THROW; the service turns them into exceptions.
    private const int ValidationError = 51401;
    private const int PermissionError = 51403;
    private const string NotFound = "Product not found.";

    private readonly IUserService _userService;

    public ProductService(IUnitOfWork unitOfWork, IMemoryCache memoryCache, IUserService userService)
        : base(unitOfWork, memoryCache)
    {
        _userService = userService;
    }

    private void EnsurePermission(Guid userId, ActivityPermissionType activity,
        string permissionCode = PermissionConstant.PRODUCT_MANAGEMENT)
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
