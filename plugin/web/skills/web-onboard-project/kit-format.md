# canon web kit format

Location: `${CLAUDE_PLUGIN_DATA}/kits/web/<repo>/`. Three files, nothing else. The session-start hook injects `rules.md` and `deviations.md` when `meta.json` matches the repo (git remote first, then folder name), so keep both short. The hook budget is 9,500 characters and the core + web rules take about 3,200, leaving about 6,000 for the kit; a kit file that does not fit is listed by path and read on demand.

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

## meta.json
```json
{
  "repo": "<repo>",
  "stack": "web",
  "match": { "gitRemote": "<host/org/repo, no credentials>", "folder": "<repo>" },
  "canonVersion": "<canon plugin version>",
  "standardModule": "<CURRENT standard module version>",
  "createdAt": "YYYY-MM-DD",
  "updatedAt": "YYYY-MM-DD"
}
```
`gitRemote` is compared case-insensitively after removing the scheme, credentials and a trailing `.git`; leave it `""` when the repo has no remote.
