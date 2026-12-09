# canon

A Claude Code plugin of coding standards: the agent copies a typechecked standard module and writes the minimum code. It injects compact rules at session start, guards secret files and destructive commands, and ships review subagents and skills. The web (React) stack is built; backend, Flutter and Android follow.

Guide (Vietnamese): https://quocvan1999.github.io/canon/

## Install
```bash
claude plugin marketplace add quocvan1999/canon && claude plugin install canon@canon
```
Then enable auto-update: `/plugin` → **Marketplaces** → `canon` → auto-update.

## Update
```bash
claude plugin marketplace update canon && claude plugin update canon@canon
```
Restart Claude Code to apply it.

## Uninstall
```bash
claude plugin uninstall canon@canon && claude plugin marketplace remove canon
```
Uninstalling also deletes the project kits stored in the plugin's data folder.

## Use
`/canon:guide` gives an overview; `/canon:web-onboard-project` creates a kit for a repo; `/canon:web-feature` builds a screen; `/canon:web-review` reviews uncommitted changes; `/canon:feedback` turns a correction into a block to send back.

## License
MIT
