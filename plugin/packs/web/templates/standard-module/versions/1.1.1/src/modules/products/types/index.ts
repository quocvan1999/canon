export interface ProductRecord {
  id: string;
  effectiveDate: string;
  price: number | null;
  discount: number | null;
  netPrice: number | null;
  isActive: boolean;
}
