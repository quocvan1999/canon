import 'package:app/common/utils/api_parser.dart';

class Product {
  final String id;
  final String name;
  final String description;
  final int quantity;
  final String effectiveDate;
  final bool isActive;

  const Product({
    required this.id,
    this.name = '',
    this.description = '',
    this.quantity = 0,
    this.effectiveDate = '',
    this.isActive = false,
  });

  factory Product.fromJson(Map<String, dynamic> json) {
    return Product(
      id: ApiParser.parseString(json['id']),
      name: ApiParser.parseString(json['name']),
      description: ApiParser.parseString(json['description']),
      quantity: ApiParser.parseInt(json['quantity']),
      effectiveDate: ApiParser.parseString(json['effectiveDate']),
      isActive: ApiParser.parseBool(json['isActive']),
    );
  }
}

class ProductPage {
  final List<Product> items;
  final int totalRecord;

  const ProductPage({required this.items, required this.totalRecord});
}

class ProductListRequest {
  final String keyword;
  final int pageIndex;
  final int pageSize;

  const ProductListRequest({
    this.keyword = '',
    this.pageIndex = 1,
    this.pageSize = 20,
  });

  Map<String, dynamic> toQueryParams() => {
    if (keyword.trim().isNotEmpty) 'keyword': keyword.trim(),
    'pageIndex': pageIndex,
    'pageSize': pageSize,
  };
}
