import 'package:app/core/configs/theme/app_colors.dart';
import 'package:flutter/material.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import '../../data/models/product.dart';

class ProductDetailContent extends StatelessWidget {
  final Product item;
  const ProductDetailContent({super.key, required this.item});

  Widget _field(String label, String value) => Padding(
    padding: EdgeInsets.only(bottom: 18.h),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: TextStyle(fontSize: 12.sp, color: AppColors.slate500),
        ),
        SizedBox(height: 6.h),
        SelectableText(
          value.isEmpty ? '—' : value,
          style: TextStyle(fontSize: 14.sp, color: AppColors.slate900),
        ),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _field('Name', item.name),
        _field('Description', item.description),
        _field('Quantity', item.quantity.toString()),
        _field('Effective date', item.effectiveDate),
        _field('Active', item.isActive ? 'Yes' : 'No'),
      ],
    );
  }
}
