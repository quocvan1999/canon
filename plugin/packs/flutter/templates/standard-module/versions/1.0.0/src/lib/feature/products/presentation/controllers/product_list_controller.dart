import 'dart:async';
import 'package:app/common/repository/dio_api.dart';
import 'package:app/controllers/base/base_controller.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../../data/models/product.dart';
import '../../services/product_permissions.dart';
import '../../services/product_service.dart';

class ProductListController extends BaseController {
  final ProductService service;
  final ProductPermissions Function() permissions;
  ProductListController({
    ProductService? service,
    ProductPermissions Function()? permissions,
  }) : service = service ?? ProductService(),
       permissions = permissions ?? ProductPermissions.current;

  final searchController = TextEditingController();
  final scrollController = ScrollController();
  final items = <Product>[].obs;
  final keyword = ''.obs;
  final isLoadingMore = false.obs;
  final loadMoreError = ''.obs;
  final hasMore = false.obs;
  Timer? _searchTimer;
  int _generation = 0;
  int _page = 0;

  @override
  void onInit() {
    super.onInit();
    scrollController.addListener(_onScroll);
    refreshList();
  }

  void _onScroll() {
    if (scrollController.position.extentAfter < 240 &&
        loadMoreError.value.isEmpty) {
      loadMore();
    }
  }

  void search(String value) {
    keyword.value = value;
    _searchTimer?.cancel();
    _generation++;
    isLoadingMore.value = false;
    setStatus(ControllerStatus.loading);
    _searchTimer = Timer(const Duration(milliseconds: 400), refreshList);
  }

  void clearSearch() {
    searchController.clear();
    keyword.value = '';
    refreshList();
  }

  Future<void> refreshList() async {
    _searchTimer?.cancel();
    final generation = ++_generation;
    isLoadingMore.value = false;
    loadMoreError.value = '';
    hasMore.value = false;
    _page = 0;
    if (!permissions().canRead) {
      items.clear();
      setStatus(ControllerStatus.error, error: 'You cannot view products.');
      return;
    }
    setStatus(ControllerStatus.loading);
    await _fetch(page: 1, generation: generation);
  }

  Future<void> loadMore() async {
    if (isLoading || isLoadingMore.value || !hasMore.value || isClosed) return;
    isLoadingMore.value = true;
    loadMoreError.value = '';
    await _fetch(page: _page + 1, generation: _generation);
  }

  Future<void> _fetch({required int page, required int generation}) async {
    try {
      final result = await service.getList(
        ProductListRequest(keyword: keyword.value, pageIndex: page),
      );
      if (isClosed || generation != _generation) return;
      if (page == 1) {
        items.assignAll(result.items);
      } else {
        final ids = items.map((item) => item.id).toSet();
        items.addAll(result.items.where((item) => ids.add(item.id)));
      }
      _page = page;
      hasMore.value =
          result.items.isNotEmpty && items.length < result.totalRecord;
      setStatus(
        items.isEmpty ? ControllerStatus.empty : ControllerStatus.success,
      );
    } catch (error) {
      if (isClosed || generation != _generation) return;
      debugPrint('Product list: $error');
      final message = error is ApiException
          ? error.message
          : 'Cannot load products. Please try again.';
      if (page == 1) {
        items.clear();
        setStatus(ControllerStatus.error, error: message);
      } else {
        loadMoreError.value = message;
      }
    } finally {
      if (!isClosed && generation == _generation) isLoadingMore.value = false;
    }
  }

  @override
  void onClose() {
    _generation++;
    _searchTimer?.cancel();
    searchController.dispose();
    scrollController.dispose();
    super.onClose();
  }
}
