import { InputNumber, type InputNumberProps } from "antd";

export default function MoneyInput(props: InputNumberProps<number>) {
  return <InputNumber<number> {...props} />;
}
