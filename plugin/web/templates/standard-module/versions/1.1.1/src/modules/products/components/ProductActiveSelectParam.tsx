import type { SelectProps } from "antd";
import SelectParam from "~/components/select/select-param";
import {
  ProductActiveFilter,
  PRODUCT_ACTIVE_FILTER_OPTIONS,
} from "../constants";

type Props = Omit<SelectProps, "options" | "value" | "onChange"> & {
  clearParams?: string[];
};

export default function ProductActiveSelectParam({
  clearParams = ["pageIndex"],
  className = "w-40",
  ...props
}: Props) {
  return (
    <SelectParam
      param="isActive"
      aria-label="Filter by status"
      placeholder="Status"
      defaultValue={ProductActiveFilter.All}
      emptyValue={ProductActiveFilter.All}
      options={PRODUCT_ACTIVE_FILTER_OPTIONS}
      showSearch={false}
      className={className}
      clearParams={clearParams}
      updateType="replaceIn"
      {...props}
    />
  );
}
