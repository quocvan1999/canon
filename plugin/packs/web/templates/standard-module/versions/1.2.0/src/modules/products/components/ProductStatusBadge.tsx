import { Badge } from "antd";
import { PRODUCT_ACTIVE_LABEL, PRODUCT_INACTIVE_LABEL } from "../constants";

type Props = {
  isActive: boolean;
};

export default function ProductStatusBadge({ isActive }: Props) {
  return (
    <Badge
      status={isActive ? "success" : "default"}
      text={isActive ? PRODUCT_ACTIVE_LABEL : PRODUCT_INACTIVE_LABEL}
    />
  );
}
