# canon UI test (main session)

For web changes that alter what the user sees or does, after step 4 passes. No UI change → skip and say so.

1. Cases come from the approved checklist: main path, validation, error, empty state, permission, only where they apply. No test files in the repo.
2. App: use the URL the user gave, else start the repo's dev command. Browser: the session's browser tools (built-in pane first, keep it visible). None, app down or no login → say the UI is untested; never claim a pass.
3. Login: the user signs in, or gives a test account for a local or test host. Never store it in the repo, kit or lessons. No production host or data. Ask before deleting records you did not create.
4. Drive it like a user. Prefer page text, console and network over screenshots; screenshot only for layout.
5. Failure inside the approved checklist → fix, rerun step 4 and the failed cases; at most 2 rounds. Anything else (outside scope, unclear requirement, UX idea) → list it with a proposed fix and ask.
6. Report one table: case, pass/fail, evidence. Untested cases stay listed as untested.
