"""The canon effect report: how canon's lanes behave in real sessions. Numbers and canon/built-in names only."""
import collections
import glob
import json
import os
import re

BIG = 20_000  # characters of one tool result (about 5k tokens)
READERS = {"Read", "Grep", "Glob", "Bash"}
BUILTIN = {"Explore", "Plan", "general-purpose", "claude", "web-fetch", "claude-code-guide", "statusline-setup", "fork"}


def agent_name(kind):
    """A user's own agent may be named after a project, so only known names are shown."""
    return kind if kind in BUILTIN or re.match(r"canon:[a-z-]+$", kind or "") else "other"


def agent_of(path):
    """Agent type of a subagent log, from the meta file beside it."""
    try:
        with open(path[: -len(".jsonl")] + ".meta.json", encoding="utf-8") as f:
            return agent_name(json.load(f).get("agentType"))
    except (OSError, ValueError):
        return "other"


def records(base, session_ids):
    """Main-session records of the given sessions."""
    for path in glob.glob(os.path.join(base, "*", "*.jsonl")):
        session = os.path.basename(path)[: -len(".jsonl")]
        if session not in session_ids:
            continue
        try:
            handle = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with handle:
            for line in handle:
                try:
                    yield session, json.loads(line)
                except ValueError:
                    continue


def scan(base, session_ids, since):
    stats = collections.defaultdict(lambda: collections.Counter())
    versions, seen, tools = {}, set(), {}
    for session, record in records(base, session_ids):
        if not isinstance(record, dict) or (since and (record.get("timestamp") or "") < since):
            continue
        uid = record.get("uuid")
        if uid in seen:
            continue
        seen.add(uid)
        row = stats[session]
        attachment = record.get("attachment")
        if isinstance(attachment, dict):
            kind, text = attachment.get("type"), json.dumps(attachment)
            found = re.search(r"canon (\d+\.\d+\.\d+) \| stacks", text)
            if found and kind == "hook_additional_context":
                versions[session] = found.group(1)
            if kind == "hook_blocking_error" and "canon check found" in text:
                row["blocks"] += 1
            if kind == "hook_system_message" and "canon saved a lesson" in text:
                row["lessons"] += 1
        content = (record.get("message") or {}).get("content")
        for part in content if isinstance(content, list) else []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use":
                tools[part.get("id")] = part.get("name")
                if part.get("name") in ("Agent", "Task"):
                    given = part.get("input") or {}
                    kind = agent_name(given.get("subagent_type") or "general-purpose")
                    row["call " + kind] += 1
                    if kind == "canon:builder" and given.get("model"):
                        row["builder_up"] += 1
                if part.get("name") == "Bash" and "core/hooks/verify" in ((part.get("input") or {}).get("command") or ""):
                    row["verify"] += 1
            elif part.get("type") == "tool_result" and tools.get(part.get("tool_use_id")) in READERS:
                if len(json.dumps(part.get("content"))) >= BIG:
                    row["big"] += 1
    return stats, versions


def signals(total, sessions, leaders, long_scout):
    """(code, measured fact) pairs; the canon repo's CLAUDE.md says which file each code points to."""
    out = []
    explore = total["call Explore"] + total["call general-purpose"]
    if explore:
        out.append(("BUILTIN_SEARCH", "%d Explore/general-purpose calls" % explore))
    if total["big"] >= 2 * sessions and total["call canon:scout"] < 0.3 * sessions:
        out.append(("BIG_READS", "%d large results read by the main session, %d scout calls" % (total["big"], total["call canon:scout"])))
    builds = total["call canon:builder"]
    if builds >= 5 and total["builder_up"] >= 0.3 * builds:
        out.append(("BUILDER_UPGRADED", "%d of %d builder calls overrode the model" % (total["builder_up"], builds)))
    built = total["built"]
    if built >= 3 and total["built_unreviewed"] >= 0.3 * built:
        out.append(("REVIEW_SKIPPED", "%d of %d sessions with a builder ran no code review" % (total["built_unreviewed"], built)))
    if built >= 3 and total["built_unverified"] >= 0.3 * built:
        out.append(("VERIFY_UNUSED", "%d of %d sessions with a builder never ran verify" % (total["built_unverified"], built)))
    if total["blocks"] >= 0.5 * sessions:
        out.append(("CHECK_BLOCKS", "%d check-hook blocks in %d sessions" % (total["blocks"], sessions)))
    if total["lessons"] >= 3:
        out.append(("CORRECTIONS", "%d lessons saved from corrections" % total["lessons"]))
    if long_scout:
        out.append(("SCOUT_LONG_PROMPT", "%d scout requests over 100k tokens (higher price)" % long_scout))
    spent = sum(leaders.values())
    opus = sum(v for k, v in leaders.items() if "opus" in k or "fable" in k)
    if spent and opus > 0.5 * spent:
        out.append(("COSTLY_LEADER", "%d%% of cost is in sessions led by Opus or Fable" % round(100 * opus / spent)))
    return out


def report(entries, price, base, since, days):
    """entries: (session, sub, model, usage, stamp, path) per API message."""
    ids = {e[0] for e in entries}
    stats, versions = scan(base, ids, since)
    cost = collections.defaultdict(collections.Counter)
    agents = collections.defaultdict(collections.Counter)
    mains = collections.defaultdict(collections.Counter)
    long_scout = 0
    for session, sub, model, usage, _, path in entries:
        tokens, usd = price(model, usage)
        cost[session]["sub" if sub else "main"] += usd or 0
        if not sub:
            mains[session][model] += usd or 0
            continue
        kind = agent_of(path)
        agents[(kind, model)]["usd"] += usd or 0
        agents[(kind, model)]["requests"] += 1
        if kind == "canon:scout" and tokens["input"] + tokens["write"] + tokens["read"] > 100_000:
            long_scout += 1

    groups, total, leaders = collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    for session in ids:
        row = stats[session]
        group = groups[versions.get(session, "none")]
        group["n"] += 1
        group["main"] += cost[session]["main"]
        group["sub"] += cost[session]["sub"]
        for key in ("big", "blocks", "lessons"):
            group[key] += row[key]
        total.update(row)
        if row["call canon:builder"]:
            total["built"] += 1
            total["built_unreviewed"] += not row["call canon:code-reviewer"]
            total["built_unverified"] += not row["verify"]
        if mains[session]:
            leader = max(mains[session], key=mains[session].get)
            leaders[leader] += cost[session]["main"] + cost[session]["sub"]

    lines = ["### canon usage report", "", "period: %s | sessions: %d" % ("last %d days" % days if days else "all logs", len(ids)), "",
             "| canon | sessions | USD/session | subagent share | large reads/session | check blocks/session | lessons |",
             "|---|---|---|---|---|---|---|"]
    for version, g in sorted(groups.items()):
        usd = g["main"] + g["sub"]
        lines.append("| %s | %d | %.3f | %d%% | %.1f | %.2f | %d |" % (
            version, g["n"], usd / g["n"], round(100 * g["sub"] / usd) if usd else 0,
            g["big"] / g["n"], g["blocks"] / g["n"], g["lessons"]))
    lines += ["", "| leader model | USD |", "|---|---|"]
    lines += ["| %s | %.2f |" % item for item in leaders.most_common()]
    lines += ["", "| agent | model | requests | USD |", "|---|---|---|---|"]
    lines += ["| %s | %s | %d | %.3f |" % (kind, model, c["requests"], c["usd"])
              for (kind, model), c in sorted(agents.items(), key=lambda kv: -kv[1]["usd"])] or ["| (none) | | 0 | 0 |"]
    calls = ", ".join("%s %d" % (k[5:], v) for k, v in sorted(total.items()) if k.startswith("call "))
    lines += ["", "agent calls: %s" % (calls or "none"), "", "signals:"]
    found = signals(total, len(ids) or 1, leaders, long_scout)
    lines += ["- %s: %s" % item for item in found] or ["- none"]
    if len(ids) < 10:
        lines.append("note: under 10 sessions, too few to judge")
    return "\n".join(lines)
