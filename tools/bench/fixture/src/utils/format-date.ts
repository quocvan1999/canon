import dayjs from "dayjs";

export const formatDisplayDate = (value?: string | null) =>
  value ? dayjs(value).format("DD/MM/YYYY") : "-";
