import 'package:app/core/configs/theme/app_colors.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';

class ProductInputField extends StatelessWidget {
  final String label;
  final TextEditingController controller;
  final bool required;
  final bool digitsOnly;
  final int maxLines;
  final VoidCallback? onTap;
  const ProductInputField({
    super.key,
    required this.label,
    required this.controller,
    this.required = false,
    this.digitsOnly = false,
    this.maxLines = 1,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: 18.h),
      child: TextFormField(
        controller: controller,
        validator: (value) => required && (value ?? '').trim().isEmpty
            ? '$label is required.'
            : null,
        autovalidateMode: AutovalidateMode.onUserInteraction,
        maxLines: maxLines,
        readOnly: onTap != null,
        onTap: onTap,
        keyboardType: digitsOnly
            ? TextInputType.number
            : maxLines > 1
            ? TextInputType.multiline
            : TextInputType.text,
        inputFormatters: digitsOnly
            ? [FilteringTextInputFormatter.digitsOnly]
            : null,
        onTapOutside: (_) => FocusManager.instance.primaryFocus?.unfocus(),
        style: TextStyle(fontSize: 14.sp, color: AppColors.slate900),
        decoration: InputDecoration(
          labelText: required ? '$label *' : label,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(8.r)),
          errorMaxLines: 2,
        ),
      ),
    );
  }
}
