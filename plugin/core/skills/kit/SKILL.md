---
name: kit
description: Manage canon's local data - list, export and import project kits and lessons, forget a lesson, or set the docs dir.
disable-model-invocation: true
argument-hint: "[list | export [file] | import <file> | lessons | forget <n> | docs [path|off]]"
allowed-tools: Bash(python3 *kit.py*)
---

# canon kit

Input: $ARGUMENTS (empty → `list`)

Run exactly one command and show its output:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/kit/kit.py" --data "${CLAUDE_PLUGIN_DATA}" <command> [args]
```
- `docs [path|off]`: the folder for working files (plans, cases, reports, prompts). No argument shows it; `off` keeps them where they went before and stops the question.
- `export [file]`: one JSON file (default in the home folder) to copy to another machine. It can hold project paths and names: the user must not publish it.
- `import <file>`: only a file the user exported. Existing kits that differ are skipped; add `--force` only when the user asks to overwrite.
