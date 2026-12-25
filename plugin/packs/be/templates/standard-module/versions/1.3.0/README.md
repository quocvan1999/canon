# standard module (.NET CRUD API) · 1.3.0

A complete CRUD feature — paged list, detail, create/update, soft delete, options, Excel export and import, a status workflow, permission checks and its SQL script, every read and write a stored procedure — written with the minimum code. New features copy it; reviews compare against it.

## What is here (read in this order)
1. `src/` — the sample feature `products` (CRUD + export, import, workflow recipes; 15 files). Copy it file by file.
2. `scaffold.py` — generates the plain CRUD part from a JSON spec.
3. `CONTRACT.md` — size budget, code-style rules, SQL rules, registration, file order, what has no sample.
4. `BLOCKLIST.md` — what a review blocks, plus the check script.
5. `SLOTS.md` — each shared type the feature relies on; the repo kit maps them.
6. `registration/` — permission code and DI snippets.

## When to use
- Any new CRUD/list feature in an ASP.NET Core (SQL Server) API that uses a Unit of Work and stored procedures.
- Not for PDF export, upload, per-user approval or jobs (no sample: ask), nor small edits inside a legacy feature: keep its own style.

## Placeholder names
`Products` (area, folder, route), `Product` / `product` / `PRODUCTS` (identifiers) and the fields `Code`, `Name`, `Price`, `IsActive`, `CategoryCode`, `Description`, `Status`, `ChangeNo` are illustrative; drop `Status`/`ChangeNo`/history without a workflow and the import/option parts without those capabilities. After copying, rename `Products` → `<Area>`, `Product` → `<Entity>`, `products` → `<kebab-area>`, `PRODUCTS` → `<PERMISSION>`; replace the fields with the real ones in the DTOs, service, SQL table and SPs together. Fix namespaces and base types with the kit's slot map.

## Definition of done (one feature)
- [ ] Tree equals `CONTRACT.md` § 0; sizes within ~1.5×; no file over 300 lines.
- [ ] Every read and write is an SP; list has 2 result sets; DTO names equal the SP aliases.
- [ ] Every service method checks permission and the write SPs check it again; the code is registered.
- [ ] Soft delete + audit fields; the SP's duplicate check skips the record's own id.
- [ ] `check_module.py` clean on the touched folders.
- [ ] Registered: permission code, DI.
- [ ] The repo's build passes; SQL not run on a shared database without the maintainer's OK.
