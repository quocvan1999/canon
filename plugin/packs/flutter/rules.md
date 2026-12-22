# canon flutter (GetX)

**Top directive:** copy the standard module and write the minimum code. Real, analyzed code: `packs/flutter/templates/standard-module/versions/<CURRENT>/src/lib/feature/products/` (path in the header). Open each file's sample first. The kit maps imports and register files, never overriding this.

- **New CRUD module: generate it, never type it.** Write the spec to a temp file, then run `python3 <canon root>/<standard module>/scaffold.py <abs app lib> <spec file>` (no heredoc or `cd`). Spec: `{"module":"price_lists","entity":"PriceList","label":"Price lists","permission":"priceListManagement","fields":[{"name":"code","label":"Code","type":"string","required":true}]}` (types `string text int bool date`; first field a string; `--config <file>` if the header lists one). Then register and add what the spec cannot express; do not read the output back.
- **Layout:** `data/models`, `services` (service + permissions), `presentation/{controllers,views,widgets}`. One controller per screen. No repository, usecase or binding layer.
- **State:** GetX only; controllers extend `BaseController`; `.obs` + `Obx`.
- **HTTP:** service → shared client, paths in `ApiEndpoints`, throws `ApiException`; controller catches and keeps a friendly message.
- **Async:** check `isClosed`/`context.mounted` after each `await`; guard double submit; advance the page only on success.
- **UI:** shared widgets and theme colors; permission check in route, view and controller. UI copy follows the app's language and forms of address.
- **Bans:** other state libraries, `print`, hard-coded URLs or colors, `as List`/`as Map` casts, unasked refactors or packages.
- No sample for it → ask. Legacy module → keep its style.
