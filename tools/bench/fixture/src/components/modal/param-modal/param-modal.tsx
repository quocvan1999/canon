import { Modal, type ModalProps } from "antd";
import { StringParam, useQueryParam } from "use-query-params";

type Props = ModalProps & { paramKey: string; paramValue: string };

export default function ParamModal({ paramKey, paramValue, ...props }: Props) {
  const [value, setValue] = useQueryParam(paramKey, StringParam);

  return <Modal {...props} open={value === paramValue} onCancel={() => setValue(undefined)} />;
}
