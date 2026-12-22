<img src="docs/logo.svg" alt="canon" width="96">

# canon — tài liệu cho người phát triển

Plugin Claude Code về chuẩn code: agent chép module chuẩn và viết ít code nhất. File này hướng dẫn cách phát triển, kiểm tra và phát hành canon.

**Hướng dẫn cho người dùng (tiếng Việt):** https://quocvan1999.github.io/canon/
**Cài cho người dùng:** `claude plugin marketplace add quocvan1999/canon && claude plugin install canon@canon`

Nguyên tắc cho mọi thay đổi: an toàn để công khai (không tên công ty, khách hàng, dự án, repo, module hay entity; không đường dẫn, URL hay bí mật thật; ví dụ dùng tên chung như `products`), gọn (câu ngắn nhất mà vẫn đúng, không lặp), tiếng Anh ở mọi nơi trừ tài liệu tiếng Việt được phép (`README.md`, `docs/design.md`, `docs/index.html`). Người duy trì tự làm mọi thao tác git.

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
├── .claude/skills/canon-release/           /canon-release: phát hành (chỉ chạy khi gõ)
├── README.md                         tài liệu này (cho người phát triển)
├── CLAUDE.md                         bản đồ cho agent phát triển canon
├── CHANGELOG.md                      lịch sử phiên bản của plugin
├── LICENSE                           MIT
├── docs/design.md                    thiết kế, lộ trình và số đo
├── docs/index.html                   hướng dẫn người dùng (GitHub Pages), SINH TỰ ĐỘNG
├── tools/
│   ├── bench/                        bộ bài thử: fixture, variants/, tasks.json, run.py, results/
│   ├── build-docs.py                 sinh docs/index.html
│   ├── check.py                      quét: JSON, đường dẫn manifest, version, giới hạn kích thước, secret, tiếng Việt, denylist
│   └── release.py                    bump version, CHANGELOG, dựng lại docs, chạy kiểm tra, in lệnh git
└── plugin/
    ├── .claude-plugin/plugin.json    manifest: version, danh sách skills/agents, hooks
    ├── core/
    │   ├── rules/core.md             LUÔN BẬT; core-detail.md = phần còn lại; lanes.md = giao việc (chỉ phiên chính); ui-test.md = test giao diện web
    │   ├── hooks/                    hooks.json, session-start, guard, allow-own-read, module-check, review-gate (chặn báo xong khi file rủi ro chưa được review), verify, lesson, panel.tsx (+ test)
    │   ├── agents/                   builder, scout, code-reviewer, security-reviewer, qa-tester
    │   └── skills/                   feature (+ assistant.md), check (review.md, test.md, debug.md, api.md, mobile.md) tự chạy;
    │                                 commit, setup (onboard.md, kit.md, kit.py), report (usage.md, feedback.md, usage.py, effect.py),
    │                                 codex (+ codex.py: chạy Codex nền, sổ job, hạn mức), guide, panel (phải gõ)
    └── packs/<stack>/                pack.json (cách nhận diện); web, be, flutter có rules.md, rules-detail.md,
                                      feature.md, review.md, onboard.md, kit-format.md, templates/standard-module/
```

- **Luôn bật** = được `session-start` chèn đầu phiên: `core.md`, `lanes.md` (chỉ phiên chính), `packs/<stack>/rules.md` của stack phát hiện được, kit của repo và bài học. `*-detail.md` chỉ được liệt kê đường dẫn và đọc khi cần.
- Dữ liệu trên máy (`${CLAUDE_PLUGIN_DATA}`): `kits/<stack>/<repo>/` (`rules.md`, `deviations.md`, `meta.json`, `scaffold.json` nếu cần), `lessons.md`, `docs-dir` (thư mục lưu tài liệu làm việc, đặt bằng `/canon:setup kit docs <đường dẫn>`, tắt bằng `docs off`), `touched/` (file đã sửa trong phiên). Kit khớp theo git remote; theo tên thư mục chỉ khi repo hoặc kit không có remote. Chỉ `kit.py` và hook ghi vào đây (công cụ Write bị Claude Code chặn).

## 3. Nhận và xử lý góp ý

Người dùng chạy `/canon:report feedback` và gửi lại một khối như sau:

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
   - rule luôn bật (`core.md`, `packs/<stack>/rules.md`) chỉ khi nó ngăn một lỗi hay gặp và tốn kém;
   - không thì `*-detail.md`;
   - rule của module mẫu: `CONTRACT.md` / `BLOCKLIST.md` (luật máy kiểm được thì thêm vào `check_module.py`);
   - lỗi quy trình: skill hoặc agent; lỗi của hook: script hook.
2. Tìm toàn bộ `plugin/` xem đã có cùng rule chưa. Sửa dòng có sẵn, không thêm câu thứ hai nói cùng một điều. Nếu file luôn bật sẽ phình ra thì rút gọn chỗ khác.
3. Nếu code mẫu sai: sửa mẫu và typecheck lại (mục 5).
4. Viết lại cho chung chung (bỏ tên dự án, đường dẫn), chạy `python3 tools/check.py`, ghi một gạch đầu dòng vào `CHANGELOG.md` khi phát hành.

## 4. Sửa rule và skill

**Giới hạn `tools/check.py` bắt buộc** (vượt là `PROBLEM`):

| Kiểm tra | Giới hạn |
| --- | --- |
| `core.md` + `rules.md` của từng stack | ≤ 3.500 ký tự (mục tiêu ~3.000) |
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
- Hiện tự chạy: `feature`, `check`. Phải gõ: `commit`, `setup`, `report`, `codex`, `guide`, `panel`. Mỗi skill gộp nhiều chế độ (`check review|test|debug`, `setup onboard|kit|codex`, `report usage|feedback`); skill chỉ đọc file của chế độ được gọi.
- Đổi nhãn này thì cập nhật bảng trong guide (`tools/build-docs.py`) và `plugin/core/skills/guide/SKILL.md`.

**Bẫy thường gặp**
- Sửa `docs/index.html` bằng tay: sẽ bị ghi đè; sửa `tools/build-docs.py`.
- Lặp rule ở nhiều file làm ngữ cảnh phình và dễ mâu thuẫn.
- Viết tiếng Việt trong file plugin: `check.py` chỉ cho tiếng Việt ở `README.md`, `docs/index.html`, `tools/build-docs.py`, `LICENSE` và hai manifest (tên tác giả).

## 5. Module mẫu

`plugin/packs/web/templates/standard-module/`:
- `CURRENT`: chứa số phiên bản đang dùng. Skill, hook và bench đọc file này.
- `versions/<v>/`:
  - `src/modules/products/`: module mẫu thật, đã typecheck (25 file).
  - `README.md`: có gì trong template, thứ tự đọc, tên placeholder.
  - `CONTRACT.md`: ngân sách kích thước, rule code, ghi chú từng lớp, thứ tự file, việc chưa có mẫu.
  - `BLOCKLIST.md`: điều review chặn.
  - `check_module.py`: script kiểm tra module; hook `core/hooks/module-check` chạy nó khi Claude kết thúc. Script khai báo `EXTENSIONS`, `module_of(path)`, `findings(dir)`, `notes(dir)` để hook dùng được cho mọi stack.
  - `SLOTS.md`: từng import dùng chung và hành vi module dựa vào; kit của repo ánh xạ slot sang file thật.
  - `CHANGELOG.md`: lịch sử của template.
  - `registration/`: snippet đăng ký quyền, menu, route.
  - `scaffold.py`: sinh module CRUD từ một đoạn JSON. File không phụ thuộc trường dữ liệu được chép và đổi tên từ mẫu; `types`, `schemas`, `columns`, form… do script viết theo dáng mẫu. `--config` nhận `scaffold.json` của kit (thư mục module, đường dẫn và tên import, chữ giao diện). **Sửa module mẫu thì phải xem lại script này.**

**Tạo phiên bản mới** khi hành vi hoặc code mẫu đổi:
1. Chép `versions/<CURRENT>/` sang `versions/<mới>/`.
2. Sửa, thêm mục vào `CHANGELOG.md` bên trong phiên bản đó.
3. Đổi `CURRENT` sang số mới.
4. Giữ **3 phiên bản mới nhất**; xoá bản cũ hơn. Không file nào ngoài `CURRENT` và chính template được ghi cứng số phiên bản.
5. Typecheck lại mẫu web: dựng project nháp ngoài repo gồm mẫu, stub cho các slot và các gói ở `SLOTS.md` § 1; mẫu phải qua `tsc --strict` và `check_module.py` trên mẫu phải ra 0 lỗi. `tools/bench/run.py --setup-only` typecheck luôn mã do `scaffold.py` sinh ra.

Mẫu Flutter: project nháp tên `app` ngoài repo, stub cho các slot ở `SLOTS.md`; `flutter analyze` không có error/warning trên mẫu và mã do `scaffold.py` sinh ra, `check_module.py` ra 0 lỗi.

## 6. Dựng stack mới (android)

Bắt đầu từ dự án chuẩn mà người duy trì chỉ định (chỉ đọc; bỏ qua `.env*`, keystore, secret). Chọn một module mẫu hoàn chỉnh và các file đăng ký của nó. Thêm vào `plugin/packs/<stack>/` theo mẫu `web/`, **không cần sửa core hay `plugin.json`**:

- **Rule:** `rules.md` gọn (~1.700 ký tự) và `rules-detail.md`.
- **Template:** `templates/standard-module/versions/1.0.0/` + `CURRENT`: module mẫu đã typecheck/compile, `CONTRACT.md`, `BLOCKLIST.md`, `SLOTS.md`, `README.md`, `CHANGELOG.md`, `registration/`, `check_module.py`.
- **Lệnh:** `feature.md`, `review.md`, `onboard.md`, `kit-format.md`. Các skill chung `feature`, `check review`, `setup onboard` đọc các file này.
- **Nhận diện:** `pack.json` (`detect`: mẫu tên file, quét tối đa 2 cấp; `contains`: regex file đó phải khớp, không bắt buộc; `hides`: stack bị che, ví dụ flutter che android).

Checklist:
- [ ] Rule gọn + chi tiết, không lặp; ngân sách luôn bật vẫn đạt.
- [ ] Module mẫu đã typecheck/compile; có script kiểm tra.
- [ ] Đủ `feature.md`, `review.md`, `onboard.md`, `kit-format.md`, `pack.json`.
- [ ] Tên đã chung chung; `python3 tools/check.py` 0 problem.
- [ ] Guide người dùng và `plugin/core/skills/guide/SKILL.md` cập nhật tình trạng stack.

## 7. Kiểm tra

```bash
python3 tools/check.py                 # phải "0 problem(s)"
claude plugin validate --strict plugin # khi đã cài Claude Code
claude plugin validate --strict .      # kiểm tra cả marketplace
python3 tools/build-docs.py            # sinh lại docs/index.html
```

Đã kiểm trên Claude Code thật (chạy lại khi đổi hook hoặc agent; thử bằng `--plugin-dir ./plugin`):
- `SubagentStart` khớp `^canon:`: subagent nhận quy tắc (trừ `canon:scout`, `session-start` bỏ qua theo `agent_type`).
- Agent có `disallowedTools` không có Write/Edit, nhưng vẫn chạy được Bash, nên chưa chỉ đọc hoàn toàn.
- Hook `Stop` chặn được; phải thoát khi `stop_hook_active`, nếu không sẽ lặp.
- Công cụ Read đọc file plugin bị hỏi quyền nếu không có hook `allow-own-read`.
- Ghi vào dữ liệu plugin bằng Write bị chặn; script hoặc hook ghi được.
- Claude có thể tự chọn `feature` khi được yêu cầu thêm màn hình (Opus chọn; Sonnet lần đo gần nhất làm thẳng theo quy tắc đã chèn).
- Quy tắc giao việc ở `lanes.md` phải viết dứt khoát thì `builder` mới được dùng; bench `tasks-parallel.json` đo đúng việc này (leader Sonnet + builder Haiku rẻ hơn tự viết khoảng 45%).
- Dòng `canon-lesson:` được ghi và được nhớ ở phiên sau.
- `onboard` lưu kit bằng `kit.py`; ở chế độ quyền mặc định có thể bị hỏi quyền cho lệnh Bash.

Đã chạy thử thật trên repo nháp: `/canon:setup onboard` tự tạo đúng `scaffold.json`; `/canon:check review` bắt được lỗi cài sẵn (lệnh typecheck gộp vẫn bị hỏi quyền).

Chưa kiểm:
- [ ] `/canon:report feedback` tạo Issue thật bằng `gh`.
- [ ] `guard` phần hỏi trước push, deploy, ghi DB mới thử bằng JSON đưa vào hook.
- [ ] Auto-update trên máy đã cài.
- [ ] `scaffold.py` và `scaffold.json` chưa thử trên dự án thật; chưa kiểm Prettier.

## 8. Bộ bài thử

`tools/bench/run.py` chạy các việc cố định trong `tasks.json` trên bản sao của một app nhỏ (`fixture/` + module mẫu `CURRENT`), dùng plugin trong `./plugin`, rồi ghi chi phí, token, số lượt và kết quả kiểm tra vào `tools/bench/results/`. Dùng để so trước và sau khi sửa canon. Lần chạy đầu cần mạng để `npm install`; **mỗi lần chạy có gọi model và tốn token thật**.

```bash
python3 tools/bench/run.py --workdir <thư mục ngoài repo> --setup-only                    # chỉ dựng và typecheck, không gọi model
python3 tools/bench/run.py --workdir <thư mục ngoài repo> --model sonnet --label <tên>    # chạy thật
```

Tuỳ chọn:
- `--repeat N`: mỗi bài chạy N lần. `--task <id>`: chỉ chạy một bài.
- `--no-plugin`: chạy không có canon, làm số đối chứng.
- `--variant deviating`: đổi fixture thành repo lệch chuẩn (tên export, đường dẫn, thư mục module) kèm kit ở `variants/deviating/`. Thêm `--no-scaffold-config` để bỏ `scaffold.json` khỏi kit. Khi chạy có plugin, kit được chép tạm vào `~/.claude/plugins/data/canon-inline/` rồi xoá.

So sánh các file kết quả cùng model. Một lần chạy mỗi bài còn dao động; chạy vài lần trước khi kết luận.


## 9. Codex (lane tùy chọn)
- Mặc định canon làm như cũ. Chỉ khi yêu cầu có `/codex` thì `lanes.md` (mục Codex lane) cho phép giao việc cho Codex.
- `plugin/core/skills/codex/codex.py` (stdlib): `status` (cài đặt, đăng nhập qua `codex login status`, hạn mức đọc từ `~/.codex/sessions/*/*/*/rollout-*.jsonl`), `start` (chạy `codex exec --json` nền, prompt qua file, thêm giới hạn canon, ghi `<task>/codex/jobs.json` và `${CLAUDE_PLUGIN_DATA}/codex-jobs.jsonl`), `wait`, `jobs`, `report` (đọc bởi `/canon:report usage`). Thoát mã 3 = Codex chưa sẵn sàng, canon quay về builder.
- Đã thử thật: prompt qua stdin, `-C`, `-s workspace-write|read-only`, `-o`, `--json` (thread id, token ở `turn.completed`), `resume` (không có `-s`/`-C`, dùng `-c sandbox_mode=...` và chạy ở thư mục repo). Mỗi lượt Codex tốn ~65-140k token vào (phần lớn cache), tính vào gói Codex.
- Panel: không có code riêng; `wait` chạy nền với mô tả `Codex <job>` thì panel liệt kê như tác vụ nền.
- Test UI: Chrome không khởi động được trong sandbox của `codex exec` (đã thử, `browserType.launch ... closed`), nên Codex chỉ VIẾT `cases.js`; canon chạy `core/skills/check/ui-runner.js` (playwright-core + Chrome có sẵn, cài bằng `/canon:setup ui` vào `${CLAUDE_PLUGIN_DATA}/ui-test`) và giữ ảnh chụp, text, lỗi console. Đã thử trên trang tĩnh (Codex viết 4 case 26 giây, runner chạy 4/4); chưa thử với app có đăng nhập SSO thật: cách lấy phiên (`--storage`) dựa vào localStorage/sessionStorage, không dùng được nếu app chỉ giữ phiên trong cookie httpOnly. Cờ `--no-git` cho thư mục không phải git (Codex từ chối chạy ngoài repo tin cậy).
- `/canon:check test ... /codex`: runner API (assistant: `packs/be/assistant/test/ask.py`) và Codex chấm; case UI theo mục trên.
- Đo bằng `tools/bench` (`--codex`, task `two-modules`, 1 mẫu mỗi bên): Claude 0,95 USD không dùng `/codex`; 1,18 / 1,05 / 0,80 khi dùng (lần 1 Codex không được dùng, lần 3 sau khi bắt leader không đọc sibling). Chưa kết luận tiết kiệm; chi phí Claude chủ yếu là leader đọc file và reviewer.
- `review-gate`: hook Stop đọc transcript, nếu file rủi ro (tên có sql, migration, permission, auth, role, policy, jwt, middleware, security) bị sửa mà chưa có `canon:code-reviewer` (và `security-reviewer` cho auth, SQL) thì chặn báo xong một lần.

## 10. Phát hành

**Khi nào bump:** mọi thay đổi dưới `plugin/` cần bump, nếu không người dùng có thể không nhận bản mới. Chỉ đổi tài liệu (README, docs, tools) thì không bump.

Trong phiên Claude Code ở repo, chạy `/canon-release` (skill `.claude/skills/canon-release/`, gọi `tools/release.py`). Chạy thử trước, rồi chạy thật:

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
