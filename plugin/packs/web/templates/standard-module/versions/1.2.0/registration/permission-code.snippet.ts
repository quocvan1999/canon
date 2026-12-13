// Registration 1/3: add ONE backend permission code to the app's PERMISSION_CODES map.
// Only codes that already exist in the backend; never invent one.

export const PERMISSION_CODES = {
  // ...existing codes...
  PRODUCTS: "PRODUCTS",
} as const;
