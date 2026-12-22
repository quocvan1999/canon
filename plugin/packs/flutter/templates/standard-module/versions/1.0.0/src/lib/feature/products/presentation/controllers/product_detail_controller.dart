import 'package:app/common/repository/dio_api.dart';
import 'package:app/controllers/base/base_controller.dart';
import 'package:flutter/foundation.dart' show debugPrint;
import 'package:get/get.dart';
import '../../data/models/product.dart';
import '../../services/product_permissions.dart';
import '../../services/product_service.dart';

class ProductDetailController extends BaseController {
  final String productId;
  final ProductService service;
  final ProductPermissions Function() permissions;
  ProductDetailController({
    required this.productId,
    ProductService? service,
    ProductPermissions Function()? permissions,
  }) : service = service ?? ProductService(),
       permissions = permissions ?? ProductPermissions.current;

  final item = Rxn<Product>();
  final isDeleting = false.obs;
  final actionError = ''.obs;
  bool get canEdit => item.value != null && permissions().canUpdate;
  bool get canDelete => item.value != null && permissions().canDelete;

  @override
  void onInit() {
    super.onInit();
    load();
  }

  Future<void> load() async {
    setStatus(ControllerStatus.loading);
    actionError.value = '';
    try {
      if (!permissions().canRead) {
        throw ApiException(message: 'You cannot view products.');
      }
      final result = await service.getDetail(productId);
      if (isClosed) return;
      item.value = result;
      setStatus(ControllerStatus.success);
    } catch (error) {
      if (isClosed) return;
      debugPrint('Product detail: $error');
      setStatus(
        ControllerStatus.error,
        error: error is ApiException
            ? error.message
            : 'Cannot load the product.',
      );
    }
  }

  Future<bool> delete() async {
    if (isDeleting.value || !isSuccess || !canDelete) return false;
    isDeleting.value = true;
    actionError.value = '';
    try {
      await service.delete(productId);
      return !isClosed;
    } catch (error) {
      if (!isClosed) {
        debugPrint('Product delete: $error');
        actionError.value = error is ApiException
            ? error.message
            : 'Cannot delete the product.';
      }
      return false;
    } finally {
      if (!isClosed) isDeleting.value = false;
    }
  }
}
