#!/usr/bin/env python3
"""BLOCKLIST checks for a module that copies the standard. Stdlib only, read-only.

  check_module.py <module dir> [<module dir> ...]

Exit 1 when there are findings. Notes (size, extra files) never fail the check.
"""
import glob
import os
import re
import sys

SAMPLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "lib", "feature", "products")

EXTENSIONS = (".dart",)


def on_base_controller(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return "extends BaseController" in f.read()


def module_of(path):
    """The nearest folder laid out like the standard; other (legacy) folders are not checked."""
    folder = os.path.dirname(path)
    while folder != os.path.dirname(folder):
        lists = glob.glob(os.path.join(glob.escape(folder), "presentation", "controllers", "*_list_controller.dart"))
        if lists and os.path.isdir(os.path.join(folder, "services")) and any(map(on_base_controller, lists)):
            return folder
        folder = os.path.dirname(folder)
    return None


UI = r"^presentation/(views|widgets)/"

# (where it applies, pattern, what to do)
RULES = [
    (UI, r"\bDioApi\b|\bApiEndpoints\b|\b\w+Service\(", "views and widgets talk to the controller only"),
    (r"^presentation/controllers/", r"\bshowDialog\b|\bshowModalBottomSheet\b|\bBuildContext\b|\bDioApi\(|\bApiEndpoints\.",
     "dialogs belong to views, HTTP to services"),
    (r"", r"""['"]https?://""", "endpoints come from ApiEndpoints"),
    (r"", r"(?<![\w.])print\(", "use debugPrint"),
    (r"", r"\bas (List|Map)\b", "check with `is!` and parse with ApiParser"),
    (r"", r"\bColor\(0x", "use the theme colors"),
    (r"", r"package:(provider|flutter_bloc|flutter_riverpod|riverpod)/", "GetX only"),
    (r"", r"\bextends (ChangeNotifier|GetxController)\b", "controllers extend BaseController"),
    (UI, r"\bsetState\(", "state lives in the controller"),
]


def sources(module):
    return sorted(glob.glob(os.path.join(glob.escape(module), "**", "*.dart"), recursive=True))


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
                for rx, advice in rules:
                    if rx.search(line):
                        out.append((path, number, advice))
                        break
    return out


def line_count(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f)


def notes(module):
    """Files over 1.5x the largest sample file of the same folder, or many more files than the sample."""
    out = []
    mine, base = sources(module), sources(SAMPLE)
    biggest = {}
    for path in base:
        kind = os.path.dirname(relative(SAMPLE, path))
        biggest[kind] = max(biggest.get(kind, 0), line_count(path))
    for path in mine:
        limit = biggest.get(os.path.dirname(relative(module, path)), max(biggest.values()))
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
