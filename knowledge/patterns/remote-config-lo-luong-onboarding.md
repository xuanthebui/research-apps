# Mẫu: Luồng onboarding khai báo bằng một chuỗi trong Remote Config

> **Trạng thái: QUAN SÁT (1 app).** Cần app thứ hai để gọi là mẫu.

## Thấy ở app nào

| App | Bằng chứng |
| :--- | :--- |
| Một app xem chỉ tay (2026-09) | `flow_onboarding_first_open = Splash.Inter.Language.Intro.Premium` · `flow_returning_user = Splash.Inter.Premium` — giống hệt nhau ở cả defaults trong APK lẫn production |

## Cơ chế

Thay vì hard-code thứ tự màn mở app, họ mô tả cả luồng bằng **một chuỗi các mã màn nối bằng dấu chấm**, đặt trong Remote Config. Đổi thứ tự onboarding, chèn hay bỏ một bước quảng cáo → sửa một dòng trên console, không cần phát hành.

Hai luồng tách riêng: lần đầu cài và lần quay lại.

## Bằng chứng

Pass 9 trong evidence pack của app đó (không kèm trong plugin). Đối chiếu được với Activity thật trong Manifest: `SplashActivity`, `LanguageActivity`, `IntroActivity`, `PremiumActivity` — mỗi token trong chuỗi khớp một class có thật.

## Đánh đổi họ chấp nhận

**Được:** A/B test thứ tự onboarding gần như miễn phí, không chờ duyệt store.

**Mất:** luồng trở thành dữ liệu chứ không phải code — sai chính tả một token là hỏng luồng mở app mà compiler không bắt được. Và nó **lộ nguyên chiến lược kiếm tiền cho bất kỳ ai đọc được Remote Config**: ở đây chuỗi nói thẳng rằng user quay lại bị đẩy vào paywall sau đúng 2 bước.

## Với user của mình thì sao

Kỹ thuật này đáng học — team 3 người, ngân sách nhỏ, thử nghiệm onboarding mà không tốn một chu kỳ phát hành là lợi thế thật.

Nhưng **nội dung luồng của họ thì không nên chép**: `Splash.Inter.Premium` nghĩa là user quay lại gặp quảng cáo xen kẽ rồi paywall ngay. `po-profile.md` ghi user bên mình là nữ 22–35, chịu đựng quảng cáo **kém**, và định hướng là "không bắt trả tiền ngay lần đầu". Lấy cơ chế, bỏ nội dung.

Liên quan: [[secret-in-remote-config]]
