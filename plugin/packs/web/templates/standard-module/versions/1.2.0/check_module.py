#!/usr/bin/env python3
"""BLOCKLIST checks for a module that copies the standard. Stdlib only, read-only.

  check_module.py <module dir> [<module dir> ...]

Exit 1 when there are findings. Notes (size, extra files) never fail the check.
"""
import glob
import os
import re
import sys

SAMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "modules", "products")

EXTENSIONS = (".ts", ".tsx")


def module_of(path):
    """The nearest folder laid out like the standard; other (legacy) folders are not checked."""
    folder = os.path.dirname(path)
    while folder != os.path.dirname(folder):
        hooks = os.path.join(folder, "hooks")
        if os.path.isfile(os.path.join(folder, "schemas.ts")) and os.path.isdir(hooks) and any(
            re.match(r"use\w+Params\.ts$", name) for name in os.listdir(hooks)
        ):
            return folder
        folder = os.path.dirname(folder)
    return None


# (where it applies, pattern, what to do)
RULES = [
    (r"^types/", r"interface \w*(Payload|Params|Request|Dto|DTO)\b|type \w*(Payload|Request|Dto|DTO)\b *=",
     "request types come from the Zod schema (z.infer)"),
    (r"^api/", r"normaliz|\.map\(|\?\? *\w+\.[A-Z]|\.\.\.payload|\.\.\.params|statusCode|message\.",
     "send the payload and return the response as-is"),
    (r"", r"encodeURIComponent", "use the backend id as-is"),
    (r"", r"Record<\w*(Status|Code|Type|Mode)\w*, *string>|_(STATUS|TYPE)_LABEL|_HINTS\b|STATUS_CODES|case \"[A-Z_]+\":|Name\??\.(includes|startsWith)\(",
     "render the backend's *Name and can*/is* flags"),
    (r"", r"\): Promise<|isLoading \|\| isFetching|isLoading && !data", "see CONTRACT.md section 3"),
    (r"^schemas\.ts$", r"\.(omit|extend|pick)\(", "one write schema with a __variant union"),
    (r"", r"\bmemo\(|displayName|response\?\.status|isAxiosError|\bretry\b", "defensive extra the sample does not have"),
    (r"", r"QueryService|MutationService|use[A-Z][A-Za-z]*State\b|use[A-Z][A-Za-z]*Columns\b", "not part of the module layout"),
    (r"", r":\s*(any|unknown)\b|as (any|unknown)\b|<(any|unknown)>", "no any/unknown"),
    (r"^(?!hooks/use\w*Params\.ts$)", r"useQueryParams", "only use<Entity>Params calls useQueryParams"),
    (r"^components/\w*Toolbar\.tsx$", r"options=\{\[", "options come from constants.ts"),
    (r"", r"(?i)useState\(.*(open|modal|visible|editing)", "dialogs open through URL params and ParamModal"),
    (r"", r"pageIndex\s*-\s*1|SttCell|getColumns\(|message\.(success|error)|notification\.",
     "static columns, row number index + 1, toasts come from the client"),
    (r"", r"^\s*(//|/\*\*)", "no comments"),
]
GROUP_COMMENT = re.compile(r"^\s*// [123]\.")


def sources(module):
    found = glob.glob(os.path.join(module, "**", "*.ts"), recursive=True)
    found += glob.glob(os.path.join(module, "**", "*.tsx"), recursive=True)
    return sorted(found)


def relative(module, path):
    return os.path.relpath(path, module).replace(os.sep, "/")


def findings(module):
    """[(path, line number, advice)] for every banned line."""
    out = []
    for path in sources(module):
        rel = relative(module, path)
        rules = [(re.compile(rx), advice) for where, rx, advice in RULES if re.search(where, rel)]
        with open(path, encoding="utf-8", errors="replace") as f:
            for number, line in enumerate(f, 1):
                if re.match(r"^hooks/use\w*Params\.ts$", rel) and GROUP_COMMENT.match(line):
                    continue
                for rx, advice in rules:
                    if rx.search(line):
                        out.append((path, number, advice))
                        break
    return out


def line_count(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f)


def notes(module):
    """Files bigger than 1.5x their sample, or many more files than the sample."""
    out = []
    mine, base = sources(module), sources(SAMPLE)
    biggest = {}
    for path in base:
        kind = os.path.dirname(relative(SAMPLE, path))
        biggest[kind] = max(biggest.get(kind, 0), line_count(path))
    for path in mine:
        kind = os.path.dirname(relative(module, path))
        kind = re.sub(r"(Table|Modify)$", "", kind.split("/")[-1]) if "components/" in kind else kind
        limit = next((v for k, v in biggest.items() if k == kind or (kind and k.endswith(kind))), max(biggest.values()))
        count = line_count(path)
        if count > limit * 1.5:
            out.append("%s: %d lines, sample files here have at most %d" % (path, count, limit))
    if len(mine) > len(base) * 1.5:
        out.append("%s: %d files, the sample has %d" % (module, len(mine), len(base)))
    return out


def main():
    modules = sys.argv[1:]
    if not modules or not all(os.path.isdir(m) for m in modules):
        sys.exit(__doc__)
    total = 0
    for module in modules:
        hits = findings(module)
        total += len(hits)
        for path, number, advice in hits:
            print("%s:%d: %s" % (path, number, advice))
        for note in notes(module):
            print("note: " + note)
    print("%d finding(s)" % total)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
