export const formatNullableCurrency = (value?: number | null) =>
  value == null ? "-" : value.toLocaleString();
