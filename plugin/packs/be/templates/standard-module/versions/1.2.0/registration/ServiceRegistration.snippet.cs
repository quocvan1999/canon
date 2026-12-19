// <the repo's service registration file>
using DomainService.Interfaces.Products;
using Infrastructure.Implements.Products;

// For Products
services.AddTransient<IProductService, ProductService>();
