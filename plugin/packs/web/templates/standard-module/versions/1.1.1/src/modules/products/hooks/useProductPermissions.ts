import { PERMISSION_CODES } from "~/constants/permission-code";
import { useHavePermission } from "~/hooks/use-have-permission";

export const useProductPermissions = () => {
  const havePermission = useHavePermission();

  return {
    canRead: havePermission({
      [PERMISSION_CODES.PRODUCTS]: ({ r }) => Boolean(r),
    }),
    canCreate: havePermission({
      [PERMISSION_CODES.PRODUCTS]: ({ c }) => Boolean(c),
    }),
    canUpdate: havePermission({
      [PERMISSION_CODES.PRODUCTS]: ({ u }) => Boolean(u),
    }),
  };
};
