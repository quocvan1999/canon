type Actions = { c?: boolean; r?: boolean; u?: boolean; d?: boolean };

export const useHavePermission = () => (rules: Record<string, (actions: Actions) => boolean>) =>
  Object.values(rules).every((rule) => rule({ c: true, r: true, u: true, d: true }));
