# CLAUDE.md — Hướng Dẫn Cho Claude Trong Workspace Này

Đây là **kho research app** của team, không phải thư mục chứa một app. Mỗi app khảo sát nằm ở `apps/<app-name>/`; những gì rút ra được từ chúng nằm ở `knowledge/`.

## Năm rule bắt buộc đọc trước khi làm bất cứ việc gì

1. **[`.claude/rules/research-workflow.md`](.claude/rules/research-workflow.md)** — **trình tự**: 7 bước, cấu trúc thư mục một app, quy ước đặt tên, checkpoint.
2. **[`.claude/rules/evidence-standard.md`](.claude/rules/evidence-standard.md)** — **cách tìm ra sự thật**: thang bằng chứng Tầng A/B/C, luật không bịa.
3. **[`.claude/rules/knowledge-base.md`](.claude/rules/knowledge-base.md)** — **cách tích luỹ**: đọc gì trước khi hỏi, ghi gì sau khi xong.
4. **[`.claude/rules/spec-standard.md`](.claude/rules/spec-standard.md)** — **cách trình bày** spec 4 view `apps/<app>/index.html` + `README.md` (khi đụng tới spec).
5. **[`.claude/rules/html-to-figma.md`](.claude/rules/html-to-figma.md)** — **chuẩn file xuất sang Figma** (khi designer cần artboard trong Figma).

## Skill

Bộ skill nằm ở `.claude/skills/`, tự kích hoạt:

| Skill | Kích hoạt khi |
| :--- | :--- |
| `apk-research` ← **cửa trước** | PO quăng file APK, hoặc nói "research app này" |
| `apk-fetch` | chỉ có link Play Store / package, chưa có file APK |
| `apk-evidence` | cần trích bằng chứng từ bản build |
| `remote-config` | cần giá trị cấu hình production đang chạy thật |
| `runtime-probe` | cần API thật / cấu hình billing / logic ẩn — soi động trên máy root (Frida) |
| `app-survey` | PO sắp cầm máy dùng app, hoặc vừa có ghi chép thô |
| `research-brief` | cần gom thành brief 8 mục |
| `brief-audit` | trước khi lưu / giao brief |
| `spec-build` | spec **RESEARCH** app mẫu (capture emulator đủ màn), xuất `.xlsx` / `.pptx` |
| `guide` | người mới / hỏi "dùng plugin thế nào", "làm gì tiếp" |
| `clone-spec` | spec **CLONE** app mình từ app mẫu — UI từ Figma + prototype |
| `spec-check` | trước khi giao / commit / publish một spec 4 view |
| `ui-redesign` | PO muốn thiết kế UI/UX mới cho app đã research — Claude Design trước, rồi 1 file HTML |
| `html-to-figma` | đưa artboard spec sang Figma, hoặc một lần nhập trước bị lỗi ảnh / lệch bố cục |
| `research-memory` | đầu phiên (đọc) và cuối app (ghi) |

PO chỉ cần nhớ **một** lệnh: `/research-apps:apk-research` (cài qua plugin) hoặc `/apk-research` (skill nằm sẵn trong workspace).

## Luật quan trọng nhất

> **Không bịa.** Mọi con số, tên màn, tên tính năng, tên thư viện phải truy ngược được về một artifact cụ thể trong bản build, hoặc một dòng ghi chép khảo sát. Không truy ngược được thì gắn nhãn `CẦN XÁC MINH` kèm đủ 3 phần: *cái gì chưa biết · vì sao không đọc được · ai cần trả lời*.

Chưa có bản build trong tay → **hỏi nguồn trước khi viết**, đừng viết theo trí nhớ về dòng app đó.

## Hai bước hay bị bỏ nhất

**Bước 0 — nạp trí nhớ.** Đọc `knowledge/po-profile.md` + `knowledge/feedback-log.md` + `INDEX.md` **trước khi hỏi PO câu nào**. Hỏi lại thứ PO đã trả lời một lần rồi là lỗi.

**Bước 6 — ghi nhớ.** Xong app thì cập nhật `knowledge/` và `INDEX.md`. Bỏ bước này thì app thứ 10 vẫn tốn công y như app thứ nhất.

## Quy ước ngôn ngữ

- **Tên thư mục, tên file, tên feature, màn hình, khoá cấu hình, endpoint: tiếng Anh** (kebab-case cho file; giữ nguyên như build cho tên kỹ thuật).
- **Nội dung, mô tả, quy tắc nghiệp vụ, ghi chú: tiếng Việt.**

## Cấu trúc

```
.claude/rules/     5 rule Claude phải đọc trước khi làm việc
knowledge/         kho tích luỹ — càng dùng càng dày
   po-profile.md       bên mình là ai, user là ai, PO ưu tiên gì
   feedback-log.md     PO sửa lưng ở đâu → luật cho lần sau
   decisions.md        đã chốt học gì / bỏ gì, kèm lý do
   glossary.md         quy ước đặt tên, nhãn nguồn, mã định danh
   patterns/           mẫu thấy ở ≥2 app
   categories/         đặc thù từng thể loại app
apps/<app-name>/   một app = một thư mục (research + spec index.html/README.md) — KHÔNG push lên git
assets/            spec-theme.css · spec-export.js (⬇ Xuất) · spec-prototype.js (▶ Demo)
index.html         portal viết tay liệt kê mọi spec
server/ server.py   server nội bộ cổng 8899 + file 1-click (chia sẻ spec trong LAN)
comparisons/       so sánh chéo nhiều app — KHÔNG push lên git
templates/         khuôn thư mục app mới
INDEX.md           danh mục mọi app đã research
docs/              GETTING-STARTED · PLUGIN
```

**`apps/` và `comparisons/` nằm trong `.gitignore`** — dữ liệu research (APK bên thứ ba, ad-unit ID, token runtime, screenshot đối thủ) chỉ ở local. Chia sẻ spec bằng server nội bộ hoặc `server/build_hosting_zip.bat`, không qua git.

## Kiểm tra trước khi giao một app

```bash
A=apps/<app-name>
test -s $A/02-evidence/evidence-pack.md && echo "evidence: ok"
test -s $A/04-brief/research-brief.md   && echo "brief: ok"
grep -c 'CẦN XÁC MINH' $A/04-brief/research-brief.md   # phải > 0
grep -n '<app-name>' INDEX.md                          # đã vào INDEX chưa
python .claude/skills/apk-research/tools/bin/speccheck.py $A   # nếu có spec 4 view
```

Xem portal: `preview_start` cấu hình `portal` (cổng 8899). `AGENTS.md` / `GEMINI.md` chỉ là cửa trỏ về các rule này cho agent khác — sửa rule ở `.claude/rules/`, không sửa ở đó.

`CẦN XÁC MINH` đếm ra 0 nghĩa là chưa soi kỹ, không phải đã xong.
