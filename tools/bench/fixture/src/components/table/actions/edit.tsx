import { Button, type ButtonProps } from "antd";

export default function Edit(props: ButtonProps) {
  return (
    <Button type="text" {...props}>
      Edit
    </Button>
  );
}
