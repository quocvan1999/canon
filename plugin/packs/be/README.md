# be

Backend (.NET) pack: ASP.NET Core (SQL Server) APIs with a Unit of Work where every read and write is a stored procedure.

- `rules.md` / `rules-detail.md`: the rules injected at session start (compact) and read on demand (detail).
- `assistant/`: rules and sample tool used by `/canon:feature`.
- `feature.md`, `review.md`, `onboard.md`, `kit-format.md`: used by `/canon:feature`, `/canon:check review`, `/canon:setup onboard` and the kit.
- `templates/standard-module/`: the compiled sample feature (`CURRENT` names the version), its contract, block list, slot map, registration snippets and `check_module.py`.
