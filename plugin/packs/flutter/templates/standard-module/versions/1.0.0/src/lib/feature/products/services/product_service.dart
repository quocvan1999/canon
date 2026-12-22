import 'package:app/common/repository/dio_api.dart';
import 'package:app/common/services/api_endpoints.dart';
import 'package:app/common/utils/api_parser.dart';
import 'package:dio/dio.dart';
import '../data/models/product.dart';
import '../data/models/product_save_request.dart';

class ProductService {
  DioApi? _client;
  ProductService({DioApi? client}) : _client = client;
  DioApi get _api => _client ??= DioApi();

  Future<ProductPage> getList(ProductListRequest request) async {
    final response = await _api.get(
      ApiEndpoints.productList,
      params: request.toQueryParams(),
    );
    final body = _body(response, 'Cannot load products. Please try again.');
    final raw = body['data'];
    if (raw is! List) {
      throw ApiException(message: 'Invalid server response.');
    }
    return ProductPage(
      items: ApiParser.parseList(raw, Product.fromJson),
      totalRecord: ApiParser.parseInt(body['totalRecord']),
    );
  }

  Future<Product> getDetail(String id) async {
    final response = await _api.get(ApiEndpoints.productDetail(id));
    final raw = _body(response, 'Cannot load the product.')['data'];
    if (raw is! Map) {
      throw ApiException(message: 'Product not found.');
    }
    return Product.fromJson(Map<String, dynamic>.from(raw));
  }

  Future<String> create(ProductSaveRequest request) async {
    final response = await _api.post(
      ApiEndpoints.productCreate,
      data: request.toJson(),
    );
    final raw = _body(response, 'Cannot create the product.')['data'];
    if (raw is! Map || ApiParser.parseString(raw['id']).isEmpty) {
      throw ApiException(
        message: 'The server did not confirm the new product.',
      );
    }
    return ApiParser.parseString(raw['id']);
  }

  Future<void> update(String id, ProductSaveRequest request) async {
    final response = await _api.put(
      ApiEndpoints.productUpdate(id),
      data: request.toJson(),
    );
    _body(response, 'Cannot update the product.');
  }

  Future<void> delete(String id) async {
    final response = await _api.delete(ApiEndpoints.productDelete(id));
    _body(response, 'Cannot delete the product.');
  }

  Map<String, dynamic> _body(Response response, String fallback) {
    final raw = response.data;
    if (raw is! Map) {
      throw ApiException(message: fallback, statusCode: response.statusCode);
    }
    final body = Map<String, dynamic>.from(raw);
    final http = response.statusCode ?? 0;
    final status = ApiParser.parseInt(body['statusCode'], http);
    if (http < 200 || http >= 300 || status != 200) {
      final message = ApiParser.parseString(body['message']);
      throw ApiException(
        statusCode: status,
        message: status >= 500 || message.isEmpty ? fallback : message,
      );
    }
    return body;
  }
}
