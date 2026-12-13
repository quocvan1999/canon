import type { ButtonProps } from "antd";
import AddButton from "~/components/button/add-button";
import { useProductParams } from "../hooks/useProductParams";

export default function CreateButton(props: ButtonProps) {
  const { openCreate } = useProductParams();

  return (
    <AddButton type="primary" {...props} onClick={openCreate}>
      Add product
    </AddButton>
  );
}
