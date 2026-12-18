---
name: canon-release
description: Release canon - bump the version, changelog, docs, checks. Prints the git commands; never runs git.
disable-model-invocation: true
allowed-tools: Read, Bash(python3 tools/*), Bash(command -v *)
---

# Release canon

Never run git: the maintainer does all git himself. Never print secret values.

1. Ask: patch, minor or major? Then 1-5 short changelog bullets (user-visible changes only, generic wording, no company, project or repo names).
2. Dry run first: `python3 tools/release.py --bump <kind> --notes "<bullet>" --dry-run` (repeat `--notes`). It writes nothing; show the version change, the entry and the check results.
3. Fix every `PROBLEM:` line (code or rules, not the scan). A denylist warning means `~/.canon-denylist` is missing: ask the user to create it (one forbidden word per line, kept outside the repo).
4. On approval, run the same command without `--dry-run`. It bumps `version` in `plugin/.claude-plugin/plugin.json` and the plugin entry in `.claude-plugin/marketplace.json`, prepends the CHANGELOG entry, regenerates `docs/index.html`, runs `tools/check.py` (JSON parse, forbidden-name and secret scan, Vietnamese-only-in-docs, size limits) and `claude plugin validate --strict` when `claude` exists (else it warns).
5. Print the git commands it shows and stop. Remind: enable GitHub Pages from `/docs` on `main` once.
