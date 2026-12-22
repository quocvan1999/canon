# BLOCKLIST — standard module (Flutter CRUD) · 1.0.0

A legacy module edited in its own style is not a block (flag only mixed styles in one module).

## 1. Review must BLOCK
- views or widgets calling the HTTP client, a service or `ApiEndpoints`; dialogs or `BuildContext` in a controller
- a second state library, a controller not extending `BaseController`, `setState` for screen state
- hard-coded URL or color, `print`, `as List`/`as Map` on a response
- missing `isClosed`/`mounted` check after `await`; double submit possible; page advanced before success
- missing permission guard on a route, action button or controller method; behaviour decided by display text
- invented fields, endpoints or permission codes; new package, repository/usecase layer or wrapper the sample lacks
- a secret in source or in a bundled asset

## 2. Checks (`M` = module dir)
```bash
python3 check_module.py "$M"
```
Every finding is a defect unless the line shows otherwise; a `note:` needs a reason or a cut. Then read what no script judges: state order (loading, error, empty, content), `onClose` disposes, route guards and bindings.

## 3. How to report
`file:line — rule — minimal fix`. No sample → "no sample, needs the user's OK"; do not block and do not invent.
