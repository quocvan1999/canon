import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'product_input_field.dart';

class ProductDateField extends StatelessWidget {
  final String label;
  final TextEditingController controller;
  final bool required;
  const ProductDateField({
    super.key,
    required this.label,
    required this.controller,
    this.required = false,
  });

  Future<void> _pick(BuildContext context) async {
    FocusManager.instance.primaryFocus?.unfocus();
    final first = DateTime(1900);
    final last = DateTime(2100);
    var initial = DateTime.tryParse(controller.text) ?? DateTime.now();
    if (initial.isBefore(first)) initial = first;
    if (initial.isAfter(last)) initial = last;
    final picked = await showDatePicker(
      context: context,
      initialDate: initial,
      firstDate: first,
      lastDate: last,
    );
    if (!context.mounted || picked == null) return;
    controller.text = DateFormat('yyyy-MM-dd').format(picked);
  }

  @override
  Widget build(BuildContext context) {
    return ProductInputField(
      label: label,
      controller: controller,
      required: required,
      onTap: () => _pick(context),
    );
  }
}
