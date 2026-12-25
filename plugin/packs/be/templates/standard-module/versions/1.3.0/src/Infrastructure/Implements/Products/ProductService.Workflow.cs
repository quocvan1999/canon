using System.Collections;
using Common.Authorization;
using Common.Constant;
using Common.Enum;
using Common.UnitOfWork.UnitOfWorkPattern;
using Microsoft.Data.SqlClient;
using Model.RequestModel.Products;
using Model.ResponseModel.Products;

namespace Infrastructure.Implements.Products;

public partial class ProductService
{
    private const string SubmitAction = "submit";

    public async Task<ProductWorkflowResponse> ChangeStatus(Guid userId, Guid id, ProductWorkflowRequest request,
        CancellationToken cancellationToken)
    {
        var isSubmit = string.Equals(request.Action, SubmitAction, StringComparison.OrdinalIgnoreCase);
        EnsurePermission(userId, ActivityPermissionType.Update,
            isSubmit ? PermissionConstant.PRODUCT_MANAGEMENT : PermissionConstant.PRODUCT_APPROVE);
        var parameters = new Hashtable
        {
            ["@CurrentUserId"] = userId,
            ["@Id"] = id,
            ["@Action"] = request.Action,
            ["@ExpectedChangeNo"] = request.ExpectedChangeNo,
            ["@Note"] = request.Note
        };
        try
        {
            var rows = await _unitOfWork.ExecuteStoreProcedureAsync<ProductWorkflowResponse>(
                "API_USP_Products_ChangeStatus", parameters, cancellationToken);
            return rows.FirstOrDefault() ?? throw new KeyNotFoundException(NotFound);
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
}
