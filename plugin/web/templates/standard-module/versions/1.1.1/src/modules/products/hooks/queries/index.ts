import { useQuery, type QueryClient } from "@tanstack/react-query";
import type { InfiniteRecord } from "~/types/response";
import { productApi } from "../../api";
import type { ProductListParams } from "../../schemas";
import type { ProductRecord } from "../../types";

export const useProductList = (
  params: ProductListParams,
  options?: { enabled?: boolean },
) => {
  return useQuery({
    queryKey: ["products", "list", params],
    queryFn: () => productApi.getList(params),
    enabled: options?.enabled,
  });
};

export const findProductInListCache = (queryClient: QueryClient, id: string) =>
  queryClient
    .getQueriesData<InfiniteRecord<ProductRecord>>({
      queryKey: ["products", "list"],
    })
    .flatMap(([, data]) => data?.data ?? [])
    .find((item) => item.id === id);
