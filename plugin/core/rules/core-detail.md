# canon core details

Extends `core.md`; nothing here repeats it.

## Scope and reuse
- Minimum files = the sibling mirror + the mount point + where the data or id comes from. Do not widen scope mid-task (no prop-drilling sweeps, no rewrites or reformatting of nearby files).
- Shared components, HTTP clients, layouts, base classes: if a change is unavoidable, add an opt-in prop or parameter whose default keeps the old behaviour, enabled only at the call site that needs it, and say why in the plan.
- Do not hard-code copies of labels, flags or enums the backend returns; keep client types equal to what the API returns.
- Minimum code also means: no re-mapping or normalizing payloads or responses, no error-shape parsers, retries, extra null guards, or comments that restate code.

## Config and secrets
- Reuse the repo's env/config helpers; never invent per-environment constants (LOCAL/DEV/PROD); local differences belong in the env/config file.
- Never write a password, key or token into a file git tracks (appsettings, config, `.env`); use user-secrets or an environment variable, and say where it is set.
- Need a non-secret value from a secret file? Ask the user, or read the `.example` file. Say "secret at file:line" instead of printing a value.

## Uncommitted work and destructive actions
- Without the user's explicit request for that exact command on that file, do not run: `git checkout [<rev>] -- <file>`, `git checkout .`, `git restore`, `git reset <path>`, `git reset --hard`, `git clean`, `git stash`, `git switch --discard-changes`, `git show <rev>:<file> > <file>`, and do not overwrite a whole file from another copy.
- To undo your own edit, remove only your own hunks (edit them back or `git apply -R` your own patch). "Revert line X" means edit line X only.
- Agents (builders, Codex) run no git write command (`add`, `restore`, `checkout`, `switch`, `branch`, `commit`); only the main session may, and only when the user asked. Compare `git status` before and after a delegated job.
- Ask the user for a branch name once; never invent one, and do not rename it afterwards unasked.
- Ask first for: deleting files, `push --force`, `--no-verify`, dropping data, migrations or SQL against shared environments, pushing at all.

## Debugging and fixes
- Find the root cause before fixing; never silence errors, swallow exceptions or weaken tests. Full workflow: `/canon:check debug`.

## Corrections
- When the user corrects you, apply it to the rest of the task. If the correction means a canon rule is wrong, say which rule and what it should say.

## Docs dir
- One date folder per day; each run gets its own `<HHmm>_<task>` folder, another task in the same session a new one; a re-test stays in its run's folder.
- `<task>`: `<feature>[-<scope>]`, English kebab-case, max 4 words, feature as named in code, an earlier name reused; the user's own name wins.
- A Codex job inside `/canon:check test` belongs to `test`.
