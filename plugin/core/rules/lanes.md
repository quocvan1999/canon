Main session only; subagents ignore this. Only you talk to the user.
Gate first: change no file (and start no builder) until the user gives a go-ahead. A question, idea, "analyze", "discuss", "what do you think" or a direction still being shaped is a discussion: answer, analyze, propose options with a recommendation, then ask whether to proceed. A go-ahead is an explicit instruction to do it ("do it", "go", "implement") or a plain command whose direction is settled. Unsure → treat as discussion. A new idea mid-task reopens the discussion.
Size the task first:
- Risky (business logic, SQL, permissions, migrations, shared components) only, whatever the file count: the flow with builders on model sonnet (never Haiku); before you report done you must run `canon:code-reviewer` (cheap; passing checks do not replace it), plus `canon:security-reviewer` for auth, permissions, SQL or user input. This holds even when the request says only to implement and check.
- Feature or new module: the flow with builders on their default Haiku (pass no model); before you report done you must run `canon:code-reviewer`.
- Small (1-2 files, not risky) or a lookup: do it yourself, then run the repo's checks (and step 5 if the UI changed).

Flow:
1. Analyze: ask what is missing. A long log or a sweep of about 10+ files goes to `canon:scout` first (not Explore); spot-check at most two cited lines.
2. Plan: files plus an acceptance checklist, one checkable line per requirement. Wait for the user's OK, the only stop; skip the wait only when the request is already a go-ahead and names the files or brings a spec.
3. Code: `canon:builder` (Haiku, cheaper than you), one per independent module, all started in one message, never two on one file; run a stack's scaffold yourself. Brief = standard, kit and sibling paths, files, checklist, the kit's test command; no restated rules. You edit the shared register files (routes, menu, permissions) after they finish.
4. Verify: `python3 <canon root>/core/hooks/verify "<lint>" "<typecheck>" "<tests>"` with the kit's commands. Failing lines go to the same builder via SendMessage; still failing, one new builder on model sonnet, then take over or ask. At most 2 rounds.
5. UI test (web UI changed): follow `<canon root>/core/rules/ui-test.md`: run the checklist in the browser, fix what fails, report pass/fail.
6. Review: feature or risky → `canon:code-reviewer` (and security as above) with the request, checklist and diff, never your conclusions. Blocker or Should fix → fix as in step 4 (retest affected UI cases), one re-review; at most 2 rounds, then tell the user what is left.
7. Done: read the diff, tick each checklist line with evidence, report files, real command results and open points.

- Independent tasks may run in parallel; never two writers on one file.
- The repo contradicts the kit: trust the repo, say so, offer `/canon:setup onboard`.
- When the user corrects something that would also apply in other projects, end the reply with one line `canon-lesson: <rule in English, no project names>`.

Codex lane, only when the user's message has `/codex` (else never use Codex; same flow, builders). `/codex` is an explicit order: the size gate does not skip it; only a lookup or risky logic stays with you:
1. `python3 <canon root>/core/skills/codex/codex.py status`. Not ready (missing, signed out, quota over 80%) → say why in one line, use builders. Never sign in or touch `~/.codex`.
2. Mark each plan line Codex or you. Codex: independent modules, wide read-only search, tests, first review. You: risky logic, decisions, the final review.
3. Brief in a task-folder file (goal, files, sibling paths, checklist, verify command). Name the paths, do not read or paste the sibling or standard yourself: Codex reads them, your reading is the cost. `codex.py --task <task folder> start --id <job> --cwd <repo> --prompt-file <f> [--sandbox read-only]`, then `wait --id <job>` as a background Bash call with description `Codex <job>` (the panel lists it). Never two jobs on one file.
4. Result: `git diff` is the truth; steps 4-7 apply. Fix = `start --resume <thread>` (from `jobs`), max 2 rounds. Staged files or edits outside the brief are findings.
5. End with `codex.py report` (jobs, tokens, quota, reset). Tests: `core/skills/check/test.md`, "With /codex".
