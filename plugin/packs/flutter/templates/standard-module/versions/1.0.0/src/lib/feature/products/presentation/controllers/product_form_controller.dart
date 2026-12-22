import 'package:app/common/repository/dio_api.dart';
import 'package:app/common/utils/app_snackbar.dart';
import 'package:app/controllers/base/base_controller.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../../data/models/product_save_request.dart';
import '../../services/product_permissions.dart';
import '../../services/product_service.dart';

class ProductFormController extends BaseController {
  final String? productId;
  final ProductService service;
  final ProductPermissions Function() permissions;
  ProductFormController({
    this.productId,
    ProductService? service,
    ProductPermissions Function()? permissions,
  }) : service = service ?? ProductService(),
       permissions = permissions ?? ProductPermissions.current;

  final formKey = GlobalKey<FormState>();
  final nameController = TextEditingController();
  final descriptionController = TextEditingController();
  final quantityController = TextEditingController();
  final effectiveDateController = TextEditingController();
  final isActive = true.obs;
  final isSubmitting = false.obs;
  final actionError = ''.obs;
  bool get isEditing => productId != null;

  bool get _allowed =>
      isEditing ? permissions().canUpdate : permissions().canCreate;

  @override
  void onInit() {
    super.onInit();
    load();
  }

  Future<void> load() async {
    if (!_allowed) {
      setStatus(ControllerStatus.error, error: 'You cannot do this action.');
      return;
    }
    if (!isEditing) {
      setStatus(ControllerStatus.success);
      return;
    }
    setStatus(ControllerStatus.loading);
    try {
      final item = await service.getDetail(productId ?? '');
      if (isClosed) return;
      nameController.text = item.name;
      descriptionController.text = item.description;
      quantityController.text = item.quantity.toString();
      effectiveDateController.text = item.effectiveDate;
      isActive.value = item.isActive;
      setStatus(ControllerStatus.success);
    } catch (error) {
      if (isClosed) return;
      debugPrint('Product form load: $error');
      setStatus(
        ControllerStatus.error,
        error: error is ApiException
            ? error.message
            : 'Cannot load the product.',
      );
    }
  }

  Future<String?> submit() async {
    if (isSubmitting.value ||
        !isSuccess ||
        !_allowed ||
        !(formKey.currentState?.validate() ?? false)) {
      return null;
    }
    FocusManager.instance.primaryFocus?.unfocus();
    isSubmitting.value = true;
    actionError.value = '';
    try {
      final request = ProductSaveRequest(
        name: nameController.text,
        description: descriptionController.text,
        quantity: int.tryParse(quantityController.text) ?? 0,
        effectiveDate: effectiveDateController.text,
        isActive: isActive.value,
      );
      final String id;
      if (isEditing) {
        id = productId ?? '';
        await service.update(id, request);
      } else {
        id = await service.create(request);
      }
      if (isClosed) return null;
      AppSnackbar.success(isEditing ? 'Product updated.' : 'Product created.');
      return id;
    } catch (error) {
      if (isClosed) return null;
      debugPrint('Product submit: $error');
      actionError.value = error is ApiException
          ? error.message
          : 'Cannot save the product.';
      return null;
    } finally {
      if (!isClosed) isSubmitting.value = false;
    }
  }

  @override
  void onClose() {
    nameController.dispose();
    descriptionController.dispose();
    quantityController.dispose();
    effectiveDateController.dispose();
    super.onClose();
  }
}
