---
name: feedback
description: Turn a correction into one sanitized feedback block to send to the canon maintainer. Shows text only.
disable-model-invocation: true
argument-hint: "[stack] [what went wrong]"
allowed-tools: Read, Bash(git status *), Bash(git diff *), Bash(git rev-parse *)
---

# canon feedback

Input: $ARGUMENTS

Produce ONE sanitized markdown block the user copies to the canon maintainer. Show it and stop. Do not write files, send anything, or change git state.

## Steps
1. **Stack:** `web`, `be`, `flutter`, `android` or `core`. Take it from the arguments or the context header (`stacks:`); if still unclear, ask once.
2. **Version:** `version` in `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` (also in the context header, `canon <version>`).
3. **What happened:** from the conversation and the arguments: what the agent did wrong and what is correct. Ask one short question if either is unclear.
4. **Optional diff:** ask whether you may read the user's own fix. If yes, run `git status --porcelain` and `git diff HEAD` (read-only) and extract the generic pattern: before, after. Never paste the diff.
5. **Where to fix:** name the canon file or area when it is obvious (`core.md`, `web.md`, `web-detail.md`, a standard module's `BLOCKLIST.md` or `CONTRACT.md`, a skill, a hook); otherwise leave it out.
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
After the block, tell the user to review it once before sending.
