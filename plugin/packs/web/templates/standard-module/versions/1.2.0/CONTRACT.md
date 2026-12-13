# CONTRACT — standard module (React CRUD list) · 1.2.0

**The code is the standard.** `src/modules/products/` is a complete, typechecked module: a list with URL filters, paging and a create/edit dialog. Copy it file by file; this text only covers what the code does not show. When this text and the code disagree, the code wins. Review checks: `BLOCKLIST.md`. Shared imports (`~/…`) are slots: `SLOTS.md` lists what each one must do, the repo's canon kit maps it to the real file.

## 0. Tree and size budget (sample line counts; a new module of the same kind stays within ~1.5×)
```text
src/modules/<module>/
├── api/index.ts                 36  `<entity>Api = { getList, create, update }`, `const baseUrl`
├── types/index.ts                8  backend response record only
├── schemas.ts                   47  list filter + ONE write schema; form/params/payload types via z.infer
├── constants.ts                 31  page label + client-only filter enum/Label/OPTIONS
├── utils/<entity>-*.ts       9–15  pure business rules (date/amount/rules); no such rule → no utils/
├── hooks/queries/index.ts       24  use<Entity>List + find<Entity>InListCache
├── hooks/mutations/index.ts     22  use<Entity>Mutations → { create, update }
├── hooks/use<Entity>Params.ts   85  the only useQueryParams; returns singles + filters + params
├── hooks/use<Entity>Permissions.ts 18  canRead/canCreate/canUpdate
├── components/CreateButton.tsx, <Entity>Toolbar.tsx, <Entity><Field>SelectParam.tsx, <Entity>StatusBadge.tsx  13–32 each
├── components/<Entity>Table/{index,columns,actions,<name>-cell}.tsx   21 / 69 / 26 / 46
├── components/<Entity>Modify/{index,<Entity>Modify,<Entity><Field>Switch|<Field>}.tsx   1 / 133 / 22–29
├── pages/<Entity>Page.tsx       88  presenter
└── index.tsx                    13  lazy page + index route + `Navigate` fallback
```
Naming: components PascalCase with the entity prefix (except `CreateButton`); files inside `<Entity>Table/` lowercase/kebab; utils `<entity>-*.ts`; hooks `use<Entity>*.ts`; plain `export default function X()` with a local `type Props` (no `memo`/`displayName`); hooks and the api object are named exports; columns export `<entity>Columns`. Total ≈ 840 lines for 25 files: more files or 2× the lines means something extra was invented.

## 1. Code style (every new module and API function, CRUD list or special screen)
1. **Types from schemas.** Filters, list params, form values and write payloads are `z.infer` types in `schemas.ts` (`<Entity>ListParams = InfinitePayload<<Entity>ListFilters>`; params of other calls = `z.infer` of a small `z.object`). `types/index.ts` = only what the backend returns (camelCase, `number | null` when nullable). A new request gets its Zod schema first, then its type. No parallel `Payload`/`Params`/`Request` interfaces in `types/`.
2. **One write schema.** `<entity>Schema` = fields + `z.discriminatedUnion("__variant", [create, update + id])` joined with `z.intersection`; when variants carry different fields, put the fields inside each variant. An extra action (publish, reopen, …) = one more `__variant` literal in the SAME union; the form's `onSubmit` narrows with `if (values.__variant === "…")`, never a cast. Types: `Create<Entity>Schema = <Entity>Schema & { __variant: "create" }`. No create/update schemas built with `.omit()`/`.extend()`/`.pick()`. Cross-field checks: `.refine(…, { path, message })` on the schema; business checks call `utils/`. Zod 4 API, messages inline.
3. **API as-is.** Every function is `get(url, { params, skipApiMessage: true })` or `post/put(url, payload, options?)` followed by `return data` (typed `InfiniteRecord<T>` / `DataRecord<T>`, return type inferred). No body re-mapping or field picking, no normalizer, no status check, no toast: the HTTP client's interceptors do case conversion, status checks and messages. Reads pass `skipApiMessage: true`; a write passes it only from a caller's `options?: { skipApiMessage?: boolean }`. Path id: `` `${baseUrl}/…/${payload.id}` ``; `encodeURIComponent` only for user-typed ids that may contain `/ ? # % &` or spaces. **Interceptor order:** axios runs request interceptors last-registered-first, so read the real order before reasoning about what reaches the backend (e.g. whether `__variant` is renamed or stripped). Never strip or rebuild the body in `api/`; a fix belongs in the shared client.
4. **No backend mirrors.** Render the backend's `statusName` / `*Name`; take behaviour from its flags (`can*`, `is*`). Backend codes are a TS literal union (`"DRAFT" | "PUBLISHED"`): no enum or const mirror (`STATUS_CODES`), no label table, no `*_HINTS` text map, no status guessed from strings. A presentation-only map keyed by the union (badge colour) is fine; its text is still `statusName`. `constants.ts` holds the page label, local business numbers (e.g. `BUSINESS_UTC_OFFSET_HOURS`) and client-only filters (`enum + Label + OPTIONS`, like `ProductActiveFilter`). A filter on a backend enum takes its options from an endpoint; none exists → ask.
5. **Minimum code.** No `memo`/`displayName`, JSDoc restating the endpoint, error-shape parsers (`response?.status ?? status ?? code`), retries, extra hooks/utils/wrappers, default-value builders, `any`/`unknown`, file-header or role comments, or tests the sample does not have. Toasts come from the client's interceptors.
6. **Scope.** New modules and new API functions follow § 1. A small edit inside a legacy module keeps that module's style; never mix both styles in one module and never refactor legacy code unasked.

## 2. Per layer
- **queries:** `useQuery({ queryKey: ["<module>", "list", params], queryFn, enabled })` with literal keys (no key factory, no query service); no getDetail: `find<Entity>InListCache` over `getQueriesData(["<module>", "list"])`.
- **mutations:** `{ create, update }`, `onSuccess: invalidate` (`["<module>", "list"]`); no `onError`, no `message.*`. Submit: `await create.mutateAsync(values, { onSuccess: () => onClose() })`.
- **params:** one `useQueryParams` (keyword, filter `withDefault(StringParam, Enum.All)`, `pageIndex`/`pageSize` defaults, `SEARCH_PARAMS.DIALOG`, `SEARCH_PARAMS.ID`); maps URL strings to typed filters; returns (1) `id`, `isEdit`, singles, `openCreate`, `openEdit(id)`, `setPagination` (2) `filters` (3) `params`. Dialog open = `setQuery({ DIALOG: MODIFY, ID }, "replaceIn")`.
- **permissions:** `useHavePermission()` + `PERMISSION_CODES.<CODE>` → `canRead/canCreate/canUpdate` (`canDelete` only with delete); only codes that exist in the backend. Query `enabled: canRead`; the Toolbar gets `canCreate`; actions and cells call the hook themselves.
- **page:** `usePageTitle` → permissions + params → list query → early returns `!canRead` → `PageForbidden`, `isError` → `PageError` (`onRetry`), `isLoading` → `PageLoading`; table `loading={isFetching}`; `PageContainer` Header (breadcrumb + toolbar) / Content (table) / Footer (`Pagination`); `ParamModal` (`paramKey=DIALOG`, `paramValue=MODIFY`, `footer={null}`, `centered`, `destroyOnHidden`) → `<Entity>Modify`.
- **toolbar:** `InputSearchParam` + `<Entity><Field>SelectParam` + `CreateButton` when `canCreate`; `clearParams = ["pageIndex"]`, `updateType="replaceIn"`; options from `constants.ts`, never inline.
- **table:** shared `Table` (`rowKey="id"`, `pagination={false}`, `scroll={true}`); static columns, row number `index + 1`, `width` + `ColumnContent`, money right-aligned, actions `fixed: "right"`. `actions.tsx`: `if (!canUpdate || !can<Edit>(record)) return null`, then shared `Edit` → `openEdit(record.id)`. Toggle cell: Badge without permission, `Switch` (`disabled={!canToggle || update.isPending}`) + `update.mutate(fullPayload)` with it. Extra row action: render only when the backend flag allows it, `publish.mutate({ __variant: "publish", id })` from `use<Entity>Mutations`; a confirm dialog has no sample → ask.
- **modify:** `useParamModal()` (`onClose`, `setClearParams([SEARCH_PARAMS.ID])` in `useLayoutEffect`); `initialData` from the list cache; `formRef.current?.reset({ __variant, … })` in `useEffect([isEdit, initialData])`; `isEdit && !initialData` → inline "not found"; `Form` + `FormGroup` per field; locked field `disabled={isEdit}`; Cancel + submit inside the form.
- **utils:** pure functions; dates via the project's dayjs + the local UTC offset + `DATE_FORMAT.DB_DATE` string compare; components only call them.
- **labels:** UI text inline in JSX and Zod in the app's language; only reused labels in `constants.ts`; every input, button and switch has an `aria-label`.

## 3. Don't copy (smells seen in real modules; the sample is already clean)
- `isLoading || isFetching` for the table → `isFetching` (TanStack Query 5: already true on the first load); `isLoading && !data` → `isLoading`.
- A guard in a cell that repeats what `disabled` and the permission check already enforce → keep only the type-narrowing check (`hasProductPrices`).
- `encodeURIComponent` around backend ids → `${payload.id}`.
- Kept on purpose: `typeof rawId === "string"` in `use<Entity>Params` (the computed `SEARCH_PARAMS.ID` key types the value `string | number`; tsc fails without it), the 3 group comments in its return, the explicit 3-entry `OPTIONS` array, `mutationFn: (data) => api.x(data)`.

## 4. Registration (outside the module)
Snippets in `registration/`: (1) permission code (only backend codes) → (2) route path constant + one menu leaf `{ key, label, path, permissionCode }` → (3) lazy `<Entity>Routes` at `${ROUTE_PATH_<ENTITY>}/*`. The kit names the real files.

## 5. File order
1. File plan (tree, permission code, menu leaf, route, real fields; which sample file each mirrors) → wait for OK.
2. `types` → `schemas` → `constants` → `utils` → `api` → `hooks/queries` → `hooks/mutations` → `use<Entity>Params` → `use<Entity>Permissions` → components small → large → page → module `index.tsx` → registration. Open the sample counterpart before writing each file.
3. Verify: the kit's lint, format check and typecheck/build commands + `BLOCKLIST.md` § 2 check.

## 6. Other repos
Rename slots, shared imports and folder names to the repo's (via the kit) — never the architecture or § 1.

## 7. No sample → stop and ask
delete or confirm dialog · custom empty state · getDetail query · tests · migrating a legacy module · a new backend permission code · changing a shared component's default or creating a new shared component · anything else the sample does not show (multi-select or date-range filters, upload, tree rows…). Describe the need, propose the smallest option, wait.
