# Mẫu: Popup đánh giá tự bung giữa luồng

> Quy tắc: **một app là quan sát, hai app mới là mẫu.**

**Thấy ở:** `sticker-maker-wastickers` (2026-10) · `inkitt-books` (2026-10)

**Cơ chế:** popup xin đánh giá app **không do user bấm**, bung chen vào giữa một luồng đang làm. Thời điểm do app chọn — sau một mốc trong luồng (WASticker) hoặc sau một khoảng thời gian dùng ở phiên đầu (Inkitt). Không app nào có khoá Remote Config cho điều kiện bung → điều kiện nằm trong code.

**Bằng chứng:**
- WASticker: `[KHẢO SÁT]` popup sao bung ngay sau ad xen kẽ / sau 2 reward trong luồng tạo sticker, thấy 2 lần (`apps/sticker-maker-wastickers/03-survey/screen-catalog.md` dòng 20, 46; brief Q6).
- Inkitt: `[KHẢO SÁT]` hộp hỏi "có thích app không" bung giữa lúc đọc chương 1, phiên đầu, ~10 phút sau khi cài; trả lời không → hỏi tiếp có muốn góp ý không (`apps/inkitt-books/03-survey/screen-catalog.md` T06–T07). `[STATIC]` 6 event nhóm Rate Us trong JS bundle.

**Đánh đổi họ chấp nhận:** cắt ngang đúng lúc user đang tập trung (đang đọc / vừa xem xong ad) để lấy được lời mời đánh giá khi cảm xúc còn nóng; Inkitt thêm một bước hỏi trước để tách user không hài lòng sang kênh góp ý riêng.

**Với user của mình:** `knowledge/po-profile.md` hiện chỉ mô tả dòng app xem chỉ tay: user chịu quảng cáo kém, **cấm chen ngang lúc xem kết quả** → popup đánh giá cũng không được đặt giữa luồng xem kết quả; đặt sau khi user đã chia sẻ / đã lưu kết quả. Với app đọc truyện (inkitt, PO chưa cập nhật hồ sơ user): đề xuất đặt ở khối cuối chương / cuối truyện thay vì giữa trang đọc — `CẦN XÁC MINH` khi PO bổ sung hồ sơ user app đọc truyện.

**Biến thể đã thấy:**
- WASticker: mời chấm sao trực tiếp, đi ngay sau ad xen kẽ (hai lần gián đoạn liền nhau).
- Inkitt: hai bước, câu hỏi cảm xúc trước → nhánh không hài lòng sang góp ý; bung theo thời gian, không đi kèm ad (app không có ads).
