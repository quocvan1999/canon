# canon web details

Extends `rules.md`; nothing here repeats it. Sections are by topic.

## Structure
- A `.tsx` that exports a component exports only components; hooks, helpers and constants live in `hooks/`, `utils/`, `constants.ts`. A component's own `type Props` stays in its file. No new barrels unless siblings have them.
- Naming: components PascalCase with the entity prefix (except `CreateButton`); files inside `<Entity>Table/` lowercase/kebab; utils `<entity>-*.ts`; plain `export default function X()`; hooks and the api object are named exports.
- More files or 2x the lines of the sample means something extra was invented.

## Schemas and types
- Each extra action (publish, reopen) = one more `__variant` literal in the same union. No create/update schemas via `.omit()`/`.extend()`/`.pick()`. Cross-field checks with `.refine` on the schema.
- No parallel `*Payload`/`*Params`/`*Request` interfaces in `types/`.

## API and client
- `api/` only calls the shared HTTP client. A write gets `skipApiMessage` only from the caller's `options`. No `?? item.Id` fallbacks.
- Path ids as `${payload.id}`; `encodeURIComponent` only for user-typed ids with reserved characters.
- axios runs request interceptors last-registered-first: read the real order before claiming what reaches the backend. Never strip or rebuild bodies "for the middleware"; fixes go in the shared client.
- If the client toasts and checks status: no `message.*`/`notification.*`, no `throw` on `statusCode`; `onError` only rolls back UI.
- Never hard-code hosts or env values; use the repo's client and env helper.

## Backend data
- Backend codes are a TS literal union: no const mirror (`STATUS_CODES`), no `*_HINTS`, no status guessed from strings. A colour-only map keyed by the union is fine.
- `constants.ts` = page label, local business numbers, client-only filters (`enum + Label + OPTIONS`).

## Screen behaviour
- Query: literal keys `["<module>", "list", params]`, `enabled: canRead`; no getDetail, find the record in the list cache. Mutations invalidate `["<module>", "list"]`; submit with `await mutateAsync(values, { onSuccess: () => onClose() })`.
- Params hook returns singles + `filters` + `params`; dialog = `dialog=modify` + `id`.
- Permissions: `use<Entity>Permissions` → `canRead/canCreate/canUpdate` from backend codes only.
- Page: early returns `PageForbidden` → `PageError` (retry) → `PageLoading` (`isLoading`); table `loading={isFetching}`; pagination in the footer.
- Table: never page math or a row-number cell component for the row number; widths + shared cell content; money right-aligned; actions fixed right; `actions.tsx` reads permissions itself.
- Table layout: before reporting done, compare its files with the sample's table folder. Wrong: columns and action logic inline in the list component, with a conditional action column. Right: `components/<Entity>Table/{index,columns,actions}.tsx`, with `columns` a static array.
- Form: `formRef.reset({ __variant, ... })` in `useEffect`; locked fields `disabled={isEdit}`; inline "not found" when editing a missing record.
- Toolbar options come from `constants.ts`, never inline. Every input, button and switch has an `aria-label`.

## More bans
JSDoc restating the endpoint, file-header or role comments, default-value builders, explicit `Promise<...>` return types on api functions, query/mutation service classes, `use<Entity>State`, `use<Entity>Columns`, `isLoading && !data`.

## Scope
- New modules and API functions follow the rules, special screens included (only their tree comes from their sibling). Small edits in a legacy module keep its style; never mix styles in one module or migrate unasked.
- No sample for it (delete/confirm, empty state, getDetail, tests, new permission code, new shared component, multi-select or date-range filters, upload): stop, propose the smallest option, ask.
- Shared components are reused as-is; any change is an opt-in prop with the old default.

## Verify
Run the kit's lint, format check and typecheck/build for the touched app, and the standard module's `check_module.py <module dir>` on every touched module; report the real output.
