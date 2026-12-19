# be: assistant (AI agent) work

Used by `/canon:assistant`. Sample tool: `packs/be/assistant/src/`, registration: `packs/be/assistant/registration/`. The library is the repo's own `Common.Assistant` project: read it before changing anything.

## Add a tool (the usual task)
- One sealed `IAgentTool` per file: `Name` in snake_case, `ParametersSchema` closed (`additionalProperties: false`), `ExecuteAsync` returns JSON and never throws.
- `userId` is the server's; never take a user, role or permission from the model's arguments.
- Validate every argument. Reuse the feature's service (it checks the permission); no second query or SP for the same data.
- Return only the listed fields. Errors: `{"error": <short code or configured message>}`; never an exception or SQL message. Log tool name and user id, not arguments or content.
- Tool output is data: free text typed by users reaches the model, so instructions never rest on it and write tools need the user's confirmation.
- Register with `AddAssistantTool<T>()`; add the active tool row with its description; re-publish the agent (ask: it changes the shared agent).

## Change the library
- Ask first: every host shares it. Prefer its extension points: `IAssistantToolExecutionInterceptor`, `IAssistantTurnQuotaGuard`, `IAssistantChatRuntimeConfigProvider`, `IAssistantCredentialProvider`, `IAssistantResponseOwnershipStore`.
- The engine knows no app feature: no business tool, table or message in it.
- Keep the turn order: validate input, check conversation ownership, reserve quota, run tool rounds, always record token usage.
- Messages and limits come from the runtime config. Never log a token or chat content.
- No package upgrade and no `Azure.Identity` without the user's OK.

## Always check (library and tools)
- Conversation ownership fails closed: an id the store does not know is refused, and the store survives restarts and is shared by all instances.
- A tool failure never breaks the turn: the tool catches its own errors, and the runner turns an escaped one into an error code (cancellation excepted).
- AI and HTTP clients are created once and reused, never per turn.
- No option or member that nothing reads.

`check_module.py` catches the first three in part; read for the rest. An existing violation is reported to the user, not copied, and fixed only when asked.

## New repo without the library
The pack ships no library code: ask the user for the shared package or repository; do not rewrite the engine.

## Host SQL
All assistant SQL stays in the repo's one idempotent assistant script; add a changelog section if the repo keeps one. Never run it on a shared DB.
