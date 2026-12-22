import 'package:app/common/widgets/common_app_bar.dart';
import 'package:app/common/widgets/common_empty_state.dart';
import 'package:app/common/widgets/common_loading_indicator.dart';
import 'package:app/core/configs/theme/app_colors.dart';
import 'package:flutter/material.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import 'package:get/get.dart';
import '../controllers/product_form_controller.dart';
import '../widgets/product_date_field.dart';
import '../widgets/product_input_field.dart';

class ProductFormView extends GetView<ProductFormController> {
  const ProductFormView({super.key});

  Future<void> _submit(BuildContext context) async {
    final id = await controller.submit();
    if (!context.mounted || id == null) return;
    Navigator.of(context).pop(id);
  }

  @override
  Widget build(BuildContext context) {
    return Obx(() {
      final busy = controller.isSubmitting.value;
      return PopScope(
        canPop: !busy,
        child: Scaffold(
          backgroundColor: AppColors.white,
          appBar: CommonAppBar(
            title: controller.isEditing ? 'Edit product' : 'Add product',
            showBackButton: true,
          ),
          body: SafeArea(
            child: controller.isLoading
                ? const CommonLoadingIndicator(isFullScreen: true)
                : controller.isError
                ? CommonEmptyState(
                    icon: Icons.error_outline_rounded,
                    title: 'Cannot open the form',
                    subtitle: controller.errorMessage,
                    onRetry: controller.load,
                  )
                : AbsorbPointer(
                    absorbing: busy,
                    child: Form(
                      key: controller.formKey,
                      child: SingleChildScrollView(
                        keyboardDismissBehavior:
                            ScrollViewKeyboardDismissBehavior.onDrag,
                        padding: EdgeInsets.all(16.w),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            ProductInputField(
                              label: 'Name',
                              required: true,
                              controller: controller.nameController,
                            ),
                            ProductInputField(
                              label: 'Description',
                              maxLines: 5,
                              controller: controller.descriptionController,
                            ),
                            ProductInputField(
                              label: 'Quantity',
                              required: true,
                              digitsOnly: true,
                              controller: controller.quantityController,
                            ),
                            ProductDateField(
                              label: 'Effective date',
                              controller: controller.effectiveDateController,
                            ),
                            SwitchListTile(
                              contentPadding: EdgeInsets.zero,
                              title: const Text('Active'),
                              value: controller.isActive.value,
                              onChanged: (value) =>
                                  controller.isActive.value = value,
                            ),
                            if (controller.actionError.value.isNotEmpty)
                              Text(
                                controller.actionError.value,
                                style: TextStyle(
                                  fontSize: 13.sp,
                                  color: AppColors.red500,
                                ),
                              ),
                            SizedBox(height: 18.h),
                            SizedBox(
                              width: double.infinity,
                              child: ElevatedButton(
                                onPressed: busy ? null : () => _submit(context),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: AppColors.primary,
                                  foregroundColor: AppColors.white,
                                  minimumSize: Size(0, 46.h),
                                ),
                                child: const Text('Save'),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
          ),
        ),
      );
    });
  }
}
