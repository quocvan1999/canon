using System.Collections;
using Common.Authorization;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using Common.Utils;
using Microsoft.Data.SqlClient;
using Model.RequestModel.Products;
using Model.ResponseModel.Products;

namespace Infrastructure.Implements.Products;

public partial class ProductService
{
    public async Task<(List<ProductListResponse> Data, int Total)> GetList(Guid userId, string? keyword,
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
            var ds = _unitOfWork.ExecuteStoreProcedureGetMultiTables("API_USP_Products_GetList", parameters)
                ?.ToDataSetSimpleRead();
            var total = ds?.TryRead<int>()?.FirstOrDefault() ?? 0;
            var data = ds?.TryRead<ProductListResponse>()?.ToList() ?? new List<ProductListResponse>();
            return (data, total);
        }
        catch (SqlException ex) when (ex.Number == ValidationError)
        {
            throw new AppException(ex.Message);
        }
    }

    public async Task<ProductDetailResponse> GetDetail(Guid userId, Guid id, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Read);
        var rows = await _unitOfWork.ExecuteStoreProcedureAsync<ProductDetailResponse>(
            "API_USP_Products_GetDetail", new Hashtable { ["@Id"] = id }, cancellationToken);
        return rows.FirstOrDefault() ?? throw new KeyNotFoundException(NotFound);
    }

    public async Task<List<ProductOptionResponse>> GetOptions(Guid userId, string optionType,
        CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Read);
        return await _unitOfWork.ExecuteStoreProcedureAsync<ProductOptionResponse>(
            "API_USP_Products_GetOptions", new Hashtable { ["@OptionType"] = optionType }, cancellationToken);
    }

    public async Task<Guid> Create(Guid userId, ProductRequest request, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Create);
        return await Save(userId, null, request, cancellationToken);
    }

    public async Task<Guid> Update(Guid userId, Guid id, ProductRequest request, CancellationToken cancellationToken)
    {
        EnsurePermission(userId, ActivityPermissionType.Update);
        return await Save(userId, id, request, cancellationToken);
    }

    private async Task<Guid> Save(Guid userId, Guid? id, ProductRequest request, CancellationToken cancellationToken)
    {
        var parameters = new Hashtable
        {
            ["@CurrentUserId"] = userId,
            ["@Id"] = id,
            ["@Code"] = request.Code,
            ["@Name"] = request.Name,
            ["@Price"] = request.Price,
            ["@IsActive"] = request.IsActive,
            ["@CategoryCode"] = request.CategoryCode,
            ["@Description"] = request.Description
        };
        try
        {
            var rows = await _unitOfWork.ExecuteStoreProcedureAsync<Guid>("API_USP_Products_Save", parameters,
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
            var rows = await _unitOfWork.ExecuteStoreProcedureAsync<Guid>("API_USP_Products_Delete", parameters,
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
