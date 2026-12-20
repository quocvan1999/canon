#!/usr/bin/env python3
"""Local canon data: project kits and personal lessons. save, list, export, import, lessons, forget, docs."""
import argparse
import datetime
import json
import os
import re
import sys

FILES = ("rules.md", "deviations.md", "meta.json", "scaffold.json")
NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*$")


def fail(message):
    sys.exit("error: " + message)


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def kit_files(data, stack, repo, files):
    """Validated {path: text} for one kit; names come from a model or an imported file."""
    if not (NAME.match(stack) and NAME.match(repo)):
        fail("bad kit name %s/%s" % (stack, repo))
    out = {}
    for name, value in files.items():
        if name not in FILES:
            fail("unexpected kit file %r" % name)
        text = value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n"
        if name == "meta.json":
            try:
                if not isinstance(json.loads(text).get("match"), dict):
                    raise ValueError
            except (ValueError, AttributeError):
                fail("meta.json needs a \"match\" object")
        out[os.path.join(data, "kits", stack, repo, name)] = text
    return out


def all_kits(data):
    base = os.path.join(data, "kits")
    for stack in sorted(os.listdir(base) if os.path.isdir(base) else []):
        folder = os.path.join(base, stack)
        for repo in sorted(os.listdir(folder) if os.path.isdir(folder) else []):
            files = {n: read(os.path.join(folder, repo, n)) for n in FILES if os.path.isfile(os.path.join(folder, repo, n))}
            if files:
                yield stack, repo, files


def lessons(data):
    return [line for line in read(os.path.join(data, "lessons.md")).splitlines() if line.startswith("- ")]


def save_lessons(data, lines):
    write(os.path.join(data, "lessons.md"), "".join(line + "\n" for line in lines))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", default=os.environ.get("CLAUDE_PLUGIN_DATA", ""))
    p.add_argument("--force", action="store_true", help="import: overwrite kits that differ")
    p.add_argument("command", choices=["save", "list", "export", "import", "lessons", "forget", "docs"])
    p.add_argument("args", nargs="*")
    a = p.parse_args()
    data, args = a.data, a.args
    if not data or "$" in data:
        fail("pass --data <canon data folder>")

    if a.command == "save":
        if len(args) not in (2, 3):
            fail("save <stack> <repo> [json file], else the JSON on stdin")
        try:
            files = json.loads(read(args[2]) if len(args) == 3 else sys.stdin.read())
        except ValueError as e:
            fail("input is not JSON: %s" % e)
        for path, text in kit_files(data, args[0], args[1], files).items():
            write(path, text)
            print("wrote " + path)
    elif a.command == "list":
        for stack, repo, files in all_kits(data):
            print("%s/%s: %s" % (stack, repo, ", ".join(files)))
        print("%d lesson(s)" % len(lessons(data)))
    elif a.command == "export":
        out = os.path.expanduser(args[0] if args else "~/canon-export-%s.json" % datetime.date.today())
        if os.path.exists(out):
            fail("%s already exists; choose another name" % out)
        bundle = {
            "canon_export": 1,
            "kits": {"%s/%s" % (s, r): f for s, r, f in all_kits(data)},
            "lessons": lessons(data),
        }
        write(out, json.dumps(bundle, indent=2, ensure_ascii=False) + "\n")
        print("exported %d kit(s), %d lesson(s) to %s" % (len(bundle["kits"]), len(bundle["lessons"]), out))
    elif a.command == "import":
        if len(args) != 1:
            fail("import <file>")
        try:
            bundle = json.loads(read(os.path.expanduser(args[0])))
            assert bundle["canon_export"] == 1
        except (ValueError, KeyError, TypeError, AssertionError):
            fail("not a canon export file")
        # validate everything before writing anything
        planned = []
        for key, files in bundle.get("kits", {}).items():
            stack, _, repo = key.partition("/")
            planned.append((key, kit_files(data, stack, repo, files)))
        for key, files in planned:
            differs = any(os.path.isfile(path) and read(path) != text for path, text in files.items())
            if differs and not a.force:
                print("skipped %s: a different kit exists (--force overwrites)" % key)
                continue
            for path, text in files.items():
                write(path, text)
            print("imported " + key)
        have = lessons(data)
        new = [l for l in bundle.get("lessons", []) if isinstance(l, str) and l.startswith("- ") and "\n" not in l and l not in have]
        if new:
            save_lessons(data, (have + new)[-20:])
        print("%d new lesson(s)" % len(new))
    elif a.command == "lessons":
        for number, line in enumerate(lessons(data), 1):
            print("%d. %s" % (number, line[2:]))
        if not lessons(data):
            print("no lessons")
    elif a.command == "docs":
        target = os.path.join(data, "docs-dir")
        value = " ".join(args).strip()
        if value:
            if value != "off":
                value = os.path.expanduser(value)
                if not os.path.isabs(value) or not value.isprintable():
                    fail("docs <absolute path> | off")
                value = os.path.normpath(value)
                os.makedirs(value, exist_ok=True)
            write(target, value + "\n")
        print("docs dir: " + (read(target).strip() or "not set"))
    elif a.command == "forget":
        have = lessons(data)
        if len(args) != 1 or not args[0].isdigit() or not 0 < int(args[0]) <= len(have):
            fail("forget <number from lessons>")
        print("removed: " + have.pop(int(args[0]) - 1)[2:])
        save_lessons(data, have)


main()
