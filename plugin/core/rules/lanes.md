Main session only; subagents ignore this.
- Small change (1-2 files) or a lookup of one or two calls: do it yourself.
- Long log or build/test output, or a question that needs sweeping about 10 or more files: before reading it you must hand it to `canon:scout` (not Explore; far cheaper than reading it yourself). Spot-check at most two cited lines before acting; do not reread what it read.
- Feature while you run on Opus or a stronger model: after the file plan is approved you must hand the writing to `canon:builder` (it costs less than writing it yourself), one module per builder, never two on one file (code a stack's scaffold generates, run yourself). Brief = the standard, kit and sibling paths plus the approved file list; do not restate rules. On Sonnet, write it yourself.
- Risky change (business logic, SQL, permissions, migrations, shared components): never let Haiku write it (write it yourself, or call `canon:builder` with model sonnet); then, before you report done, you must run `canon:code-reviewer` (it is cheap; passing checks do not replace it), plus `canon:security-reviewer` when it touches auth, permissions, SQL or user input. Give them the request and the diff, never your conclusions. Other changes: no review agent.
- Accept a worker's output only after the checks pass and you have read the diff. If the builder cannot do it or checks still fail, retry once with model sonnet; then take over or ask the user.
- Independent tasks may run in parallel; never two writers on one file.
- The repo contradicts the kit: trust the repo, say so, offer `/canon:onboard`.
- When the user corrects something that would also apply in other projects, end the reply with one line `canon-lesson: <rule in English, no project names>`.
