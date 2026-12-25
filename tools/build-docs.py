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


MANUAL = "<strong>phải gõ</strong>"
AUTO = "<strong>tự chạy</strong>"

SKILL_VI = {
    "feature": "làm màn hình, module hoặc API mới theo chuẩn của stack (tự nhận diện), đưa kế hoạch file và chờ duyệt; cũng dùng cho trợ lý AI của backend .NET",
    "check": "kiểm tra: <code>review</code> (thay đổi chưa commit hoặc cả nhánh so với <code>&lt;base&gt;</code>, chỉ đọc), <code>test</code> (tính năng đang chạy theo tài liệu), <code>debug</code> (tìm nguyên nhân gốc của lỗi)",
    "codex": "giao việc cho Codex chạy nền rồi kiểm lại kết quả; xem job và hạn mức Codex (hoặc gắn <code>/codex</code> vào yêu cầu bất kỳ)",
    "commit": "stage và commit chỉ các file của việc đang làm, thông điệp gọn (không push)",
    "setup": "<code>onboard</code> (quét repo, tạo kit), <code>kit</code> (xem, xuất, nhập kit và bài học, khai báo thư mục docs), <code>codex</code> (kiểm tra Codex sẵn sàng chưa)",
    "report": "<code>usage</code> (token, chi phí, hạn mức Codex, canon có hiệu quả không) và <code>feedback</code> (khối góp ý đã làm sạch, đồng ý thì gửi thành GitHub Issue)",
    "panel": "mở hoặc đóng bảng theo dõi trực tiếp (tự mở mỗi phiên)",
    "guide": "tóm tắt canon và các lệnh ngay trong chat, kèm liên kết trang này",
}
AGENT_VI = {
    "builder": "viết một module đã duyệt kế hoạch theo module chuẩn (Haiku, không đạt hoặc việc rủi ro thì Sonnet); mỗi module độc lập một builder, chạy song song",
    "scout": "tìm kiếm rộng, đọc log build/test dài rồi báo kết quả kèm bằng chứng (Haiku); không sửa file",
    "code-reviewer": "review thay đổi và chạy kiểm tra thật (lint, typecheck, build, test); nên dùng cho việc rủi ro: SQL, phân quyền, migration, component dùng chung",
    "security-reviewer": "rà soát bảo mật: phân quyền, injection, bí mật trong code, lỗi OWASP",
    "qa-tester": "viết và chạy test theo quy ước test của repo",
}


def badge(name):
    return '<span class="badge%s">%s</span>' % (" auto" if name == AUTO else "", name)


def listed_rows(items, vi_map, prefix):
    rows = []
    for name, manual, read_only in items:
        text = vi_map.get(name, "")
        if read_only:
            text += " (chỉ đọc)"
        rows.append("<tr><td><code>%s%s</code> %s</td><td>%s</td></tr>" % (prefix, E(name), badge(MANUAL if manual else AUTO), text))
    return "\n".join(rows)


def build():
    plugin = json.loads(read(os.path.join(ROOT, "plugin", ".claude-plugin", "plugin.json")))
    sk = [(s["name"], s["manual"], False) for s in skills()]
    order = list(SKILL_VI)
    sk.sort(key=lambda x: order.index(x[0]) if x[0] in order else len(order))
    ag = []
    for p in sorted(glob.glob(os.path.join(ROOT, "plugin", "*", "agents", "*.md"))):
        fm = frontmatter(read(p))
        ag.append((fm.get("name", ""), False, "Write" in fm.get("disallowedTools", "")))
    ag_order = list(AGENT_VI)
    ag.sort(key=lambda x: ag_order.index(x[0]) if x[0] in ag_order else len(ag_order))
    return TEMPLATE.format(version=E(plugin.get("version", "?")), skill_rows=listed_rows(sk, SKILL_VI, "/canon:"),
                           agent_rows=listed_rows(ag, AGENT_VI, "canon:"), changelog=changelog())


TEMPLATE = """<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>canon — hướng dẫn</title>
<link rel="icon" href="logo.svg" type="image/svg+xml">
<style>
:root {{ --fg:#1f2328; --muted:#59636e; --line:#d1d9e0; --bg:#fff; --code:#f6f8fa; --accent:#0969da; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fg:#e6edf3; --muted:#9198a1; --line:#30363d; --bg:#0d1117; --code:#161b22; --accent:#4493f8; }} }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:820px; margin:0 auto; padding:32px 20px 80px; }}
h1 {{ display:flex; align-items:center; gap:12px; margin:0 0 4px; font-size:2rem; }} h2 {{ margin-top:2.4rem; padding-bottom:6px; border-bottom:1px solid var(--line); }} h3 {{ margin-top:1.6rem; }}
.sub {{ color:var(--muted); margin:0 0 24px; }}
nav {{ display:flex; flex-wrap:wrap; gap:6px 16px; margin:16px 0 8px; }} nav a {{ color:var(--accent); text-decoration:none; }}
code {{ background:var(--code); padding:1px 5px; border-radius:4px; font-size:.9em; }}
pre {{ background:var(--code); border:1px solid var(--line); border-radius:6px; padding:12px 14px; overflow-x:auto; }} pre code {{ background:none; padding:0; }}
table {{ width:100%; border-collapse:collapse; margin:8px 0; }} td {{ border-top:1px solid var(--line); padding:8px 6px; vertical-align:top; }} td:first-child {{ white-space:nowrap; }}
.note {{ border-left:3px solid var(--accent); padding:4px 14px; color:var(--muted); }}
h4 {{ margin:1.2rem 0 .4rem; font-size:1rem; }}
details {{ border-top:1px solid var(--line); padding:8px 0; }} summary {{ cursor:pointer; font-weight:600; }}
.badge {{ display:inline-block; font-size:.75em; padding:0 6px; border:1px solid var(--line); border-radius:10px; color:var(--muted); white-space:nowrap; }}
.badge.auto {{ border-color:var(--accent); color:var(--accent); }}
</style>
</head>
<body>
<main>
<h1><img src="logo.svg" alt="" width="44" height="44">canon</h1>
<p class="sub">Plugin Claude Code: agent chép module chuẩn và viết ít code nhất. Phiên bản {version}.</p>
<nav><a href="#start">1. Lần đầu</a><a href="#daily">2. Hàng ngày</a><a href="#improve">3. Xem hiệu quả, góp ý</a><a href="#more">Tra cứu</a></nav>

<h2 id="start">1. Lần đầu (làm một lần)</h2>
<p class="note">Mục tiêu: cài xong và để canon hiểu dự án của bạn.</p>
<p>Cần có <strong>Claude Code</strong> và <code>python3</code>.</p>
<h3>Bước 1. Cài (chạy trong Terminal)</h3>
<pre><code>claude plugin marketplace add quocvan1999/canon
claude plugin install canon@canon</code></pre>
<h3>Bước 2. Bật tự cập nhật (trong Claude Code)</h3>
<p>Gõ <code>/plugin</code> → tab <strong>Marketplaces</strong> → <code>canon</code> → bật <strong>auto-update</strong>.</p>
<h3>Bước 3. Tạo kit (mỗi dự án một lần)</h3>
<p>Mở dự án, mở phiên mới rồi gõ:</p>
<pre><code>/canon:setup onboard</code></pre>
<p>Claude quét dự án (chỉ đọc), cho bạn <strong>xem trước</strong>, bạn đồng ý thì mới lưu. Kit lưu trên máy, không ghi vào repo. Hiện dự án <strong>React</strong>, <strong>.NET</strong> và <strong>Flutter</strong> có kit; stack khác bỏ qua bước này.</p>
<p><strong>Xong khi:</strong> đầu phiên mới có dòng <code>canon {version} | stacks: web | kit: web/…</code></p>

<h2 id="daily">2. Làm việc hàng ngày</h2>
<p class="note">Mục tiêu: cứ nói yêu cầu như bình thường; muốn chắc canon làm đúng quy trình thì gõ lệnh.</p>
<table>
<tr><td><strong>Bạn muốn</strong></td><td><strong>Làm gì</strong></td></tr>
<tr><td>Làm màn hình, API, tính năng mới</td><td><code>/canon:feature danh sách sản phẩm có lọc và thêm/sửa</code><br>Claude đưa danh sách file → bạn duyệt → nó viết và kiểm tra.</td></tr>
<tr><td>Test tính năng đang chạy</td><td><code>/canon:check test màn hình sản phẩm, theo spec docs/products.md</code><br>Claude hỏi thông tin còn thiếu → bạn duyệt test case → nó chạy và báo pass/fail.</td></tr>
<tr><td>Dùng Codex (khi bạn có)</td><td>Gắn <code>/codex</code> vào yêu cầu: <code>làm module sản phẩm /codex</code>. Không gắn thì canon làm như bình thường.<br>Canon tự giao cho Codex chạy nền (bạn không phải dán gì), kiểm lại bằng <code>git diff</code> và báo token, hạn mức Codex.<br>Test sâu: <code>/canon:check test trợ lý AI /codex</code>. Codex chưa cài, chưa đăng nhập hoặc gần hết hạn mức thì canon báo và dùng cách thường.</td></tr>
<tr><td>Lưu kế hoạch, test case, báo cáo, prompt ngoài source</td><td><code>/canon:setup kit docs /đường/dẫn/thư/mục</code> (một lần; đổi bằng cách gõ lại, tắt bằng <code>docs off</code>)<br>File nằm ở <code>thư mục/tên repo/năm/tháng/ngày_công-việc/</code>.</td></tr>
<tr><td>Trợ lý AI của backend .NET</td><td><code>/canon:feature thêm tool tra cứu sản phẩm</code></td></tr>
<tr><td>Sửa nhỏ</td><td>Chỉ cần nói yêu cầu.</td></tr>
<tr><td>Sửa lỗi</td><td>Mô tả lỗi. Cần kỹ thì gõ <code>/canon:check debug</code></td></tr>
<tr><td>Review trước khi commit</td><td><code>/canon:check review</code>; cả nhánh: <code>/canon:check review main</code></td></tr>
<tr><td>Commit</td><td><code>/canon:commit</code> (không push)</td></tr>
<tr><td>Quên lệnh</td><td><code>/canon:guide</code></td></tr>
</table>
<h3>Claude làm một tính năng thế nào</h3>
<ol>
<li><strong>Bàn trước, làm sau:</strong> câu hỏi hay ý tưởng thì Claude chỉ phân tích và đề xuất; bạn đồng ý (ví dụ "làm đi") thì mới sửa file.</li>
<li><strong>Kế hoạch:</strong> danh sách file và checklist, mỗi yêu cầu một dòng.</li>
<li><strong>Viết:</strong> agent <code>builder</code> viết, các module độc lập chạy song song.</li>
<li><strong>Kiểm tra:</strong> chạy lint, typecheck và test của dự án; đổi giao diện web thì thử trên trình duyệt.</li>
<li><strong>Review:</strong> tính năng mới hoặc việc rủi ro thì agent review soát lại.</li>
<li><strong>Báo cáo:</strong> đánh dấu từng dòng checklist kèm bằng chứng và kết quả lệnh thật.</li>
</ol>
<p>Việc nhỏ (1-2 file, không rủi ro) Claude tự làm rồi kiểm tra.</p>

<h3>Đỡ tốn chi phí</h3>
<ul>
<li>Việc thường ngày chọn <strong>Sonnet</strong> (<code>/model</code>). Việc khó hoặc rủi ro chọn <strong>Opus</strong>.</li>
<li>Việc lặp theo mẫu (thêm cột, màn hình CRUD): chọn <strong>Haiku</strong> ngay từ đầu phiên là rẻ nhất.</li>
<li>Đọc log dài hoặc tìm khắp dự án: nói "dùng <code>canon:scout</code>".</li>
</ul>
<p>Canon cũng tự giao việc cho agent phụ, nhưng đó là lời nhắc nên Claude có thể không làm. Muốn chắc thì nói rõ.</p>

<h2 id="improve">3. Xem hiệu quả và góp ý</h2>
<p class="note">Mục tiêu: biết canon có giúp không, và gửi lại để nó tốt lên.</p>
<table>
<tr><td><strong>Theo dõi trực tiếp</strong></td><td><code>/canon:panel open</code> / <code>close</code><br>Bảng tự mở mỗi phiên, cạnh khung chat: tool đang chạy, thời gian, % context, chi phí, lý do guard và check chặn, lesson, trạng thái review, cảnh báo lệch lane.</td></tr>
<tr><td><strong>Xem hiệu quả</strong> (mỗi tuần)</td><td><code>/canon:report usage --days 7</code><br>Có nhận xét, chi phí và một khối <code>canon usage report</code>. Dưới 10 phiên thì chưa đủ để đánh giá.</td></tr>
<tr><td><strong>Nâng cấp plugin</strong></td><td>Dán khối báo cáo đó cho người giữ canon. Khối chỉ có số, tên model và tên agent.</td></tr>
<tr><td><strong>Claude làm sai</strong></td><td>Sửa cho đúng rồi gõ <code>/canon:report feedback mô tả điều đã sai</code><br>Nội dung được làm sạch; bạn đồng ý thì mới gửi thành GitHub Issue công khai.</td></tr>
</table>

<h2 id="more">Tra cứu (khi cần)</h2>
<details><summary>Tất cả lệnh và subagent</summary>
<p><span class="badge auto"><strong>tự chạy</strong></span>: Claude có thể tự chọn. <span class="badge"><strong>phải gõ</strong></span>: chỉ chạy khi bạn gõ.</p>
<table>
<tr><td><strong>Skill</strong></td><td></td></tr>
{skill_rows}
<tr><td><strong>Subagent</strong></td><td></td></tr>
{agent_rows}
</table>
</details>
<details><summary>Những gì tự chạy</summary>
<ul>
<li><strong>Quy tắc:</strong> đầu phiên canon nạp quy tắc, kit và các bài học đã lưu.</li>
<li><strong>Kiểm tra code (React, .NET, Flutter):</strong> khi Claude làm xong, script soát module vừa sửa và bắt Claude sửa lỗi.</li>
<li><strong>Bảo vệ:</strong> chặn đọc file bí mật (<code>.env</code>, khóa…). Hỏi bạn trước khi push, deploy, ghi database, hoặc chạy lệnh có thể làm mất code. Đây không phải rào chắn tuyệt đối.</li>
<li><strong>Bài học:</strong> khi bạn sửa lỗi đúng cho mọi dự án, canon nhớ lại trên máy này.</li>
</ul>
</details>
<details><summary>Kit, đổi máy</summary>
<ul>
<li>Cấu trúc dự án đổi nhiều, hoặc thấy <code>kit may be stale</code>: chạy lại <code>/canon:setup onboard</code>.</li>
<li>Đổi máy: <code>/canon:setup kit export</code> ở máy cũ, <code>/canon:setup kit import &lt;file&gt;</code> ở máy mới. File này có tên dự án, <strong>đừng đăng công khai</strong>.</li>
<li>Xem, xóa bài học: <code>/canon:setup kit lessons</code>, <code>/canon:setup kit forget &lt;số&gt;</code>.</li>
</ul>
</details>
<details><summary>Stack được hỗ trợ</summary>
<p><strong>React:</strong> đầy đủ (module mẫu, sinh code, kit, kiểm tra). <strong>.NET:</strong> đầy đủ (module mẫu kèm export/import/duyệt, sinh code, kit, kiểm tra). <strong>Flutter (GetX):</strong> đầy đủ (module mẫu danh sách/chi tiết/form, sinh code, kit, kiểm tra). <strong>Android:</strong> mới có quy tắc chung và bảo vệ.</p>
</details>
<details><summary>Cập nhật thủ công, gỡ cài đặt</summary>
<p>Cập nhật:</p>
<pre><code>claude plugin marketplace update canon
claude plugin update canon@canon</code></pre>
<p>Gỡ (<strong>xóa luôn kit và bài học trên máy</strong>, không đụng repo):</p>
<pre><code>claude plugin uninstall canon@canon
claude plugin marketplace remove canon</code></pre>
</details>
<details id="changelog"><summary>Changelog</summary>
{changelog}
</details>
<p class="note">Người phát triển canon: xem <a href="https://github.com/quocvan1999/canon/blob/main/README.md">README.md</a>.</p>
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
