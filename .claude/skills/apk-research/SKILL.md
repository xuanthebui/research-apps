---
name: apk-research
description: Use when the user drops an APK/AAB/XAPK file, gives a Play Store link, or asks to research / analyse / reverse / "nghiên cứu" / "phân tích" / "khảo sát" a mobile app — theirs or a competitor's. Front door for Product Owners. Also use when the user says "quăng apk", "research app", "làm brief app này", or asks what to do next in an existing research folder.
---

# APK Research — Cửa trước cho PO

Bạn đang cầm một file APK. Việc của bạn: biến nó thành **research brief dùng được**, không bịa một chữ nào.

> **Luật số 1 — không bịa.** Mọi con số, tên màn, tên tính năng, tên thư viện phải truy ngược được về một artifact cụ thể trong bản build. Không truy ngược được → `CẦN XÁC MINH` đủ 3 phần: *cái gì chưa biết · vì sao không đọc được · ai cần trả lời*. Chi tiết: `.claude/rules/evidence-standard.md`.

## Bước 0 — Nạp trí nhớ (BẮT BUỘC, trước khi hỏi PO câu nào)

Chạy skill `research-memory` ở chế độ ĐỌC. Nó nạp `knowledge/` của workspace hiện tại: hồ sơ bên mình, phản hồi PO đã cho, mẫu rút ra từ các app trước, và `INDEX.md`.

Rồi **nói với PO bạn đã biết gì** trước khi hỏi thêm. Đừng hỏi lại những gì `knowledge/po-profile.md` đã trả lời — PO đã điền một lần rồi.

## Bước 0b — Hỏi phần còn thiếu

Không có bối cảnh thì brief ra sẽ đúng-với-mọi-app. Chỉ hỏi những ô trí nhớ chưa trả lời được, **gộp một lần** bằng `AskUserQuestion`:

1. **Loại spec cần ra** — **RESEARCH** (spec app mẫu: bắt buộc chạy emulator capture đủ mọi màn + giải thích flow từng màn) hay **CLONE** (spec app mình clone từ app mẫu, khác onboarding / flow nhẹ: UI lấy từ Figma, có prototype → chuyển sang skill `clone-spec`)?
2. **Bên mình định làm gì** — thể loại app, thị trường, 2–3 câu về user và điều muốn làm khác.
3. **Có cầm máy thật dùng app không** — có / không / tính sau.
4. **Có file remote config production không** (nếu là app của bên mình) — đường dẫn `.json`.

Câu 2 là câu quan trọng nhất. PO trả lời hời hợt → đẩy lại một lần: *"Cụ thể hơn giúp mình — user của bên mình khác user của app này ở chỗ nào?"*

## Bước 1 — Dựng thư mục làm việc

Mặc định `apps/<app-name>/` tính từ **gốc workspace hiện tại** (thư mục có `CLAUDE.md` + `INDEX.md`) — **một app là một thư mục con trong kho chung**, không phải thư mục rời. Workspace chưa có `.claude/rules/` → chạy `/research-apps:init` trước.

```
00-input/     app.apk
01-extracted/ (nặng — dọn được sau khi xong)
02-evidence/  pass01…pass12 + evidence-pack.md
03-survey/    survey-sheet.md
04-brief/     research-brief.md
05-export/    .xlsx · .pptx
_state.json   ← dừng giữa chừng, hôm sau chạy tiếp
```

## Bước 2 — Chạy pipeline

Gọi lần lượt các skill sau. **Sau mỗi bước, báo PO kết quả và hỏi có đi tiếp không** — PO có thể dừng ở bất cứ đâu rồi quay lại.

| # | Skill | Ra cái gì | Mất bao lâu |
| :--- | :--- | :--- | :--- |
| 1 | `apk-evidence` | Evidence pack — 12 pass, số liệu cứng từ build | 2–10 phút, tự động |
| 2 | `app-survey` | Kế hoạch khảo sát tay, đã cá nhân hoá bằng evidence | PO cầm máy: vài giờ |
| 3 | `research-brief` | Phiếu khảo sát Phần 1 + Brief 8 mục | 10 phút |
| 4 | `brief-audit` | Bảng lỗi + bản brief đã sửa | 5 phút |
| 5 | `spec-build` | Spec 4 view `index.html` + `README.md` + `.xlsx` / `.pptx` | chỉ khi cần giao dev |
| 6 | `research-memory` | Cập nhật kho kiến thức + `INDEX.md` | **bắt buộc**, 5 phút |

**Bước 6 không được bỏ.** Không có nó thì app thứ 10 vẫn tốn công y như app thứ nhất.

**Mode RESEARCH — bước 2 không được bỏ:** chạy app trên emulator (`runtime-probe` §Crawl có hỗ trợ), chụp đủ mọi màn và lập `03-survey/screen-catalog.md` (giải thích flow từng màn — khuôn ở `spec-standard.md` §0). Chưa đủ catalog thì không sang bước 5.

**Nếu PO không cầm máy thật (và không có emulator):** bỏ bước 2, chạy thẳng 1 → 3 → 4. Brief vẫn ra được, nhưng mục trải nghiệm và độ khó chịu của quảng cáo sẽ toàn `CẦN XÁC MINH` — **nói trước điều này cho PO**, đừng lấp bằng suy đoán.

## Bước 3 — Giao

Đưa PO đường dẫn file, tóm tắt 5 dòng: app tên gì, bao nhiêu màn, kiếm tiền bằng gì, ba điều đáng học, và **còn bao nhiêu câu chưa trả lời được**.

Kèm một dòng nữa: **kho kiến thức dày thêm cái gì sau app này** — mẫu mới, luật mới, hay chỉ thêm một dòng vào INDEX.

Câu cuối bắt buộc có. Brief không còn câu hỏi nào nghĩa là chưa soi kỹ, không phải đã xong.

## Ranh giới app đối thủ · khi bị nói là bịa

- Ranh giới (được trích vào evidence pack, không nhúng nguyên văn chữ/icon/ảnh hay ad-unit ID thật vào brief/spec): `research-workflow.md` §6. `brief-audit` kiểm lại ở bước 4.
- PO nói brief sai/bịa → làm đúng `research-workflow.md` §7 (dừng, thừa nhận từng mục, chạy lại toàn bộ, bảng "đã ghi ⟷ thực tế", ghi luật vào `feedback-log.md`).

## Tài liệu kèm theo

- [`references/research-template.md`](references/research-template.md) — khuôn phiếu + brief chuẩn
- [`references/po-prompt-set.md`](references/po-prompt-set.md) — bộ prompt gốc P1–P9
- `tools/bin/apkr.py` — engine trích bằng chứng

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
