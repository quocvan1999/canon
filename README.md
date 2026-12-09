# canon

A Claude Code plugin of coding standards: the agent copies a typechecked standard module and writes the minimum code.

**Full guide (in Vietnamese): [https://quocvan1999.github.io/canon/](https://quocvan1999.github.io/canon/)**

## Install

In a terminal:
```bash
claude plugin marketplace add quocvan1999/canon && claude plugin install canon@canon
```

Or inside a Claude Code session:
```text
/plugin marketplace add quocvan1999/canon
/plugin install canon@canon
```

Requires Claude Code. To keep it up to date, enable auto-update in `/plugin` → **Marketplaces** → `canon`.

## What's inside

**Stacks**

| Stack | Status |
| --- | --- |
| Web (React) | rules, standard module, feature / review / onboard skills |
| Backend (.NET), Flutter, Android | common rules and safety hook only; dedicated sets coming later |

**Skills** (invoke as `/canon:<name>`)

| Skill | What it does |
| --- | --- |
| `web-feature` | build a screen from the standard module, with a file plan first |
| `web-review` | review the uncommitted diff against the standard (read-only) |
| `web-onboard-project` | create or update a repo's kit (preview first) |
| `feedback` | render one sanitized feedback block for the maintainer |
| `debug-systematically` | root-cause debugging workflow |
| `safe-git-commit` | stage and commit only the task's changes |
| `guide` | short in-chat overview of canon |

**Agents:** `canon:code-reviewer`, `canon:verifier`, `canon:security-reviewer` (read-only) and `canon:qa-tester`.

**Hooks:** compact rules and the matching kit are injected at session start; a guard blocks reading secret files and asks before destructive git or `rm -rf` commands.

## For maintainers

`CLAUDE.md` maps the repo and explains how to apply feedback, add template versions and build a new stack. Release with `/release` (it prints the git commands; it never runs git).

## License

MIT. See [LICENSE](LICENSE).
