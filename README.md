# canon — tài liệu cho người phát triển

Plugin Claude Code về chuẩn code: agent chép module chuẩn và viết ít code nhất. File này hướng dẫn cách phát triển, kiểm tra và phát hành canon.

**Hướng dẫn cho người dùng (tiếng Việt):** https://quocvan1999.github.io/canon/
**Cài cho người dùng:** `claude plugin marketplace add quocvan1999/canon && claude plugin install canon@canon`

Nguyên tắc cho mọi thay đổi: an toàn để công khai (không tên công ty, khách hàng, dự án, repo, module hay entity; không đường dẫn, URL hay bí mật thật; ví dụ dùng tên chung như `products`), gọn (câu ngắn nhất mà vẫn đúng, không lặp), tiếng Anh ở mọi nơi trừ tài liệu tiếng Việt được phép (`README.md`, `docs/index.html`). Người duy trì tự làm mọi thao tác git.

## 1. Chuẩn bị môi trường

1. Clone repo:
   ```bash
   git clone https://github.com/quocvan1999/canon.git
   cd canon
   ```
2. Cài **Claude Code** (cần cho lệnh `claude plugin validate` và để thử plugin). Các công cụ trong `tools/` chỉ cần `python3`.
3. Tạo denylist tên cấm **ngoài repo**: `~/.canon-denylist` (hoặc đặt biến `CANON_DENYLIST` trỏ tới file khác). Mỗi dòng một từ, chữ thường; dòng bắt đầu bằng `#` bị bỏ qua. `tools/check.py` báo "denylist word #N: file:dòng" nhưng không in ra từ đó. Chưa có file này thì `check.py` cảnh báo và bỏ qua phần quét tên.
4. Thử plugin từ bản làm việc, không cần push. Hai cách theo tài liệu chính thức ([Create plugins](https://code.claude.com/docs/en/plugins/create.md), [Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)):
   - **Nạp cho một phiên** (chỉ phiên khởi động với cờ này):
     ```bash
     claude --plugin-dir ./plugin
     ```
     Nếu bản `canon` đã cài từ marketplace cùng tên, bản nạp bằng `--plugin-dir` sẽ thay nó trong phiên đó.
   - **Cài từ thư mục repo như một marketplace** (gốc marketplace là thư mục chứa `.claude-plugin/marketplace.json`):
     ```bash
     claude plugin marketplace add ./
     claude plugin install canon@canon
     ```
     Sau khi sửa file, làm mới marketplace và cập nhật plugin, rồi khởi động lại Claude Code:
     ```bash
     claude plugin marketplace update canon
     claude plugin update canon@canon
     ```

## 2. Cấu trúc repo

Chỉ `plugin/` được gửi tới người dùng (marketplace trỏ `source: ./plugin`). Phần còn lại chỉ phục vụ phát triển.

```text
canon/
├── .claude-plugin/marketplace.json   marketplace "canon", plugin ở ./plugin, có version
├── .claude/skills/release/           /release: phát hành (chỉ chạy khi gõ)
├── README.md                         tài liệu này (cho người phát triển)
├── CLAUDE.md                         bản đồ cho agent phát triển canon
├── CHANGELOG.md                      lịch sử phiên bản của plugin
├── LICENSE                           MIT
├── docs/index.html                   hướng dẫn người dùng (GitHub Pages), SINH TỰ ĐỘNG
├── tools/
│   ├── build-docs.py                 sinh docs/index.html
│   ├── check.py                      quét: JSON, đường dẫn manifest, version, giới hạn kích thước, secret, tiếng Việt, denylist
│   └── release.py                    bump version, CHANGELOG, dựng lại docs, chạy kiểm tra, in lệnh git
└── plugin/
    ├── .claude-plugin/plugin.json    manifest: version, danh sách skills/agents, hooks
    ├── core/
    │   ├── rules/core.md             LUÔN BẬT; core-detail.md = phần còn lại, đọc khi cần
    │   ├── hooks/                    hooks.json, session-start (chèn rule + kit), guard (file bí mật, git/rm nguy hiểm)
    │   ├── agents/                   code-reviewer, verifier, security-reviewer, qa-tester
    │   └── skills/                   feedback, guide (phải gõ), debug-systematically (tự chạy), safe-git-commit (phải gõ)
    ├── web/
    │   ├── rules/web.md              LUÔN BẬT khi phát hiện web; web-detail.md = phần còn lại, đọc khi cần
    │   ├── skills/                   web-feature (tự chạy), web-review, web-onboard-project (phải gõ; + kit-format.md)
    │   └── templates/standard-module/  CURRENT + versions/<v>/ (module mẫu products)
    └── be/ flutter/ android/         chỉ có README "chưa build"
```

- **Luôn bật** = được `session-start` chèn vào ngữ cảnh đầu phiên: `core/rules/core.md`, rule gọn của stack phát hiện được (`<stack>/rules/<stack>.md`) và kit của repo nếu có. File chi tiết (`*-detail.md`) chỉ được liệt kê đường dẫn trong header và đọc khi việc đang làm cần đến.
- Kit của repo nằm ở `${CLAUDE_PLUGIN_DATA}/kits/<stack>/<repo>/` (`rules.md`, `deviations.md`, `meta.json`), khớp theo git remote rồi tên thư mục. Định dạng: `plugin/web/skills/web-onboard-project/kit-format.md`.

## 3. Nhận và xử lý góp ý

Người dùng chạy `/canon:feedback` và gửi lại một khối như sau:

```markdown
canon feedback
- canon: <version>
- stack: <stack>
- agent did: <một dòng>
- correct: <một dòng>
- suggested change: <file hoặc vùng của canon> — <một dòng>   (bỏ khi chưa rõ)
- example:
  ```
  <đoạn mẫu hoặc lệnh chung tối thiểu: sai, rồi đúng>
  ```
```

Xử lý khối này (theo `CLAUDE.md`):
1. Tìm **đúng một chỗ** để sửa:
   - rule luôn bật (`core.md`, `<stack>.md`) chỉ khi nó ngăn một lỗi hay gặp và tốn kém;
   - không thì `*-detail.md`;
   - rule của module mẫu: `CONTRACT.md` / `BLOCKLIST.md` (kèm lệnh grep khi được);
   - lỗi quy trình: skill hoặc agent; lỗi của hook: script hook.
2. Tìm toàn bộ `plugin/` xem đã có cùng rule chưa. Sửa dòng có sẵn, không thêm câu thứ hai nói cùng một điều. Nếu file luôn bật sẽ phình ra thì rút gọn chỗ khác.
3. Nếu code mẫu sai: sửa mẫu và typecheck lại (mục 5).
4. Viết lại cho chung chung (bỏ tên dự án, đường dẫn), chạy `python3 tools/check.py`, ghi một gạch đầu dòng vào `CHANGELOG.md` khi phát hành.

## 4. Sửa rule và skill

**Giới hạn `tools/check.py` bắt buộc** (vượt là `PROBLEM`):

| Kiểm tra | Giới hạn |
| --- | --- |
| `core.md` + `web.md` (rule luôn bật) | ≤ 3.500 ký tự (mục tiêu ~3.000) |
| Mô tả skill (`description`) | ≤ 260 ký tự |
| `SKILL.md` | ≤ 200 dòng |

Ngoài ra Claude Code giới hạn `additionalContext` của hook ở 10.000 ký tự; hook dùng ngân sách 9.500 (`CAP` trong `session-start`). Vượt ngân sách thì file đó chỉ được liệt kê đường dẫn.

**Viết tiết kiệm token**
- Mô tả skill ngắn vì nạp mỗi lượt. Rule luôn bật chỉ giữ điều cốt lõi: chỉ dẫn chính, bố cục, vài rule quan trọng nhất, danh sách cấm.
- **Progressive disclosure:** chi tiết theo chủ đề nằm trong `*-detail.md`, đọc khi cần. Không lặp cùng một ý giữa file gọn và file chi tiết.
- Skill trỏ tới template qua `CURRENT`, không ghi cứng số phiên bản.

**Skill tự chạy và phải gõ**
- Có `disable-model-invocation: true` trong frontmatter = **phải gõ** (chỉ chạy khi người dùng gõ lệnh).
- Không có dòng đó = **tự chạy** (Claude có thể tự chọn).
- Hiện tự chạy: `web-feature`, `debug-systematically`. Phải gõ: `web-review`, `web-onboard-project`, `feedback`, `guide`, `safe-git-commit`.
- Đổi nhãn này thì cập nhật bảng trong guide (`tools/build-docs.py`) và `plugin/core/skills/guide/SKILL.md`.

**Bẫy thường gặp**
- Sửa `docs/index.html` bằng tay: sẽ bị ghi đè; sửa `tools/build-docs.py`.
- Lặp rule ở nhiều file làm ngữ cảnh phình và dễ mâu thuẫn.
- Viết tiếng Việt trong file plugin: `check.py` chỉ cho tiếng Việt ở `README.md`, `docs/index.html`, `tools/build-docs.py`, `LICENSE` và hai manifest (tên tác giả).

## 5. Module mẫu

`plugin/web/templates/standard-module/`:
- `CURRENT`: chứa số phiên bản đang dùng (hiện `1.1.1`). Skill và hook đọc file này.
- `versions/<v>/`:
  - `src/modules/products/`: module mẫu thật, đã typecheck (25 file).
  - `README.md`: có gì trong template, thứ tự đọc, tên placeholder.
  - `CONTRACT.md`: ngân sách kích thước, rule code, ghi chú từng lớp, thứ tự file, việc chưa có mẫu.
  - `BLOCKLIST.md`: điều review chặn và lệnh grep kiểm tra.
  - `SLOTS.md`: từng import dùng chung và hành vi module dựa vào; kit của repo ánh xạ slot sang file thật.
  - `CHANGELOG.md`: lịch sử của template.
  - `registration/`: snippet đăng ký quyền, menu, route.

**Tạo phiên bản mới** khi hành vi hoặc code mẫu đổi:
1. Chép `versions/<CURRENT>/` sang `versions/<mới>/`.
2. Sửa, thêm mục vào `CHANGELOG.md` bên trong phiên bản đó.
3. Đổi `CURRENT` sang số mới.
4. Giữ **3 phiên bản mới nhất**; xoá bản cũ hơn. Không file nào ngoài `CURRENT` và chính template được ghi cứng số phiên bản.
5. Typecheck lại mẫu web: dựng project nháp ngoài repo gồm mẫu, stub cho các slot và các gói ở `SLOTS.md` § 1; mẫu phải qua `tsc --strict` và các grep `BLOCKLIST.md` § 2 phải sạch.

## 6. Dựng stack mới (be / flutter / android)

Bắt đầu từ dự án chuẩn mà người duy trì chỉ định (chỉ đọc; bỏ qua `.env*`, keystore, secret). Chọn một module mẫu hoàn chỉnh và các file đăng ký của nó. Tạo `plugin/<stack>/` theo mẫu `web/`:

- **Rule:** `rules/<stack>.md` gọn (~1.700 ký tự: chỉ dẫn chính, bố cục, vài rule quan trọng nhất, danh sách cấm) và `rules/<stack>-detail.md` (phần còn lại, theo chủ đề, không lặp).
- **Template:** `templates/standard-module/versions/1.0.0/` + `CURRENT`: module mẫu (tên chung, ít code nhất, đã typecheck/compile), `CONTRACT.md`, `BLOCKLIST.md`, `SLOTS.md`, `README.md`, `CHANGELOG.md`, `registration/`.
- **Skill:** `<stack>-feature` (tự chạy), `<stack>-review` (phải gõ; chỉ diff chưa commit, chỉ lệnh git đọc), `<stack>-onboard-project` (phải gõ; + `kit-format.md`). Mô phỏng các skill web; mỗi `SKILL.md` dưới 200 dòng, mô tả dưới ~200 ký tự, có bước cuối bắt buộc chạy kiểm tra BLOCKLIST.
- **Nhận diện stack:** `detect_stacks()` trong `plugin/core/hooks/session-start` (quét tối đa 2 cấp: `package.json` → web, `*.csproj` → be, `pubspec.yaml` → flutter, `build.gradle`/`build.gradle.kts`/`AndroidManifest.xml` → android; repo flutter bỏ nhãn android). Stack chưa có `rules/<stack>.md` được báo "no rules yet".
- **Đăng ký:** thêm `./<stack>/skills/` vào `skills` của `plugin/.claude-plugin/plugin.json`; thay README placeholder của stack; cập nhật bản đồ trong `CLAUDE.md`.

Checklist:
- [ ] Rule gọn + chi tiết, không lặp; ngân sách luôn bật vẫn đạt.
- [ ] Module mẫu đã typecheck/compile; `BLOCKLIST.md` có lệnh grep.
- [ ] 3 skill đúng nhãn tự chạy/phải gõ.
- [ ] `plugin.json` đã liệt kê thư mục skill mới.
- [ ] Tên đã chung chung; `python3 tools/check.py` 0 problem.
- [ ] Guide người dùng và `plugin/core/skills/guide/SKILL.md` cập nhật tình trạng stack.

## 7. Kiểm tra

```bash
python3 tools/check.py                 # phải "0 problem(s)"
claude plugin validate --strict plugin # khi đã cài Claude Code
claude plugin validate --strict .      # kiểm tra cả marketplace
python3 tools/build-docs.py            # sinh lại docs/index.html
```

Chỉ kiểm được trên Claude Code thật (thử bằng `--plugin-dir ./plugin`):
- [ ] Matcher `^canon:` của `SubagentStart` có khớp tên agent dạng plugin không.
- [ ] `disallowedTools` của các agent chỉ đọc (code-reviewer, verifier, security-reviewer) có chặn đúng Write/Edit không.
- [ ] `/canon:web-review` chạy grep mà không hỏi quyền (`allowed-tools`).
- [ ] Claude có tự chọn `web-feature` khi người dùng chỉ mô tả tính năng không.
- [ ] Auto-update chỉ áp dụng khi version đổi.

## 8. Phát hành

**Khi nào bump:** mọi thay đổi dưới `plugin/` cần bump, nếu không người dùng có thể không nhận bản mới. Chỉ đổi tài liệu (README, docs, tools) thì không bump.

Trong phiên Claude Code ở repo, chạy `/release` (skill `.claude/skills/release/`, gọi `tools/release.py`). Chạy thử trước, rồi chạy thật:

```bash
python3 tools/release.py --bump patch --notes "<thay đổi 1>" --notes "<thay đổi 2>" --dry-run
python3 tools/release.py --bump patch --notes "<thay đổi 1>" --notes "<thay đổi 2>"
```

`--bump` nhận `patch`, `minor` hoặc `major`. Lệnh thật đổi `version` ở `plugin/.claude-plugin/plugin.json` và entry plugin trong `.claude-plugin/marketplace.json`, thêm mục `CHANGELOG.md`, **dựng lại `docs/index.html`**, chạy `check.py` và `claude plugin validate --strict` (nếu có), rồi in lệnh git.

Người duy trì tự chạy git:
```bash
git add -A
git commit -m "release <version>"
git push
git tag v<version> && git push --tags   # tuỳ chọn
```

## License

MIT. Xem [LICENSE](LICENSE).
