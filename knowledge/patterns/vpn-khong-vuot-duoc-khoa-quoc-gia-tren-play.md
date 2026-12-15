# Phát hiện: VPN không vượt được khóa quốc gia của app trên Google Play

> Đây là **ghi chú kỹ thuật về khâu lấy APK**, không phải pattern sản phẩm của app đối thủ. Để ở `patterns/` cho dễ tra khi gặp lại.

## Bối cảnh

Cần lấy APK `com.tomo.aipdfscanner` (AI PDF Scanner & PDF Editor, dev "Tools for Everyday") để research. App **có phân phối ở Việt Nam** (listing trả về tiếng Việt) nhưng **không có trên mọi mirror miễn phí** (APKPure/apkcombo/apkmirror/uptodown/aptoide — xác nhận bằng `apkeep`: APKPure list version rỗng; apkcombo.com đã NXDOMAIN).

Thử tải bằng **Aurora Store (tài khoản ẩn danh)** trên emulator root → báo **"App not purchased / unavailable in your country"**.

## Thí nghiệm & kết quả

1. **Re-roll tài khoản ẩn danh** của Aurora (Remove → login Anonymous mới): **vẫn cùng lỗi**. → Tài khoản gộp của Aurora cố định ở (nhóm) quốc gia không có app.
2. **Kiểm IP egress thật** (`ipinfo.io`): `1.52.1.94 · VN · HCMC · FPT Telecom` — tức **đang ở đúng Việt Nam**, nơi app CÓ bán, mà Aurora **vẫn fail**.

## Kết luận (bằng chứng cứng)

> Google Play xét **availability của app theo QUỐC GIA CỦA TÀI KHOẢN**, không theo IP. IP đã là VN mà account gộp (non-VN) vẫn bị chặn → **VPN đổi IP là vô ích**, thậm chí phản tác dụng (route ra khỏi nước đang có app).

## Với việc của mình thì sao

- App **khóa quốc gia** → không có cách tự động miễn-đăng-nhập nào lấy được nếu nó cũng vắng mặt trên mirror.
- Chỉ lấy được bằng **tài khoản thuộc đúng nước có app**: Aurora đăng nhập **Google account của người dùng** (người dùng tự gõ mật khẩu), hoặc **`adb pull` từ máy** người dùng đã cài.
- Đừng phí thời gian dựng VPN cho ca khóa-quốc-gia nữa.

## Cập nhật (2026-10) — bỏ Aurora, dùng Play Store trên emulator

Aurora ẩn danh từng dùng để lấy app global, **nhưng đã bỏ**: app cài qua Aurora (sideload) bị **lỗi Play Billing** (license check cần app do Play Store cài). Cách chuẩn hiện tại: **emulator có Play Store + root**, người dùng đăng nhập tài khoản Google (test) rồi cài từ Play → billing chạy đúng, vẫn root để Frida. Chi tiết: [[apk-fetch]] §Phương án 3 + skill `runtime-probe`.
