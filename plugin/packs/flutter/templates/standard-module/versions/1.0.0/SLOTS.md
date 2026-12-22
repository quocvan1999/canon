# SLOTS — what the sample imports · 1.0.0

`package:app/…` imports are slots: the behaviour the module relies on. The kit maps each to the repo's real file or says "none". Missing slot: use the closest equivalent; none → ask. Never reshape the module to fit.

## 1. Packages
`flutter`, `get`, `dio`, `flutter_screenutil` (`.w .h .sp .r`), `intl`.

## 2. Slots
| Import (`package:app/…`) | Names | Contract |
| --- | --- | --- |
| `common/repository/dio_api.dart` | `DioApi`, `ApiException` | `get(url, params:)`, `post/put(url, data:)`, `delete(url)` return a dio `Response`; adds auth; `DioApi()` needs no arguments; `ApiException({statusCode, message})` |
| `common/services/api_endpoints.dart` | `ApiEndpoints` | one static per call, on `Config.baseUrl` or the repo's equivalent |
| `common/utils/api_parser.dart` | `ApiParser` | `parseList`, `parseString`, `parseInt`, `parseBool` with defaults |
| `common/utils/app_snackbar.dart` | `AppSnackbar` | `success(message)` |
| `common/widgets/common_app_bar.dart` | `CommonAppBar` | `title`, `showBackButton`, `onAddPressed`, `addButtonTooltip` |
| `common/widgets/common_search_bar.dart` | `CommonSearchBar` | `controller`, `hintText`, `searchQuery`, `isLoading`, `onSearchChanged`, `onClearSearch` |
| `common/widgets/common_empty_state.dart` | `CommonEmptyState` | `icon`, `title`, `subtitle`, `onRetry?` |
| `common/widgets/common_loading_indicator.dart` | `CommonLoadingIndicator` | `isFullScreen` (optional) |
| `controllers/base/base_controller.dart` | `BaseController`, `ControllerStatus` | `setStatus(status, error:)`, `isLoading/isSuccess/isError/isEmpty/isInitial`, `errorMessage` |
| `core/configs/theme/app_colors.dart` | `AppColors` | `primary`, `white`, `red500`, `slate50/200/400/500/600/900` |
| `core/configs/constants/permission.dart` | `PermissionCode`, `PermissionAction` | `READ`, `CREATE`, `UPDATE`, `DELETE` |
| `core/configs/utils/permission_utils.dart` | `PermissionUtils` | `hasPermission(code, action:)` |
| `router/app_router.dart` | `AppRouter` | route name constants; the router also provides `NoPermissionScreen` |

## 3. API envelope the sample assumes (change to the real one)
`{ statusCode, message, data, totalRecord }`; list params `keyword`, `pageIndex`, `pageSize`.
