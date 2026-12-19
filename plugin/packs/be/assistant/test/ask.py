#!/usr/bin/env python3
"""Send a fixed question set to an assistant chat endpoint and save the replies.

    ask.py cases.json --count                 number of requests, sends nothing
    ask.py cases.json --out results.json [--only ID ...] [--host NAME]

cases.json (tokens only as ${env:NAME}, never literal):
    {"url": "http://localhost:5000/<chat path>",
     "accounts": {"user": {"Authorization": "Bearer ${env:TOKEN_USER}"}},
     "body": {"message": "${message}", "conversationId": "${conversation}"},
     "reply": "data.answer",            dotted path in the JSON reply or in each SSE data line
     "conversation": "data.id",         optional, carries a multi-turn chat
     "cases": [{"id": "stock-1", "criterion": "accuracy", "account": "user",
                "turns": ["..."], "expect": "what a correct answer says",
                "contains": [], "excludes": [], "runs": 3}]}

contains/excludes are checked on the last reply; `expect` is judged by the reader.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

LOCAL = {"localhost", "127.0.0.1", "::1"}
RAW_LIMIT = 8000


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # a redirect would carry the token to another host


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)


def env(value):
    def get(match):
        name = match.group(1)
        if name not in os.environ:
            sys.exit("environment variable %s is not set" % name)
        return os.environ[name]

    return re.sub(r"\$\{env:([A-Za-z_][A-Za-z0-9_]*)\}", get, value)


def fill(node, values):
    if isinstance(node, dict):
        return {k: fill(v, values) for k, v in node.items()}
    if isinstance(node, list):
        return [fill(v, values) for v in node]
    if isinstance(node, str):
        for key, value in values.items():
            if node == "${%s}" % key:
                return value
    return node


def pick(data, path):
    for part in path.split("."):
        if isinstance(data, list) and part.isdigit() and int(part) < len(data):
            data = data[int(part)]
        elif isinstance(data, dict):
            data = data.get(part)
        else:
            return None
    return data


def documents(raw):
    """The JSON documents of a reply: one body, or every SSE `data:` line."""
    lines = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")]
    found = []
    for chunk in lines or [raw]:
        try:
            found.append(json.loads(chunk))
        except ValueError:
            continue
    return found


def send(config, headers, body):
    request = urllib.request.Request(
        config["url"],
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    started = time.time()
    try:
        with OPENER.open(request, timeout=config.get("timeout", 120)) as response:
            status, raw = response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read().decode("utf-8", "replace")
    except OSError as error:
        status, raw = 0, str(error)
    return status, raw, int((time.time() - started) * 1000)


def run_case(config, case, headers):
    conversation, turns = None, []
    for message in case["turns"]:
        body = fill(config["body"], {"message": message, "conversation": conversation})
        status, raw, ms = send(config, headers, body)
        docs = documents(raw)
        parts = [pick(d, config["reply"]) for d in docs]
        reply = "".join(p for p in parts if isinstance(p, str))
        if config.get("conversation"):
            conversation = next(
                (v for v in (pick(d, config["conversation"]) for d in docs) if v), conversation
            )
        turns.append({"message": message, "status": status, "ms": ms,
                      "reply": reply, "raw": raw[:RAW_LIMIT]})
        if not 200 <= status < 300:
            break
    last = turns[-1]
    failed = []
    if not 200 <= last["status"] < 300:
        failed.append("status %d" % last["status"])
    elif not last["reply"]:
        failed.append("empty reply (check the `reply` path)")
    text = last["reply"].lower()
    failed += ["missing: " + s for s in case.get("contains", []) if s.lower() not in text]
    failed += ["present: " + s for s in case.get("excludes", []) if s.lower() in text]
    return {"turns": turns, "failed": failed}


def main():
    parser = argparse.ArgumentParser(description="run an assistant question set")
    parser.add_argument("cases")
    parser.add_argument("--out")
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--host", help="allow this named non-local test host")
    args = parser.parse_args()

    with open(args.cases, encoding="utf-8") as f:
        config = json.load(f)
    cases = [c for c in config["cases"] if not args.only or c["id"] in args.only]
    total = sum(len(c["turns"]) * c.get("runs", 1) for c in cases)
    if args.count:
        print("%d cases, %d requests" % (len(cases), total))
        return
    if not args.out:
        parser.error("--out is required")
    host = urlsplit(config["url"]).hostname or ""
    if not (host in LOCAL or host.endswith((".localhost", ".test")) or host == args.host):
        sys.exit("%s is not a local host; pass --host %s only for a test environment" % (host, host))

    accounts = {
        name: {k: env(v) for k, v in config["accounts"][name].items()}
        for name in {c["account"] for c in cases}
    }
    results = []
    for case in cases:
        for run in range(1, case.get("runs", 1) + 1):
            result = run_case(config, case, accounts[case["account"]])
            results.append({"id": case["id"], "run": run, "criterion": case.get("criterion"),
                            "account": case["account"], "expect": case.get("expect"), **result})
            print("%s #%d: %s" % (case["id"], run, "; ".join(result["failed"]) or "sent, to judge"))
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
