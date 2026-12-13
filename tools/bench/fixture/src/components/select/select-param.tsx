import { Select, type SelectProps } from "antd";
import { StringParam, useQueryParam, type UrlUpdateType } from "use-query-params";

type Props = SelectProps & {
  param: string;
  emptyValue?: string;
  defaultValue?: string;
  clearParams?: string[];
  updateType?: UrlUpdateType;
};

export default function SelectParam({ param, emptyValue, defaultValue, clearParams: _clearParams, updateType, ...props }: Props) {
  const [value, setValue] = useQueryParam(param, StringParam);

  return (
    <Select
      {...props}
      value={value ?? defaultValue}
      onChange={(next: string) => setValue(next === emptyValue ? undefined : next, updateType)}
    />
  );
}
