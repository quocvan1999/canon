# BLOCKLIST — standard module (React CRUD list) · 1.2.0

Use in review, in delegation specs (name this file instead of restating rules) and for self-check. § 1 A applies to every new module (CRUD list or special screen); § 1 B to modules that follow the CRUD list. A legacy module edited in its own style is NOT a block (flag only mixing styles inside one module). Details: `CONTRACT.md`. The mechanical rules are checked by `check_module.py` (§ 2).

## 1. Review must BLOCK
**A. Code style**
- parallel request DTO / `*Payload` / `*Params` / `*Request` interfaces in `types/` for data a Zod schema already describes
- an API function that rebuilds, picks or normalizes the body/params/response (`{ ...payload, x: … }`, `.map(` over the response, `normalize*`, `?? item.Id`), checks status or toasts
- `encodeURIComponent` around backend-generated ids
- stripping `__variant` or rebuilding the body in `api/` "because of the interceptors"
- `skipApiMessage` on a write that does not come from the caller's `options`
- label tables (`Record<…, string>`, `switch` labels, `*_HINTS`), const mirrors (`STATUS_CODES`) or status guessed from strings when the backend returns `statusName`/`*Name`/`can*`/`is*` (NOT a block: a colour-only map keyed by the literal union)
- separate create/update Zod schemas via `.omit()`/`.extend()`/`.pick()`; an extra action without its own `__variant` literal
- defensive extras the sample does not have: error-shape parsers, retries, `memo`/`displayName`, wrapper hooks/utils, JSDoc restating the endpoint, file-header/role comments, explicit `Promise<…>` return types on api functions, tests
- `any` / `unknown`; manual `message.success/error` or `onError` toasts

**B. CRUD list structure**
- query/mutation service classes, `use<Entity>State`, `use<Entity>Columns`
- `useQueryParams` outside `use<Entity>Params` (shared `*Param` controls are fine); a dialog opened with `useState` instead of the URL `ParamModal`
- select options hard-coded in the Toolbar; the table wrapped in an extra card; row number depending on `pageIndex`
- `onClose` not inside `onSuccess`
- NOT a block: delete / empty state / getDetail / tests added → flag "no sample, needs the user's OK".

## 2. Checks (`M` = module dir)
Run the script beside this file; it covers every mechanical rule above, so do not grep by hand:
```bash
python3 check_module.py "$M"
```
Every finding is a defect unless the line shows otherwise. A `note:` line (file over 1.5× its sample, extra files) needs a reason or a cut.

Then read, because no script can judge: page early returns `PageForbidden` → `PageError` → `PageLoading` (`isLoading`); query `enabled: canRead`; `ParamModal footer={null} centered destroyOnHidden`; Modify `formRef` + `reset` in `useEffect`, `setClearParams([SEARCH_PARAMS.ID])`, `onClose` only in `onSuccess`; Table `rowKey="id" pagination={false} scroll={true}`; mutations invalidate `["<module>", "list"]`; registration.

## 3. How to report
Per finding: `file:line — rule — minimal fix` (usually "delete", "send the payload as-is", "render statusName"). No sample → "no sample, needs the user's OK"; do not block and do not invent.
