import { useMutation, useQueryClient } from "@tanstack/react-query";
import { productApi } from "../../api";
import type { CreateProductSchema, UpdateProductSchema } from "../../schemas";

export const useProductMutations = () => {
  const queryClient = useQueryClient();

  const invalidate = () =>
    queryClient.invalidateQueries({ queryKey: ["products", "list"] });

  const create = useMutation({
    mutationFn: (data: CreateProductSchema) => productApi.create(data),
    onSuccess: invalidate,
  });

  const update = useMutation({
    mutationFn: (data: UpdateProductSchema) => productApi.update(data),
    onSuccess: invalidate,
  });

  return { create, update };
};
