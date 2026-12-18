# canon web kit format

Location: `<canon data>/kits/web/<repo>/`. Three files plus the optional `scaffold.json`, nothing else. The session-start hook injects `rules.md` and `deviations.md` when `meta.json` matches the repo (git remote; folder name only when the repo or the kit has no remote), so keep both short. It also warns when a source path written in backticks in `rules.md` no longer exists, so write paths from the repo root. The hook budget is 9,500 characters and core, lanes and web rules take about 6,000, leaving about 3,500 for the kit; a kit file that does not fit is listed by path and read on demand.

## rules.md
```markdown
# <repo> — canon web kit

## Apps
- `<app path>`: new modules in `<folder>`; alias `~/` = `<path>`.

## Slots
| Slot | Real import |
| --- | --- |
| `~/config/axios` → `customAxios` | `<real path>` → `<name>` |
| ... every slot in SLOTS.md ... | `none` (closest: `<path>`) |

## HTTP client
- Interceptors (real run order): <case conversion / status check / messages / field stripping>.

## Registration
- Permission codes: `<file>`; menu: `<file>`; routes: `<file>`.

## Overrides
- <rule> → <what this repo does instead> — reason: <why>.

## Commands
- lint: `<cmd>` · format check: `<cmd>` · typecheck/build: `<cmd>`
```
Rules: paths and names only; no code blocks copied from the repo; no env values, hosts, URLs or secrets; an override always has a reason.

## deviations.md
```markdown
# <repo> — deviations (do not copy)

| Path | What deviates | Don't copy |
| --- | --- | --- |
| `<module or file>` | <difference from the standard> | <the pattern not to copy> |
```

## scaffold.json
Read by the standard module's `scaffold.py`, so a new module lands in the right folder with the repo's imports. Leave out what equals the sample; no file at all when nothing differs.
```json
{
  "modulesDir": "features",
  "alias": "@/",
  "imports": {
    "~/config/dayjs": "@/lib/dayjs",
    "customAxios": { "from": "@/lib/http", "name": "http", "default": false }
  },
  "text": { "Cancel": "<the app's wording>" }
}
```
- `modulesDir`: under `<app src>`. `alias`: replaces `~/` in every unmapped import.
- `imports`: a sample path → real path, or a sample name (every binding in `SLOTS.md` § 2) → `from`, `name` (real export), `default` (true for a default export). Map only what has the same props and behaviour; a slot that differs stays in `rules.md` for the agent to adapt.
- `text`: exact UI strings of the sample, when the app's language differs.

## meta.json
```json
{
  "repo": "<repo>",
  "stack": "web",
  "match": { "gitRemote": "<host/org/repo, no credentials>", "folder": "<root folder name>" },
  "canonVersion": "<canon plugin version>",
  "standardModule": "<CURRENT standard module version>",
  "createdAt": "YYYY-MM-DD",
  "updatedAt": "YYYY-MM-DD"
}
```
`gitRemote` is compared case-insensitively after removing the scheme, credentials and a trailing `.git`; leave it `""` when the repo has no remote.
