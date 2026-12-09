# Changelog — standard module

## 1.1.1
- First public release in canon. Sample module `products` (25 files), contract, block list, slot map and registration snippets.
- API rule: path ids are sent as `${payload.id}`; `encodeURIComponent` only for user-typed ids with reserved characters.
- Interceptor note: axios runs request interceptors last-registered-first; read the real order, never rebuild bodies in `api/`.
- "Don't copy" list (`CONTRACT.md` § 3) applied to the sample: table `loading={isFetching}`, page `isLoading`, no repeated guard in the toggle cell.
