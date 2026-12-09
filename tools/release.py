#!/usr/bin/env python3
"""Release helper for canon. Stdlib only. Never runs git; prints the git commands for the maintainer.

  python3 tools/release.py --bump patch|minor|major --notes "item 1" --notes "item 2" [--dry-run]
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json")
MARKET = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def dump(p, data):
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def bump(version, kind):
    major, minor, patch = (int(x) for x in version.split("."))
    if kind == "major":
        return "%d.0.0" % (major + 1)
    if kind == "minor":
        return "%d.%d.0" % (major, minor + 1)
    return "%d.%d.%d" % (major, minor, patch + 1)


def run(cmd):
    print("$ " + " ".join(cmd))
    return subprocess.call(cmd, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bump", choices=["patch", "minor", "major"], required=True)
    ap.add_argument("--notes", action="append", default=[], help="one changelog bullet; repeat")
    ap.add_argument("--dry-run", action="store_true", help="change nothing in the repo")
    args = ap.parse_args()
    if not args.notes:
        sys.exit("give at least one --notes")

    plugin, market = load(PLUGIN), load(MARKET)
    old = plugin["version"]
    new = bump(old, args.bump)
    today = datetime.date.today().isoformat()
    entry = "## %s — %s\n%s\n" % (new, today, "\n".join("- " + n for n in args.notes))
    print("version: %s -> %s%s" % (old, new, "  (dry run: nothing is written)" if args.dry_run else ""))
    print("changelog entry:\n" + entry)

    if not args.dry_run:
        plugin["version"] = new
        for e in market["plugins"]:
            if e["name"] == plugin["name"]:
                e["version"] = new
        dump(PLUGIN, plugin)
        dump(MARKET, market)
        with open(CHANGELOG, encoding="utf-8") as f:
            text = f.read()
        head, _, rest = text.partition("\n## ")
        with open(CHANGELOG, "w", encoding="utf-8") as f:
            f.write(head + "\n" + entry + "\n## " + rest)

    out = os.path.join(tempfile.mkdtemp(), "index.html") if args.dry_run else os.path.join(ROOT, "docs", "index.html")
    failed = run([sys.executable, "tools/build-docs.py", "--out", out]) != 0
    failed |= run([sys.executable, "tools/check.py"]) != 0
    if shutil.which("claude"):
        failed |= run(["claude", "plugin", "validate", "--strict", "plugin"]) != 0
        failed |= run(["claude", "plugin", "validate", "--strict", "."]) != 0
    else:
        print("WARNING: `claude` not found; run `claude plugin validate --strict plugin` and `claude plugin validate --strict .` yourself")

    print("\nResult: %s" % ("FIX THE PROBLEMS ABOVE BEFORE PUBLISHING" if failed else "checks passed"))
    if not args.dry_run and not failed:
        print("\nRun these yourself (nothing was committed):\n"
              "  git add -A\n"
              "  git commit -m \"release %s\"\n"
              "  git tag v%s\n"
              "  git push && git push --tags" % (new, new))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
