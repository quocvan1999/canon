# bench-deviating — canon web kit

## Apps
- `.`: new modules in `src/features`; alias `~/` = `src`.

## Slots
| Slot | Real import |
| --- | --- |
| `~/config/axios` → `customAxios` | `~/lib/http` → `{ http }` |
| `~/components/button/add-button` → `AddButton` | `~/ui/buttons` → `{ CreateActionButton }` |
| `~/components/table/table` → `Table` | `~/ui/data-table` → `{ DataTable }` |
| `~/components/page-container` → `PageContainer` | `~/layout/page` → `{ Page }` |
| every other slot | same path and name as the sample |

## Registration
- Permission codes: `src/constants/permission-code.ts`; menu: `src/config/menu-defaults.ts`; route paths: `src/constants/route-path.ts`; routes: `src/routes/AppRoutes.tsx`.

## Commands
- typecheck: `npm run typecheck`
