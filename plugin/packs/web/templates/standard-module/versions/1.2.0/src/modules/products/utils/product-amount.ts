export const calcNetPrice = (
  price?: number | null,
  discount?: number | null,
): number | undefined => {
  if (price == null || discount == null) {
    return undefined;
  }
  return price - discount;
};

export const hasProductPrices = (record: {
  price: number | null;
  discount: number | null;
}): record is { price: number; discount: number } =>
  record.price !== null && record.discount !== null;
