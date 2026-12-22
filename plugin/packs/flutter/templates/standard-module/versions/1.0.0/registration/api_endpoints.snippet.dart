// In ApiEndpoints; paths come from the real backend.
static String get productList => '${Config.baseUrl}/products';
static String productDetail(String id) =>
    '${Config.baseUrl}/products/${Uri.encodeComponent(id)}';
static String get productCreate => '${Config.baseUrl}/products';
static String productUpdate(String id) =>
    '${Config.baseUrl}/products/${Uri.encodeComponent(id)}';
static String productDelete(String id) =>
    '${Config.baseUrl}/products/${Uri.encodeComponent(id)}';
