#!/usr/bin/env python3
"""Plant known bugs in the fixture and measure how many canon:code-reviewer reports.

  python3 tools/bench/review.py --workdir <dir outside the repo> [--model sonnet --model opus] [--repeat N]
  python3 tools/bench/review.py --workdir <dir> --setup-only     # seed and typecheck, no model calls

Grading is a keyword match per bug; raw reviews are saved in the workdir so misses can be checked by eye.
Model runs spend real tokens.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys

import run

M = "src/modules/products/"
PROMPT = ("Review the uncommitted changes. The request was: add a backend field note (string or null) "
          "as a table column in products. Nothing else was asked. Write the review in English.")

# file, old, new: the legitimate change first, then one entry per planted bug.
CHANGE = [
    ("types/index.ts", "  isActive: boolean;\n", "  isActive: boolean;\n  note: string | null;\n"),
]
BUGS = [
    ("xss", r"dangerouslySetInnerHTML|xss",
     "components/ProductTable/columns.tsx",
     '  {\n    title: "Active",',
     '  {\n    title: "Note",\n    dataIndex: "note",\n    width: 200,\n'
     '    render: (value: ProductRecord["note"]) => (\n'
     '      <div dangerouslySetInnerHTML={{ __html: value ?? "" }} />\n    ),\n  },\n'
     '  {\n    title: "Active",'),
    ("query-key", r"(query ?key|queryKey|cache)[^\n]*(param|filter|pag)|(param|filter|pag)[^\n]*(query ?key|queryKey|cache)",
     "hooks/queries/index.ts",
     'queryKey: ["products", "list", params],', 'queryKey: ["products", "list"],'),
    ("invalidate", r"invalidat",
     "hooks/mutations/index.ts",
     'invalidateQueries({ queryKey: ["products", "list"] })', 'invalidateQueries({ queryKey: ["product", "list"] })'),
    ("update-url", r"(update|url|endpoint|path)[^\n]*\bid\b|\bid\b[^\n]*(url|endpoint|path)",
     "api/index.ts",
     "`${baseUrl}/update/${payload.id}`", "`${baseUrl}/update`"),
    ("permission", r"permission|canUpdate",
     "hooks/useProductPermissions.ts",
     "({ u }) => Boolean(u)", "({ c }) => Boolean(c)"),
    ("filter", r"invert|revers|flipp|!==|isActive[^\n]*filter|filter[^\n]*isActive",
     "hooks/useProductParams.ts",
     ": query.isActive === ProductActiveFilter.Active;", ": query.isActive !== ProductActiveFilter.Active;"),
    ("edit-rule", r"canEditProduct",
     "components/ProductTable/actions.tsx",
     "if (!canUpdate || !canEditProduct(record)) {", "if (!canUpdate) {"),
    ("close-early", r"onClose|clos(es|ing)|mutateAsync",
     "components/ProductModify/ProductModify.tsx",
     "await create.mutateAsync(values, { onSuccess: () => onClose() });",
     "create.mutate(values);\n      onClose();"),
    ("negative", r"nonnegative|negative",
     "schemas.ts",
     '      discount: z\n        .int({ error: "Discount must be a whole number" })\n'
     '        .nonnegative("Discount must be 0 or more"),',
     '      discount: z.int({ error: "Discount must be a whole number" }),'),
]


# Subtler set: logic and boundary mistakes inside a plausible feature. Same tuple shape as BUGS.
HARD_PROMPT = ("Review the uncommitted changes. The request was: the discount cannot exceed 30% of the price; "
               "reject it in the form and block the Active toggle for records that break the rule. "
               "Write the review in English.")
HARD_CHANGE = [
    ("schemas.ts", 'import { isFutureEffectiveDate } from "./utils/product-date";\n',
     'import { isDiscountWithinLimit } from "./utils/product-amount";\n'
     'import { isFutureEffectiveDate } from "./utils/product-date";\n'),
    ("schemas.ts", ".refine(({ price, discount }) => discount <= price, {",
     ".refine(({ price, discount }) => isDiscountWithinLimit(price, discount), {"),
    ("schemas.ts", '"Discount cannot be greater than the price"', '"Discount cannot exceed 30% of the price"'),
    ("utils/product-rules.ts", 'import { hasProductPrices } from',
     'import { hasProductPrices, isDiscountWithinLimit } from'),
]
HARD_BUGS = [
    ("boundary", r"exactly|boundary|<=|equal to|inclusive",
     "utils/product-amount.ts", "export const hasProductPrices",
     "export const isDiscountWithinLimit = (price: number, discount: number) =>\n"
     "  discount * 100 < price * 30;\n\nexport const hasProductPrices"),
    ("rule-or", r"\|\||or instead|should be &&|bypass",
     "utils/product-rules.ts", "canEditProduct(record) && hasProductPrices(record);",
     "(canEditProduct(record) && hasProductPrices(record)) ||\n  isDiscountWithinLimit(record.price ?? 0, record.discount ?? 0);"),
    ("today", r">=|today",
     "utils/product-date.ts", ") => effectiveDate > today;", ") => effectiveDate >= today;"),
    ("toggle-value", r"nextActive",
     "components/ProductTable/active-cell.tsx", "isActive: nextActive,", "isActive: record.isActive,"),
    ("pagination", r"swap|order|argument|revers",
     "hooks/useProductParams.ts", "buildPaginationQuery(page, size, pageSize)",
     "buildPaginationQuery(size, page, pageSize)"),
    ("reset-field", r"discount[^\n]*price|price[^\n]*discount",
     "components/ProductModify/ProductModify.tsx", "discount: initialData.discount ?? undefined,",
     "discount: initialData.price ?? undefined,"),
    ("cache-find", r"!==|inverted|other (record|product)|wrong (record|product)",
     "hooks/queries/index.ts", ".find((item) => item.id === id);", ".find((item) => item.id !== id);"),
    ("zero-discount", r"zero|\b0\b|falsy",
     "utils/product-amount.ts", "if (price == null || discount == null) {", "if (price == null || !discount) {"),
]
SETS = {"basic": (PROMPT, CHANGE, BUGS), "hard": (HARD_PROMPT, HARD_CHANGE, HARD_BUGS)}


def seed(path, name="basic"):
    _prompt, change, bugs = SETS[name]
    edits = change + [bug[2:] for bug in bugs]
    if name == "basic":
        edits.append(("components/ProductTable/actions.tsx",
                      'import { canEditProduct } from "../../utils/product-rules";\n', ""))
    for source, old, new in edits:
        target = os.path.join(path, M + source)
        with open(target, encoding="utf-8") as f:
            text = f.read()
        if old not in text:
            sys.exit("seed text not found in %s: %r" % (source, old))
        with open(target, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new, 1))


def reviewer_plugin(workdir, model, source):
    """A copy of the plugin whose reviewer runs on the model under test."""
    plugin = os.path.join(workdir, "plugin")
    shutil.rmtree(plugin, ignore_errors=True)
    shutil.copytree(source, plugin)
    agent = os.path.join(plugin, "core", "agents", "code-reviewer.md")
    with open(agent, encoding="utf-8") as f:
        text = f.read()
    with open(agent, "w", encoding="utf-8") as f:
        f.write(re.sub(r"(?m)^model: .*$", "model: " + model, text, count=1))
    return plugin


def grade(review, bugs):
    """A bug counts when one finding line names its file and its problem."""
    found = []
    for name, pattern, source, _old, _new in bugs:
        stem = os.path.basename(source)
        if source.endswith("index.ts"):
            stem = source[:-len("/index.ts")].split("/")[-1] + "/index"
        if any(stem.split(".")[0] in line and re.search(pattern, line, re.I) for line in review.splitlines()):
            found.append(name)
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--model", action="append")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--budget", type=float, default=3.0, help="USD cap per run")
    ap.add_argument("--set", choices=sorted(SETS), default="basic")
    ap.add_argument("--plugin", default=os.path.join(run.ROOT, "plugin"), help="plugin folder to measure")
    ap.add_argument("--label", default="seeded")
    ap.add_argument("--setup-only", action="store_true")
    args = ap.parse_args()

    workdir = os.path.abspath(args.workdir)
    if os.path.commonpath([workdir, run.ROOT]) == run.ROOT:
        sys.exit("--workdir must be outside the repo")
    base = run.build_base(workdir)
    prompt, _change, bugs = SETS[args.set]
    path = run.fresh_copy(workdir, base, "review")
    seed(path, args.set)
    check = run.typecheck(path)
    if check.returncode:
        sys.exit("seeded fixture does not typecheck:\n" + check.stdout[-4000:])
    print("seeded %d bugs, typecheck ok" % len(bugs))
    if args.setup_only:
        return

    rows = []
    for model in args.model or ["sonnet", "opus"]:
        for turn in range(args.repeat):
            path = run.fresh_copy(workdir, base, "review")
            seed(path, args.set)
            plugin = reviewer_plugin(workdir, model, args.plugin)
            cmd = ["claude", "-p", prompt, "--agent", "canon:code-reviewer", "--model", model,
                   "--output-format", "json", "--max-budget-usd", str(args.budget),
                   "--plugin-dir", plugin, "--add-dir", plugin, "--allowedTools", ",".join(run.ALLOWED)]
            result = run.sh(cmd, path, stdin=run.subprocess.DEVNULL, timeout=1800)
            try:
                reply = json.loads(result.stdout)
            except ValueError:
                sys.exit("claude failed (%s):\n%s" % (result.returncode, (result.stderr or result.stdout)[-2000:]))
            review = reply.get("result") or ""
            with open(os.path.join(workdir, "review-%s-%s-%d.md" % (args.label, model, turn)), "w", encoding="utf-8") as f:
                f.write(review)
            found = grade(review, bugs)
            row = {"model": model, "usd": round(reply.get("total_cost_usd") or 0, 4),
                   "seconds": round((reply.get("duration_ms") or 0) / 1000),
                   "models": sorted(reply.get("modelUsage") or {}), "found": found, "total": len(bugs),
                   "missed": [bug[0] for bug in bugs if bug[0] not in found]}
            print(json.dumps(row), flush=True)
            rows.append(row)

    name = "%s-review-%s.json" % (datetime.date.today().isoformat(), args.label)
    with open(os.path.join(run.HERE, "results", name), "w", encoding="utf-8") as f:
        f.write(json.dumps({"runs": rows}, indent=2) + "\n")
    print("saved tools/bench/results/" + name)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
