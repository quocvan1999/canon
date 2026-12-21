---
name: setup
description: Set up canon for a repo or machine: onboard (scan the repo and create its kit), kit (list, export, import kits and lessons, set the docs dir), codex (check that Codex is ready), ui (install the UI test runner).
disable-model-invocation: true
argument-hint: "[onboard [stack] | kit [list|export|import|lessons|forget|docs] | codex | ui]"
allowed-tools: Bash(python3 *kit.py*), Bash(python3 *codex.py* status*), Bash(git rev-parse *), Bash(git remote *), Bash(npm install playwright-core*), Bash(ls *)
---

# canon setup

Input: $ARGUMENTS

First word = mode (none → ask which). Read only that file:
- `onboard [stack]`: `${CLAUDE_PLUGIN_ROOT}/core/skills/setup/onboard.md`.
- `kit ...`: `${CLAUDE_PLUGIN_ROOT}/core/skills/setup/kit.md`.
- `codex`: run `python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/codex/codex.py" status` and say in one line whether Codex is installed, signed in and under the quota limit; if not signed in, tell the user to run `codex login` themselves. Codex is optional.
- `ui`: the UI test runner needs `playwright-core` and Google Chrome (no browser download). Check `${CLAUDE_PLUGIN_DATA}/ui-test/node_modules/playwright-core` and `/Applications/Google Chrome.app` (macOS; elsewhere the user says where Chrome is). Missing package: say it is an npm download of about 14 MB into canon's data folder, and only after the user says yes run `npm install playwright-core --prefix "${CLAUDE_PLUGIN_DATA}/ui-test" --no-audit --no-fund --ignore-scripts`. No Chrome: tell the user to install it; stop.
