# kit

Empty input → `list`.

Run exactly one command and show its output:
```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/setup/kit.py" --data "${CLAUDE_PLUGIN_DATA}" <command> [args]
```
- `docs [path|off]`: the folder for working files (plans, cases, reports, prompts). No argument shows it; `off` keeps them where they went before and stops the question.
- `export [file]`: one JSON file (default in the home folder) to copy to another machine. It can hold project paths and names: the user must not publish it.
- `import <file>`: only a file the user exported. Existing kits that differ are skipped; add `--force` only when the user asks to overwrite.
