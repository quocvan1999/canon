# BLOCKLIST — standard module (React CRUD list) · 1.1.1

Use in review, in delegation specs (name this file instead of restating rules) and for self-check. § 1 A applies to every new module (CRUD list or special screen); § 1 B to modules that follow the CRUD list. A legacy module edited in its own style is NOT a block (flag only mixing styles inside one module). Details: `CONTRACT.md`.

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

## 2. Grep checks (`M` = module dir; adapt folder names)
- size vs sample: `find $M -type f | sort | xargs wc -l` (compare with `CONTRACT.md` § 0; >1.5× per file or extra files → justify or cut)
- `grep -rnE 'interface \w*(Payload|Params|Request|Dto|DTO)\b|type \w*(Payload|Request|Dto|DTO)\b *=' $M/types`
- `grep -nE 'normaliz|\.map\(|\?\? *\w+\.[A-Z]|\.\.\.payload|\.\.\.params|statusCode|message\.' $M/api/*.ts`
- `grep -rnE 'encodeURIComponent' $M`
- `grep -rnE 'Record<\w*(Status|Code|Type|Mode)\w*, *string>|_(STATUS|TYPE)_LABEL|_HINTS\b|STATUS_CODES|case "[A-Z_]+":|Name\??\.(includes|startsWith)\(' $M`
- `grep -rnE '^\s*(//|/\*\*)' $M` (comments: the sample has only the 3 group comments in `use<Entity>Params`)
- `grep -rnE '\): Promise<|isLoading \|\| isFetching|isLoading && !data' $M` (`CONTRACT.md` § 3)
- `grep -nE '\.(omit|extend|pick)\(' $M/schemas.ts`
- `grep -rnE '\bmemo\(|displayName|response\?\.status|isAxiosError|retry' $M`
- `grep -rnE 'QueryService|MutationService|use[A-Z][A-Za-z]*State\b|use[A-Z][A-Za-z]*Columns\b' $M`
- `grep -rnE ':\s*(any|unknown)\b|as (any|unknown)\b|<(any|unknown)>' $M`
- `grep -rln 'useQueryParams' $M | grep -v 'Params.ts$'`
- `grep -nE 'options=\{\[' $M/components/*Toolbar.tsx`
- `grep -nE 'await .*mutateAsync|onClose\(\)' $M/components/*Modify/*.tsx` (read the lines)
- `grep -rniE 'useState\(.*(open|modal|visible|editing)' $M`
- `grep -rnE 'pageIndex\s*-\s*1|SttCell|getColumns\(|message\.(success|error)|notification\.' $M`
- also read: page early returns `PageForbidden` → `PageError` → `PageLoading` (`isLoading`); query `enabled: canRead`; `ParamModal footer={null} centered destroyOnHidden`; Modify `formRef` + `reset` in `useEffect`, `setClearParams([SEARCH_PARAMS.ID])`; Table `rowKey="id" pagination={false} scroll={true}`; mutations invalidate `["<module>", "list"]`; registration.

## 3. How to report
Per finding: `file:line — rule — minimal fix` (usually "delete", "send the payload as-is", "render statusName"). No sample → "no sample, needs the user's OK"; do not block and do not invent.
