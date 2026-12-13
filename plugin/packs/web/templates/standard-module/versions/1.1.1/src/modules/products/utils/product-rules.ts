import type { ProductRecord } from "../types";
import { hasProductPrices } from "./product-amount";
import { isFutureEffectiveDate } from "./product-date";

export const canEditProduct = (record: Pick<ProductRecord, "effectiveDate">) =>
  isFutureEffectiveDate(record.effectiveDate);

export const canToggleProductActive = (record: ProductRecord) =>
  canEditProduct(record) && hasProductPrices(record);
