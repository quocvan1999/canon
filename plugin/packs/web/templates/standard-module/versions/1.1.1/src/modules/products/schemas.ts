import { z } from "zod";
import type { InfinitePayload } from "~/types/response";
import { isFutureEffectiveDate } from "./utils/product-date";

export const productListFilterSchema = z.object({
  keyword: z.string().optional(),
  isActive: z.boolean().optional(),
});

export type ProductListFilters = z.infer<typeof productListFilterSchema>;

export type ProductListParams = InfinitePayload<ProductListFilters>;

export const productSchema = z
  .intersection(
    z.object({
      effectiveDate: z.iso
        .date({ error: "Pick a valid effective date" })
        .refine((date) => isFutureEffectiveDate(date), {
          message: "The effective date must be after today",
        }),
      price: z
        .int({ error: "Price must be a whole number" })
        .nonnegative("Price must be 0 or more"),
      discount: z
        .int({ error: "Discount must be a whole number" })
        .nonnegative("Discount must be 0 or more"),
      isActive: z.boolean(),
    }),
    z.discriminatedUnion("__variant", [
      z.object({
        __variant: z.literal("create"),
      }),
      z.object({
        __variant: z.literal("update"),
        id: z.string(),
      }),
    ]),
  )
  .refine(({ price, discount }) => discount <= price, {
    path: ["discount"],
    message: "Discount cannot be greater than the price",
  });

export type ProductSchema = z.infer<typeof productSchema>;
export type CreateProductSchema = ProductSchema & { __variant: "create" };
export type UpdateProductSchema = ProductSchema & { __variant: "update" };
