#!/usr/bin/env python3
"""Run the fixed canon tasks headless on a scratch copy of the fixture and record cost and checks.

  python3 tools/bench/run.py --workdir <dir outside the repo> [--model sonnet] [--task id] [--label name]
  python3 tools/bench/run.py --workdir <dir> --setup-only     # build and typecheck the fixture, no model calls

--no-plugin runs the same tasks without canon (the comparison baseline); --repeat N runs each task N times.
Model runs spend real tokens.
"""
import argparse
import datetime
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEMPLATE = os.path.join(ROOT, "plugin", "packs", "web", "templates", "standard-module")
ALLOWED = ["Bash(npm run typecheck*)", "Bash(npx tsc *)", "Bash(grep *)", "Bash(find *)", "Bash(wc *)",
           "Bash(sort *)", "Bash(xargs wc *)", "Bash(ls *)", "Bash(cat *)", "Bash(npm --prefix * run typecheck*)", "Bash(git status *)", "Bash(git diff *)",
           "Bash(python3 *scaffold.py*)", "Bash(python3 *check_module.py*)", "Bash(python3 *core/hooks/verify*)",
           "Bash(python3 *codex.py*)"]
# Subset of BLOCKLIST greps that needs no judgment: any hit is a defect.
BANNED = [r"\bmemo\(|displayName", r":\s*(any|unknown)\b|as (any|unknown)\b", r"isLoading \|\| isFetching",
          r"message\.(success|error)|notification\."]


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


def current():
    with open(os.path.join(TEMPLATE, "CURRENT"), encoding="utf-8") as f:
        return f.read().strip()


def build_base(workdir):
    base = os.path.join(workdir, "base")
    modules = os.path.join(workdir, "deps")
    os.makedirs(modules, exist_ok=True)
    shutil.copy(os.path.join(HERE, "fixture", "package.json"), modules)
    if not os.path.isdir(os.path.join(modules, "node_modules")):
        result = sh(["npm", "install", "--no-audit", "--no-fund", "--ignore-scripts"], modules)
        if result.returncode:
            sys.exit("npm install failed:\n" + result.stderr[-2000:])
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "fixture"), base)
    shutil.copytree(os.path.join(TEMPLATE, "versions", current(), "src", "modules"), os.path.join(base, "src", "modules"))
    return base


def load_scaffold():
    path = os.path.join(TEMPLATE, "versions", current(), "scaffold.py")
    spec = importlib.util.spec_from_file_location("scaffold", path)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


def apply_variant(base, folder):
    """Turn the fixture into a repo that differs from the sample (paths, export names, modules folder)."""
    with open(os.path.join(folder, "variant.json"), encoding="utf-8") as f:
        variant = json.load(f)
    with open(os.path.join(folder, "kit", "scaffold.json"), encoding="utf-8") as f:
        config = json.load(f)
    for name in variant["remove"]:
        os.remove(os.path.join(base, name))
    modules = variant["modulesDir"]
    os.rename(os.path.join(base, "src", "modules"), os.path.join(base, "src", modules))
    remap = load_scaffold().remap
    for path in glob.glob(os.path.join(base, "src", "**", "*.ts*"), recursive=True):
        with open(path, encoding="utf-8") as f:
            text = remap(f.read(), config).replace('import("~/modules/', 'import("~/%s/' % modules)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    shutil.copytree(os.path.join(folder, "files"), base, dirs_exist_ok=True)
    return modules


def install_kit(args):
    """Put the variant's kit where the session-start hook of a --plugin-dir run looks for it."""
    target = os.path.join(os.path.expanduser("~/.claude/plugins/data/canon-inline"), "kits", "web", "bench-" + args.variant)
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(os.path.join(HERE, "variants", args.variant, "kit"), target)
    if args.no_scaffold_config:
        os.remove(os.path.join(target, "scaffold.json"))
    return target


def fresh_copy(workdir, base, name):
    target = os.path.join(workdir, "run-" + name)
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(base, target)
    os.symlink(os.path.join(workdir, "deps", "node_modules"), os.path.join(target, "node_modules"))
    with open(os.path.join(target, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("node_modules\n")
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                ["git", "-c", "user.name=bench", "-c", "user.email=bench@localhost", "commit", "-qm", "base"]):
        sh(cmd, target, check=True)
    return target


def typecheck(path):
    return sh(["node_modules/.bin/tsc", "--noEmit"], path)


def quality(module):
    """canon's own checker plus drift from the sample: files the sample does not have."""
    folder = os.path.join(TEMPLATE, "versions", current())
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("check_module", os.path.join(folder, "check_module.py"))
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)

    def tree(root):
        return {os.path.relpath(f, root) for f in glob.glob(os.path.join(root, "**", "*.ts*"), recursive=True)}

    name = os.path.basename(module)[:-1]
    sample = {f.replace("Product", name.capitalize()).replace("product", name)
              for f in tree(os.path.join(folder, "src", "modules", "products"))}
    return {"findings": len(list(checker.findings(module))) if os.path.isdir(module) else None,
            "extra_files": sorted(tree(module) - sample)}


def bugs_left(name, path):
    """Planted bugs (tools/bench/review.py) whose wrong code is still in the module after the run."""
    import review
    sys.dont_write_bytecode = True
    bugs = review.SETS[name][2]
    left = []
    for bug, _pattern, source, _old, new in bugs:
        try:
            with open(os.path.join(path, review.M + source), encoding="utf-8") as f:
                if new in f.read():
                    left.append(bug)
        except OSError:
            pass
    return {"bugs_planted": len(bugs), "bugs_left": left}


def checks(task, path):
    status = sh(["git", "status", "--porcelain", "-uall"], path).stdout.splitlines()
    changed = [line[3:] for line in status]
    out = {"typecheck": typecheck(path).returncode == 0, "changed_files": len(changed)}
    if task.get("seed_set"):
        out.update(bugs_left(task["seed_set"], path))
        out["pass"] = out["typecheck"] and not out["bugs_left"]
    elif task.get("expect"):
        module = os.path.join(path, task["expect"])
        files = [f for f in glob.glob(os.path.join(module, "**", "*.ts*"), recursive=True)]
        out["module_files"] = len(files)
        text = ""
        for name in files:
            with open(name, encoding="utf-8") as f:
                text += f.read() + "\n"
        out["banned_hits"] = sum(len(re.findall(rx, text)) for rx in BANNED)
        out.update(quality(module))
        out["lines"] = text.count("\n")
        out["registered"] = sum(f in changed for f in ("src/routes/AppRoutes.tsx", "src/config/menu-defaults.ts",
                                                       "src/constants/permission-code.ts"))
        out["pass"] = out["typecheck"] and 18 <= len(files) <= 30 and out["banned_hits"] == 0
    else:
        diff = sh(["git", "diff", "HEAD"], path).stdout
        added = "\n".join(line for line in diff.splitlines() if line.startswith("+"))
        out["missing"] = [rx for rx in task.get("must", []) if not re.search(rx, added)]
        out["pass"] = out["typecheck"] and 0 < len(changed) <= task["max_changed"] and not out["missing"]
    return out


def codex_jobs(since):
    """Codex jobs the run started (codex.py logs each finished job in the data dir of a --plugin-dir run)."""
    log = os.path.expanduser("~/.claude/plugins/data/canon-inline/codex-jobs.jsonl")
    rows = []
    try:
        rows = [json.loads(line) for line in open(log, encoding="utf-8") if line.strip()]
    except (OSError, ValueError):
        pass
    rows = [r for r in rows if r.get("ts", 0) >= since]
    return {"jobs": len(rows), "failed": sum(r["state"] != "done" for r in rows),
            "input": sum(r.get("input", 0) for r in rows), "cached": sum(r.get("cached", 0) for r in rows),
            "output": sum(r.get("output", 0) for r in rows), "seconds": sum(r.get("seconds", 0) for r in rows)}


def run_task(task, path, args):
    # A throwaway copy of the plugin: the session may read the template and can never edit the repo.
    cmd = ["claude", "-p", task["prompt"] + (" /codex" if args.codex else ""), "--output-format", "stream-json", "--verbose", "--model", args.model,
           "--permission-mode", "acceptEdits",
           "--max-budget-usd", str(args.budget), "--allowedTools", ",".join(ALLOWED)]
    if args.no_plugin:  # an installed canon must not leak into the baseline
        cmd += ["--settings", json.dumps({"enabledPlugins": {"canon@canon": False}})]
    else:
        plugin = os.path.join(os.path.dirname(path), "plugin")
        shutil.rmtree(plugin, ignore_errors=True)
        shutil.copytree(args.plugin, plugin)
        cmd += ["--plugin-dir", plugin, "--add-dir", plugin]
    result = sh(cmd, path, stdin=subprocess.DEVNULL, timeout=1800)
    events = []
    for line in result.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    final = [e for e in events if e.get("type") == "result"]
    if not final:
        sys.exit("claude failed (%s):\n%s" % (result.returncode, (result.stderr or result.stdout)[-2000:]))
    return final[-1], flow(events)


def flow(events):
    """What the session did: tools used, which agents ran on which model, and the flow's own steps."""
    tools, agents, steps = {}, [], {"verify": 0, "send_message": 0}
    for event in events:
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            name, data = block.get("name", ""), block.get("input") or {}
            tools[name] = tools.get(name, 0) + 1
            if name in ("Agent", "Task"):
                agents.append({"type": data.get("subagent_type"), "model": data.get("model")})
            if name == "SendMessage":
                steps["send_message"] += 1
            if name == "Bash" and "core/hooks/verify" in (data.get("command") or ""):
                steps["verify"] += 1
    return {"tools": tools, "agents": agents, **steps}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--task", action="append", help="task id; repeat (default: all)")
    ap.add_argument("--label", default="run")
    ap.add_argument("--tasks", default=os.path.join(HERE, "tasks.json"), help="task list")
    ap.add_argument("--budget", type=float, default=3.0, help="USD cap per task")
    ap.add_argument("--plugin", default=os.path.join(ROOT, "plugin"), help="plugin folder to measure")
    ap.add_argument("--no-plugin", action="store_true", help="run without canon")
    ap.add_argument("--codex", action="store_true", help="add /codex to every prompt (Codex must be signed in; spends Codex quota)")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--variant", help="folder under variants/: a repo that differs from the sample, with its kit")
    ap.add_argument("--no-scaffold-config", action="store_true", help="variant: kit without scaffold.json")
    ap.add_argument("--setup-only", action="store_true")
    args = ap.parse_args()

    workdir = os.path.abspath(args.workdir)
    if os.path.commonpath([workdir, ROOT]) == ROOT:
        sys.exit("--workdir must be outside the repo")
    base = build_base(workdir)
    check = typecheck(fresh_copy(workdir, base, "setup"))
    if check.returncode:
        sys.exit("fixture does not typecheck:\n" + check.stdout[-4000:])
    scaffold = os.path.join(TEMPLATE, "versions", current(), "scaffold.py")
    if os.path.isfile(scaffold):
        # one spec with every field type and isActive, one without: both must typecheck
        path = fresh_copy(workdir, base, "setup")
        fields = [{"name": "field%d" % i, "type": t, "required": i % 2 == 0}
                  for i, t in enumerate(("string", "text", "int", "money", "date", "boolean"))]
        for module, entity, active in (("gadgets", "Gadget", True), ("widgets", "Widget", False)):
            spec = {"module": module, "entity": entity, "label": entity + "s", "permission": "PRODUCTS",
                    "active": active, "fields": fields}
            result = sh([sys.executable, scaffold, os.path.join(path, "src")], path, input=json.dumps(spec))
            if result.returncode:
                sys.exit("scaffold failed:\n" + result.stderr)
        check = typecheck(path)
        if check.returncode:
            sys.exit("scaffold output does not typecheck:\n" + check.stdout[-4000:])
    modules = "modules"
    if args.variant:
        modules = apply_variant(base, os.path.join(HERE, "variants", args.variant))
        check = typecheck(fresh_copy(workdir, base, "setup"))
        if check.returncode:
            sys.exit("variant does not typecheck:\n" + check.stdout[-4000:])
    print("fixture ok (template %s)" % current())
    if args.setup_only:
        return

    with open(args.tasks, encoding="utf-8") as f:
        tasks = [t for t in json.load(f) if not args.task or t["id"] in args.task]
    with open(os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    for task in tasks:
        if task.get("expect"):
            task["expect"] = task["expect"].replace("src/modules/", "src/%s/" % modules)
    rows = []
    kit = install_kit(args) if args.variant and not args.no_plugin else None
    for task in [t for t in tasks for _ in range(args.repeat)]:
        path = fresh_copy(workdir, base, task["id"])
        if task.get("seed_set"):
            import review
            review.seed(path, task["seed_set"])
        started = int(__import__("time").time())
        reply, trace = run_task(task, path, args)
        row = {"task": task["id"], "usd": round(reply.get("total_cost_usd") or 0, 4),
               "turns": reply.get("num_turns"), "seconds": round((reply.get("duration_ms") or 0) / 1000),
               "denied": len(reply.get("permission_denials") or []), "error": bool(reply.get("is_error")),
               "models": {m: {k: u.get(k) for k in ("inputTokens", "outputTokens", "cacheReadInputTokens",
                                                    "cacheCreationInputTokens")}
                          for m, u in (reply.get("modelUsage") or {}).items()},
               "flow": trace, "checks": checks(task, path)}
        if args.codex:
            row["codex"] = codex_jobs(started)
        print(json.dumps(row))
        rows.append(row)
    if kit:
        shutil.rmtree(kit, ignore_errors=True)

    out = os.path.join(HERE, "results")
    os.makedirs(out, exist_ok=True)
    if args.no_plugin:
        version = "none"
    name = "%s-canon%s-%s-%s.json" % (datetime.date.today().isoformat(), version, args.model, args.label)
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(json.dumps({"canon": version, "model": args.model, "tasks": rows}, indent=2) + "\n")
    print("saved tools/bench/results/" + name)


if __name__ == "__main__":
    main()
