# standard module (React CRUD list) · 1.2.0

A complete list screen — URL filters, paging, permission checks and a create/edit dialog — written with the minimum code. New modules copy it; reviews compare against it.

## What is here (read in this order)
1. `src/modules/products/` — the sample module (25 files, ~840 lines). Copy it file by file.
2. `CONTRACT.md` — size budget, code-style rules, per-layer notes, file order, what has no sample.
3. `BLOCKLIST.md` — what a review blocks, plus the check script.
4. `SLOTS.md` — each shared `~/…` import and the behaviour the module relies on; the repo kit maps them.
5. `registration/` — permission code, menu leaf, route snippets.

6. `scaffold.py` — generates a new CRUD list from a short JSON spec, in the sample's shape.

## When to use
- Use for any new list/filter/dialog screen in a React app with antd, TanStack Query 5, React Hook Form + Zod 4 and `use-query-params`.
- Special screens (calendar, dashboard, report): take the tree from the repo's nearest sibling, but `CONTRACT.md` § 1 still applies.
- Not for small edits inside a legacy module: keep that module's own style.

## Placeholder names
`products` (module folder, query key, URL), `Product` / `product` / `PRODUCT` (identifiers) and the fields `effectiveDate`, `price`, `discount`, `netPrice`, `isActive` are illustrative. After copying, rename in this order: `products` → `<module>`, `Products` → `<Module>`, `Product` → `<Entity>`, `product` → `<entity>`, `PRODUCT` → `<ENTITY>`; then replace the fields with the real backend fields. Drop `utils/` files whose rule the new screen does not have. Fix imports to the repo's real files using the kit's slot map.

## Definition of done (one screen)
- [ ] Tree equals `CONTRACT.md` § 0; sizes within ~1.5×.
- [ ] `use<Entity>Params` is the only `useQueryParams`; returns the 3 groups; dialog via `dialog=modify` + `id`.
- [ ] Permissions via `use<Entity>Permissions`; query `enabled: canRead`; the code exists in the backend.
- [ ] Page early returns `PageForbidden` → `PageError` → `PageLoading`; table in `Content`; pagination in `Footer`.
- [ ] Table: static `<entity>Columns`, row number `index + 1`, widths + `ColumnContent`, money right-aligned.
- [ ] Form: one Zod schema with `__variant`, `.refine` on the schema, `formRef` + `reset` in `useEffect`, `onClose` only in `onSuccess`.
- [ ] `CONTRACT.md` § 1 holds; `BLOCKLIST.md` § 2 check clean.
- [ ] Registered: permission code, menu leaf with `permissionCode`, lazy route.
- [ ] The repo's lint, format check and typecheck/build pass.
