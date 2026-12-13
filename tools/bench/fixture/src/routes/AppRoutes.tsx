import { lazy } from "react";
import { Route, Routes } from "react-router-dom";
import { ROUTE_PATH_PRODUCTS } from "~/constants/route-path";

const ProductRoutes = lazy(() => import("~/modules/products"));

export default function AppRoutes() {
  return (
    <Routes>
      <Route path={`${ROUTE_PATH_PRODUCTS}/*`} element={<ProductRoutes />} />
    </Routes>
  );
}
