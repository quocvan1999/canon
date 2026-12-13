import { lazy } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

const ProductPage = lazy(() => import("./pages/ProductPage"));

const ProductRoutes = () => (
  <Routes>
    <Route index element={<ProductPage />} />
    <Route path="*" element={<Navigate to="." replace />} />
  </Routes>
);

export default ProductRoutes;
