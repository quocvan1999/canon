namespace Model.ResponseModel.Products;

public class ProductImportResponse
{
    public int Imported { get; set; }
    public List<ProductImportError> Errors { get; set; } = new List<ProductImportError>();
}

public class ProductImportError
{
    public int RowNo { get; set; }
    public string Message { get; set; } = string.Empty;
}
