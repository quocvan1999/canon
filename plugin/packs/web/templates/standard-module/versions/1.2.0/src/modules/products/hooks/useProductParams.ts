import {
  NumberParam,
  StringParam,
  useQueryParams,
  withDefault,
} from "use-query-params";
import { PAGE_INDEX_DEFAULT, PAGE_SIZE_DEFAULT } from "~/constants/pagination";
import { SEARCH_PARAM_VALUES, SEARCH_PARAMS } from "~/constants/search-params";
import { buildPaginationQuery } from "~/utils/build-pagination-query";
import { ProductActiveFilter } from "../constants";
import type { ProductListFilters, ProductListParams } from "../schemas";

export const useProductParams = () => {
  const [query, setQuery] = useQueryParams({
    keyword: StringParam,
    isActive: withDefault(StringParam, ProductActiveFilter.All),
    pageIndex: withDefault(NumberParam, PAGE_INDEX_DEFAULT),
    pageSize: withDefault(NumberParam, PAGE_SIZE_DEFAULT),
    [SEARCH_PARAMS.DIALOG]: StringParam,
    [SEARCH_PARAMS.ID]: StringParam,
  });

  const rawId = query[SEARCH_PARAMS.ID];
  const id = typeof rawId === "string" ? rawId : undefined;
  const isEdit = Boolean(id);
  const { keyword: rawKeyword, pageIndex, pageSize } = query;
  const keyword = rawKeyword ?? undefined;

  const isActive =
    query.isActive === ProductActiveFilter.All
      ? undefined
      : query.isActive === ProductActiveFilter.Active;

  const filters: ProductListFilters = {
    keyword,
    isActive,
  };

  const params: ProductListParams = {
    ...filters,
    pageIndex,
    pageSize,
  };

  const openCreate = () => {
    setQuery(
      {
        [SEARCH_PARAMS.DIALOG]: SEARCH_PARAM_VALUES.MODIFY,
        [SEARCH_PARAMS.ID]: undefined,
      },
      "replaceIn",
    );
  };

  const openEdit = (recordId: string) => {
    setQuery(
      {
        [SEARCH_PARAMS.DIALOG]: SEARCH_PARAM_VALUES.MODIFY,
        [SEARCH_PARAMS.ID]: recordId,
      },
      "replaceIn",
    );
  };

  const setPagination = (page: number, size: number) => {
    setQuery(buildPaginationQuery(page, size, pageSize), "replaceIn");
  };

  return {
    // 1. singles
    id,
    isEdit,
    keyword,
    isActive,
    pageIndex,
    pageSize,
    openCreate,
    openEdit,
    setPagination,
    // 2. filters: no pageIndex/pageSize, no handlers
    filters,
    // 3. params: with pageIndex/pageSize, no handlers
    params,
  };
};
