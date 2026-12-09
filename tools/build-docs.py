#!/usr/bin/env python3
"""Generate docs/index.html from the repo (plugin version, skills, agents, CHANGELOG). Stdlib only.
Do not edit docs/index.html by hand; edit this script, a SKILL.md/agent description, or CHANGELOG.md, then rerun."""
import argparse
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STACK_ORDER = ["core", "web", "be", "flutter", "android"]
STACK_LABEL = {"core": "Chung (core)", "web": "Web (React)", "be": "Backend", "flutter": "Flutter", "android": "Android"}
E = html.escape


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        if v:
            out[k.strip()] = v.strip()
    return out


def skills():
    found = []
    for p in sorted(glob.glob(os.path.join(ROOT, "plugin", "*", "skills", "*", "SKILL.md"))):
        parts = os.path.relpath(p, os.path.join(ROOT, "plugin")).split(os.sep)
        fm = frontmatter(read(p))
        found.append({"stack": parts[0], "name": fm.get("name", parts[2]), "description": fm.get("description", ""),
                      "hint": fm.get("argument-hint", "").strip('"'), "manual": fm.get("disable-model-invocation") == "true"})
    return found


def agents():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "plugin", "*", "agents", "*.md"))):
        fm = frontmatter(read(p))
        out.append((fm.get("name", ""), fm.get("description", ""), "disallowedTools" in fm))
    return out


def changelog():
    path = os.path.join(ROOT, "CHANGELOG.md")
    if not os.path.isfile(path):
        return "<p>Chưa có.</p>"
    out, in_list = [], False
    for line in read(path).splitlines():
        if line.startswith("## "):
            out.append("</ul>" if in_list else "")
            in_list = False
            out.append("<h3>%s</h3>" % E(line[3:].strip()))
        elif line.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>%s</li>" % re.sub(r"`([^`]+)`", r"<code>\1</code>", E(line[2:].strip())))
    out.append("</ul>" if in_list else "")
    return "\n".join(x for x in out if x)


def skill_rows(items):
    rows = []
    for s in items:
        arg = " <em>%s</em>" % E(s["hint"]) if s["hint"] else ""
        rows.append("<tr><td><code>/canon:%s</code>%s</td><td>%s</td></tr>" % (E(s["name"]), arg, E(s["description"])))
    return "\n".join(rows)


def build():
    plugin = json.loads(read(os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json")))
    sk = skills()
    by_stack = {}
    for s in sk:
        by_stack.setdefault(s["stack"], []).append(s)
    auto = [s for s in sk if not s["manual"]]
    command_tables = "".join(
        "<h3>%s</h3><table>%s</table>" % (E(STACK_LABEL.get(st, st)), skill_rows(by_stack[st]))
        for st in STACK_ORDER if st in by_stack
    )
    agent_rows = "".join(
        "<tr><td><code>canon:%s</code></td><td>%s%s</td></tr>" % (E(n), E(d), " <em>(chỉ đọc)</em>" if ro else "")
        for n, d, ro in agents()
    )
    auto_rows = skill_rows(auto) or "<tr><td colspan='2'>Không có.</td></tr>"
    return TEMPLATE.format(version=E(plugin.get("version", "?")), commands=command_tables, agents=agent_rows,
                           auto_skills=auto_rows, changelog=changelog())


TEMPLATE = """<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>canon — hướng dẫn</title>
<style>
:root {{ --fg:#1f2328; --muted:#59636e; --line:#d1d9e0; --bg:#fff; --code:#f6f8fa; --accent:#0969da; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fg:#e6edf3; --muted:#9198a1; --line:#30363d; --bg:#0d1117; --code:#161b22; --accent:#4493f8; }} }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:820px; margin:0 auto; padding:32px 20px 80px; }}
h1 {{ margin:0 0 4px; font-size:2rem; }} h2 {{ margin-top:2.4rem; padding-bottom:6px; border-bottom:1px solid var(--line); }} h3 {{ margin-top:1.6rem; }}
.sub {{ color:var(--muted); margin:0 0 24px; }}
nav {{ display:flex; flex-wrap:wrap; gap:6px 16px; margin:16px 0 8px; }} nav a {{ color:var(--accent); text-decoration:none; }}
code {{ background:var(--code); padding:1px 5px; border-radius:4px; font-size:.9em; }}
pre {{ background:var(--code); border:1px solid var(--line); border-radius:6px; padding:12px 14px; overflow-x:auto; }} pre code {{ background:none; padding:0; }}
table {{ width:100%; border-collapse:collapse; margin:8px 0; }} td {{ border-top:1px solid var(--line); padding:8px 6px; vertical-align:top; }} td:first-child {{ white-space:nowrap; }}
.note {{ border-left:3px solid var(--accent); padding:4px 14px; color:var(--muted); }}
</style>
</head>
<body>
<main>
<h1>canon</h1>
<p class="sub">Plugin Claude Code: agent chép module chuẩn và viết ít code nhất. Phiên bản {version}.</p>
<nav><a href="#start">Bắt đầu</a><a href="#auto">Agent tự dùng</a><a href="#commands">Lệnh bạn gọi</a><a href="#kit">Kit dự án</a><a href="#feedback">Góp ý</a><a href="#changelog">Changelog</a></nav>

<h2 id="start">Bắt đầu</h2>
<p>Cài một lần bằng hai lệnh:</p>
<pre><code>claude plugin marketplace add quocvan1999/canon &amp;&amp; claude plugin install canon@canon</code></pre>
<p>Bật tự cập nhật: trong Claude Code mở <code>/plugin</code> → <strong>Marketplaces</strong> → chọn <code>canon</code> → bật <strong>auto-update</strong>. Khi có bản mới, Claude Code tự lấy ở lần khởi động sau.</p>
<p>Mở một phiên mới trong dự án. Dòng đầu ngữ cảnh cho biết canon đã nhận ra stack nào và dự án có kit chưa. Hiện chỉ stack <strong>web</strong> có quy tắc; backend, Flutter và Android chỉ dùng quy tắc chung và hook an toàn.</p>

<h2 id="auto">Agent tự dùng</h2>
<p>Không cần gọi gì: những phần này chạy hoặc được Claude tự chọn.</p>
<ul>
<li><strong>Quy tắc luôn bật:</strong> bộ quy tắc chung gọn và quy tắc của stack được nhận diện, chèn đầu mỗi phiên cùng kit của dự án. File chi tiết chỉ được đọc khi việc đang làm cần đến.</li>
<li><strong>Hook bảo vệ:</strong> chặn đọc file bí mật (<code>.env*</code>, keystore, khóa) và hỏi lại trước lệnh nguy hiểm như <code>git push --force</code>, <code>reset --hard</code>, <code>git clean</code>, <code>--no-verify</code>, <code>rm -rf</code>.</li>
</ul>
<h3>Subagent</h3>
<table>{agents}</table>
<h3>Skill Claude tự gọi khi phù hợp</h3>
<table>{auto_skills}</table>

<h2 id="commands">Lệnh bạn gọi</h2>
<p>Gõ <code>/canon:&lt;tên&gt;</code> trong Claude Code.</p>
{commands}

<h2 id="kit">Kit dự án</h2>
<p>Kit cho canon biết dự án của bạn ánh xạ vào module chuẩn thế nào: file thật cho từng thành phần dùng chung, nơi đăng ký route/menu/quyền, lệnh lint và build, và các chỗ dự án khác chuẩn (không được chép).</p>
<ol>
<li>Mở dự án, chạy <code>/canon:web-onboard-project</code>.</li>
<li>Đọc bản xem trước (bảng ánh xạ, file đăng ký, lệnh, chỗ khác chuẩn) rồi duyệt. Canon chỉ ghi sau khi bạn đồng ý.</li>
<li>Kit gồm 3 file <code>rules.md</code>, <code>deviations.md</code>, <code>meta.json</code>, lưu ở thư mục dữ liệu riêng của plugin, <strong>không ghi vào repo</strong>. Kit được giữ khi cập nhật plugin và mất khi gỡ plugin.</li>
<li>Từ phiên sau, kit tự được nạp nếu git remote hoặc tên thư mục khớp. Chạy lại lệnh để cập nhật kit; lệnh an toàn khi chạy lặp.</li>
</ol>
<p class="note">Kit không chứa bí mật, giá trị môi trường, địa chỉ máy chủ thật hay đoạn code chép từ dự án.</p>

<h2 id="feedback">Góp ý</h2>
<p>Khi agent làm sai quy tắc, hoặc quy tắc chưa đúng, bạn sửa lại cho đúng rồi chạy <code>/canon:feedback</code>. Canon tạo <strong>một khối markdown đã làm sạch</strong>: phiên bản, stack, agent đã làm gì sai, cách đúng, đề xuất sửa ở đâu và một ví dụ tối thiểu. Tên dự án, công ty, repo, đường dẫn, URL, bí mật và dữ liệu cá nhân đều bị loại. Khối này chỉ hiển thị để bạn xem và sao chép gửi cho người duy trì canon; canon không gửi gì, không ghi file, không đụng git.</p>

<h2 id="changelog">Changelog</h2>
{changelog}
</main>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "index.html"))
    args = ap.parse_args()
    page = build()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote %s (%d bytes)" % (args.out, len(page.encode("utf-8"))))


if __name__ == "__main__":
    sys.exit(main())
