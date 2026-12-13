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
    "feature": "làm màn hình, module hoặc API mới theo chuẩn của stack, đưa kế hoạch file và chờ duyệt",
    "review": "review thay đổi chưa commit so với chuẩn của stack (chỉ đọc)",
    "onboard": "quét repo, tạo hoặc cập nhật kit (xem trước rồi mới lưu)",
    "kit": "xem, xuất, nhập kit và bài học trên máy; xóa một bài học",
    "debug-systematically": "tìm nguyên nhân gốc cho lỗi, test fail hoặc bản sửa chưa hiệu quả",
    "safe-git-commit": "stage và commit chỉ các file của việc đang làm, thông điệp gọn",
    "feedback": "tạo khối góp ý đã làm sạch; bạn đồng ý thì gửi thành GitHub Issue",
    "usage": "xem token và chi phí ước tính theo model và phiên, chỉ đọc log trên máy (thêm --all cho mọi dự án, --days N)",
    "guide": "tóm tắt canon và các lệnh ngay trong chat, kèm liên kết trang này",
}
AGENT_VI = {
    "builder": "viết một module đã duyệt kế hoạch theo module chuẩn (Sonnet); dùng khi phiên chính chạy model mạnh hơn",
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
        rows.append("<tr><td><code>%s%s</code> %s</td><td>%s</td></tr>" % (prefix, E(name), badge(MANUAL if manual else AUTO), E(text)))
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
h4 {{ margin:1.2rem 0 .4rem; font-size:1rem; }}
.badge {{ display:inline-block; font-size:.75em; padding:0 6px; border:1px solid var(--line); border-radius:10px; color:var(--muted); white-space:nowrap; }}
.badge.auto {{ border-color:var(--accent); color:var(--accent); }}
</style>
</head>
<body>
<main>
<h1>canon</h1>
<p class="sub">Plugin Claude Code: agent chép module chuẩn và viết ít code nhất. Phiên bản {version}.</p>
<nav><a href="#install">1. Cài plugin</a><a href="#autoupdate">2. Bật tự cập nhật</a><a href="#kit">3. Tạo kit</a><a href="#daily">4. Dùng hằng ngày</a><a href="#feedback">5. Gửi góp ý</a><a href="#system">6. Hệ thống tự chạy</a><a href="#uninstall">7. Gỡ cài đặt</a><a href="#changelog">Changelog</a></nav>

<h2 id="install">1. Cài plugin</h2>
<p>Yêu cầu: đã cài <strong>Claude Code</strong> và <code>python3</code> (các hook của canon chạy bằng Python).</p>
<p><strong>Trong Terminal</strong> (một lệnh):</p>
<pre><code>claude plugin marketplace add quocvan1999/canon &amp;&amp; claude plugin install canon@canon</code></pre>
<p><strong>Hoặc bên trong phiên Claude Code</strong> (gõ vào ô chat):</p>
<pre><code>/plugin marketplace add quocvan1999/canon
/plugin install canon@canon</code></pre>
<p>Lệnh thứ hai mở trang chi tiết của plugin; bấm cài ở đó.</p>
<p><strong>Kiểm tra đã cài:</strong> trong Claude Code gõ <code>/plugin</code>, mở tab <strong>Installed</strong>: có <code>canon</code> và trạng thái bật. Sau đó mở một phiên mới trong dự án; dòng đầu ngữ cảnh bắt đầu bằng <code>canon {version} | stacks: …</code>.</p>

<h2 id="autoupdate">2. Bật tự cập nhật</h2>
<ol>
<li>Trong phiên Claude Code gõ <code>/plugin</code>.</li>
<li>Mở tab <strong>Marketplaces</strong>.</li>
<li>Chọn <code>canon</code> để mở menu.</li>
<li>Bật <strong>auto-update</strong>.</li>
</ol>
<p>Khi có bản mới, Claude Code lấy bản đó sau khi một phiên bắt đầu và áp dụng từ lần khởi động sau. Bản mới chỉ được áp dụng khi <strong>version đổi</strong>: người duy trì đổi số version khi phát hành, nên thay đổi không đổi version sẽ không tới máy bạn.</p>
<p><strong>Xem version hiện tại:</strong> dòng <code>canon &lt;version&gt; | …</code> ở đầu ngữ cảnh mỗi phiên, hoặc tab <strong>Installed</strong> trong <code>/plugin</code>. Cập nhật thủ công: trong Terminal chạy <code>claude plugin marketplace update canon</code> rồi <code>claude plugin update canon@canon</code>, sau đó khởi động lại Claude Code.</p>

<h2 id="kit">3. Tạo kit cho dự án</h2>
<p>Kit cho canon biết dự án của bạn ánh xạ vào module chuẩn của stack thế nào: file thật cho từng thành phần dùng chung, nơi đăng ký, lệnh kiểm tra/build, và các chỗ dự án khác chuẩn (không được chép). Một lệnh cho mọi stack:</p>
<pre><code>/canon:onboard</code></pre>
<ol>
<li>Mở repo trong Claude Code, gõ <code>/canon:onboard</code> (khi repo chưa có kit, canon cũng tự đề nghị). Repo nhiều app hoặc nhiều stack: cho biết phần cần onboard.</li>
<li>Claude quét repo (chỉ đọc) và hiện <strong>bản xem trước</strong>: bảng ánh xạ, file đăng ký, lệnh, chỗ khác chuẩn.</li>
<li>Duyệt thì Claude mới <strong>lưu</strong> kit. Lệnh chạy lại được: cùng repo thì cập nhật đúng kit cũ, không tạo trùng.</li>
</ol>
<p><strong>Kit nằm ở đâu:</strong> thư mục dữ liệu riêng của plugin, <code>~/.claude/plugins/data/&lt;plugin&gt;/kits/&lt;stack&gt;/&lt;repo&gt;/</code> (3 file <code>rules.md</code>, <code>deviations.md</code>, <code>meta.json</code>, thêm <code>scaffold.json</code> khi repo lệch chuẩn), <strong>không ghi vào repo</strong>. Kit được giữ khi cập nhật plugin và <strong>bị xoá khi gỡ plugin</strong>. Từ phiên sau, kit tự được nạp khi git remote hoặc tên thư mục khớp.</p>
<p><strong><code>scaffold.json</code></strong> (web) cho công cụ sinh module biết repo khác mẫu ở đâu: thư mục chứa module, đường dẫn và tên export của từng thành phần dùng chung, chữ giao diện. Nhờ đó module mới sinh ra đã đúng import của repo. <code>/canon:onboard</code> đề xuất file này trong bản xem trước.</p>
<p><strong>Khi nào chạy lại:</strong> khi cấu trúc repo đổi nhiều (đổi file dùng chung, nơi đăng ký, lệnh build). Sửa nhỏ không cần. Đầu phiên, nếu một đường dẫn file ghi trong kit không còn, canon báo <code>kit may be stale</code> và đề nghị chạy lại.</p>
<h3 id="move">Đổi máy</h3>
<ol>
<li>Máy cũ: gõ <code>/canon:kit export</code>. Được một file <code>canon-export-&lt;ngày&gt;.json</code> ở thư mục home, chứa kit và bài học.</li>
<li>Chép file sang máy mới (file có tên và đường dẫn dự án: <strong>đừng đăng công khai</strong>).</li>
<li>Máy mới: cài canon, gõ <code>/canon:kit import &lt;đường dẫn file&gt;</code>. Kit đã có mà khác nội dung thì được giữ nguyên, trừ khi bạn yêu cầu ghi đè. Chỉ nhập file do chính bạn xuất.</li>
</ol>
<p><strong>Biết kit đã được nạp:</strong> xem dòng đầu ngữ cảnh đầu phiên, ví dụ <code>canon {version} | stacks: web | kit: web/&lt;repo&gt;</code>. Nếu thấy <code>kit: none</code> thì chưa có kit, hoặc git remote và tên thư mục không khớp.</p>
<h3>Tình trạng theo stack</h3>
<table>
<tr><td>Web (React)</td><td><strong>Sẵn sàng</strong>: module chuẩn, công cụ sinh module, kit, script kiểm tra. Nhận diện khi <code>package.json</code> có <code>react-dom</code></td></tr>
<tr><td>Backend (.NET)</td><td>Chưa có chuẩn: chỉ dùng quy tắc chung và hook bảo vệ</td></tr>
<tr><td>Flutter</td><td>Chưa có chuẩn: chỉ dùng quy tắc chung và hook bảo vệ</td></tr>
<tr><td>Android</td><td>Chưa có chuẩn: chỉ dùng quy tắc chung và hook bảo vệ</td></tr>
</table>
<p class="note">Kit không chứa bí mật, giá trị môi trường, địa chỉ máy chủ thật hay đoạn code chép từ dự án.</p>

<h2 id="daily">4. Dùng hằng ngày</h2>
<p>Ba lệnh dùng cho mọi stack: <code>/canon:feature</code> để làm mới, <code>/canon:review</code> để review, <code>/canon:onboard</code> để tạo kit (mục 3). Tình trạng từng stack: xem bảng ở mục 3.</p>
<p><strong>Stack và quy tắc luôn được nhận diện và chèn đầu phiên</strong> (mục 6). Vì vậy khi bạn chỉ mô tả một tính năng, Claude <em>có thể</em> tự dùng skill feature của stack, nhưng <strong>không đảm bảo</strong>. Muốn chắc chắn, hãy gõ lệnh, ví dụ <code>/canon:feature &lt;yêu cầu&gt;</code>. Kể cả khi skill không được dùng, quy tắc đã chèn vẫn áp dụng.</p>

<p><strong>Chọn model:</strong> việc thường ngày dùng Sonnet; chuyển sang Opus bằng <code>/model</code> cho việc khó hoặc rủi ro.</p>
<table>
<tr><td><strong>Việc nhỏ</strong> (1-2 file)</td><td>Claude tự làm.</td></tr>
<tr><td><strong>Tính năng mới</strong></td><td>Trên Sonnet: tự làm. Trên Opus hoặc mạnh hơn: sau khi bạn duyệt kế hoạch, giao phần viết code cho <code>canon:builder</code> (rẻ hơn, nhưng chậm hơn).</td></tr>
<tr><td><strong>Việc rủi ro</strong> (SQL, phân quyền, migration, component dùng chung)</td><td>Thêm <code>canon:code-reviewer</code> (Opus) và <code>canon:security-reviewer</code>.</td></tr>
</table>
<p>Đây là quy tắc Claude được nhắc, không phải cơ chế bắt buộc: Claude có thể không làm đúng. Muốn chắc, hãy yêu cầu rõ trong câu.</p>

<h3>Web (React) — ví dụ đang dùng được</h3>
<h4>Làm màn hình mới: <code>/canon:feature &lt;yêu cầu&gt;</code> — <span class="badge auto"><strong>tự chạy</strong></span> (không đảm bảo: muốn chắc thì gõ lệnh)</h4>
<pre><code>/canon:feature trang danh sách sản phẩm: bộ lọc từ khoá, lọc trạng thái, hộp thoại thêm/sửa
Thêm màn hình quản lý danh mục theo module chuẩn</code></pre>
<p>Canon đọc quy tắc web và module chuẩn, đọc kit của repo (nếu có). Trước khi ghi file nó đưa <strong>kế hoạch file</strong> (cây file, mỗi file soi theo file mẫu nào, field và endpoint thật, nơi đăng ký quyền/menu/route) và <strong>chờ bạn duyệt</strong>. Sau đó nó viết theo đúng thứ tự mẫu, chạy lệnh lint/build của repo rồi báo kết quả thật; kiểm tra module chuẩn chạy tự động khi Claude kết thúc (mục 6). Gặp thứ module chuẩn không có mẫu (xoá, trạng thái rỗng, test…) thì nó dừng hỏi.</p>
<p><strong>Màn hình danh sách CRUD mới</strong> được sinh bằng công cụ: Claude mô tả module (tên, các trường, quyền) và script tạo khoảng 20 file theo đúng mẫu; Claude chỉ đăng ký và viết phần nghiệp vụ riêng. Trên bộ bài thử, chi phí giảm khoảng một nửa và nhanh hơn khoảng ba lần so với viết tay; dự án thật nhiều nghiệp vụ sẽ tiết kiệm ít hơn. Công cụ hỗ trợ trường chữ, đoạn văn, số nguyên, tiền, ngày, đúng/sai và cờ đang hoạt động; chưa có dropdown lấy từ API, xoá hay xem chi tiết. Nên chạy lệnh format của repo sau khi sinh.</p>
<h4>Review thay đổi: <code>/canon:review</code> — <span class="badge"><strong>phải gõ</strong></span></h4>
<pre><code>/canon:review</code></pre>
<p>Chỉ đọc. Nó xét <strong>thay đổi chưa commit</strong> (staged + unstaged so với <code>HEAD</code>, cộng file chưa theo dõi), không xét commit cũ. Nó so cấu trúc với module chuẩn hoặc module tương tự, chạy script kiểm tra module chuẩn ở bước cuối, rồi báo theo mức <strong>Blocker / Should fix / Nit</strong> dạng <code>file:line — quy tắc — cách sửa</code>, kèm kết luận một dòng. Nếu kit có lệnh typecheck/lint, nó chạy thêm và báo kết quả thật.</p>

<h3>Tất cả lệnh và subagent</h3>
<p><span class="badge auto"><strong>tự chạy</strong></span>: Claude có thể tự chọn dùng khi phù hợp. <span class="badge"><strong>phải gõ</strong></span>: chỉ chạy khi bạn gõ lệnh. Cách gọi subagent: nói rõ trong câu, ví dụ "dùng <code>canon:code-reviewer</code> kiểm tra lại".</p>
<table>
<tr><td><strong>Skill</strong></td><td></td></tr>
{skill_rows}
<tr><td><strong>Subagent</strong></td><td></td></tr>
{agent_rows}
</table>

<h3>Lệnh dùng chung (mọi stack)</h3>
<ul>
<li><code>/canon:debug-systematically</code> — <span class="badge auto"><strong>tự chạy</strong></span>: Claude tự dùng khi có lỗi, test fail, hoặc bản sửa trước không hiệu quả; quy trình tìm nguyên nhân gốc rồi sửa nhỏ nhất. Muốn ép dùng, gõ <code>/canon:debug-systematically</code>.</li>
<li><code>/canon:safe-git-commit</code> — <span class="badge"><strong>phải gõ</strong></span>: chỉ chạy khi bạn gõ. Nó chỉ commit các file thuộc việc đang làm, với thông điệp gọn, và không push, và không dùng <code>--no-verify</code> trừ khi bạn đồng ý. Canon không tự commit nếu bạn không yêu cầu.</li>
<li><code>/canon:guide</code> — <span class="badge"><strong>phải gõ</strong></span>: tóm tắt các lệnh của canon ngay trong chat, kèm liên kết tới trang này.</li>
</ul>

<h2 id="feedback">5. Gửi góp ý — <code>/canon:feedback</code></h2>
<p>Khi agent làm sai, hoặc quy tắc chưa đúng, bạn sửa lại cho đúng rồi chạy <code>/canon:feedback</code>. Lệnh dùng được cho <strong>mọi stack và cho quy tắc chung</strong>. Nếu <strong>bỏ qua stack</strong>, canon lấy stack từ dòng đầu ngữ cảnh của phiên (hỏi thêm nếu vẫn chưa rõ).</p>
<pre><code>/canon:feedback &lt;stack&gt; &lt;mô tả ngắn điều đã sai&gt;</code></pre>
<table>
<tr><td>Web</td><td><code>/canon:feedback web bảng mới tự tính số thứ tự theo trang, phải là index + 1</code></td></tr>
<tr><td>Backend (.NET)</td><td><code>/canon:feedback be service trả lỗi nuốt exception thay vì để middleware xử lý</code></td></tr>
<tr><td>Flutter</td><td><code>/canon:feedback flutter màn hình mới gọi API thẳng trong widget</code></td></tr>
<tr><td>Android</td><td><code>/canon:feedback android tạo lớp mới thay vì dùng lớp nền có sẵn</code></td></tr>
<tr><td>Quy tắc chung</td><td><code>/canon:feedback core agent sửa thêm file ngoài danh sách đã duyệt</code></td></tr>
</table>
<p>Canon hỏi có được đọc diff của bản sửa của bạn không (chỉ lệnh git đọc). Kết quả là <strong>một khối markdown đã làm sạch</strong>: phiên bản canon, stack, agent đã làm gì sai, cách đúng, đề xuất sửa ở file nào và một ví dụ tối thiểu. Tên dự án, công ty, repo, đường dẫn, URL, bí mật và dữ liệu cá nhân đều bị loại. Bạn xem khối đó; <strong>chỉ khi bạn đồng ý</strong>, canon mới tạo GitHub Issue <strong>công khai</strong> trên repo canon bằng <code>gh</code> (cần cài và đăng nhập <code>gh</code>). Không có <code>gh</code> thì bạn tự sao chép.</p>

<h3>Bài học tự ghi trên máy</h3>
<p>Khi bạn sửa một lỗi mà quy tắc đó đúng cho cả dự án khác, Claude kết thúc câu trả lời bằng dòng <code>canon-lesson: …</code>; canon lưu lại (tối đa 20 dòng), báo cho bạn và nạp ở các phiên sau trên máy này. Xem bằng <code>/canon:kit lessons</code>, xóa bằng <code>/canon:kit forget &lt;số&gt;</code>. Claude không phải lúc nào cũng ghi dòng này; muốn chắc thì nói "ghi nhớ cho mọi dự án".</p>

<h2 id="system">6. Hệ thống tự chạy</h2>
<p>Không cần làm gì: những phần này tự chạy hoặc được Claude tự chọn.</p>
<ul>
<li><strong>Chèn quy tắc luôn bật:</strong> đầu mỗi phiên (và khi subagent <code>canon:*</code> bắt đầu) canon chèn bộ quy tắc chung gọn, quy tắc của stack nhận diện được (hiện: web) và kit của repo nếu có. File chi tiết chỉ được đọc khi việc đang làm cần đến. Repo Flutter, Android và .NET được báo "no rules yet"; backend Node và React Native không được nhận là web. Phiên chính còn được chèn quy tắc giao việc (mục 4) và bài học (mục 5).</li>
<li><strong>Subagent và skill tự chọn:</strong> 4 subagent (<code>canon:builder</code>, <code>canon:code-reviewer</code>, <code>canon:security-reviewer</code>, <code>canon:qa-tester</code>) và các skill có nhãn "tự chạy" ở bảng mục 4; danh sách đầy đủ ở đó.</li>
<li><strong>Kiểm tra tự động (web):</strong> khi Claude kết thúc lượt, canon chạy script kiểm tra trên các module chuẩn mà nó vừa sửa, chỉ tính dòng mới thêm. Có lỗi thì gửi lại cho Claude đúng một lần; module cũ viết theo kiểu khác được bỏ qua.</li>
<li><strong>Đọc file của canon không hỏi quyền:</strong> canon tự cho phép công cụ Read đọc file trong thư mục plugin và kit. Không cho phép gì khác.</li>
<li><strong>Hook bảo vệ:</strong> <strong>chặn</strong> đọc file bí mật (<code>.env*</code> trừ <code>.env.example/.sample/.template/.dist</code>, <code>local.properties</code>, <code>key.properties</code>, <code>id_rsa</code>, <code>id_ed25519</code>, <code>*.keystore</code>, <code>*.jks</code>, <code>*.p12</code>, <code>*.pfx</code>, <code>*.pem</code>, <code>*.key</code>). <strong>Hỏi bạn</strong> trước <strong>mọi <code>git push</code></strong>, lệnh publish/deploy (npm publish, docker push, kubectl apply, helm, terraform apply, vercel, firebase deploy, <code>gh pr merge</code>, xoá repo hoặc release bằng <code>gh</code>, <code>supabase db reset/push</code>, lệnh docker xoá volume…), lệnh ghi cơ sở dữ liệu (<code>psql</code>, <code>mysql</code>, <code>sqlcmd</code>, migration) và các lệnh có thể mất việc chưa commit: <code>git push --force</code>, <code>reset --hard</code>, <code>reset &lt;path&gt;</code>, <code>git clean</code>, <code>--no-verify</code>, <code>checkout</code>/<code>restore</code>/<code>stash</code> file, <code>switch --discard-changes</code>, <code>git show &lt;rev&gt;:&lt;file&gt; &gt; &lt;file&gt;</code>, <code>git branch -D</code>, và <code>rm -rf</code> ngoài <code>/tmp</code> và ngoài thư mục build (<code>dist</code>, <code>build</code>, <code>node_modules/.cache</code>). Hook chỉ nhận ra các dạng lệnh trên, không phải rào chắn tuyệt đối. Nếu hook lỗi, lệnh được cho chạy tiếp.</li>
</ul>
<h2 id="uninstall">7. Gỡ cài đặt</h2>
<p>Trong Terminal:</p>
<pre><code>claude plugin uninstall canon@canon
claude plugin marketplace remove canon</code></pre>
<p>Hoặc trong phiên Claude Code: <code>/plugin</code> → tab <strong>Installed</strong> → <code>canon</code> → gỡ cài đặt. Gỡ plugin sẽ <strong>xoá thư mục dữ liệu của plugin, gồm các kit dự án</strong>; repo của bạn không bị đụng tới. Gỡ marketplace sẽ gỡ luôn các plugin lấy từ marketplace đó.</p>

<h2 id="changelog">Changelog</h2>
{changelog}
<p class="note">Dành cho người phát triển canon: xem <a href="https://github.com/quocvan1999/canon/blob/main/README.md">README.md</a> trong repo.</p>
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
