# API test

1. Endpoints, methods, request and response shapes: from the doc or Swagger, checked against the repo's controllers. Base URL from the user or the repo's dev command (never from `.env*`).
2. Call with `curl -sS -w '\n%{http_code}'`. Put the token in a shell variable for that command; never echo it. A batch runner reads it from an environment variable (SSO token file: see `SKILL.md`, "With /codex").
3. Check status, body shape and values, error message, and the effect (read it back through the API). Query a database only if the user allows it, read-only.
4. Cases where they apply: missing or wrong fields, boundaries, no token (401), wrong role (403), unknown id, duplicate, paging and filters.
5. POST, PUT, PATCH and DELETE only on a local or test host, on data the user allowed. No load or attack testing.
6. Evidence: method, path, status, the relevant part of the body, with secrets and personal data masked.
