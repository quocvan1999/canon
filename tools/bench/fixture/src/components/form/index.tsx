import { DatePicker, type DatePickerProps } from "antd";
import dayjs from "dayjs";
import { cloneElement, useImperativeHandle, type ReactElement, type ReactNode, type Ref } from "react";
import {
  Controller,
  FormProvider,
  useForm,
  type DefaultValues,
  type FieldValues,
  type Path,
  type Resolver,
} from "react-hook-form";

export type FormRef<T> = { reset: (values: DefaultValues<T>) => void };

type FormProps<T extends FieldValues> = {
  ref?: Ref<FormRef<T>>;
  resolver: Resolver<T>;
  onSubmit: (values: T) => void | Promise<void>;
  className?: string;
  children: ReactNode;
};

export function Form<T extends FieldValues>({ ref, resolver, onSubmit, className, children }: FormProps<T>) {
  const form = useForm<T>({ resolver });
  useImperativeHandle(ref, () => ({ reset: (values) => form.reset(values) }), [form]);

  return (
    <FormProvider {...form}>
      <form className={className} onSubmit={form.handleSubmit(onSubmit)}>
        {children}
      </form>
    </FormProvider>
  );
}

type GroupProps<T> = {
  name: Path<T>;
  label?: string;
  isRequired?: boolean;
  getValueFromEvent?: (value: unknown) => unknown;
  children: ReactElement<{ onChange?: (value: unknown) => void }>;
};

export function FormGroup<T extends FieldValues>({ name, label, getValueFromEvent, children }: GroupProps<T>) {
  return (
    <Controller
      name={name}
      render={({ field, fieldState }) => (
        <label>
          {label}
          {cloneElement(children, {
            ...field,
            onChange: (value: unknown) => field.onChange(getValueFromEvent ? getValueFromEvent(value) : value),
          })}
          {fieldState.error?.message}
        </label>
      )}
    />
  );
}

type DateProps = Omit<DatePickerProps, "value" | "onChange"> & {
  value?: string;
  onChange?: (value: string | undefined) => void;
};

export function FormDatePicker({ value, onChange, ...props }: DateProps) {
  return (
    <DatePicker
      {...props}
      value={value ? dayjs(value) : null}
      onChange={(date) => onChange?.(date ? date.format("YYYY-MM-DD") : undefined)}
    />
  );
}
