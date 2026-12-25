#!/usr/bin/env python3
"""BLOCKLIST checks for backend files that copy the standard. Stdlib only, read-only.

  check_module.py <folder> [<folder> ...]     a feature folder: Controllers/<Area>, Implements/<Area>, ...

Exit 1 when there are findings. Notes (size) never fail the check.
"""
import glob
import os
import re
import sys

EXTENSIONS = (".cs", ".sql")
LAYERS = {"Controllers", "Implements", "Interfaces", "Entities", "RequestModel", "ResponseModel", "DatabaseScript", "Common.Assistant"}
SKIP = re.compile(r"/(bin|obj|Migrations)/")
MAX_LINES = 300


def module_of(path):
    """The folder of a source file that sits under a standard layer folder; anything else is not checked."""
    unix = path.replace(os.sep, "/")
    if SKIP.search(unix) or not LAYERS.intersection(unix.split("/")[:-1]):
        return None
    return os.path.dirname(path)


CODE = r"(Implements|Controllers|Common\.Assistant)/.*\.cs$"
SQL_TEXT = r"\b(SELECT\s.*\bFROM\s|INSERT\s+INTO\s|UPDATE\s+\S+\s+SET\s|DELETE\s+FROM\s|EXEC(UTE)?\s)"

# (where the file path must match, pattern, what to do)
RULES = [
    (r"\.cs$", r"^\s*(public|private|protected|internal)\b[^;{]*=>|\b(get|set)\s*=>", "block body { }, no expression-bodied members"),
    (r"Controller[\w.]*\.cs$", r":guid\}", "route {id}, never {id:guid}"),
    (r"Controller[\w.]*\.cs$", r"\b(try|catch)\b\s*[\({]?", "no try/catch in a controller: throw from the service"),
    (r"Controller[\w.]*\.cs$", r"\bnew \w+Service\(|ModelState\.|\bif \(.*(IsNullOrWhiteSpace|== null)", "controller only calls the service and returns Ok(...)"),
    (r"(RequestModel|Entities)/.*\.cs$", r"\[(Required|MaxLength|StringLength|Timestamp|ConcurrencyCheck|Column)\b|\bRowVersion\b|IEntityTypeConfiguration",
     "no validation or mapping attributes: validate in the service/SP"),
    (r"Entities/(?!.*BaseEntity).*\.cs$", r"public \S+ (IsDeleted|CreatedDate|UpdatedDate|Creator|Modifier|CreatedById|UpdatedById)\b", "inherited from BaseEntity"),
    (r"Implements/.*\.cs$", r"_memoryCache|memoryCache\.|\bIMemoryCache [_\w]*\s*[;=]", "no caching: query the database"),
    (r"Implements/.*\.cs$", r"Repository<\w+>\(|\.(SaveChangesAsync|AddAsync|AsNoTracking|AsQueryable)\(|_unitOfWork\.Set<", "every read and write goes through a stored procedure: no EF/LINQ on tables"),
    (r"Implements/.*\.cs$", r"^\s{8,}(private |internal |public )?(sealed )?(class|record|struct) \w+|TotalCountResponse", "DTOs live in Model/, never inside a service"),
    (r"Implements/.*\.cs$", r"(?i:\b\w*(repository|repo|dbset)|\b(_?db|_?context|\w*(db|app)context)(\.\w+)?|\bSet<\w+>\(\))\.(Remove|RemoveRange|RemoveAsync|DeleteAsync)\(|ExecuteDelete", "soft delete only: IsDeleted = true plus audit"),
    (r"Implements/.*\.cs$", r"Task\.FromResult|Task\.CompletedTask|Task\.Run\(", "no fake async"),
    (r"Implements/.*\.cs$", r"(GetPermission|EnsurePermission)\([^)]*\"|(Role|RoleName)\w*\s*==\s*\"", "permission codes and roles come from PermissionConstant, never a string literal"),
    (r"Assistant/Tools/.*\.cs$", r"(TryGetProperty|GetProperty)\(\"(userId|user_id|role|permission)|\\?\"(userId|user_id)\\?\"\s*:", "a tool takes the user from the server, never from model arguments"),
    (r"(Common\.Assistant|Implements)/.*(ChatClient|ChatEngine|Tool)[\w.]*\.cs$", r"^(?!.*(Lazy|\b_\w+\s*(\?\?)?=)).*new AIProjectClient\(", "create the AI client once and reuse it, not on every chat turn"),
    (r"Assistant/Tools/.*\.cs$", r"\b(ex|exception|e)\.(Message|ToString\()", "return a code or configured message to the model, never exception text"),
    (r"Implements/.*\.cs$", r"KeyExistsException|new SqlConnection|class \w*Exception\b", "use AppException / KeyNotFoundException; no custom exceptions or raw connections"),
    (r"Implements/(?!.*(Assistant/|(Worker|BackgroundService|HostedService|Job)\.cs$)).*\.cs$", r"catch \(SqlException(?!\s+\w+\)\s+when\s+\(\w+\.Number)", "map SQL errors as catch (SqlException ex) when (ex.Number == ...)"),
    (CODE, r"\b(ex|exception|e)\.Message\.(Contains|StartsWith|EndsWith|IndexOf|Equals)\(", "classify an error by number or type, never by its message text"),
    (CODE, r"^(?!.*\bawait\b).*\w+Async(<[^()]*>)?\([^;]*\)\.Result\b|\.Wait(All|Any)?\(|\.GetAwaiter\(\)\.GetResult\(", "use the async form with await, never block"),
    (CODE, r"\basync void\b", "return Task, never async void"),
    (CODE, r"\bThread\.Sleep\(", "await Task.Delay(..., cancellationToken), never Thread.Sleep"),
    (CODE, r"\bConsole\.Write", "use the logger, never Console"),
    (CODE, r"DangerousAcceptAnyServerCertificateValidator|Certificate\w*Callback\s*\+?=.*\btrue\b|TrustServerCertificate\s*=\s*[Tt]rue", "never disable the TLS certificate check"),
    (CODE, r"\$@?\"(?=[^\"]*\{)[^\"]*" + SQL_TEXT + r"|\"[^\"]*" + SQL_TEXT + r"[^\"]*\"\s*\+", "no SQL built from strings: stored procedure with parameters"),
    (r"Assistant/.*\.cs$", r"when\s*\(\s*\w+ is not (OperationCanceled|TaskCanceled)Exception\s*\)", "rethrow a cancellation only when the caller's token is cancelled; an internal timeout becomes an error code"),
    (r"Implements/.*\.cs$", r"\[(Required|MaxLength)\b|Validator<", "validation lives in the service or the SP"),
    (r"\.sql$", r"FOREIGN KEY|REFERENCES\s+\[?\w+\]?\.?\[?\w+\]?\s*\(", "no physical foreign keys"),
    (r"\.sql$", r"23:59:59", "filter dates with >= @From AND < DATEADD(DAY, 1, @To)"),
    (r"\.sql$", r"^\s*(DROP\s+(TABLE|COLUMN)|DELETE\s+FROM|TRUNCATE\b)", "no drop/hard delete in an install script"),
    (r"\.sql$", r"(?i)(?<!EXISTS \()(?<!EXISTS\()\bSELECT\s+(DISTINCT\s+|TOP\s*\(?[@\w]+\)?\s+)?(\w+\.)?\*(?!\s*FROM\s+[#@])", "list the columns, no SELECT *"),
    (r"\.sql$", r"^\s*:(r|setvar)\b", "the script runs in a plain editor: no :r or :setvar"),
]
SQL_SETS = (r"SET XACT_ABORT ON;", r"SET NOCOUNT ON;", r"SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;")
PROC = re.compile(r"\s*(CREATE(\s+OR\s+ALTER)?|ALTER)\s+PROC", re.I)
PROC_NAME = re.compile(r"\bPROC(?:EDURE)?\s+([\w.\[\]]+)", re.I)
SQL_STRING = re.compile(r"([Nn]?)'((?:[^']|'')*)'")
# a string (kept) or a comment (blanked, line breaks kept)
SQL_TOKEN = re.compile(r"('(?:[^']|'')*')|--[^\n]*|/\*.*?\*/", re.S)
CS_TOKEN = re.compile(r"(\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])')|//[^\n]*|/\*.*?\*/", re.S)
EMPTY_CATCH = re.compile(r"\bcatch\b(?!\s*\(\s*(?:OperationCanceled|TaskCanceled)Exception)\s*(?:\([^)]*\))?\s*(?:when\s*\([^{]*\))?\s*\{\s*\}")


def without_comments(text, path):
    token = SQL_TOKEN if path.endswith(".sql") else CS_TOKEN
    return token.sub(lambda m: m.group(1) or "\n" * m.group(0).count("\n"), text)


def sources(module):
    found = [p for ext in EXTENSIONS for p in glob.glob(os.path.join(module, "*" + ext))]
    return sorted(found)


def sql_findings(path, lines):
    out = []
    if re.search(r"_(fix|patch|update|hotfix)_", os.path.basename(path), re.I):
        out.append((path, 1, "fix the canonical all-in-one script; no separate fix/patch script"))
    if re.search(r"_datafix_", os.path.basename(path), re.I) and not re.search(r"@IsPreview\s+(AS\s+)?BIT\s*=\s*1\b", "\n".join(lines), re.I):
        out.append((path, 1, "a data-fix script declares @IsPreview BIT = 1 and previews the affected rows first"))
    script = "\n".join(lines)
    for m in SQL_STRING.finditer(script):
        if not m.group(1) and not m.group(2).isascii():
            out.append((path, script.count("\n", 0, m.start()) + 1, "non-ASCII text needs N'...'"))
    starts = [i for i, line in enumerate(lines) if PROC.match(line)]
    seen = set()
    for start in starts:
        name = PROC_NAME.search(lines[start])
        key = name and re.sub(r"^dbo\.", "", re.sub(r"[\[\]]", "", name.group(1).lower()))
        if key and key in seen:
            out.append((path, start + 1, "define each object once in the script"))
        seen.add(key)
    for n, start in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        block = [re.sub(r"\s+", " ", l.strip().upper()) for l in lines[start:end]]
        head = " ".join(block[:25])
        at = [m.start() if m else -1 for m in (re.search(rx, head) for rx in SQL_SETS)]
        if min(at) < 0 or at != sorted(at):
            out.append((path, start + 1, "procedure must start with SET XACT_ABORT ON; SET NOCOUNT ON; SET TRANSACTION ISOLATION LEVEL ...; in this order"))
        else:
            text = "\n".join(block)
            tran = re.search(r"\bBEGIN TRAN", text)
            dml = re.search(r"^(INSERT|UPDATE|DELETE|MERGE)\s+(INTO\s+)?\[?DBO\]?\.", text, re.M)
            if tran and not re.search(r"READ COMMITTED;\s*BEGIN TRAN", text):
                out.append((path, start + 1, "a procedure with a transaction sets READ COMMITTED right before BEGIN TRANSACTION"))
            elif not tran and dml:
                out.append((path, start + 1, "a procedure that writes does it in a transaction"))
            elif not tran and "READ COMMITTED;" in text:
                out.append((path, start + 1, "a read-only procedure stays READ UNCOMMITTED"))
            if tran and "@CURRENTUSERID" in text and "FN_API_CHECKPERMISSION" not in text:
                out.append((path, start + 1, "a procedure that writes checks the permission with fn_API_CheckPermission"))
    return out


def findings(module):
    """[(path, line number, advice)] for every banned line."""
    out = []
    for path in sources(module):
        unix = path.replace(os.sep, "/")
        rules = [(re.compile(rx), advice) for where, rx, advice in RULES if re.search(where, unix)]
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            lines = without_comments(f.read(), path).splitlines()
        for number, code in enumerate(lines, 1):
            if path.endswith(".cs") and re.match(r"\s*=>", code) and number > 1 and lines[number - 2].rstrip().endswith(")"):
                out.append((path, number, "block body { }, no expression-bodied members"))
                continue
            for rx, advice in rules:
                if rx.search(code):
                    out.append((path, number, advice))
                    break
        text = "\n".join(lines)
        if path.endswith(".cs"):
            for miss in EMPTY_CATCH.finditer(text):
                out.append((path, text.count("\n", 0, miss.start()) + 1, "never swallow an exception: log it or let it go"))
        if "/Assistant/Tools/" in unix and ": IAgentTool" in text and "ParametersSchema" in text \
                and '"additionalProperties":false' not in re.sub(r"\\|\s", "", text):
            out.append((path, 1, "tool schema needs \"additionalProperties\": false"))
        if path.endswith(".cs") and "Common.Assistant" in unix or "/Assistant/" in unix and path.endswith(".cs"):
            bare = "\n".join(re.sub(r"//.*$", "", re.sub(r'"(?:\\.|[^"\\])*"', '""', l)) for l in lines)
            open_miss = re.search(r"!\s*[\w.]+\.TryGetValue\([^;{]*\)\s*\)\s*\{?[^{}]*?\breturn\s*;", bare)
            if "Ownership" in os.path.basename(path) and open_miss:
                out.append((path, bare.count("\n", 0, open_miss.start()) + 1, "an unknown conversation id is refused, never let through"))
            call = re.search(r"\b_tools\.ExecuteAsync\(", bare)
            if call and not re.search(r"\bcatch\b", bare):
                out.append((path, bare.count("\n", 0, call.start()) + 1, "catch a failing tool here and give the model an error code"))
            if "Implements/" in unix and re.search(r":\s*IAgentTool\b", bare) and not re.search(r"\bcatch\b", bare):
                out.append((path, 1, "a tool catches its own errors and returns an error code"))
        if path.endswith(".sql"):
            out += sql_findings(path, lines)
        elif len(lines) > MAX_LINES:
            out.append((path, MAX_LINES + 1, "over %d lines: split the partial by responsibility" % MAX_LINES))
    return out


def notes(module):
    """Files getting close to the size limit."""
    out = []
    for path in sources(module):
        if path.endswith(".cs"):
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                count = sum(1 for _ in f)
            if MAX_LINES * 0.8 < count <= MAX_LINES:
                out.append("%s: %d lines, the limit is %d" % (path, count, MAX_LINES))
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
