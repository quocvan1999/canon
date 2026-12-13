import { Input, type InputProps } from "antd";
import { StringParam, useQueryParam, type UrlUpdateType } from "use-query-params";

type Props = InputProps & { clearParams?: string[]; updateType?: UrlUpdateType };

export default function InputSearchParam({ clearParams: _clearParams, updateType, ...props }: Props) {
  const [keyword, setKeyword] = useQueryParam("keyword", StringParam);

  return <Input {...props} value={keyword ?? ""} onChange={(event) => setKeyword(event.target.value, updateType)} />;
}
