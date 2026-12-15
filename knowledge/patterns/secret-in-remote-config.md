# Mẫu: Để secret trong Firebase Remote Config

> **Trạng thái: QUAN SÁT (1 app).** Chưa đủ 2 app để gọi là mẫu. Gặp app thứ hai thì nâng cấp dòng này.

## Thấy ở app nào

| App | Bằng chứng |
| :--- | :--- |
| Một app xem chỉ tay (2026-09) | Remote Config production trả về `sender_email` và `password_sender_email`; khoá thứ hai chứa app password Gmail 16 ký tự. Lấy được ngày 2026-09-24 bằng `rcfetch.py fetch` |

## Cơ chế

App gửi mail feedback trực tiếp từ client qua SMTP thay vì qua backend. Muốn đổi được tài khoản gửi mà không phải phát hành bản mới → nhét cả email lẫn mật khẩu vào Remote Config.

## Bằng chứng

Pass 9 trong evidence pack của app đó (không kèm trong plugin) — hai khoá chỉ có ở production, không có trong `res/xml/remote_config_defaults.xml`. Tức là được thêm vào **sau khi phát hành**, qua console Firebase.

## Vì sao đây là lỗ hổng, không phải lựa chọn đánh đổi

Firebase Remote Config là **kênh public theo thiết kế**. Bốn định danh cần để đọc nó (`google_api_key`, `google_app_id`, `project_id`, `gcm_defaultSenderId`) nằm nguyên văn trong `res/values/strings.xml` của mọi APK. Lấy toàn bộ config chỉ cần hai lệnh gọi REST — không root, không dịch ngược, không vượt qua bất cứ lớp bảo vệ nào.

Đổi lại họ được: đổi tài khoản gửi mail không cần update app. Cái mất: bất kỳ ai tải APK cũng chiếm được hộp thư đó.

## Với user của mình thì sao

App nào có màn feedback cũng gặp rủi ro này. Hai luật rút ra:

1. **Không đặt bất cứ credential nào vào Remote Config.** Gửi mail feedback phải đi qua backend của mình; client chỉ gọi endpoint, không cầm mật khẩu.
2. **Trước mỗi lần phát hành, chạy `rcfetch.py fetch` lên chính app của mình** và đọc lại danh sách khoá. Coi đó là bước kiểm tra bắt buộc, giống như xem lại quyền trong Manifest.

Liên quan: [[remote-config-lo-luong-onboarding]]
