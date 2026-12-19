namespace Model.ResponseModel.Products;

public class ProductListResponse
{
    public Guid Id { get; set; }
    public string Code { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public decimal Price { get; set; }
    public bool IsActive { get; set; }
    public string? CategoryCode { get; set; }
    public int Status { get; set; }
    public int ChangeNo { get; set; }
    public DateTime CreatedDate { get; set; }
    public string? Creator { get; set; }
}

public class ProductDetailResponse : ProductListResponse
{
    public string? Description { get; set; }
    public DateTime? UpdatedDate { get; set; }
    public string? Modifier { get; set; }
}

public class ProductOptionResponse
{
    public string Value { get; set; } = string.Empty;
    public string Label { get; set; } = string.Empty;
}
