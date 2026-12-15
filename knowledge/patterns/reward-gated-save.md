# Mẫu: reward-gated-save — bắt xem quảng cáo để lấy thứ user vừa tự làm ra

**Thấy ở:** `sticker-maker-wastickers` (2026-10) · `photo-editor-video-maker` (2026-10)

**Cơ chế:**
Toàn bộ quá trình sáng tạo để **miễn phí và không chặn** — user chọn mẫu, chỉnh sửa, xem bản xem trước thoải mái. Cổng thu tiền đặt ở **bước cuối cùng**: nút lưu / xuất / tải về. Tới đó mới bật rewarded ad bắt buộc.

Điểm chung quan trọng: **cổng nằm sau khi user đã bỏ công**, nên chi phí tâm lý để bỏ đi là cao nhất. User đã đầu tư 2–5 phút, không ai thoát ở giây thứ 30 của một rewarded ad.

Hai app đều **báo trước** bằng badge `Ad` ngay trên nút, không bẫy. Đây là phần tử tế của mẫu — user biết mình sắp đổi gì.

**Bằng chứng:**
- `sticker-maker-wastickers` — `[KHẢO SÁT]` lưu sticker phải xem **2 reward liên tiếp**.
- `photo-editor-video-maker` — `[KHẢO SÁT]` nút `Save` màn AI Background và nút `Export` màn Create Video đều mang badge `Ad`; bấm `Export` hiện *"Reward in 6 seconds"* trước khi bắt đầu xuất. Dialog mở khoá template nền còn **nhét thêm native 660 px vào trong chính dialog** rồi mới cho xem reward.

**Đánh đổi họ chấp nhận:**
Đổi **tỉ lệ hoàn thành** lấy **doanh thu mỗi lượt dùng**. Họ chấp nhận mất những user bỏ đi ở bước cuối, để thu được tiền từ những user đã lỡ đầu tư công sức. Hệ quả phụ: user không bao giờ tích luỹ được thư viện tác phẩm của mình một cách dễ dàng — mỗi lần lưu là một lần trả phí — nên **giá trị giữ chân dài hạn thấp**.

**Với user của mình:**
`po-profile.md` ghi độ chịu đựng quảng cáo của user bên mình là **KÉM**, và nguyên văn: *"quảng cáo cắt ngang lúc đang xem kết quả = mất user luôn"*. Mẫu này đặt quảng cáo đúng vào khoảnh khắc đó.

Nhưng **vị trí đặt cổng thì đáng học, chỉ loại cổng là không**: ý hay nằm ở chỗ *cho dùng hết luồng rồi mới thu*, trùng đúng định hướng "cho dùng thử thoải mái trước, không bắt trả tiền ngay lần đầu" của PO. Cách dùng được cho bên mình:
- Lưu / chia sẻ ở chất lượng thường: **miễn phí, không ad** — vì user của mình chia sẻ lên story là hành vi cốt lõi, chặn nó là tự chặn kênh tăng trưởng.
- Cổng đặt ở thứ **cộng thêm**: bản độ phân giải cao, bỏ watermark, mẫu đặc biệt, lượt thứ n trong ngày.

**Biến thể đã thấy:**
| Biến thể | App | Ghi chú |
| :--- | :--- | :--- |
| 2 rewarded liên tiếp cho một lần lưu | `sticker-maker-wastickers` | Nặng nhất đã gặp |
| 1 rewarded / lần xuất, không có đường free | `photo-editor-video-maker` (Create Video) | Không có cách nào xuất mà không xem ad |
| Rewarded để mở khoá mẫu, **reset theo ngày** | `photo-editor-video-maker` (template nền) | `unlockedTemplateDate` trong prefs — mở khoá hôm nay, mai phải xem lại |
| Rewarded chỉ từ lượt thứ n trong ngày | `photo-editor-video-maker` (AI Image, n=3) | Nhẹ nhất — có hạn mức free thật trước đó |
