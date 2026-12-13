export const PRODUCT_LABEL = "Products";
export const PRODUCT_ACTIVE_LABEL = "Active";
export const PRODUCT_INACTIVE_LABEL = "Inactive";
export const BUSINESS_UTC_OFFSET_HOURS = 7;

export enum ProductActiveFilter {
  All = "all",
  Active = "true",
  Inactive = "false",
}

export const ProductActiveFilterLabel: Record<ProductActiveFilter, string> = {
  [ProductActiveFilter.All]: "All statuses",
  [ProductActiveFilter.Active]: PRODUCT_ACTIVE_LABEL,
  [ProductActiveFilter.Inactive]: PRODUCT_INACTIVE_LABEL,
};

export const PRODUCT_ACTIVE_FILTER_OPTIONS = [
  {
    value: ProductActiveFilter.All,
    label: ProductActiveFilterLabel[ProductActiveFilter.All],
  },
  {
    value: ProductActiveFilter.Active,
    label: ProductActiveFilterLabel[ProductActiveFilter.Active],
  },
  {
    value: ProductActiveFilter.Inactive,
    label: ProductActiveFilterLabel[ProductActiveFilter.Inactive],
  },
];
