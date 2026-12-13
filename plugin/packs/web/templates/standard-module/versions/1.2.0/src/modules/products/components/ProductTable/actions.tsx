import Edit from "~/components/table/actions/edit";
import { useProductParams } from "../../hooks/useProductParams";
import { useProductPermissions } from "../../hooks/useProductPermissions";
import type { ProductRecord } from "../../types";
import { canEditProduct } from "../../utils/product-rules";

type Props = {
  record: ProductRecord;
};

export default function ProductActions({ record }: Props) {
  const { canUpdate } = useProductPermissions();
  const { openEdit } = useProductParams();

  if (!canUpdate || !canEditProduct(record)) {
    return null;
  }

  return (
    <Edit
      title="Edit product"
      aria-label="Edit product"
      onClick={() => openEdit(record.id)}
    />
  );
}
