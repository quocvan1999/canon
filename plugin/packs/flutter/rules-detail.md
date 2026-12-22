# canon flutter details

Extends `rules.md`; nothing here repeats it. Sections are by topic.

## Structure
- Files `snake_case` with the entity prefix; classes `<Entity>ListController`, `<Entity>ListView`, `<Entity>Card`. Imports: `package:` for shared code, relative inside the module.
- A screen file holds its layout and navigation; a repeated or long block becomes a widget in `widgets/`. A controller past ~250 lines: move pure rules to `services/` or a helper, as the repo's siblings do.

## Data
- Models have `const` constructors and `fromJson` through the shared parser with a safe default per field. A list request has `toQueryParams()`, a write request `toJson()` (multipart only when there are files).
- Field names, envelope keys and status codes come from the real API; read the service of a sibling first. Never match behaviour on display text: use codes, enums and backend flags.

## Services
- Every response passes one body check (HTTP and body status) before `data` is read; server errors (>= 500) show the fallback text, never SQL or stack traces.
- Constructor takes an optional client, so tests inject a fake.

## Controllers
- Dependencies (`service`, `permissions`) are optional constructor arguments with real defaults.
- List: `_generation` drops stale responses; search debounced; load more appends by unseen id; a failed page keeps the items and retries the same page.
- Dispose every controller and timer in `onClose`.

## Screens
- States in this order: loading, error (retry), empty, content. Keyboard closes on tap outside and on scroll; `PopScope` blocks Back while saving or deleting.
- Sizes through the repo's screen-util extensions; destructive actions ask first.
- Routes: one `GetPage` per screen with its `Get.lazyPut` binding and permission guard; arguments are validated in the route.

## Platform
- Never change native folders, signing, Firebase, OTA or release config unasked. Files bundled as assets ship inside the app: put no secret there.

## Verify
`dart format` on the touched files, `flutter analyze`, the tests the repo already has for the area, and the standard module's `check_module.py <module dir>`; report the real output. Say what still needs a device or simulator.

## No sample → stop and ask
File upload, preview or download · date-range or select filters · pickers from another API · tabs, calendar, chart · offline cache · push, deep link, native code · a new shared widget or changing one · a new permission code. Copy the repo's nearest sibling after the user agrees.
