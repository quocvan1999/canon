# CONTRACT — standard module (Flutter CRUD) · 1.0.0

**The code is the standard.** This text covers only what the code does not show; when they disagree, the code wins. Code rules: the pack's `rules.md` and `rules-detail.md`. Checks: `BLOCKLIST.md`.

## 0. Tree and size budget (a new module stays within ~1.5× of each file)
```text
lib/<modules dir>/<module>/
├── data/models/<entity>.dart                      model, page, list request
├── data/models/<entity>_save_request.dart         write body
├── services/<entity>_service.dart                 getList, getDetail, create, update, delete
├── services/<entity>_permissions.dart             canRead/canCreate/canUpdate/canDelete
├── presentation/controllers/<entity>_{list,detail,form}_controller.dart
├── presentation/views/<entity>_{list,detail,form}_view.dart
└── presentation/widgets/<entity>_{card,detail_content,input_field,date_field}.dart
```
Keep only the screens the request needs. A read-only module drops the form, save request and write calls.

## 1. File order
File plan (tree, real fields, endpoints, permission code, routes, menu entry) → wait for OK → models → service → permissions → controllers → widgets → views → registration. Open the sample counterpart before each file.

## 2. Registration (outside the module)
`PermissionCode` constant (backend codes only) → `ApiEndpoints` → route names and `GetPage`s → menu entry, copied from a sibling. The kit names the real files.

## 3. Not in the sample → stop and ask
See "No sample" in `rules-detail.md`.
