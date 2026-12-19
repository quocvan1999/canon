namespace Model.RequestModel.Products;

public class ProductRequest
{
    public string? Code { get; set; }
    public string? Name { get; set; }
    public decimal? Price { get; set; }
    public bool? IsActive { get; set; }
    public string? CategoryCode { get; set; }
    public string? Description { get; set; }
}
