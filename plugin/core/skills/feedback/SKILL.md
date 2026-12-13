---
name: feedback
description: Turn a correction into one sanitized feedback block and, after the user approves it, a GitHub Issue for the canon maintainer.
disable-model-invocation: true
argument-hint: "[stack] [what went wrong]"
allowed-tools: Read, Bash(git status *), Bash(git diff *), Bash(git rev-parse *)
---

# canon feedback

Input: $ARGUMENTS

Produce ONE sanitized markdown block for the canon maintainer and show it. Do not change files or git state. Send nothing before the user has read the block and said yes.

## Steps
1. **Stack:** `web`, `be`, `flutter`, `android` or `core`. Take it from the arguments or the context header (`stacks:`); if still unclear, ask once.
2. **Version:** `version` in `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` (also in the context header, `canon <version>`).
3. **What happened:** from the conversation and the arguments: what the agent did wrong and what is correct. Ask one short question if either is unclear.
4. **Optional diff:** ask whether you may read the user's own fix. If yes, run `git status --porcelain` and `git diff HEAD` (read-only) and extract the generic pattern: before, after. Never paste the diff.
5. **Where to fix:** name the canon file or area when it is obvious (`core.md`, `packs/<stack>/rules.md`, `rules-detail.md`, a standard module's `BLOCKLIST.md` or `CONTRACT.md`, a skill, a hook); otherwise leave it out.
6. **Sanitize every line:** remove company, project, repo, module and entity names, file paths, URLs, hosts, emails, tokens, secrets and personal data. Rename domain identifiers to generic ones (`products`, `orders`). Keep only what another project would also need.

## Output format
````markdown
canon feedback
- canon: <version>
- stack: <stack>
- agent did: <one line>
- correct: <one line>
- suggested change: <canon file or area> — <one line>   (omit when unsure)
- example:
  ```
  <minimal generic snippet or command: wrong, then right>
  ```
````
## Send (only after the user says yes to the exact block)
The issue is public. Repository: `repository` in `plugin.json`. With `gh` installed and signed in:
```bash
gh issue create --repo <owner>/<repo> --title "feedback(<stack>): <agent did, short>" --body-file - <<'CANON_FEEDBACK'
<the block>
CANON_FEEDBACK
```
Report the issue URL. No `gh`, not signed in, or the user says no: tell them to copy the block themselves.
