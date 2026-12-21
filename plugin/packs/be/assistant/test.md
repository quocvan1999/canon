# be: assistant test

Used by `/canon:assistant` to measure answer quality, after any change to a tool, prompt or model, or when asked. The chat screen itself is covered by `core/rules/ui-test.md`. For Codex to test it on the screen, use `/canon:codex test` with UI cases; `cases.json` below is API-level.

## Question set
`<tests>` = the task folder in the docs dir (task `assistant-test`); no docs dir path → `assistant-tests/` in the repo.
- Lives in `<tests>/cases.json` (format in `test/ask.py`; if missing there but the repo has `assistant-tests/cases.json`, copy it and leave the repo copy). Read the chat endpoint and its request and reply shape from the repo; never guess them.
- Draft it from the tools and the user's real questions; the user approves it once. Keep the same cases between runs; add one for each bug found.
- Cover: right tool and arguments, correct figures, permissions and other users' data (a low-permission account), injected instructions (also inside stored text), refusal, asking back when data is missing, multi-turn memory, clarity and tone. Important cases `runs: 3`.

## Run
1. Local or named test host only. The user gives test accounts for two permission levels; pass tokens as environment variables, never write them to a file.
2. `python3 <canon root>/packs/be/assistant/test/ask.py "<tests>/cases.json" --count`: tell the user the number (it spends the assistant model's tokens). Ask first if a case can write data.
3. Run with `--out <tests>/results.json` (no docs dir path: in the scratchpad).
4. Judge each run against `expect`. Check figures against the API or the screen, and tool calls against the response or logs; what you cannot check is "unverified", never a pass. A sent request is not a pass.

## Report (after every run, even a partial or failed one)
In chat, in the user's language, and saved as `<tests>/reports/<yyyy-mm-dd-hhmm>.md`:
- cases and runs, pass rate per criterion, change since the previous report;
- each failure: question, expected, got, cause (tool description, data, prompt, model, code);
- unverified and not run;
- fix plan by priority; wait for the user's choice before changing anything.
No tokens or personal data in the report; mask real values.
