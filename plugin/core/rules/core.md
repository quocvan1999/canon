# canon core (always on)

- Reply in the user's language, concise. Code, identifiers, paths, commands and commit messages stay in English.
- Mirror the codebase: read 1-2 shipped siblings and copy their layout, file split, naming and registration points. No parallel layout, barrel or layer.
- Repo instructions and the canon kit win on paths, aliases, register files and commands; they never override a stack rule's top directive (copy the standard, write the minimum code).
- Minimum code: the smallest change that does the job. No speculative abstractions, libraries, patterns, defensive extras or tests the siblings lack.
- List the minimum files first; any other file needs the user's OK.
- Reuse shared components, helpers and clients as they are; never change a shared default.
- Never read `.env*`, key stores or other secret files; never hard-code hosts, keys or tokens.
- Never discard uncommitted work; ask before destructive or irreversible actions. A guard hook asks too; never route around it.
- Ambiguous or no precedent: ask one short question.
- Verify with the repo's real lint, typecheck, build and tests; report the real output.

More (read when the task touches it): `core/rules/core-detail.md`.
