---
name: debug-systematically
description: Root-cause debugging for errors, failing tests and unexpected behaviour, or when an earlier fix did not work.
---

# Debug systematically

Do not guess and patch. Find the root cause, then make the smallest fix.

1. **Capture:** the exact error, stack trace, logs, inputs, environment, and what changed recently (`git log`, `git diff`).
2. **Reproduce:** get a reliable repro (test, request, command). If you cannot, say so and gather more data instead of fixing blindly.
3. **Locate:** trace from the failing point back through the call chain; read the real code. Check config and environment differences by name only; never read secret files.
4. **Hypothesize:** 1-3 likely causes with evidence for each; test the cheapest first (a log, an assertion, a small test).
5. **Fix:** the minimal change at the root cause, in the existing patterns. No unrelated refactors; never silence errors or weaken tests.
6. **Verify:** rerun the repro and the related tests; check neighbouring behaviour.
7. **Report:** root cause, evidence, fix, how it was verified. Remove temporary debug code.

After two failed fix attempts, stop, summarize what you learned and re-check assumptions with the user instead of stacking patches.
