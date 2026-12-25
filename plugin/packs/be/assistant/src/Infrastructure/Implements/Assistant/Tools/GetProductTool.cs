using System.Text.Json;
using Common.Assistant.Abstractions;
using DomainService.Interfaces.Products;
using Microsoft.Extensions.Logging;

namespace Infrastructure.Implements.Assistant.Tools;

public sealed class GetProductTool : IAgentTool
{
    private const string ToolName = "get_product";
    private const string IdArgument = "id";
    private const string InvalidArgument = "InvalidArgument";
    private const string NotFoundError = "NotFound";
    private const string ForbiddenError = "Forbidden";
    private const string SystemError = "SystemError";

    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase
    };

    private readonly IProductService _products;
    private readonly ILogger<GetProductTool> _log;

    public GetProductTool(IProductService products, ILogger<GetProductTool> log)
    {
        _products = products;
        _log = log;
    }

    public string Name
    {
        get { return ToolName; }
    }

    public string ParametersSchema
    {
        get
        {
            return """{"type":"object","properties":{"id":{"type":"string","description":"Product id (GUID)"}},"required":["id"],"additionalProperties":false}""";
        }
    }

    // userId is the signed-in user from the server, never a model argument; the service checks the permission.
    public async Task<string> ExecuteAsync(Guid userId, string? argumentsJson, CancellationToken cancellationToken)
    {
        Guid id;
        try
        {
            using var arguments = JsonDocument.Parse(string.IsNullOrWhiteSpace(argumentsJson) ? "{}" : argumentsJson);
            if (arguments.RootElement.ValueKind != JsonValueKind.Object
                || !arguments.RootElement.TryGetProperty(IdArgument, out var value)
                || value.ValueKind != JsonValueKind.String || !Guid.TryParse(value.GetString(), out id))
                return Error(InvalidArgument);
        }
        catch (JsonException)
        {
            return Error(InvalidArgument);
        }

        try
        {
            var product = await _products.GetDetail(userId, id, cancellationToken);
            // Only the fields the model needs: no ids of people, no internal or secret columns.
            return JsonSerializer.Serialize(new { product.Code, product.Name, product.Price, product.IsActive },
                JsonOptions);
        }
        catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
        {
            throw;
        }
        catch (KeyNotFoundException)
        {
            return Error(NotFoundError);
        }
        catch (UnauthorizedAccessException)
        {
            return Error(ForbiddenError);
        }
        catch (Exception ex)
        {
            _log.LogError(ex, "Assistant tool failed. ToolName={ToolName} UserId={UserId}", ToolName, userId);
            return Error(SystemError);
        }
    }

    private static string Error(string code)
    {
        return JsonSerializer.Serialize(new { error = code }, JsonOptions);
    }
}
