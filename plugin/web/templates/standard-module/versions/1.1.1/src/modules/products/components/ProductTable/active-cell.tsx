import { Switch } from "antd";
import { useProductMutations } from "../../hooks/mutations";
import { useProductPermissions } from "../../hooks/useProductPermissions";
import type { ProductRecord } from "../../types";
import { hasProductPrices } from "../../utils/product-amount";
import { canToggleProductActive } from "../../utils/product-rules";
import ProductStatusBadge from "../ProductStatusBadge";

type Props = {
  record: ProductRecord;
};

export default function ProductActiveCell({ record }: Props) {
  const { canUpdate } = useProductPermissions();
  const { update } = useProductMutations();
  const canToggle = canToggleProductActive(record);

  if (!canUpdate) {
    return <ProductStatusBadge isActive={record.isActive} />;
  }

  const handleChange = (nextActive: boolean) => {
    if (!hasProductPrices(record)) {
      return;
    }

    update.mutate({
      __variant: "update",
      id: record.id,
      effectiveDate: record.effectiveDate,
      price: record.price,
      discount: record.discount,
      isActive: nextActive,
    });
  };

  return (
    <Switch
      checked={record.isActive}
      disabled={!canToggle || update.isPending}
      loading={update.isPending}
      onChange={handleChange}
      aria-label="Active"
    />
  );
}
