import type { ColumnsType } from "antd/es/table";
import ColumnContent from "~/components/table/column-content";
import { formatNullableCurrency } from "~/utils/format-currency";
import { formatDisplayDate } from "~/utils/format-date";
import type { ProductRecord } from "../../types";
import ProductActions from "./actions";
import ProductActiveCell from "./active-cell";

export const productColumns: ColumnsType<ProductRecord> = [
  {
    title: "#",
    key: "rowNumber",
    align: "center",
    width: 64,
    render: (_value, _record, index) => index + 1,
  },
  {
    title: "Effective date",
    dataIndex: "effectiveDate",
    width: 140,
    render: (value: ProductRecord["effectiveDate"]) => (
      <ColumnContent width={140} content={formatDisplayDate(value)} />
    ),
  },
  {
    title: "Price",
    dataIndex: "price",
    align: "right",
    width: 160,
    render: (value: ProductRecord["price"]) => (
      <ColumnContent width={160} content={formatNullableCurrency(value)} />
    ),
  },
  {
    title: "Discount",
    dataIndex: "discount",
    align: "right",
    width: 140,
    render: (value: ProductRecord["discount"]) => (
      <ColumnContent width={140} content={formatNullableCurrency(value)} />
    ),
  },
  {
    title: "Net price",
    dataIndex: "netPrice",
    align: "right",
    width: 140,
    render: (value: ProductRecord["netPrice"]) => (
      <ColumnContent width={140} content={formatNullableCurrency(value)} />
    ),
  },
  {
    title: "Active",
    dataIndex: "isActive",
    align: "center",
    width: 100,
    render: (_value: ProductRecord["isActive"], record) => (
      <ProductActiveCell record={record} />
    ),
  },
  {
    title: "Actions",
    key: "actions",
    align: "center",
    fixed: "right",
    width: 90,
    render: (_value, record) => <ProductActions record={record} />,
  },
];
