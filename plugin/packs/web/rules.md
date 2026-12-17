# canon web (React / TypeScript)

**Top directive:** copy the standard module and write the minimum code. Real, typechecked code: `packs/web/templates/standard-module/versions/<CURRENT>/src/modules/products/` (path in the header). Open each file's sample first. The kit maps imports and register files, never overriding this.

- **New CRUD list: generate it, never type it.** Write the spec to a temp file, then run `python3 <canon root>/<standard module>/scaffold.py <abs app src> <spec file>` (no heredoc or `cd`). Spec: `{"module":"price-lists","entity":"PriceList","label":"Price lists","permission":"PRICE_LISTS","active":true,"fields":[{"name":"code","label":"Code","type":"string","required":true}]}` (types `string text int money date boolean`; `active` = isActive; `--config <file>` if the header lists one). Then register and add what the spec cannot express; do not read the output back.
- **Layout:** module = `api/index.ts`, `types/index.ts`, `schemas.ts`, `constants.ts`, `utils/` (real business rules only), `hooks/{queries,mutations}`, `use<Entity>Params.ts`, `use<Entity>Permissions.ts`, `components/`, `pages/<Entity>Page.tsx`, `index.tsx`. Table = `index` + static `columns` + `actions` (+ cells), as the sample. Dialog = `<Entity>Modify/`. Each file <=1.5x its sample; a CRUD list is ~25 files / ~840 lines.
- **Types:** params, filters, forms and payloads are `z.infer` types from `schemas.ts`; `types/` = backend records only. One write schema with a `__variant` discriminated union.
- **API as-is:** `get(url, { params, skipApiMessage: true })` / `post|put(url, payload, options?)`, then `return data`. No re-mapping, normalizing, status checks or toasts. Read the client's interceptors first.
- **Backend data:** render `statusName`/`*Name`, use `can*`/`is*` flags; no enum, label-table or hint mirrors.
- **Screens:** `useQueryParams` only in `use<Entity>Params`; dialogs open via URL params and `ParamModal`; static columns with row number `index + 1`; `onClose` inside `onSuccess`.
- **Bans:** `memo`, `displayName`, comments, error parsers, retries, wrapper hooks/utils, `any`/`unknown`, tests, `isLoading || isFetching`.
- No sample for it → ask. Legacy module → keep its style.

Details by topic (read what you touch): `packs/web/rules-detail.md`.
