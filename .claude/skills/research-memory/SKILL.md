---
name: research-memory
description: Use to read or update the accumulated app-research knowledge base in knowledge/ of this workspace — PO profile, feedback log of PO corrections, cross-app patterns, per-category notes, decisions, and the INDEX of researched apps. Use at the START of any research session (before asking the PO anything) and at the END of an app. Also use when the PO corrects you, when a mechanism shows up in a second app, or when asked what the team already knows about a category or competitor.
---

# Research Memory — làm workspace thông minh dần lên

App thứ 10 phải nhanh và sâu hơn app thứ nhất. Luật đầy đủ (bảng file, năm chỗ ghi, năm luật ghi nhớ, so sánh chéo): **`.claude/rules/knowledge-base.md`** — đọc nó, skill này chỉ là cách chạy.

## Chế độ 1 — ĐỌC (đầu mỗi phiên, trước câu hỏi đầu tiên)

Đọc `knowledge/po-profile.md` · `knowledge/feedback-log.md` · `knowledge/decisions.md` · `INDEX.md`; rồi `knowledge/patterns/*.md` và `knowledge/categories/<loại>.md` liên quan.

Rồi **nói với PO bạn đã biết gì**, chỉ hỏi phần còn thiếu:

> *"Đã đọc hồ sơ: bên mình làm app học gấp giấy cho thị trường VN, user chịu quảng cáo kém. Đã research 3 app cùng loại, rút ra mẫu paywall-sau-lần-thử-đầu. Lần trước bạn nhắc đừng ước lượng số màn. Mình chỉ cần hỏi một câu: app lần này là đối thủ trực tiếp hay tham khảo chéo thể loại?"*

Hỏi lại thứ `po-profile.md` đã trả lời là lỗi. Mỗi dòng `feedback-log.md` là một luật phải theo.

## Chế độ 2 — GHI (cuối mỗi app, sau `brief-audit`)

Cập nhật năm chỗ theo `knowledge-base.md` §2: `INDEX.md` · `feedback-log.md` · `patterns/` · `categories/` · `po-profile.md` (**hỏi PO trước khi sửa file này**).

- `feedback-log.md`: ghi **luật**, không ghi sự việc — "PO bảo sai số màn" ✗ → "Số màn lấy từ pass 4; không nhận diện được quy ước thì `CẦN XÁC MINH`, không ước lượng" ✓.
- `patterns/<pattern-name>.md`: chỉ tạo khi cơ chế xuất hiện ở **app thứ hai**. Chép khuôn `knowledge/patterns/_template.md`; ô **"Với user của mình"** bắt buộc.
- Dòng cũ sai → sửa và ghi rõ đã sửa, không để hai dòng mâu thuẫn.

## Chế độ 3 — SO SÁNH CHÉO

PO hỏi *"mấy app này khác nhau chỗ nào"* → `comparisons/<chủ-đề>-comparison.md`, một cột một app. Chỉ dùng số trong evidence pack từng app; thiếu ô → `CẦN XÁC MINH`, không lấy app này suy ra app kia.

## Báo khi xong

Một dòng cho PO: **kho dày thêm cái gì** — mẫu mới, luật mới, hay chỉ thêm một dòng INDEX.
