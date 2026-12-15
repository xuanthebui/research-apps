# Mẫu: ad-che-mất-chức-năng — khối quảng cáo co giãn đẩy nút chính ra khỏi màn

**Thấy ở:** `sticker-maker-wastickers` (2026-10) · `photo-editor-video-maker` (2026-10)

**Cơ chế:**
Khối quảng cáo được đặt **trong cùng một layout co giãn** với nội dung và điều hướng, thay vì trong một container **chiều cao cố định đã dành sẵn chỗ**. Khi mạng quảng cáo trả về một creative cao bất thường (native "collab"/"custom" cỡ lớn), khối ad nở ra và **đẩy phần tử phía dưới ra khỏi vùng nhìn thấy** — hoặc tệ hơn, ra khỏi **cả cây view**.

Đây **không phải "quảng cáo khó chịu"** — đây là **app hỏng**: chức năng biến mất hoàn toàn và người dùng không có cách nào tới được, kể cả cuộn.

**Bằng chứng:**
- `sticker-maker-wastickers` — `[KHẢO SÁT]` banner che CTA.
- `photo-editor-video-maker` — `[KHẢO SÁT]` hai chỗ, **đều có nhóm đối chứng**:
  - **Home**: native chiếm **846/1920 px = 44 % chiều cao màn**, **bottom nav biến mất khỏi cả cây view lẫn màn hình** (3/3 lần khởi động lại). Chặn IP mạng quảng cáo → nav hiện lại. Mất mạng → nav hiện lại. Cuộn hết vùng nội dung **không** kéo được nav vào tầm nhìn; mũi tên thu gọn ở góc khối ad lại **nằm trong vùng bấm của chính quảng cáo** nên bấm vào là mở trình duyệt.
  - **AI Video**: nút `Generate Video` **không tồn tại trong cây view**, cuộn hết form cũng không tới. Chặn quảng cáo → nút hiện ở `y=1788`.

**Đánh đổi họ chấp nhận:**
Không rõ là họ *chấp nhận* — nhiều khả năng **họ không biết**. Lỗi chỉ xuất hiện khi mạng quảng cáo trả creative cỡ lớn, nên không tái hiện được bằng Test Ad và không xuất hiện trong mọi phiên. Đó chính là điều đáng sợ: **một lỗi chặn đường dùng chính mà QA nội bộ gần như chắc chắn bỏ sót**, vì QA thường chạy với tài khoản test (không ad) hoặc với Test Ad (cỡ cố định).

**Với user của mình:**
Hai việc cụ thể, cả hai đều rẻ:

1. **Luật kỹ thuật** — khối quảng cáo luôn nằm trong container **chiều cao cố định, đặt chỗ trước** (reserve space), không bao giờ là phần tử co giãn chung layout với bottom nav hay CTA chính. Ad không load → ô trống giữ nguyên kích thước, bố cục không nhảy.
2. **Luật kiểm thử** — thêm vào định nghĩa Done: *"mọi màn phải được kiểm với quảng cáo **thật** đang phục vụ ở cỡ lớn nhất, không chỉ với Test Ad"*, và phải kiểm **có / không có ad** như hai nhóm đối chứng.

Với user bên mình (chịu đựng quảng cáo **KÉM**), một lần gặp bottom nav biến mất là một lần gỡ app — họ không có lý do để thử lại.

**Biến thể đã thấy:**
| Biến thể | Hậu quả |
| :--- | :--- |
| Banner đẩy CTA xuống dưới mép màn | Còn cuộn tới được — nhẹ nhất |
| Native cỡ lớn che bottom nav | **Không chuyển tab được**, cuộn không cứu được |
| Native cỡ lớn làm nút chính **biến mất khỏi cây view** | Nặng nhất — tính năng coi như không tồn tại |

**Cách kiểm lại khi research app khác:** crawl **hai lượt** — một lượt để quảng cáo chạy bình thường, một lượt chặn IP mạng quảng cáo — rồi so cây view (`uiautomator dump`) của cùng một màn. Phần tử nào chỉ có ở lượt chặn ad chính là phần tử bị quảng cáo nuốt. Đây là cách duy nhất biến *"hình như ad che mất"* thành kết luận có đối chứng.
