import type { ReactNode } from "react";

export default function ColumnContent({ width, content }: { width: number; content?: ReactNode }) {
  return <div style={{ width }}>{content ?? "-"}</div>;
}
