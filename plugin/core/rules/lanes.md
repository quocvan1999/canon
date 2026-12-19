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
- The repo contradicts the kit: trust the repo, say so, offer `/canon:onboard`.
- When the user corrects something that would also apply in other projects, end the reply with one line `canon-lesson: <rule in English, no project names>`.
