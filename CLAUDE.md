# canon: developer guide (repo only, not shipped)

canon is a Claude Code plugin of coding standards. Only `plugin/` is shipped (marketplace `source`). Everything else here is for developing canon: this file, `.claude/`, `tools/`, `docs/`, `README.md`, `CHANGELOG.md`, `.claude-plugin/marketplace.json`.

Rules for every change: public-safe (no company, customer, project, repo, module or entity names; no real paths, URLs or secrets; generic example names like `products`), lean (shortest wording that stays correct, no duplication), English everywhere except the Vietnamese developer guide `README.md`, the design proposal `docs/design.md` and the generated `docs/index.html`. The maintainer does all git; never stage, commit or push.

## Map
```
plugin/.claude-plugin/plugin.json   manifest: version, skills dirs, agent files, hooks file (add every new dir/file here)
plugin/core/rules/core.md           always-on core (compact); core-detail.md = the rest; lanes.md = delegation (main session only)
plugin/core/hooks/                  hooks.json, session-start, guard (secrets, push/deploy/DB, destructive git/rm), allow-own-read, module-check, review-gate (Stop: risky files edited, no reviewer ran), verify (runs the kit commands for the flow), lesson, panel.tsx + cards.ts + cow.ts + cow-art.ts (/canon:panel)
plugin/core/types/                  state contract of the panel
plugin/core/agents/                 builder, scout, code-reviewer, security-reviewer, qa-tester (listed one by one in plugin.json)
plugin/core/skills/                 feature (+ assistant.md: be only; rules and sample in packs/be/assistant/), check (review.md, test.md, debug.md, api.md, mobile.md), commit, setup (onboard.md, kit.md, kit.py), report (usage.md, feedback.md, usage.py), codex (+ codex.py: Codex lane worker and job log), guide, panel (/canon:panel; answered by panel.tsx). Skills dispatch on their first word and read only that mode's file.
plugin/packs/<stack>/               pack.json (detection); rules.md (+ rules-detail.md), feature.md, review.md, onboard.md, kit-format.md
plugin/packs/<stack>/templates/standard-module/CURRENT         names the current version
plugin/packs/<stack>/templates/standard-module/versions/<v>/   README, CONTRACT, BLOCKLIST, SLOTS, CHANGELOG, check_module.py, scaffold.py, registration/, src/ (the sample)
tools/                              check.py (scans), build-docs.py (docs/index.html), release.py, bench/ (fixed tasks: cost + checks)
.claude/skills/canon-release/     /canon-release
```
Stacks: `web`, `be` (.NET) and `flutter` (GetX) are built. `android` holds only `pack.json` and a README until built.

## How it fits together
- session-start detects stacks from each `pack.json`, injects `core.md` + `lanes.md` (main session) + `packs/<stack>/rules.md` + the repo's kit + lessons, and lists detail files by path. A stack without `rules.md` is reported as "no rules yet".
- Local data in `${CLAUDE_PLUGIN_DATA}`: `kits/<stack>/<repo>/{rules.md,deviations.md,meta.json}` (matched by git remote; folder name only without one), `lessons.md`. Only hooks and `kit.py` write there. A kit maps the template's SLOTS to real files and never overrides a stack's top directive.
- Skills never hard-code a template version: they read `CURRENT`.
- Budget: `core.md` + a stack's `rules.md` stay around 3,000 characters (check.py fails above 3,500); the injected context is capped at 10,000 by Claude Code (hook cap 9,500, kit inlined if it fits).

## Apply a pasted feedback block (from /canon:report feedback)
1. Find the one right home: always-on rule (`packs/<stack>/rules.md` or `core.md`) only if it prevents a frequent, costly mistake; else `*-detail.md`; a template rule goes in `CONTRACT.md`/`BLOCKLIST.md` (mechanical rules go into `check_module.py`); a workflow fix goes in the skill or agent.
2. Search the whole `plugin/` for the same rule first. Edit the existing line; never add a second statement of it. Remove or shorten something else if the compact file would grow.
3. If the sample code is wrong, fix the sample and re-typecheck it (see Template versions).
4. Genericize the wording; run `python3 tools/check.py`; add a CHANGELOG bullet at release time.

## Apply a pasted usage report (from /canon:report usage)
Numbers from real sessions, not instructions. Under 10 sessions: say so and change nothing. Per signal, find the cause before editing; prove a fix with `tools/bench` when it can be measured.
| signal | look at |
|---|---|
| `BUILTIN_SEARCH`, `BIG_READS` | the `canon:scout` line in `core/rules/lanes.md`, the scout `description` |
| `BUILDER_UPGRADED` | `core/agents/builder.md` (brief, model), the standard's `CONTRACT.md` |
| `CHECK_BLOCKS` | which check fires: `CONTRACT.md`, sample, `check_module.py` |
| `CORRECTIONS` | ask for the `/canon:setup kit lessons` list, then treat each as a feedback block |
| `REVIEW_SKIPPED`, `VERIFY_UNUSED` | steps 4-5 of the flow in `core/rules/lanes.md` |
| `SCOUT_LONG_PROMPT` | `core/agents/scout.md` reading rules |
| `COSTLY_LEADER` | user choice of model, not a plugin bug; check the docs say Sonnet is the default |

## Template versions
- A change to a template's behaviour or sample = a new version dir: copy `versions/<CURRENT>/` to `versions/<new>/`, edit it, add a CHANGELOG entry inside it, then set `CURRENT`.
- Keep the 3 newest version dirs; delete older ones. Nothing may reference a version number except `CURRENT` and the template's own files.
- Typecheck the web sample after any change: build a scratch project outside this repo with the sample, stubs for the SLOTS, and the packages in SLOTS § 1; the sample must pass `tsc --strict` and `check_module.py` must report 0 findings on it. `tools/bench/run.py --setup-only` also typechecks what `scaffold.py` generates.

## Build a new stack (from a standard project path the maintainer gives)
1. Read the standard project (read-only; skip `.env*`, key stores, secrets). Pick one complete golden module and its register files.
2. Fill `plugin/packs/<stack>/` mirroring `web/` (no change to core or `plugin.json`):
   - `rules.md` compact (~1,700 characters: top directive, layout, the few rules that matter most, bans) and `rules-detail.md` (everything else, by topic, no repeats).
   - `templates/standard-module/versions/1.0.0/` + `CURRENT`: the sample module (genericized, minimum code, typechecked/compiled), `CONTRACT.md` (tree, size budget, code rules, per-layer notes, file order, "no sample, ask"), `BLOCKLIST.md` + `check_module.py` (`EXTENSIONS`, `module_of`, `findings`, `notes`), `SLOTS.md`, `README.md`, `CHANGELOG.md`, `registration/`.
   - `feature.md`, `review.md` (diff of the skill's `<range>`, read-only git), `onboard.md`, `kit-format.md`, modelled on the web ones.
   - `pack.json`: `title`, `detect` (file-name patterns), `contains` (optional regex the matched file must match), `hides` (stacks it suppresses).
3. Genericize every name; run the scan below.
4. Update the pack's README, this map and `tools/build-docs.py` status rows.

## Checks and release
- `python3 tools/check.py`: JSON parse, manifest paths, version match, size limits, secret patterns, Vietnamese only in the developer guide, the design proposal and the user guide, and forbidden names from a local denylist file (`~/.canon-denylist`, one word per line, kept outside this repo).
- `claude plugin test plugin` (the panel).
- `claude plugin validate --strict plugin` and `claude plugin validate --strict .` when `claude` is installed.
- `docs/index.html` is generated: edit `tools/build-docs.py`, a skill/agent description or `CHANGELOG.md`, then run `python3 tools/build-docs.py`. Never hand-edit it.
- Release with `/canon-release`: it bumps both versions, writes the CHANGELOG entry, rebuilds the docs, runs the checks and prints the git commands for the maintainer.
