import 'package:app/common/utils/app_snackbar.dart';
import 'package:app/common/widgets/common_app_bar.dart';
import 'package:app/common/widgets/common_empty_state.dart';
import 'package:app/common/widgets/common_loading_indicator.dart';
import 'package:app/core/configs/theme/app_colors.dart';
import 'package:app/router/app_router.dart';
import 'package:flutter/material.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import 'package:get/get.dart';
import '../controllers/product_detail_controller.dart';
import '../widgets/product_detail_content.dart';

class ProductDetailView extends GetView<ProductDetailController> {
  const ProductDetailView({super.key});

  Future<void> _edit(BuildContext context) async {
    final result = await Get.toNamed(
      AppRouter.productEdit,
      arguments: controller.productId,
    );
    if (!context.mounted || controller.isClosed) return;
    if (result != null) await controller.load();
  }

  Future<void> _delete(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Delete product?'),
        content: const Text('This cannot be undone.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('Cancel'),
          ),
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(true),
            style: TextButton.styleFrom(foregroundColor: AppColors.red500),
            child: const Text('Delete'),
          ),
        ],
      ),
    );
    if (!context.mounted || confirmed != true) return;
    final success = await controller.delete();
    if (!context.mounted || !success) return;
    Navigator.of(context).pop(true);
    AppSnackbar.success('Product deleted.');
  }

  @override
  Widget build(BuildContext context) {
    return Obx(() {
      final deleting = controller.isDeleting.value;
      final item = controller.item.value;
      return PopScope(
        canPop: !deleting,
        child: Scaffold(
          backgroundColor: AppColors.white,
          appBar: const CommonAppBar(
            title: 'Product detail',
            showBackButton: true,
          ),
          body: SafeArea(
            child: controller.isLoading || controller.isInitial
                ? const CommonLoadingIndicator(isFullScreen: true)
                : controller.isError || item == null
                ? CommonEmptyState(
                    icon: Icons.error_outline_rounded,
                    title: 'Cannot load the product',
                    subtitle: controller.errorMessage,
                    onRetry: controller.load,
                  )
                : Column(
                    children: [
                      Expanded(
                        child: SingleChildScrollView(
                          padding: EdgeInsets.all(16.w),
                          child: ProductDetailContent(item: item),
                        ),
                      ),
                      if (controller.actionError.value.isNotEmpty)
                        Text(
                          controller.actionError.value,
                          style: TextStyle(
                            fontSize: 13.sp,
                            color: AppColors.red500,
                          ),
                        ),
                      Padding(
                        padding: EdgeInsets.all(16.w),
                        child: Row(
                          children: [
                            if (controller.canDelete)
                              Expanded(
                                child: OutlinedButton(
                                  onPressed: deleting
                                      ? null
                                      : () => _delete(context),
                                  style: OutlinedButton.styleFrom(
                                    foregroundColor: AppColors.red500,
                                  ),
                                  child: const Text('Delete'),
                                ),
                              ),
                            if (controller.canDelete && controller.canEdit)
                              SizedBox(width: 12.w),
                            if (controller.canEdit)
                              Expanded(
                                child: ElevatedButton(
                                  onPressed: deleting
                                      ? null
                                      : () => _edit(context),
                                  style: ElevatedButton.styleFrom(
                                    backgroundColor: AppColors.primary,
                                    foregroundColor: AppColors.white,
                                  ),
                                  child: const Text('Edit'),
                                ),
                              ),
                          ],
                        ),
                      ),
                    ],
                  ),
          ),
        ),
      );
    });
  }
}
