#!/usr/bin/env python3
"""Token usage per model and session from the local Claude Code logs. Stdlib only, read-only, offline.

  usage.py [--project DIR | --all] [--days N] [--sessions N] [--json]
"""
import argparse
import collections
import datetime
import glob
import json
import os
import sys

sys.dont_write_bytecode = True
import effect

# USD per million tokens: input, output, cache write 5m, cache write 1h, cache read.
PRICES_AS_OF = "2026-11"
PRICES = {
    "claude-fable-5-2": (8.0, 40.0, 10.0, 16.0, 0.20),
    "claude-opus-5-5": (4.0, 20.0, 5.0, 8.0, 0.20),
    "claude-sonnet-5-5": (2.0, 10.0, 2.5, 4.0, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.20, 0.01),
}
# Haiku 5.5 has a second rate card for prompts over 100K tokens.
LONG_PROMPT = {"claude-haiku-5-5": (100_000, (0.50, 2.50, 0.625, 1.00, 0.05))}
FIELDS = ("calls", "input", "write", "read", "output", "cost")


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")


def inside(path, root):
    path = os.path.realpath(path)
    return path == root or path.startswith(root + os.sep)


def load(root, since):
    """One entry per API message: the logs repeat a message once per content block."""
    messages = {}
    base = os.path.join(config_dir(), "projects")
    for path in glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True):
        parts = os.path.relpath(path, base).split(os.sep)
        session = parts[1][:-6] if len(parts) == 2 else parts[1]
        sub = "subagents" in parts
        try:
            handle = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with handle:
            for line in handle:
                if '"usage"' not in line:
                    continue
                try:
                    record = json.loads(line)
                    message = record["message"]
                    usage = message["usage"]
                    model = message["model"]
                    key = message["id"]
                except (ValueError, KeyError, TypeError):
                    continue
                if model.startswith("<"):
                    continue
                if root and not inside(record.get("cwd") or "/", root):
                    continue
                stamp = record.get("timestamp") or ""
                if since and stamp < since:
                    continue
                old = messages.get(key)
                if old is None or (usage.get("output_tokens") or 0) >= (old[3].get("output_tokens") or 0):
                    messages[key] = (session, sub, model, usage, stamp, path)
    return list(messages.values())


def price(model, usage):
    """(tokens per field, USD or None when the model has no known price)."""
    fresh = usage.get("input_tokens") or 0
    total_write = usage.get("cache_creation_input_tokens") or 0
    read = usage.get("cache_read_input_tokens") or 0
    out = usage.get("output_tokens") or 0
    tokens = {"calls": 1, "input": fresh, "write": total_write, "read": read, "output": out}
    name = next((n for n in PRICES if model == n or model.startswith(n + "-")), None)
    if not name:
        return tokens, None
    rates = PRICES[name]
    limit, high = LONG_PROMPT.get(name, (None, None))
    if limit and fresh + total_write + read > limit:
        rates = high
    hour = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
    hour = min(hour, total_write)
    usd = (fresh * rates[0] + out * rates[1] + (total_write - hour) * rates[2]
           + hour * rates[3] + read * rates[4]) / 1e6
    return tokens, usd


def add(bucket, tokens, usd):
    for key, value in tokens.items():
        bucket[key] += value
    if usd is None:
        bucket["unpriced"] += 1
    else:
        bucket["cost"] += usd


def summarize(entries):
    models = collections.defaultdict(collections.Counter)
    sessions = collections.defaultdict(collections.Counter)
    total = collections.Counter()
    for session, sub, model, usage, stamp, _ in entries:
        tokens, usd = price(model, usage)
        add(models[model + (" (subagent)" if sub else "")], tokens, usd)
        add(total, tokens, usd)
        row = sessions[session]
        add(row, tokens, usd)
        if sub:
            row["sub_calls"] += 1
    started = {}
    for session, _, _, _, stamp, _ in entries:
        started[session] = min(started.get(session, stamp), stamp)
    return models, sessions, total, started


def short(n):
    return "%.2fM" % (n / 1e6) if n >= 1e6 else "%.1fk" % (n / 1e3) if n >= 1e3 else str(int(n))


def table(title, rows):
    print("\n%s" % title)
    print("%-36s %6s %8s %9s %9s %8s %9s" % ("", "calls", "input", "cache wr", "cache rd", "output", "USD"))
    for name, c in rows:
        usd = "%.3f%s" % (c["cost"], "+?" if c["unpriced"] else "")
        print("%-36s %6d %8s %9s %9s %8s %9s" % (
            name[:36], c["calls"], short(c["input"]), short(c["write"]), short(c["read"]), short(c["output"]), usd))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", default=os.getcwd(), help="only work done under this folder (default: current)")
    ap.add_argument("--all", action="store_true", help="every project")
    ap.add_argument("--days", type=int, help="only the last N days")
    ap.add_argument("--sessions", type=int, default=5, help="how many recent sessions to list")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    since = ""
    if args.days:
        then = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=args.days)
        since = then.strftime("%Y-%m-%dT%H:%M:%S")
    root = None if args.all else os.path.realpath(args.project)
    entries = load(root, since)
    if not entries:
        sys.exit("no usage found (try --all)")
    models, sessions, total, started = summarize(entries)
    recent = sorted(sessions, key=lambda s: started[s], reverse=True)[: args.sessions]

    if args.json:
        print(json.dumps({"models": models, "total": total,
                          "sessions": {s: dict(sessions[s], started=started[s]) for s in recent}}, indent=2))
        return
    table("By model", sorted(models.items(), key=lambda kv: -kv[1]["cost"]) + [("TOTAL", total)])
    table("Recent sessions", [("%s %s" % (started[s][:16].replace("T", " "), s[:8]), sessions[s]) for s in recent])
    print("\nUSD = API list price as of %s, for comparison only; a subscription is not billed this way."
          " '+?' = some calls have no known price." % PRICES_AS_OF)
    print()
    print(effect.report(entries, price, os.path.join(config_dir(), "projects"), since, args.days))


if __name__ == "__main__":
    main()
