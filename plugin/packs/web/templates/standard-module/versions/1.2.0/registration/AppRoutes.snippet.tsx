// Registration 3/3: lazy-load the module router under `${ROUTE_PATH_PRODUCTS}/*`
// (the trailing /* lets the module's own <Routes> handle sub-paths). The kit names the real routes file.
import { lazy } from "react";
import { Route } from "react-router-dom";
import { ROUTE_PATH_PRODUCTS } from "./menu-defaults.snippet";

const ProductRoutes = lazy(() => import("../src/modules/products"));

export const exampleRoute = (
  <Route path={`${ROUTE_PATH_PRODUCTS}/*`} element={<ProductRoutes />} />
);
