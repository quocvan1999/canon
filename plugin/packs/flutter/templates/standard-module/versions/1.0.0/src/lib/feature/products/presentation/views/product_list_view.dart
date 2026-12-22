import 'package:app/common/widgets/common_app_bar.dart';
import 'package:app/common/widgets/common_empty_state.dart';
import 'package:app/common/widgets/common_loading_indicator.dart';
import 'package:app/common/widgets/common_search_bar.dart';
import 'package:app/core/configs/theme/app_colors.dart';
import 'package:app/router/app_router.dart';
import 'package:flutter/material.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import 'package:get/get.dart';
import '../controllers/product_list_controller.dart';
import '../widgets/product_card.dart';

class ProductListView extends GetView<ProductListController> {
  const ProductListView({super.key});

  Future<void> _open(String route, {String? id}) async {
    final current = controller;
    FocusManager.instance.primaryFocus?.unfocus();
    await Get.toNamed(route, arguments: id);
    if (!current.isClosed) await current.refreshList();
  }

  @override
  Widget build(BuildContext context) {
    final canCreate = controller.permissions().canCreate;
    return Scaffold(
      backgroundColor: AppColors.slate50,
      appBar: CommonAppBar(
        title: 'Products',
        showBackButton: true,
        onAddPressed: canCreate ? () => _open(AppRouter.productCreate) : null,
        addButtonTooltip: 'Add product',
      ),
      body: SafeArea(
        child: Column(
          children: [
            Obx(
              () => CommonSearchBar(
                controller: controller.searchController,
                hintText: 'Search products',
                searchQuery: controller.keyword.value,
                isLoading: controller.isLoading,
                onSearchChanged: controller.search,
                onClearSearch: controller.clearSearch,
              ),
            ),
            Expanded(
              child: RefreshIndicator(
                onRefresh: controller.refreshList,
                child: Obx(() {
                  Widget? placeholder;
                  if (controller.isLoading || controller.isInitial) {
                    placeholder = const CommonLoadingIndicator(
                      isFullScreen: true,
                    );
                  } else if (controller.isError) {
                    placeholder = CommonEmptyState(
                      icon: Icons.cloud_off_outlined,
                      title: 'Cannot load products',
                      subtitle: controller.errorMessage,
                      onRetry: controller.refreshList,
                    );
                  } else if (controller.isEmpty) {
                    placeholder = const CommonEmptyState(
                      icon: Icons.inbox_outlined,
                      title: 'No products',
                      subtitle: 'Try another keyword.',
                    );
                  }
                  return CustomScrollView(
                    controller: controller.scrollController,
                    physics: const AlwaysScrollableScrollPhysics(),
                    keyboardDismissBehavior:
                        ScrollViewKeyboardDismissBehavior.onDrag,
                    slivers: [
                      if (placeholder != null)
                        SliverFillRemaining(
                          hasScrollBody: false,
                          child: placeholder,
                        )
                      else ...[
                        SliverPadding(
                          padding: EdgeInsets.all(16.w),
                          sliver: SliverList.builder(
                            itemCount: controller.items.length,
                            itemBuilder: (context, index) {
                              final item = controller.items[index];
                              return Padding(
                                padding: EdgeInsets.only(bottom: 12.h),
                                child: ProductCard(
                                  item: item,
                                  onTap: () => _open(
                                    AppRouter.productDetail,
                                    id: item.id,
                                  ),
                                ),
                              );
                            },
                          ),
                        ),
                        SliverToBoxAdapter(child: _footer()),
                      ],
                    ],
                  );
                }),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _footer() {
    if (controller.isLoadingMore.value) return const CommonLoadingIndicator();
    if (!controller.hasMore.value) return const SizedBox.shrink();
    final error = controller.loadMoreError.value;
    return Column(
      children: [
        if (error.isNotEmpty)
          Text(
            error,
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 12.sp, color: AppColors.red500),
          ),
        TextButton(
          onPressed: controller.loadMore,
          child: Text(error.isEmpty ? 'Load more' : 'Retry'),
        ),
      ],
    );
  }
}
