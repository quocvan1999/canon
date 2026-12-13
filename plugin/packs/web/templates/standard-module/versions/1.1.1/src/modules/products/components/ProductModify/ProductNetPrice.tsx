import { Typography } from "antd";
import { useWatch } from "react-hook-form";
import MoneyInput from "~/components/input/money-input";
import type { ProductSchema } from "../../schemas";
import { calcNetPrice } from "../../utils/product-amount";

export default function ProductNetPrice() {
  const price = useWatch<ProductSchema, "price">({
    name: "price",
  });
  const discount = useWatch<ProductSchema, "discount">({
    name: "discount",
  });

  return (
    <div className="w-full min-w-0 max-w-full">
      <Typography.Title level={5} className="!mb-2 !text-sm">
        Net price
      </Typography.Title>
      <MoneyInput
        aria-label="Net price"
        value={calcNetPrice(price, discount)}
        disabled
        precision={0}
        controls={false}
      />
    </div>
  );
}
