import { Table as AntTable, type TableProps } from "antd";

type Props<T> = Omit<TableProps<T>, "scroll"> & { scroll?: boolean };

export function DataTable<T extends object>({ scroll, ...props }: Props<T>) {
  return <AntTable<T> {...props} scroll={scroll ? { x: "max-content" } : undefined} />;
}
