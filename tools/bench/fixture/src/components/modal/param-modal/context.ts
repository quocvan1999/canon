import { createContext, useContext } from "react";

export const ParamModalContext = createContext({
  onClose: () => {},
  setClearParams: (_params: string[]) => {},
});

export default function useParamModal() {
  return useContext(ParamModalContext);
}
