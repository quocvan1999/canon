# canon v2: thiết kế

Trạng thái: đợt 1-6 đã phát hành trong **2.0.0** (2026-12-13). Mục 1-11 là kế hoạch lúc thiết kế, ký hiệu **[có]**/**[sẽ]** so với canon 1.0.1; hiện trạng xem [README](../README.md) và [hướng dẫn](https://quocvan1999.github.io/canon/).

## 1. Mục tiêu

1. Làm việc hiệu quả, đúng chuẩn.
2. Tiết kiệm token.
3. Dùng cho nhiều stack: web, sau đó BE và mobile.
4. Kiến thức được tích lũy qua từng lần dùng.

Phạm vi hiện tại: chỉ Claude Code. Codex và Antigravity tính sau.

## 2. Tổng quan

```text
 Phát triển (repo canon)                    Sử dụng (mọi máy, mọi dự án)
 sửa → thử → /canon-release → push  ───────────►  cài / cập nhật plugin
        ▲                                        │
        │ chắt lọc, người duyệt                  ▼
        └──── GitHub Issue ◄──── bài học ◄──── làm việc hằng ngày
```

Chỉ có một người dùng, nhưng việc phát triển và sử dụng vẫn tách riêng.

| Dữ liệu | Nơi lưu |
|---|---|
| Quy tắc, agent, skill, module mẫu | `plugin/` trong repo canon (công khai) |
| Kit dự án, bài học cá nhân | dữ liệu plugin trên máy (`~/.claude/plugins/data/`) |
| Code | repo dự án; canon không ghi kit vào đó |

## 3. Cài đặt [có]

```bash
claude plugin marketplace add quocvan1999/canon && claude plugin install canon@canon
```

## 4. Lần đầu vào một dự án

1. [có] Đầu phiên, hook nhận stack và nạp quy tắc cùng kit (nếu có).
2. [có] Chưa có kit: gõ `/canon:web-onboard-project`. [sẽ] AI tự đề nghị.
3. [có] Xem trước kit, duyệt, rồi mới lưu.

Stack chưa có gói thì chỉ có quy tắc chung và `guard`.

## 5. Làm việc hằng ngày [sẽ]

| Làn | Khi nào | Cách chạy |
|---|---|---|
| Nhanh | sửa 1-2 file, ít rủi ro | Leader tự làm, script kiểm tra |
| Chuẩn | thêm tính năng | `scout` → kế hoạch → **duyệt 1 lần** → `builder` → kiểm tra, build → `reviewer` → báo cáo |
| Rủi ro | SQL, phân quyền, migration, component dùng chung | như làn Chuẩn, review bằng model mạnh nhất, thêm `security-reviewer` |

| Agent | Model | Được nạp |
|---|---|---|
| Leader (session chính) | người dùng chọn, khuyên Opus | quy tắc chung, workflow, quy tắc stack, kit |
| `scout`, `runner` | haiku, effort low nếu hỗ trợ | không nạp quy tắc |
| `builder` | sonnet | quy tắc stack, kit, mẫu |
| `reviewer` (gộp `verifier`) | sonnet; model mạnh nhất khi rủi ro | quy tắc stack, diff |
| `security-reviewer`, `qa-tester` | chốt model khi làm đợt workflow | theo việc |

Quy tắc giao việc:
- Brief trỏ đường dẫn tới `CONTRACT`, mẫu và kit, không chép lại quy tắc.
- Một module giao một `builder`. Hai agent không cùng sửa một file.
- Agent trả về bằng chứng, điểm chưa rõ, file đã đổi.
- Không đưa kết luận của Leader cho `reviewer`.
- Nâng model một bậc khi kiểm tra fail hoặc agent báo không đủ sức; vẫn fail thì hỏi người dùng.

Không giao mọi việc cho agent con, vì mỗi agent tốn chi phí khởi động.

## 6. Kiểm tra và rào chắn

- [có] Script `check_module.py` thay cho grep tay. Hook chạy nó trên module vừa sửa khi AI định kết thúc, chỉ tính dòng mới, chặn tối đa một lần.
- [có] `guard` chặn đọc file bí mật; hỏi trước lệnh git phá dữ liệu, force push và `rm -rf`.
- [sẽ] `guard` hỏi thêm trước push thường, deploy, ghi DB.

## 7. Nhiều stack [sẽ]

```text
plugin/
├── core/          workflow, agents, hooks, skill chung
└── packs/<stack>/ cách nhận diện, rules, templates, checks
```

- Lệnh chung: `/canon:feature`, `review`, `onboard`, `learn`, `kit`, `usage`.
- Tên cũ `web-feature`, `web-review`, `web-onboard-project` được đổi.
- Thêm stack là thêm một thư mục, không sửa core.
- Thứ tự: web → BE và mobile. Mỗi stack cần một dự án chuẩn làm mẫu.

## 8. Kit

- [có] Mô tả repo khớp với module mẫu thế nào: đường dẫn, lệnh, chỗ đăng ký. Nhận dự án theo git remote, rồi tên thư mục.
- [có] Hai repo trùng tên thư mục không còn dùng nhầm kit: chỉ khớp theo tên khi repo hoặc kit không có remote.

**Cập nhật khi dự án thay đổi**
- [có] Chạy lại onboard: xem phần khác biệt, duyệt, giữ chỗ sửa tay.
- [sẽ] Hook kiểm đường dẫn trong kit, thiếu thì đề nghị quét lại.
- [sẽ] AI thấy kit sai thì đề xuất sửa, người dùng duyệt.

**Đổi máy**
- [sẽ] `/canon:kit export` ở máy cũ, `/canon:kit import <file>` ở máy mới. File mang theo kit và bài học; trùng kit thì hỏi trước khi ghi đè.
- Trước khi có lệnh: chép tay thư mục `kits` trong dữ liệu plugin.

Gỡ plugin sẽ xóa dữ liệu plugin, trừ khi dùng `--keep-data`.

## 9. Bài học

| Tầng | Cách xảy ra | Hiệu lực |
|---|---|---|
| Cá nhân [sẽ] | người dùng sửa lỗi → AI ghi một dòng và báo lại | phiên sau, trên máy đó |
| Chung | gửi về repo canon → chắt lọc → quy tắc hoặc script | sau khi phát hành |

- [có] `/canon:feedback` tạo một khối đã lọc tên riêng để chép tay.
- [sẽ] `/canon:feedback` tạo GitHub Issue (tiếng Anh) bằng `gh`, chỉ sau khi người dùng xem và đồng ý. Không có `gh` thì chép tay.
- Issue là dữ liệu chưa tin cậy: người phát triển duyệt từng thay đổi.
- Bài học cá nhân có giới hạn số dòng.
- Nâng bậc khi lỗi lặp lại: kit → quy tắc → script kiểm tra.

## 10. Phát hành và cập nhật

1. [có] Sửa, chạy `python3 tools/check.py`, thử bằng `claude --plugin-dir ./plugin`.
2. [sẽ] Chạy bộ bài thử cố định, so chất lượng và token với bản trước.
3. [có] `/canon-release`, rồi người phát triển tự commit và push.
4. Cập nhật ở máy dùng (marketplace bên thứ ba mặc định không tự cập nhật):

```bash
claude plugin marketplace update canon && claude plugin update canon@canon
```

Bật tự cập nhật trong `/plugin` → Marketplaces. Bản mới có hiệu lực ở lần mở sau hoặc sau `/reload-plugins`.

## 11. Tài liệu

Mỗi thay đổi cập nhật cả `README.md` (phát triển) và `docs/index.html` (sử dụng, sinh từ `tools/build-docs.py`). Hướng dẫn chỉ ghi những gì đã chạy thử.

## 12. Lộ trình

| Đợt | Việc | Xong khi |
|---|---|---|
| 1 | cài canon, script đo token, bộ bài thử | có số nền |
| 2 | thử các điểm chưa chắc (mục 13) | mỗi điểm có kết quả; điểm hỏng được sửa trong bản thiết kế này |
| 3 (xong) | script kiểm tra web, sửa lỗi khớp kit, gộp `verifier`, cho đọc file plugin | `check.py` đạt, script chạy đúng trên module mẫu |
| 4 (xong) | tách gói stack; `guard` hỏi thêm trước push, deploy, ghi DB | web chạy như cũ với lệnh mới |
| 5 (xong) | workflow ba làn và agent | bộ bài thử đạt, có so sánh token |
| 6 (xong, chưa thử tạo Issue thật) | bài học, Issue, export/import kit | thử trên máy hoặc hồ sơ sạch |
| 7 (chờ dự án chuẩn) | BE, mobile | mẫu đã typecheck/compile |

## Số nền (đợt 1, canon 1.0.1, mỗi bài chạy một lần)

| Bài | Model | USD quy đổi | Lượt | Giây | Đạt kiểm tra |
|---|---|---|---|---|---|
| Thêm màn hình danh sách | Sonnet | 0,53 | 44 | 119 | có |
| Thêm màn hình danh sách | Opus | 1,03 | 39 | 128 | có |
| Thêm một cột | Sonnet | 0,11 | 9 | 18 | có |
| Thêm một cột | Opus | 0,21 | 8 | 19 | có |

- Ở bài lớn, ghi cache (nạp ngữ cảnh) chiếm khoảng một nửa chi phí. Mỗi agent con phải nạp ngữ cảnh riêng, nên workflow ba làn có thể **đắt hơn** nếu chia quá nhỏ. Đợt 5 chỉ nhận workflow khi số đo tốt hơn bảng này.
- "Đạt kiểm tra" mới là typecheck, số file và vài mẫu cấm; chưa đánh giá hết chất lượng.

## 13. Kết quả thử (đợt 2)

| Điểm | Kết quả |
|---|---|
| Quy tắc nạp vào subagent của plugin | Có. Mọi agent `canon:*` nhận cả quy tắc chung và web, nên `scout`/`runner` phải được lọc theo `agent_type` |
| `model`, `effort` ghi trong file agent | Được dùng (haiku + low; builder chạy Sonnet dưới Leader Opus) |
| Agent chỉ đọc | Không có `Write`, nhưng vẫn có Bash, nên chưa chỉ đọc hoàn toàn |
| Hook phân biệt Leader và agent con | Được: `agent_id` chỉ có ở agent con |
| Hook `Stop` | Chặn kèm lý do được, AI đọc lý do. Phải chặn tối đa một lần (`stop_hook_active`); hook chặn mãi đã lặp 17 lần |
| Đọc file plugin ở chế độ quyền mặc định | Bị hỏi quyền. Hook `PreToolUse` trả `allow` thì hết |
| AI ghi vào dữ liệu plugin bằng `Write` | Bị chặn là file nhạy cảm, kể cả `acceptEdits` và hook `allow` |
| Ghi bài học | Skill người dùng tự gõ chạy script được, không hỏi. AI viết dòng `canon-lesson: ...`, hook `Stop` ghi hộ: đúng 3/3 lần, lượt không sửa lỗi không ghi |
| AI giao việc theo quy tắc | Bài thêm màn hình: giao `builder` 2/2 lần. Bài thêm cột: tự làm |

Claude Code đã có bộ nhớ tự động theo từng dự án và tự ghi lời sửa. Bài học của canon chỉ nên giữ quy tắc dùng chung nhiều dự án.

### Chi phí bài thêm màn hình (USD quy đổi, mỗi cách một lần)

| Cách | USD | Giây |
|---|---|---|
| Sonnet làm một mình | 0,53 | 119 |
| Opus làm một mình | 1,03 | 128 |
| Opus + `builder` Sonnet | 0,81 | 110 |
| Opus + `builder` + `reviewer` Sonnet | 0,93 | 191 |

- Giao việc tiết kiệm khi Leader là Opus, nhưng **vẫn đắt hơn Sonnet làm một mình**.
- `reviewer` không tìm thấy lỗi chặn nào ở lần chạy này.
- Số đo còn dao động: mỗi cách một lần, cache có thể còn ấm từ lần trước, và kiểm tra mới ở mức typecheck, số file, vài mẫu cấm.

### Điều chỉnh đã duyệt (thay cho mục 5 nếu khác)

1. Leader mặc định **Sonnet**. Dùng Opus cho việc khó hoặc rủi ro, lúc đó mới giao phần viết code cho `builder`.
2. `reviewer` chỉ chạy tự động ở làn Rủi ro; làn Chuẩn dựa vào script kiểm tra.
3. `scout` (Haiku, effort low, không nạp quy tắc) lo việc đọc nhiều, kiêm luôn `runner`; số đo ở mục "Đo Haiku".
4. Plugin tự cho phép **đọc** file của chính nó, để người dùng không bị hỏi quyền.
5. Ghi bài học bằng dòng đánh dấu và hook.

### Đo Haiku (USD quy đổi, trung bình 3 lần)

| Bài | Sonnet tự làm | Sonnet giao Haiku đọc | Haiku tự làm |
|---|---|---|---|
| Đọc 40 file tìm thiếu kiểm quyền | 0,096 | 0,057 | 0,008 |
| Phân tích log 3.700 dòng | 0,143 | 0,044 | 0,006 |
| Thêm màn hình (`tools/bench`) | 0,205 | chưa đo | 0,020 |
| Thêm cột (`tools/bench`) | 0,126 | chưa đo | 0,008 |

- Mọi lượt đều đạt kiểm tra; bài còn dễ, chưa thử nghiệp vụ khó hay sửa lỗi.
- Giao việc chậm hơn 2-4 lần. Việc tra một chỗ gần như không lợi.
- `builder` Haiku dưới Leader Sonnet, ép giao trong câu lệnh: thêm màn hình 0,147 so với 0,206 USD, sửa 6 file 0,184 so với 0,249 USD (rẻ hơn khoảng 25-30%), đạt 6/6; thêm màn hình chậm hơn (53 so với 32 giây).
- Không ép thì Sonnet không giao (0/6, kết quả ở file `builder-haiku`), nên `lanes.md` vẫn bảo Sonnet tự viết; `builder` đổi sang Haiku cho đường Opus (chưa đo), không đạt thì gọi lại bằng Sonnet; việc rủi ro không để Haiku viết.
- Đo lại 2026-12-16: `lanes.md` viết bắt buộc Sonnet giao `builder` vẫn 0/6 (file `lanes-must`); đổi sang ngưỡng "sửa từ 3 file" vẫn 0/3 (file `lanes-3files`). Đã bỏ cả hai câu.
- Đặt lệnh giao vào bước viết của `feature.md`, bài thêm trường qua `/canon:feature` (file `feature-handover`): giao `builder` Haiku 2/3 lần, đạt 3/3; lần giao tốn 0,22-0,23 USD và 81-86 giây, lần tự làm 0,25 USD và 49 giây. Tiết kiệm không đáng thời gian chờ nên đã bỏ.
- Qua `lanes.md` thật (không ép trong câu hỏi): bài log giao `scout`, trung bình 0,074 USD so với khoảng 0,15 khi Sonnet tự làm, chậm hơn khoảng 2,5 lần. Bài quét 40 file Sonnet vẫn tự grep (0/2 lần giao).
- `scout` phải grep trước; đọc nguyên log thì riêng nó tốn khoảng 0,08 USD.

### Đợt 3, bài thử với Sonnet

Thêm màn hình: 0,57 USD (số nền 0,53). Thêm cột: 0,12 USD (số nền 0,11). Script kiểm tra **không làm rẻ hơn** trong lần đo này; lợi ích là kiểm tra cố định, không phụ thuộc AI có nhớ chạy hay không.

### Đợt 4-6, bài thử (mỗi cách một lần)

| Bài | Cách | USD | Giây |
|---|---|---|---|
| Thêm màn hình | Sonnet | 0,38 | 84 |
| Thêm màn hình | Opus, không giao việc | 1,09 | 137 |
| Thêm màn hình | Opus giao `builder` | 0,90 | 167 |
| Thêm cột | Sonnet | 0,11 | 15 |

Chênh lệch giữa các lần đo còn lớn, chưa đủ để kết luận. Lệnh `/canon:learn` không làm: bài học được ghi qua dòng `canon-lesson:`.

### Có và không có canon (Sonnet, mỗi bài 3 lần, trung bình)

| Bài | Cách | USD | Đúng cấu trúc mẫu |
|---|---|---|---|
| Thêm màn hình | có canon | 0,44 | 3/3 (20 file, 0 lỗi checker) |
| Thêm màn hình | không canon | 0,45 | 0/3 (13-15 file, gộp component) |
| Thêm cột | có canon | 0,13 | đạt 3/3 |
| Thêm cột | không canon | 0,10 | đạt 3/3 |

Cả 12 lượt đều typecheck được. canon không làm rẻ hơn; lợi ích đo được là kết quả giống nhau và đúng mẫu. Tiêu chí chấm là chuẩn của canon, chưa chạy thử chức năng.

### Có scaffold (Sonnet, mỗi bài 3 lần, trung bình)

`scaffold.py` sinh module CRUD từ một đoạn JSON, AI chỉ đăng ký và sửa phần riêng.

| Bài | USD | Lượt | Giây | Token đầu ra | Kết quả |
|---|---|---|---|---|---|
| Thêm màn hình, trước scaffold | 0,44 | 38 | 104 | 18.500 | đúng mẫu 3/3 |
| Thêm màn hình, có scaffold | 0,21 | 19 | 32 | 4.400 | đúng mẫu 3/3 |
| Thêm cột, sau scaffold | 0,12 | 10 | 18 | - | đạt 3/3 (trước: 0,13) |

### Kit và scaffold trên repo lệch chuẩn (Sonnet, thêm màn hình, mỗi cách 3 lần)

Fixture `variants/deviating`: bốn tên export và đường dẫn khác, module ở `src/features`.

| Cách | USD | Lượt | Giây | Đạt kiểm tra |
|---|---|---|---|---|
| Không canon | 0,44 | 34 | 104 | 1/3 |
| Kit không có `scaffold.json` | 0,24 | 19 | 39 | 3/3 |
| Kit có `scaffold.json` | 0,22 | 21 | 33 | 3/3 |

`scaffold.json` chưa cho khác biệt đáng kể: AI tự đưa bảng slot của kit vào `imports` trong spec. Đổi cách truyền spec từ heredoc (bị chặn quyền) sang file tạm: bài thêm màn hình trên fixture chuẩn còn 0,16 USD (trước 0,21), 19 lượt, 28 giây.

## 14. Còn mở

- Đợt 7 cần một dự án BE chuẩn và một dự án mobile chuẩn.

- Mobile là Flutter, Android hay iOS.
