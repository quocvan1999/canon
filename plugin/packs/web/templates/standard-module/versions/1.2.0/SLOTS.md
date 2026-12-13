# SLOTS — what the sample imports · 1.2.0

The sample imports shared code through `~/…` paths (`~/` = the app's `src/` alias). Each path is a **slot**: the behaviour the module relies on. The repo's canon kit (`rules.md`, "Slots") maps every slot to the repo's real file or says "none". A repo without a slot: reuse its closest equivalent; if there is none, ask before creating a minimal one with the signature below. Never reshape the module to fit.

## 1. npm packages
`react`, `react-router-dom` (`Routes/Route/Navigate`), `antd` 5 (+ `antd/es/table` `ColumnsType`), `@tanstack/react-query` 5, `use-query-params` 2 (+ the app's router adapter), `react-hook-form` + `@hookform/resolvers/zod`, `zod` 4 (`z.iso.date`, `z.int`, `error:`), `dayjs` (`utc` plugin configured once).

## 2. Slots
| Slot | Used by | Contract the sample relies on |
| --- | --- | --- |
| `~/config/axios` → `customAxios` | `api/` | axios instance; `get/post/put(url, body?, { params?, skipApiMessage? })`; interceptors convert case, check the response status, show write messages and errors (see § 3) |
| `~/types/response` → `InfinitePayload<T>`, `DataRecord<T>`, `InfiniteRecord<T>` | schemas, api, queries | `InfinitePayload<T> = T & { pageIndex; pageSize }`; `DataRecord<T> = { data: T; totalRecord: number; message: string; statusCode: number }`; `InfiniteRecord<T> = DataRecord<T[]>` |
| `~/constants/search-params` → `SEARCH_PARAMS`, `SEARCH_PARAM_VALUES` | params, page, Modify | `SEARCH_PARAMS.{ KEYWORD, PAGE_INDEX, PAGE_SIZE, DIALOG: "dialog", ID: "id" }`, `SEARCH_PARAM_VALUES.MODIFY = "modify"` |
| `~/constants/pagination` | params | `PAGE_INDEX_DEFAULT = 1`, `PAGE_SIZE_DEFAULT` |
| `~/constants/date-format` (default `DATE_FORMAT`) | utils, Modify | `DATE` (display) and `DB_DATE: "YYYY-MM-DD"` |
| `~/constants/permission-code` → `PERMISSION_CODES` | permissions | `as const` map of backend permission codes |
| `~/hooks/use-have-permission` → `useHavePermission` | permissions | `havePermission({ [CODE]: ({ c, r, u, d }) => boolean })` |
| `~/utils/build-pagination-query` → `buildPaginationQuery(page, size, currentSize)` | params | `{ pageIndex, pageSize }` with `undefined` for defaults; page 1 when the size changes |
| `~/utils/format-currency` → `formatNullableCurrency(n?)` | columns | `"—"` for null, else formatted money |
| `~/utils/format-date` → `formatDisplayDate(s?)` | columns | `"—"` if empty, display format if valid |
| `~/config/dayjs` | utils | side-effect import that registers dayjs plugins |
| `~/context/page-title` → `usePageTitle(title)` | page | sets the layout title |
| `~/components/page-container` (default `PageContainer`) | page | compound `.Header({ breadcrumb?, right? })`, `.Content`, `.Footer` |
| `~/components/fallbacks/page-forbidden` · `page-error` · `page-loading` | page | `PageForbidden({ breadcrumbLabel, subTitle })`, `PageError({ breadcrumbLabel, title, onRetry? })`, `PageLoading({ breadcrumbLabel, right? })`, all inside the page frame |
| `~/components/modal/param-modal/param-modal` (default `ParamModal`) | page | opens when URL `paramKey === paramValue`; antd `ModalProps`; on close clears `paramKey` + registered params |
| `~/components/modal/param-modal/context` (default `useParamModal`) | Modify | `{ onClose(), setClearParams(string[]) }` |
| `~/components/form` → `Form`, `FormGroup`, `FormDatePicker`, `FormRef` | Modify | RHF shell: `Form({ ref, resolver, onSubmit, className })`, `FormRef.reset`; `FormGroup({ name, label?, isRequired?, getValueFromEvent? })` wraps `Controller` + label + error; `FormDatePicker` stores a `DB_DATE` string |
| `~/components/input/money-input` (default `MoneyInput`) | Modify | `InputNumber` with money formatting; the form stores a number |
| `~/components/input/keyword-param` (default `InputSearchParam`) | Toolbar | debounced keyword ↔ URL; `clearParams`, `updateType` |
| `~/components/select/select-param` (default `SelectParam`) | SelectParam | Select ↔ URL `param`; `emptyValue`/`defaultValue` remove the param |
| `~/components/button/add-button` (default `AddButton`) | CreateButton | antd button with a plus icon |
| `~/components/table/table` (default `Table`) | Table | antd `Table` + `scroll={true}` for auto height |
| `~/components/table/column-content` (default `ColumnContent`) | columns | `{ width, content }`, one line + tooltip, `"-"` when empty |
| `~/components/table/actions/edit` (default `Edit`) | actions | text button with an edit icon |

## 3. Interceptor behaviour the sample depends on (describe the real one in the kit)
- Write success messages and all errors are shown by the client's interceptors, so modules never toast and have no `onError`; reads pass `skipApiMessage: true`.
- Case conversion (if any) happens in interceptors: client types are camelCase and modules never normalize.
- A body-level error status (HTTP 200 with an error code) is turned into an error by an interceptor, so `api/` never checks `statusCode`.
- Request interceptors run last-registered-first in axios. Before claiming what reaches the backend (e.g. `__variant`), read the real registration order.
- A repo whose client does none of this: follow the kit; the module still must not toast by hand.
