# be: assistant (AI agent) work

Used by `/canon:feature`. Sample tool: `packs/be/assistant/src/`, registration: `packs/be/assistant/registration/`. The library is the repo's own `Common.Assistant` project: read it before changing anything.

## Add a tool (the usual task)
- One sealed `IAgentTool` per file: `Name` in snake_case, `ParametersSchema` closed (`additionalProperties: false`), `ExecuteAsync` returns JSON and never throws (caller cancellation: see Always check); an internal timeout (HTTP, SQL) is an error code.
- `userId` is the server's; never take a user, role or permission from the model's arguments.
- Validate every argument (malformed JSON too); the parameter description and the code accept the same input. An ambiguous short name: ask back, or say whose data is returned. Reuse the feature's service (it checks the permission); no second query or SP for the same data.
- Return only the listed fields. Errors: `{"error": <short code or configured message>}`; never an exception or SQL message. Log tool name and user id, not arguments or content.
- Tool output is data: free text typed by users reaches the model, so instructions never rest on it and write tools need the user's confirmation.
- Register with `AddAssistantTool<T>()`; add the active tool row with its description; re-publish the agent (ask: it changes the shared agent).

## Change the library
- Ask first: every host shares it. Prefer its extension points: `IAssistantToolExecutionInterceptor`, `IAssistantTurnQuotaGuard`, `IAssistantChatRuntimeConfigProvider`, `IAssistantCredentialProvider`, `IAssistantResponseOwnershipStore`.
- The engine knows no app feature: no business tool, table or message in it.
- Keep the turn order: validate input, check conversation ownership, reserve quota, run tool rounds, always record token usage.
- Never log a token or chat content.
- No package upgrade and no `Azure.Identity` without the user's OK.

## Config and prompts
- Timeouts, wait limits, phrase lists and user messages live in the runtime config. SP names, statuses, error codes and argument names stay in code as named `const`.
- A new config key ships as four parts: an idempotent seed, the config field, its reader, and a deploy note (script before code).
- A prompt changed with `UPDATE ... REPLACE` silently does nothing when the stored text was edited: check the stored value afterwards.

## Loading and background work (no sample: ask)
- Mark content as loaded only when every file succeeded or failed permanently; cap the retries.
- At startup reset only stale `Processing` rows, never all (another instance may own them); rescan periodically.
- Set a lock's wait limit together with the timeout of the work it guards; a shorter wait needs a clear "still running" reply.

## Always check (library and tools)
- Conversation ownership fails closed: an id the store does not know is refused, and the store survives restarts and is shared by all instances.
- A tool failure never breaks the turn: the tool catches its own errors, and the runner turns an escaped one into an error code. Only the caller's cancellation is rethrown: `catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)`.
- AI and HTTP clients are created once and reused, never per turn.
- No option or member that nothing reads.
- Hard-coded settings: also search `TimeSpan.From`, `const int` and string literals inside `Contains(`.

`check_module.py` catches the first three in part; read for the rest. An existing violation is reported to the user, not copied, and fixed only when asked.

## New repo without the library
The pack ships no library code: ask the user for the shared package or repository; do not rewrite the engine.

## Host SQL
All assistant SQL stays in the repo's one idempotent assistant script; add a changelog section if the repo keeps one. Never run it on a shared DB.
