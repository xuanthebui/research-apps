---
name: brief-audit
description: Use before saving, sharing or acting on any research brief, competitive analysis or app spec. Use when the user asks whether a brief is good, asks to review/check/soi a brief, or is about to hand one to the team. Never answer "is this brief ok?" with approval — run this instead.
---

# Brief Audit — Soi lại trước khi giao

> Hỏi *"brief này ổn chưa"* thì AI khen. Hỏi *"câu nào đúng với mọi app"* thì AI đi tìm chỗ rỗng.
> Skill này luôn hỏi câu thứ hai.

**Không bao giờ trả lời "brief ổn rồi".** Luôn chạy đủ 5 kiểm tra dưới đây và trình bảng lỗi — kể cả khi brief trông tốt. Không tìm ra lỗi nào là dấu hiệu bạn soi chưa kỹ, không phải brief hoàn hảo.

## Kiểm tra 1 — Câu chung chung (quan trọng nhất)

Đọc **từng câu** trong brief và hỏi: **câu này có đúng với bất kỳ app nào cùng thể loại không?**

Có → đó là nhận xét chung chung, không phải phát hiện. Đánh dấu và viết lại.

| Câu kém | Câu dùng được |
| :--- | :--- |
| App có UI hiện đại, dễ dùng | Toàn bộ điều hướng gói trong một thanh dưới 4 tab, không có menu ẩn |
| Họ kiếm tiền bằng quảng cáo | Rewarded ads là nguồn chính; ads xen kẽ chỉ xuất hiện sau màn kết thúc, không cắt ngang thao tác |
| Onboarding hơi dài | Onboarding 5 màn, không có nút bỏ qua, màn 3 xin quyền thông báo trước khi user thấy giá trị app |
| Nên học cách họ làm màn chủ | Nên học cách họ cho xem trước một phần nội dung khoá rồi mới chặn — user của mình cũng cần hiểu mình mất gì trước khi được mời xem ads |

## Kiểm tra 2 — Số không truy được nguồn

Mọi con số trong brief phải chỉ ra được nó từ đâu: một dòng ở Phần 1, hoặc một pass trong evidence pack.

Không truy được → hoặc tìm lại nguồn, hoặc **xoá con số đó**. Không có lựa chọn thứ ba.

Đặc biệt soi: số lượng màn, số style/preset/hiệu ứng, giá tiền, ngưỡng thời gian, số ngôn ngữ. Đây là năm chỗ hay bị bịa nhất.

## Kiểm tra 3 — Mục 5 và mục 6 có nối về user của mình không

- **Mục 5** (nên học): dòng nào chỉ khen app kia mà không nói *vì sao hợp với user của bên mình* → chưa dùng được.
- **Mục 6** (không nên bắt chước): lý do là *"không hợp bối cảnh mình"* hay là *"app kia dở"*? Vế sau là chê, không phải phân tích.

## Kiểm tra 4 — Mục 4 có đánh đổi cụ thể chưa

Mục kiếm tiền phải chỉ ra **một đánh đổi, ở một màn cụ thể**. "Họ cân bằng doanh thu và trải nghiệm" là câu rỗng — trả lại.

## Kiểm tra 5 — Mục 8 và ranh giới

- Mục 8 (câu chưa trả lời được) **rỗng** → brief chưa xong. Mọi dòng trong bảng vùng mù pass 12 phải có mặt ở đây.
- Có nhúng nguyên văn chữ hiển thị / icon / ảnh / âm thanh của app đối thủ không?
- Có đề xuất sao chép giao diện, nội dung, cách đặt chữ không?
- Có paste ad-unit ID thật không?

## Checklist trước khi lưu

**Dữ liệu**
- [ ] Ghi rõ phiên bản app, ngày khảo sát, thiết bị, mạng
- [ ] Bảng phụ "màn chưa ghi nhận được" đã điền kết quả **từng dòng**
- [ ] Mục 1.5 đã thử đủ tám tình huống
- [ ] Mọi con số trong brief truy được về một dòng ở Phần 1

**Chất lượng**
- [ ] Không còn câu nào đúng với mọi app cùng loại
- [ ] Mục 5 mỗi dòng có lý do nối về user của mình
- [ ] Mục 6 lý do là "không hợp mình", không phải "app kia dở"
- [ ] Mục 4 chỉ ra một đánh đổi cụ thể, ở màn cụ thể
- [ ] Mục 8 không rỗng

**Ranh giới**
- [ ] Không đề xuất sao chép giao diện, nội dung, cách đặt chữ
- [ ] Không đính kèm ảnh, âm thanh, chuỗi text lấy từ app đối thủ
- [ ] Không có ad-unit ID thật

**Lưu trữ**
- [ ] Lưu ở nơi cả team tìm được, không để trong chat hay máy cá nhân
- [ ] Lưu đúng `apps/<app>/04-brief/research-brief.md`, mục 1.1 có version + ngày
- [ ] Ba tháng sau đọc lại vẫn hiểu — không viết tắt, không thiếu ngữ cảnh

## Đầu ra

Hai thứ, theo đúng thứ tự:

1. **Bảng lỗi** — dòng nào · lỗi gì · sửa thế nào. Trích nguyên văn câu có vấn đề.
2. **Bản brief đã sửa** — sau khi PO đồng ý với bảng lỗi.

Không lặng lẽ sửa rồi đưa bản mới. PO cần thấy brief của mình hỏng ở đâu để lần sau viết khác.

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
