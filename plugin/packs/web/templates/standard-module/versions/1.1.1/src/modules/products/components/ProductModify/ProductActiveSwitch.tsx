import { Switch } from "antd";
import { forwardRef } from "react";

type Props = {
  value?: boolean;
  onChange?: (checked: boolean) => void;
};

const ProductActiveSwitch = forwardRef<HTMLButtonElement, Props>(
  function ProductActiveSwitch({ value, onChange }, ref) {
    return (
      <Switch
        ref={ref}
        checked={Boolean(value)}
        onChange={onChange}
        aria-label="Active"
      />
    );
  },
);

export default ProductActiveSwitch;
