class ProductSaveRequest {
  final String name;
  final String description;
  final int quantity;
  final String effectiveDate;
  final bool isActive;

  const ProductSaveRequest({
    required this.name,
    required this.description,
    required this.quantity,
    required this.effectiveDate,
    required this.isActive,
  });

  Map<String, dynamic> toJson() => {
    'name': name.trim(),
    'description': description.trim(),
    'quantity': quantity,
    'effectiveDate': effectiveDate.isEmpty ? null : effectiveDate,
    'isActive': isActive,
  };
}
