import Table from "~/components/table/table";
import type { ProductRecord } from "../../types";
import { productColumns } from "./columns";

type Props = {
  dataSource: ProductRecord[];
  loading?: boolean;
};

export default function ProductTable({ dataSource, loading }: Props) {
  return (
    <Table<ProductRecord>
      rowKey="id"
      columns={productColumns}
      dataSource={dataSource}
      loading={loading}
      pagination={false}
      scroll={true}
    />
  );
}
