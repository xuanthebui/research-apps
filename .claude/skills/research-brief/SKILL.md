---
name: research-brief
description: Use when turning APK evidence and/or hands-on survey notes into the standard research deliverable — the Part-1 survey sheet and the Part-2 eight-section research brief. Use when the user asks for a research brief, a competitive analysis write-up, a monetization breakdown, or "gom lại thành brief".
---

# Research Brief — Phiếu Phần 1 + Brief 8 mục

Đầu ra chính của cả quy trình. Người không tham gia khảo sát đọc brief là đủ hiểu.

Khuôn chuẩn: [`../apk-research/references/research-template.md`](../apk-research/references/research-template.md). Bám đúng khuôn, đừng tự đổi cấu trúc.

## Luật nhãn nguồn — quan trọng nhất trong skill này

Mỗi dòng dữ liệu phải biết nó từ đâu ra. Bốn nhãn, **không được lẫn vào nhau**:

| Nhãn | Nghĩa | Ví dụ |
| :--- | :--- | :--- |
| `[STATIC]` | Trích từ bản build | `[STATIC]` 47 màn — registry analytics, pass 4 |
| `[KHẢO SÁT]` | PO quan sát bằng tay | `[KHẢO SÁT]` Onboarding 5 màn, không có nút bỏ qua |
| `[SUY LUẬN]` | Ghép ≥ 2 bằng chứng, **nói rõ ghép từ đâu** | `[SUY LUẬN]` Ad-unit `native_uni_question/_confirm/_thankyou` + PO thấy 3 popup khi gỡ → luồng gỡ app 3 bước |
| `CẦN XÁC MINH` | Không đọc được, **không đoán** | `CẦN XÁC MINH` Ngưỡng giữa hai lần quảng cáo · vì sao: hard-code trong bytecode đã bị R8 làm rối · ai trả lời: đo bằng đồng hồ ở phiên 2 |

Số liệu `[STATIC]` **luôn thắng** ước lượng của PO. PO ghi "khoảng 20 màn", pass 4 ra 47 → ghi 47, và nói cho PO biết chênh lệch đó nghĩa là có 27 màn chưa đi tới.

## Phần 1 — Phiếu khảo sát

Điền trước mọi ô mà evidence pack trả lời được. Ô nào chỉ khảo sát tay mới có mà PO chưa làm → để trống kèm `CẦN XÁC MINH`, **không suy đoán**.

| Mục | Nguồn |
| :--- | :--- |
| 1.1 Thông tin chung (package, version, minSdk, ngày khảo sát, thiết bị, mạng) | `[STATIC]` pass 2 · phần thiết bị/mạng do PO điền |
| 1.2 Kế hoạch ba phiên | `app-survey` |
| 1.3 Danh sách màn + **bảng phụ màn chưa ghi nhận** | `[STATIC]` pass 4 ghép với `[KHẢO SÁT]` |
| 1.4 Kiếm tiền — 3 bảng | pass 9 + 10 ghép với quan sát |
| 1.5 Trạng thái & lỗi — 8 tình huống | `[KHẢO SÁT]` thuần |
| 1.6 Kỹ thuật (dung lượng, quyền, SDK, mạng quảng cáo) | `[STATIC]` pass 1, 2, 3, 10 |

**Ba bảng kiếm tiền:**
1. *Điểm chạm quảng cáo* — vị trí trong luồng · định dạng · điều kiện kích hoạt · user được gì · **mức khó chịu 1–5** (chỉ PO chấm được).
2. *Vật phẩm và giá* — tên · giá · kiếm free được không · mất bao lâu · **quy đổi ra bao nhiêu lượt xem ads**.
3. *Gói trả phí* — gói · giá · gỡ được gì · có dùng thử không.

> Cột *quy đổi ra lượt xem ads* hay bị bỏ, nhưng nó cho biết họ **định giá gói trả phí dựa trên cái gì**. Đừng bỏ.

## Phần 2 — Brief 8 mục

1. **App tham khảo** — tên, quy mô, vị thế. 2–3 dòng.
2. **Bài toán họ giải cho user** — họ giúp user thoát khỏi việc gì. **Không mô tả tính năng ở mục này.**
3. **Danh sách tính năng** — bảng, đánh dấu cốt lõi / phụ trợ.
4. **Mô hình kiếm tiền** — 3–4 dòng. Nguồn doanh thu chính là gì, và **họ đánh đổi trải nghiệm ở chỗ nào** để có nguồn đó. Phải chỉ ra một đánh đổi **cụ thể, ở màn cụ thể**.
5. **Ba điều nên học** — mỗi điều kèm **vì sao hợp với user của bên mình**.
6. **Ba điều không nên bắt chước** — lý do phải nối về **user của bên mình**, không phải chê app kia.
7. **Ba khoảng trống** — họ bỏ ngỏ chỗ nào, mình khai thác được gì.
8. **Câu chưa trả lời được** — bảng: câu hỏi · vì sao khảo sát không ra · cách tìm tiếp.

> **Mục 8 rỗng nghĩa là chưa soi kỹ, không phải đã xong.** Mọi dòng trong bảng vùng mù (pass 12) phải xuất hiện lại ở đây.

## Ba lỗi làm brief thành vô dụng

1. **Câu đúng với mọi app.** "App có UI hiện đại, dễ dùng" → vứt. Viết: "Toàn bộ điều hướng gói trong một thanh dưới 4 tab, không có menu ẩn."
2. **Mục 5 chỉ khen app kia.** "Nên học cách họ làm màn chủ" → vô dụng. Viết: "Nên học cách họ cho xem trước một phần nội dung khoá rồi mới chặn — user của mình cũng cần hiểu mình mất gì trước khi được mời xem ads."
3. **Mục 4 nói nước đôi.** "Họ cân bằng giữa doanh thu và trải nghiệm" → rỗng. Chỉ ra một đánh đổi, ở một màn.

## Ranh giới

Brief mô tả **cơ chế**, không chứa nguyên văn chữ hiển thị, icon, ảnh, âm thanh của app đối thủ. Mục 5 chỉ ghi ý tưởng và cách tiếp cận — không đề xuất sao chép giao diện, nội dung hay cách đặt chữ. Ad-unit ghi tên vị trí, **không ghi ID thật**.

## Lưu

`apps/<app>/04-brief/research-brief.md` — đúng tên này (`server.py`, `specgen.py` và bước kiểm tra trong `CLAUDE.md` tìm đúng file này). Phiên bản app + ngày khảo sát ghi trong mục 1.1, không ghi vào tên file.

## Bước tiếp theo — bắt buộc

Chạy skill `brief-audit` **trước khi** giao cho ai. Đừng tự tuyên bố brief đã xong.

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
