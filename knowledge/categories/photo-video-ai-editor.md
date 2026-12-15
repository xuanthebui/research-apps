# Thể loại: Photo / Video AI Editor (IAA + subscription)

**Số app đã research:** 1 — `photo-editor-video-maker` (2026-10)

> Mới 1 app. Mọi dòng dưới đây là **quan sát**, chưa đủ gọi là đặc thù thể loại. App thứ hai sẽ xác nhận hoặc bác bỏ.

## Màn hình thể loại này gần như luôn có

| Màn | Vì sao cần | App nào có |
| :--- | :--- | :--- |
| Thư viện template làm cửa vào | User không biết bắt đầu từ đâu; template xoá bước "nghĩ ra làm gì" | `photo-editor-video-maker` |
| Bottom sheet chọn ảnh dùng chung | Mọi nhánh đều cần ảnh đầu vào — dùng lại một sheet cho tất cả | `photo-editor-video-maker` |
| Màn "đang xử lý" có tip + nút huỷ | Chờ AI là lúc dễ bỏ đi nhất | `photo-editor-video-maker` |
| Màn kết quả: Save · Share · Close | Đích đến của mọi luồng | `photo-editor-video-maker` |
| Library / My Creations, tách AI và Local | Hai nguồn nội dung khác nhau về chi phí và vòng đời | `photo-editor-video-maker` |
| Dialog chọn chất lượng xuất | 720p / 1080p — cũng là chỗ đặt cổng premium | `photo-editor-video-maker` |

## Chỗ người khảo sát hay bỏ sót

| Chỗ | Vì sao dễ sót |
| :--- | :--- |
| **Xử lý trên máy hay gọi backend** | Nhìn UI không phân biệt được. Phải đối chiếu `.properties` (SDK on-device) với string pool (endpoint). Ở app này: tách nền chạy **ML Kit trên máy**, sinh ảnh/video gọi **backend riêng** — chi phí biên khác nhau hoàn toàn, quyết định được tính năng nào để free |
| **Hạn mức free theo ngày nằm ở Remote Config** | `free_gen_image_daily` / `free_gen_video_daily` — không đọc RC thì tưởng là hard-code và ghi sai |
| **Credit có thể bị mã hoá trên máy** | `credit_prefs.xml` lưu base64 + `_iv` riêng mỗi khoá → không đọc thẳng được số dư, đừng tưởng là prefs rỗng |
| **Trạng thái mất mạng thường không được dựng** | App có sẵn 9 chuỗi lỗi mạng mà **không màn nào render**. Chỉ lượt crawl offline mới phát hiện ra |
| **Thất bại im lặng** | Bấm `Generate` khi thiếu đầu vào → không phản hồi gì. Chỉ bắt được khi cố tình thao tác sai, không bắt được khi crawl theo đường hạnh phúc |
| **Chọn template có thể đổ prompt vào ô nhập** | Prompt hơn 1 000 ký tự hiện nguyên văn cho user đọc — là chi tiết sản phẩm thật, dễ lướt qua |
| **App có thể là white-label** | Namespace code khác hẳn `applicationId` (`com.tomo.makermusic` vs `com.tomo.photo.editor.video.maker`) → phần "cốt lõi" thực ra là engine cũ, phần AI là lớp gắn thêm. Ảnh hưởng tới ước lượng công sức khi clone |

## Mô hình kiếm tiền phổ biến

| Mô hình | App nào dùng | Đánh đổi |
| :--- | :--- | :--- |
| IAA nặng (9 mạng mediation, 40 vị trí) + subscription 3 gói | `photo-editor-video-maker` | **60/81 giây đầu mỗi phiên là quảng cáo**; quảng cáo che mất chức năng ở 2 màn |
| Hạn mức free theo **ngày**, vượt thì đổi bằng rewarded | `photo-editor-video-maker` | Giữ được nhịp quay lại hằng ngày, nhưng không ai dùng nhiều được trong một phiên |
| Reward gate ở **bước lưu / xuất** | `photo-editor-video-maker` | Xem [[reward-gated-save]] |
| Credit theo gói, nhưng **credit không phải đòn bẩy** | `photo-editor-video-maker` | Gói tháng và gói năm cấp credit ngang nhau theo tuần (~254); đòn bẩy duy nhất là cách hiển thị giá quy ra tuần |

## Câu hỏi nên hỏi ngay từ đầu khi research app thể loại này

1. **Tính năng nào chạy trên máy, tính năng nào gọi backend?** — quyết định cái gì để free được. Kiểm bằng `.properties` + endpoint trong string pool, không đoán từ tên tính năng.
2. **Hạn mức free là theo ngày, theo phiên, hay theo tài khoản?** — đọc khoá Remote Config, không suy từ UI.
3. **Cổng thu tiền đặt ở bước nào của luồng sáng tạo?** — đầu (chặn vào), giữa (chặn tính năng), hay cuối (chặn lưu/xuất)?
4. **Vendor AI là ai?** — nhánh endpoint thường lộ (`/api/v1/runware/` → Runware). Quyết định chi phí mỗi lượt sinh của bên mình.
5. **Màn kết quả có được thiết kế để chia sẻ không?** — tỉ lệ theo nền tảng, khung, watermark. Đây là chỗ hay bỏ ngỏ nhất, và là trục khác biệt rẻ nhất.
6. **Crawl hai lượt có / không có quảng cáo chưa?** — xem [[ad-che-mat-chuc-nang]].
