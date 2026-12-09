import { Pagination } from "antd";
import { PageError } from "~/components/fallbacks/page-error";
import { PageForbidden } from "~/components/fallbacks/page-forbidden";
import { PageLoading } from "~/components/fallbacks/page-loading";
import ParamModal from "~/components/modal/param-modal/param-modal";
import PageContainer from "~/components/page-container";
import { SEARCH_PARAM_VALUES, SEARCH_PARAMS } from "~/constants/search-params";
import { usePageTitle } from "~/context/page-title";
import ProductModify from "../components/ProductModify";
import ProductTable from "../components/ProductTable";
import ProductToolbar from "../components/ProductToolbar";
import { PRODUCT_LABEL } from "../constants";
import { useProductList } from "../hooks/queries";
import { useProductParams } from "../hooks/useProductParams";
import { useProductPermissions } from "../hooks/useProductPermissions";

export default function ProductPage() {
  usePageTitle(PRODUCT_LABEL);

  const { canRead, canCreate } = useProductPermissions();
  const { id, params, setPagination } = useProductParams();

  const { data, isLoading, isFetching, isError, refetch } = useProductList(
    params,
    { enabled: canRead },
  );

  const rows = data?.data ?? [];
  const total = data?.totalRecord ?? 0;
  const toolbar = <ProductToolbar canCreate={canCreate} />;

  if (!canRead) {
    return (
      <PageForbidden
        breadcrumbLabel={PRODUCT_LABEL}
        subTitle="You do not have permission to view products."
      />
    );
  }

  if (isError) {
    return (
      <PageError
        breadcrumbLabel={PRODUCT_LABEL}
        title="Could not load the product list"
        onRetry={() => void refetch()}
      />
    );
  }

  if (isLoading) {
    return <PageLoading breadcrumbLabel={PRODUCT_LABEL} right={toolbar} />;
  }

  return (
    <PageContainer>
      <PageContainer.Header
        breadcrumb={[{ label: PRODUCT_LABEL }]}
        right={toolbar}
      />
      <PageContainer.Content>
        <ProductTable dataSource={rows} loading={isFetching} />
      </PageContainer.Content>
      <PageContainer.Footer>
        <Pagination
          current={params.pageIndex}
          pageSize={params.pageSize}
          total={total}
          showSizeChanger
          showTotal={(count) => `${count} products`}
          onChange={setPagination}
        />
      </PageContainer.Footer>

      <ParamModal
        title={id ? "Edit product" : "Add product"}
        paramKey={SEARCH_PARAMS.DIALOG}
        paramValue={SEARCH_PARAM_VALUES.MODIFY}
        footer={null}
        centered
        destroyOnHidden
      >
        <ProductModify />
      </ParamModal>
    </PageContainer>
  );
}
