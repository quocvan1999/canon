# usage

Run this once, adding only the flags the user asked for (`--all`, `--days N`, `--sessions N`, `--project DIR`):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/report/usage.py" <flags>
```

Show the two tables as printed, then the whole `canon usage report` section inside one ```` ```markdown ```` block so the user can copy it. It holds only numbers, model names and canon or built-in agent names, so it is safe to send back to the canon repo to improve the plugin.

Then run `python3 "${CLAUDE_PLUGIN_ROOT}/core/skills/codex/codex.py" report` and show its two lines under the tables (Codex quota and jobs; empty when `/codex` was never used).

Then, in the user's language, at most 5 lines: does canon look effective (compare the canon rows; under 10 sessions say there is not enough data; different tasks make this a hint, not proof), and what each signal means in plain words. The script only reads local logs and sends nothing; do not open the log files yourself.
