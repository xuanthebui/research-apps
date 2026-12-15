# Mẫu: AI gateway của hãng + secret hardcode + reward-ad gate

> **Một app là quan sát** — mới thấy ở `com.pdf.reader.document.office.viewer.file` (2026-10). Chờ app thứ 2 để thành mẫu chắc, nhưng cơ chế đáng ghi ngay.

**Thấy ở:** PDF Reader & PDF File Edit (dev Jays Pokevault / "VTN_125H").

**Cơ chế:** Tính năng AI (summary/translate) không gọi thẳng OpenAI mà qua **gateway riêng của hãng** `api.code12.cloud`:
1. `POST /app/paygate-oauth/token` với `{"appId":"VTN_125H","secretKey":"<hardcode>"}` + header `X-KEY:<hardcode>` → nhận JWT.
2. `GET /app/v2/pdf-summary/language` + `POST /app/v2/pdf-summary/solve?uuid=` (Bearer JWT) → AI thật.
3. Mỗi lần dùng AI bị **gate bằng reward ad** ("Ad is loading…", RC `reward_ai`) — xem quảng cáo mới được dùng free.

**Bằng chứng:** Frida TLS capture `apps/pdf-reader-editor/02-evidence/runtime/*-okhttp_url-*.jsonl` (request body + header + response, giữ trong máy).

**Đánh đổi họ chấp nhận:** tự dựng gateway → giấu được API key của vendor AI thật khỏi client, kiểm soát hạn mức/đổi vendor không cần update app; đổi lại phải nuôi server. Nhưng **secretKey + X-KEY lại hardcode trong client** → ai mổ app cũng gọi được gateway ⇒ gateway phải tự chống abuse bằng rate-limit/đổi key, không dựa vào bí mật client.

**Với user của mình:** nếu làm tính năng AI, học mô hình **gateway trung gian** (giấu vendor key, đổi model linh hoạt, gate bằng reward ad để vừa free vừa có doanh thu ad). **Không** hardcode secret gateway trong client — dùng token ngắn hạn cấp theo thiết bị / Firebase App Check.

**Luật xử lý secret:** appId/secretKey/X-KEY/JWT bắt được **chỉ nằm trong `.jsonl` (đã gitignore)**. Tuyệt đối không chép vào brief/spec/doc chia sẻ. Liên quan: [[secret-in-remote-config]].
