// In AppRouter: route names, then one GetPage per screen in `routes`.
static const products = '/products';
static const productCreate = '/products/create';
static const productEdit = '/products/edit';
static const productDetail = '/products/detail';

GetPage(
  name: products,
  page: () => ProductPermissions.current().canRead
      ? const ProductListView()
      : const NoPermissionScreen(),
  binding: BindingsBuilder(() => Get.lazyPut(() => ProductListController())),
),
GetPage(
  name: productCreate,
  page: () => ProductPermissions.current().canCreate
      ? const ProductFormView()
      : const NoPermissionScreen(),
  binding: BindingsBuilder(() => Get.lazyPut(() => ProductFormController())),
),
GetPage(
  name: productEdit,
  page: () => ProductPermissions.current().canUpdate && Get.arguments is String
      ? const ProductFormView()
      : const NoPermissionScreen(),
  binding: BindingsBuilder(() {
    final args = Get.arguments;
    Get.lazyPut(
      () => ProductFormController(productId: args is String ? args : ''),
    );
  }),
),
GetPage(
  name: productDetail,
  page: () => ProductPermissions.current().canRead && Get.arguments is String
      ? const ProductDetailView()
      : const NoPermissionScreen(),
  binding: BindingsBuilder(() {
    final args = Get.arguments;
    Get.lazyPut(
      () => ProductDetailController(productId: args is String ? args : ''),
    );
  }),
),
