namespace Model.RequestModel.Products;

public class ProductWorkflowRequest
{
    public string Action { get; set; } = string.Empty;
    public int? ExpectedChangeNo { get; set; }
    public string? Note { get; set; }
}
