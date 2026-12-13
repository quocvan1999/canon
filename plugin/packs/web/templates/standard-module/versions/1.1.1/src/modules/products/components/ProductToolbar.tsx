import InputSearchParam from "~/components/input/keyword-param";
import CreateButton from "./CreateButton";
import ProductActiveSelectParam from "./ProductActiveSelectParam";

type Props = {
  canCreate: boolean;
};

const CLEAR_PARAMS_ON_FILTER_CHANGE = ["pageIndex"];

export default function ProductToolbar({ canCreate }: Props) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <InputSearchParam
        placeholder="Search products"
        aria-label="Search products"
        className="w-56"
        clearParams={CLEAR_PARAMS_ON_FILTER_CHANGE}
        updateType="replaceIn"
      />
      <ProductActiveSelectParam clearParams={CLEAR_PARAMS_ON_FILTER_CHANGE} />
      {canCreate ? <CreateButton /> : null}
    </div>
  );
}
