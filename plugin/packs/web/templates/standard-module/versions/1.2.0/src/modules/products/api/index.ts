import { customAxios } from "~/config/axios";
import type { DataRecord, InfiniteRecord } from "~/types/response";
import type {
  CreateProductSchema,
  ProductListParams,
  UpdateProductSchema,
} from "../schemas";
import type { ProductRecord } from "../types";

const baseUrl = "/products";

export const productApi = {
  getList: async (params: ProductListParams) => {
    const { data } = await customAxios.get<InfiniteRecord<ProductRecord>>(
      `${baseUrl}/get-list`,
      { params, skipApiMessage: true },
    );
    return data;
  },

  create: async (payload: CreateProductSchema) => {
    const { data } = await customAxios.post<DataRecord<boolean>>(
      `${baseUrl}/create`,
      payload,
    );
    return data;
  },

  update: async (payload: UpdateProductSchema) => {
    const { data } = await customAxios.put<DataRecord<boolean>>(
      `${baseUrl}/update/${payload.id}`,
      payload,
    );
    return data;
  },
};
