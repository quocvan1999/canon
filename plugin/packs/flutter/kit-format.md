# canon flutter kit format

Location: `<canon data>/kits/flutter/<repo>/`: `rules.md`, `deviations.md`, `meta.json`, optional `scaffold.json`. The first two are injected at session start, so keep them short (~3,500 characters together). Write source paths from the repo root in backticks: the hook warns when one disappears.

## rules.md
```markdown
# <repo> — canon flutter kit
## App
- package `<name>`; new modules in `<folder>`.
## Slots
| Slot | Real import and name |
| --- | --- |
| ... every slot in SLOTS.md ... | `none` (closest: `<path>`) |
## API
- envelope and status check; list params; what the client's interceptors do.
## Registration
- permissions: `<file>`; endpoints: `<file>`; routes: `<file>`; menu: `<file>`.
## UI copy
- language and forms of address.
## Overrides
- <rule> → <what this repo does> — reason: <why>.
## Commands
- format: `<cmd>` · analyze: `<cmd>` · test: `<cmd>`
```
Paths and names only: no code, env values, hosts or secrets; an override always has a reason.

## deviations.md
`| Path | What deviates | Don't copy |` table.

## scaffold.json
Read by `scaffold.py`; leave out what equals the sample.
```json
{
  "modulesDir": "feature",
  "package": "my_app",
  "imports": {"package:app/common/repository/dio_api.dart": "package:my_app/core/http.dart", "ApiException": "HttpError"},
  "text": {"Cancel": "<the app's wording>"}
}
```
Map only what behaves the same; a slot that differs stays in `rules.md`. `text` matches whole quoted strings of the sample.

## meta.json
```json
{"repo": "<repo>", "stack": "flutter", "match": {"gitRemote": "<host/org/repo>", "folder": "<root folder>"},
 "canonVersion": "<plugin version>", "standardModule": "<CURRENT>", "createdAt": "YYYY-MM-DD", "updatedAt": "YYYY-MM-DD"}
```
`gitRemote` is `""` when the repo has no remote.
