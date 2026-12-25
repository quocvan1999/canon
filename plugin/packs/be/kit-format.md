# canon be kit format

Location: `<canon data>/kits/be/<repo>/`. Three files plus the optional `scaffold.json`, nothing else. The session-start hook injects `rules.md` and `deviations.md` when `meta.json` matches the repo (git remote; folder name only when the repo or the kit has no remote), so keep both short. It also warns when a source path written in backticks in `rules.md` no longer exists, so write paths from the repo root. The hook budget is 9,500 characters and core, lanes and be rules take about 6,300, leaving about 3,000 for the kit; a kit file that does not fit is listed by path and read on demand.

## rules.md
```markdown
# <repo> — canon be kit

## Hosts
- `<host project>`: controllers in `<folder>`; namespaces `<root>`.

## Slots
| Slot | Real type |
| --- | --- |
| `BaseController` | `<namespace>.<type>` in `<path>` |
| ... every slot in SLOTS.md ... | `none` (closest: `<path>`) |

## Layout
- Interfaces `<folder>`, implementations `<folder>`, request/response `<folder>`, SQL `<folder>` (`<naming>`).

## Errors and permissions
- How `AppException`, `KeyNotFoundException` and `UnauthorizedAccessException` reach HTTP; list return style (tuple or envelope).

## Registration
- Permission codes: `<file>`; DI: `<file>`; the SQL function that checks a permission and the account table the SPs read for the audit name.

## Core files (never edit)
- `<file>`, `<file>`.

## Overrides
- <rule> → <what this repo does instead> — reason: <why>.
- (only if the team differs) new endpoint in a `Repository<T>()` module → SP-first — reason: <why>.

## Commands
- build: `<cmd>` · test: `<cmd or none>`
```
Rules: paths and names only; no code blocks copied from the repo; no connection strings, hosts, URLs or secrets; an override always has a reason.

## deviations.md
```markdown
# <repo> — deviations (do not copy)

| Path | What deviates | Don't copy |
| --- | --- | --- |
| `<feature or file>` | <difference from the standard> | <the pattern not to copy> |
```

## scaffold.json
Read by the standard module's `scaffold.py`, so a new feature lands in the repo's folders and namespaces. Leave out what equals the sample; no file when nothing differs.
```json
{
  "dirs": { "controller": "src/Api/Controllers/{Area}", "service": "src/Services/{Area}" },
  "namespaces": { "controller": "Company.Api.Controllers", "userService": "Company.Services.Users", "baseController": "Company.Api.Controllers" }
}
```
- `dirs` keys: `controller`, `interface`, `service`, `request`, `response`, `sql`; `{Area}` is replaced by the area name.
- `namespaces` keys: the same plus `userService` (namespace of `IUserService`) and `baseController`. Check each against the real files.

## meta.json
```json
{
  "repo": "<repo>",
  "stack": "be",
  "match": { "gitRemote": "<host/org/repo, no credentials>", "folder": "<root folder name>" },
  "canonVersion": "<canon plugin version>",
  "standardModule": "<CURRENT standard module version>",
  "createdAt": "YYYY-MM-DD",
  "updatedAt": "YYYY-MM-DD"
}
```
`gitRemote` is compared case-insensitively after removing the scheme, credentials and a trailing `.git`; leave it `""` when the repo has no remote.
