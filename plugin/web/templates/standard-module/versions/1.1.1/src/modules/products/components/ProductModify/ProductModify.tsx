import { zodResolver } from "@hookform/resolvers/zod";
import { useQueryClient } from "@tanstack/react-query";
import { Button, Flex } from "antd";
import { useEffect, useLayoutEffect, useRef } from "react";
import {
  Form,
  FormDatePicker,
  FormGroup,
  type FormRef,
} from "~/components/form";
import MoneyInput from "~/components/input/money-input";
import useParamModal from "~/components/modal/param-modal/context";
import DATE_FORMAT from "~/constants/date-format";
import { SEARCH_PARAMS } from "~/constants/search-params";
import { useProductMutations } from "../../hooks/mutations";
import { findProductInListCache } from "../../hooks/queries";
import { useProductParams } from "../../hooks/useProductParams";
import { productSchema, type ProductSchema } from "../../schemas";
import { isFutureEffectiveDate } from "../../utils/product-date";
import ProductActiveSwitch from "./ProductActiveSwitch";
import ProductNetPrice from "./ProductNetPrice";

export default function ProductModify() {
  const { onClose, setClearParams } = useParamModal();
  const { id, isEdit } = useProductParams();
  const queryClient = useQueryClient();
  const initialData = id ? findProductInListCache(queryClient, id) : undefined;
  const formRef = useRef<FormRef<ProductSchema>>(null);

  const { create, update } = useProductMutations();
  const loading = create.isPending || update.isPending;

  useLayoutEffect(() => {
    setClearParams([SEARCH_PARAMS.ID]);
  }, [setClearParams]);

  const onSubmit = async (values: ProductSchema) => {
    if (values.__variant === "create") {
      await create.mutateAsync(values, { onSuccess: () => onClose() });
      return;
    }
    await update.mutateAsync(values, { onSuccess: () => onClose() });
  };

  useEffect(() => {
    if (isEdit && initialData) {
      formRef.current?.reset({
        __variant: "update",
        id: initialData.id,
        effectiveDate: initialData.effectiveDate,
        price: initialData.price ?? undefined,
        discount: initialData.discount ?? undefined,
        isActive: initialData.isActive,
      });
      return;
    }

    formRef.current?.reset({
      __variant: "create",
      discount: 0,
      isActive: true,
    });
  }, [isEdit, initialData]);

  if (isEdit && !initialData) {
    return (
      <p className="py-6 text-center text-sm text-neutral-500">
        Product not found.
      </p>
    );
  }

  return (
    <Form<ProductSchema>
      ref={formRef}
      resolver={zodResolver(productSchema)}
      onSubmit={onSubmit}
      className="space-y-4 pt-2"
    >
      <FormGroup<ProductSchema>
        name="effectiveDate"
        label="Effective date"
        isRequired
      >
        <FormDatePicker
          aria-label="Effective date"
          disabled={isEdit}
          disabledDate={(date) =>
            !isFutureEffectiveDate(date.format(DATE_FORMAT.DB_DATE))
          }
        />
      </FormGroup>
      <FormGroup<ProductSchema> name="price" label="Price" isRequired>
        <MoneyInput
          aria-label="Price"
          min={0}
          precision={0}
          step={1}
          controls={false}
        />
      </FormGroup>
      <FormGroup<ProductSchema> name="discount" label="Discount" isRequired>
        <MoneyInput
          aria-label="Discount"
          min={0}
          precision={0}
          step={1}
          controls={false}
        />
      </FormGroup>
      <ProductNetPrice />
      <FormGroup<ProductSchema>
        name="isActive"
        label="Active"
        getValueFromEvent={(checked) => Boolean(checked)}
      >
        <ProductActiveSwitch />
      </FormGroup>
      <Flex justify="end" gap={8} align="center" className="pt-2">
        <Button disabled={loading} onClick={() => onClose()}>
          Cancel
        </Button>
        <Button type="primary" htmlType="submit" loading={loading}>
          {isEdit ? "Update" : "Save"}
        </Button>
      </Flex>
    </Form>
  );
}
