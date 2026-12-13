import { PERMISSION_CODES } from "~/constants/permission-code";
import { ROUTE_PATH_PRODUCTS } from "~/constants/route-path";

export const MENU_DEFAULTS = [
  { key: "products", label: "Products", path: ROUTE_PATH_PRODUCTS, permissionCode: PERMISSION_CODES.PRODUCTS },
];
