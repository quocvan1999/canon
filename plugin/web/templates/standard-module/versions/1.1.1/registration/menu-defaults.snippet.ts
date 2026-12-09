// Registration 2/3: route path constant + one menu leaf, so the menu shows the screen
// only to users who can read it. The kit names the real menu file.
import { PERMISSION_CODES } from "~/constants/permission-code";

export const ROUTE_PATH_PRODUCTS = "/products";

export const exampleMenuLeaf = {
  key: "products",
  label: "Products",
  path: ROUTE_PATH_PRODUCTS,
  permissionCode: PERMISSION_CODES.PRODUCTS,
};
