#!/usr/bin/env python3
"""Pre-release checks for the canon repo. Stdlib only. Prints locations, never matched values."""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "node_modules"}
GENERIC = [
    ("home path", re.compile(r"/(Users|home)/[A-Za-z0-9._-]+/")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("slack token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("api key", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("credential assignment", re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\"'][^\"'\s]{6,}[\"']")),
    ("url with credentials", re.compile(r"[a-z]+://[^/\s:@]+:[^/\s@]+@")),
]
VI_CHARS = re.compile("[\u0102\u0103\u00c2\u00e2\u00ca\u00ea\u00d4\u00f4\u01a0\u01a1\u01af\u01b0\u0110\u0111\u1ea0-\u1ef9]")
VI_ALLOWED = {"docs/index.html", "tools/build-docs.py", ".claude-plugin/marketplace.json", "plugin/.claude-plugin/plugin.json", "LICENSE", "README.md", "docs/design.md"}
BINARY_EXT = {".png", ".jpg", ".gif", ".ico", ".tgz", ".zip"}


def files():
    for cur, dirs, names in os.walk(ROOT):
        # the engine writes .claude-plugin/types/ when it loads the panel module (git-ignored)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (d == "types" and cur.endswith(".claude-plugin"))]
        for n in names:
            if os.path.splitext(n)[1].lower() not in BINARY_EXT:
                yield os.path.join(cur, n)


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        if v:
            out[k.strip()] = v.strip()
    return out


def safety_tests():
    """verify runs only project tools, and the allow hook passes only a plain verify call."""
    hooks = os.path.join(ROOT, "plugin", "core", "hooks")
    out = []
    for command in ("rm -rf x", "ls; ls", "npm run x && rm y", "$(whoami)"):
        run = subprocess.run([sys.executable, os.path.join(hooks, "verify"), command], capture_output=True, text=True)
        if run.returncode == 0 or "not run" not in run.stdout:
            out.append("verify ran a command it must refuse: %s" % command)
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=os.path.join(ROOT, "plugin"))
    script = os.path.join(hooks, "verify")
    for command, allowed in (('python3 "%s" "npm run lint"' % script, True),
                             ('python3 "%s" "npm run lint"; rm -rf x' % script, False),
                             ("python3 /tmp/verify", False), ("npm run lint", False)):
        data = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
        run = subprocess.run([sys.executable, os.path.join(hooks, "allow-own-read")], input=data,
                             capture_output=True, text=True, env=env)
        if ("allow" in run.stdout) != allowed:
            out.append("allow hook %s: %s" % ("missed" if allowed else "allowed", command))
    return out


def docs_dir_tests():
    """session-start in each docs dir state, and guard stays out of the way inside the docs dir."""
    base = os.path.join(ROOT, "plugin")
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        data, docs = os.path.join(tmp, "data"), os.path.join(tmp, "my docs")
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=base, CLAUDE_PLUGIN_DATA=data, CLAUDE_PROJECT_DIR=tmp)

        def hook(name, payload):
            return subprocess.run([sys.executable, os.path.join(base, "core", "hooks", name)], input=json.dumps(payload),
                                  capture_output=True, text=True, env=env).stdout

        def expect(state, event, wanted):
            text = hook("session-start", {"hook_event_name": event})
            text = json.loads(text)["hookSpecificOutput"]["additionalContext"] if text else ""
            found = next((l for l in text.splitlines() if l.startswith("docs dir:")), "")
            if not (found.startswith(wanted) if wanted else not found):
                out.append("session-start docs dir line wrong: %s, %s" % (state, event))

        def set_docs(value):
            return subprocess.run([sys.executable, os.path.join(base, "core", "skills", "setup", "kit.py"),
                                   "--data", data, "docs", value], capture_output=True, text=True).returncode

        expect("unset", "SessionStart", "docs dir: not set")
        expect("unset", "SubagentStart", "")
        if set_docs("relative/path") == 0 or set_docs(docs + "\nx") == 0:
            out.append("kit docs accepted a relative path")
        set_docs(docs)
        for event in ("SessionStart", "SubagentStart"):
            expect("set", event, "docs dir: " + docs)
        if "docs repo: " + os.path.basename(tmp) not in hook("session-start", {}):
            out.append("session-start docs repo line missing")
        report = os.path.join(docs, "report.md")
        calls = [(t, {"file_path": report}) for t in ("Read", "Write", "Edit")]
        calls.append(("Bash", {"command": 'mkdir -p "%s" && cat "%s"' % (docs, report)}))
        for tool, given in calls:
            if hook("guard", {"tool_name": tool, "tool_input": given, "cwd": tmp}):
                out.append("guard stops %s in the docs dir" % tool)
        set_docs("off")
        expect("off", "SessionStart", "")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--denylist", default=os.environ.get("CANON_DENYLIST") or os.path.expanduser("~/.canon-denylist"),
                    help="file with one forbidden word per line (kept OUTSIDE the repo)")
    args = ap.parse_args()
    problems, notes = [], []

    for p in files():
        if p.endswith(".json"):
            try:
                json.loads(read(p))
            except ValueError as e:
                problems.append("json parse: %s (%s)" % (rel(p), e))

    try:
        plugin = json.loads(read(os.path.join(ROOT, "plugin/.claude-plugin/plugin.json")))
        market = json.loads(read(os.path.join(ROOT, ".claude-plugin/marketplace.json")))
        entry = next((e for e in market.get("plugins", []) if e.get("name") == plugin.get("name")), {})
        if entry.get("version") != plugin.get("version"):
            problems.append("version mismatch: plugin.json %s vs marketplace.json %s" % (plugin.get("version"), entry.get("version")))
        base = os.path.join(ROOT, "plugin")
        paths = list(plugin.get("skills", [])) + list(plugin.get("agents", []))
        hooks = plugin.get("hooks")
        paths += [hooks] if isinstance(hooks, str) else []
        for ref in paths:
            if not os.path.exists(os.path.join(base, ref)):
                problems.append("manifest path missing: %s" % ref)
    except Exception as e:
        problems.append("manifest check failed: %s" % e)

    sizes = 0
    core = len(read(os.path.join(ROOT, "plugin/core/rules/core.md")))
    for c in sorted(glob.glob(os.path.join(ROOT, "plugin/packs/*/rules.md"))):
        sizes = core + len(read(c))
        stack = os.path.basename(os.path.dirname(c))
        if sizes > 3500:
            problems.append("always-on budget: core + %s compact rules are %d chars (limit ~3,500)" % (stack, sizes))
        notes.append("always-on core + %s compact rules: %d chars" % (stack, sizes))

    for p in glob.glob(os.path.join(ROOT, "plugin", "**", "SKILL.md"), recursive=True):
        text = read(p)
        fm = frontmatter(text)
        if len(fm.get("description", "")) > 260:
            problems.append("skill description over 260 chars: %s" % rel(p))
        if text.count("\n") > 200:
            problems.append("SKILL.md over 200 lines: %s" % rel(p))

    for p in files():
        r = rel(p)
        text = read(p)
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, rx in GENERIC:
                if rx.search(line):
                    problems.append("%s: %s:%d" % (label, r, lineno))
            if r not in VI_ALLOWED and VI_CHARS.search(line):
                problems.append("Vietnamese text outside the guide: %s:%d" % (r, lineno))

    if os.path.isfile(args.denylist):
        words = [w.strip().lower() for w in read(args.denylist).splitlines() if w.strip() and not w.startswith("#")]
        for p in files():
            low = read(p).lower()
            for lineno, line in enumerate(low.splitlines(), 1):
                for w in words:
                    if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(w), line):
                        problems.append("denylist word #%d: %s:%d" % (words.index(w) + 1, rel(p), lineno))
        notes.append("denylist: %d words from %s" % (len(words), os.path.basename(args.denylist)))
    else:
        notes.append("WARNING: no denylist file (%s); company/project-name scan skipped" % args.denylist)

    problems += safety_tests()
    problems += docs_dir_tests()

    for n in notes:
        print("note:", n)
    for p in problems:
        print("PROBLEM:", p)
    print("%d problem(s)" % len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
