import dayjs from "dayjs";
import "~/config/dayjs";
import DATE_FORMAT from "~/constants/date-format";
import { BUSINESS_UTC_OFFSET_HOURS } from "../constants";

export const getBusinessNow = () => dayjs().utcOffset(BUSINESS_UTC_OFFSET_HOURS);

export const getBusinessToday = () =>
  getBusinessNow().format(DATE_FORMAT.DB_DATE);

export const isFutureEffectiveDate = (
  effectiveDate: string,
  today = getBusinessToday(),
) => effectiveDate > today;
