import 'package:app/core/configs/constants/permission.dart';
import 'package:app/core/configs/utils/permission_utils.dart';

class ProductPermissions {
  final bool canRead;
  final bool canCreate;
  final bool canUpdate;
  final bool canDelete;

  const ProductPermissions({
    this.canRead = false,
    this.canCreate = false,
    this.canUpdate = false,
    this.canDelete = false,
  });

  factory ProductPermissions.current() {
    bool has(String action) => PermissionUtils.hasPermission(
      PermissionCode.productManagement,
      action: action,
    );
    return ProductPermissions(
      canRead: has(PermissionAction.READ),
      canCreate: has(PermissionAction.CREATE),
      canUpdate: has(PermissionAction.UPDATE),
      canDelete: has(PermissionAction.DELETE),
    );
  }
}
