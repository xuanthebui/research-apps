<!-- Bản sao của .claude/rules/evidence-standard.md — sửa ở rule, rồi chép sang đây. -->
# Rule: Evidence Standard (Chuẩn Bằng Chứng)

> **Áp dụng cho:** Claude Code khi làm việc trong workspace này.
> **Kích hoạt tự động khi:** viết bất kỳ con số, tên màn, tên tính năng hay tên thư viện nào vào brief / spec.
> **Quan hệ với rule khác:** rule này quy định **cách tìm ra sự thật**. [`research-workflow.md`](../../../rules/research-workflow.md) quy định **trình tự**. [`knowledge-base.md`](../../../rules/knowledge-base.md) quy định **cách tích luỹ**.
> **Nguồn gốc:** kế thừa `apk-research-protocol.md` (bản đầy đủ ở `.claude/skills/apk-research/references/`).

> **Mọi câu trong brief / spec phải truy ngược được về một artifact cụ thể trong bản build.**
> Không truy ngược được thì **không viết**, hoặc viết kèm nhãn `CẦN XÁC MINH`.

## Ba việc bị CẤM tuyệt đối

| # | Hành vi | Ví dụ sai đã từng xảy ra |
| :--- | :--- | :--- |
| 1 | **Bịa con số** — số style, số preset, số bước, giá tiền, ngưỡng thời gian | Ghi "28 phong cách", "50 credit chào mừng", "70+ chuyển cảnh" trong khi build ghi 2 credit / 57 shader |
| 2 | **Bịa tính năng hoặc luồng** — thêm màn, thêm bước, thêm cơ chế "theo thông lệ ngành" | Bịa "phân tier thị trường Tier 1/2/3" cho paywall trong khi build không có bất kỳ khoá quốc gia nào |
| 3 | **Bịa công nghệ** — đoán thư viện, vendor, kiến trúc từ tên tính năng | Ghi "Real-ESRGAN, GFPGAN, MediaPipe Face Mesh 468 điểm" trong khi build không hề có |

## Ba việc BẮT BUỘC

1. **Trích nguyên văn.** Chuỗi giao diện, tên khoá, endpoint, tên sự kiện → copy y hệt, đặt trong `` ` `` .
2. **Ghi nguồn.** Mỗi bảng nói rõ lấy từ đâu: `strings.xml`, `AndroidManifest.xml`, registry analytics, DDL…
3. **Đánh dấu chỗ mù.** Không đọc được → `CẦN XÁC MINH` + **vì sao** không đọc được + **ai** cần trả lời.

## Thang bằng chứng

### ✅ Tầng A — bằng chứng cứng, dùng được ngay

| Artifact | Rút được gì | Vì sao R8 không che |
| :--- | :--- | :--- |
| `AndroidManifest.xml` | package, version, minSdk/targetSdk, **tên class component thật**, quyền, meta-data | Hệ điều hành phải khởi chạy được → tên phải khớp class thật |
| `res/values/strings.xml` | Toàn bộ chữ hiển thị | Tài nguyên không nằm trong bytecode |
| `res/` (layout · raw · font · xml) | Màn XML, id view, dialog, shader, font, video, file cấu hình | Như trên |
| **String pool trong `.dex`** | **Tên sự kiện analytics, endpoint, khoá Remote Config, DDL SQL, URL** | R8 mặc định **không mã hoá chuỗi** |
| `*.properties` | Phiên bản chính xác thư viện Google/Firebase | Là tài nguyên đóng gói kèm |
| File config production do PO đưa | Giá trị thật đang chạy | Nằm ngoài APK |

### ⚠️ Tầng B — suy luận có căn cứ (được dùng, **phải nói rõ là suy luận**)

| Cách suy | Ví dụ |
| :--- | :--- |
| Tên ad-unit → vị trí trong sản phẩm | `native_photo_ai_processing` → có native ad **trong lúc đang xử lý ảnh** |
| Tên sự kiện → nút có thật trên UI | `ai_video_scr_duration_click` → màn AI Video **có** bộ chọn thời lượng |
| Tên endpoint → tính năng có backend | `api/v1/body-styles` → AI Body là tính năng thật |
| ContentProvider của SDK → SDK thực sự được nhúng | `…vungle-provider` → có Vungle |
| Tên file layout → màn hình XML có thật | `activity_select_music.xml` → màn dựng bằng View, không phải Compose |

### ❌ Tầng C — vùng mù, **KHÔNG được đoán**

| Không đọc được | Vì sao |
| :--- | :--- |
| Logic điều kiện (khi nào bung dialog, thứ tự ưu tiên, công thức) | Nằm trong bytecode đã bị làm rối tên |
| Nội dung UI Compose hardcode (không qua `strings.xml`) | Chuỗi còn nhưng không biết thuộc màn nào |
| Ngưỡng hard-code không qua Remote Config | Chỉ là số nguyên, không phân biệt được |
| Bố cục / thứ tự màn Compose | Không có file layout để đọc |
| Trải nghiệm: quảng cáo khó chịu tới đâu, app xử lý mất mạng ra sao | Không có trong file — **chỉ khảo sát tay mới ra** |
| Giá gói trả phí thực tế | Google Play trả về lúc chạy, không nằm trong APK |

> **Quy tắc vàng:** thông tin chỉ có thể lấy từ Tầng C → viết `CẦN XÁC MINH`, không đoán.

### 🔬 Tầng runtime — soi động trên máy đã root (`runtime-probe`)

Một số vùng mù Tầng C **đọc được khi chạy app thật** bằng Frida (skill [`runtime-probe`](../../runtime-probe/SKILL.md)). Giá trị bắt được là **sự thật**, không phải suy luận — nhưng phải truy ngược về **một dòng trong file capture `.jsonl` cụ thể** (tên file + số dòng), đúng như Tầng A truy về `strings.xml`.

| Bắt được lúc chạy | Giải vùng mù |
| :--- | :--- |
| Payload + response API thật (OkHttp) | Giá trị thật của endpoint pass 7 |
| productId · giá · chu kỳ · luồng mua (Play Billing) | "Giá gói trả phí thực tế" ở Tầng C trên |
| SharedPreferences đọc/ghi lúc chạy | Cờ trạng thái, số đếm hard-code |
| Lần gọi hàm thật + tham số (`trace`) | Logic điều kiện — **chỉ phần quan sát được**, không suy ra phần không chạy tới |

Ba giới hạn vẫn là `CẦN XÁC MINH`: **không bắt được** (Cronet, OkHttp bị đổi tên, body nhị phân), hành vi của **nhánh code chưa chạy tới**, và kết quả của **thí nghiệm ép giá trị** (script Frida ép hàm trả về) — cái đó là *thí nghiệm*, ghi rõ "suy ra từ thí nghiệm ép …", không ghi thành sự thật.

## Ba loại nội dung — không bao giờ để lẫn

| Loại | Nhãn | Ví dụ |
| :--- | :--- | :--- |
| Sự thật | (không cần nhãn) | `signup_grant = 1` |
| Suy luận có căn cứ | nói rõ "suy ra từ…" | Ad-unit `native_uni_question/confirm/thankyou` → suy ra luồng gỡ app 3 bước |
| Đề xuất của agent | `Đề xuất (chưa có trong build)` | Nên thêm cột `task_uuid` vào `library_creations` |

## Nhãn `CẦN XÁC MINH` phải đủ 3 phần

> `CẦN XÁC MINH` — **Cái gì chưa biết:** ngưỡng giữa hai lần quảng cáo xen kẽ.
> **Vì sao không đọc được:** hard-code trong bytecode đã bị R8 làm rối tên, không có khoá Remote Config tương ứng.
> **Ai trả lời:** PO đo bằng đồng hồ ở phiên khảo sát 2.

Thiếu một phần là nhãn vô dụng — người đọc không biết phải làm gì tiếp.

## Khi bị nói là bịa

Dừng ngay → thừa nhận **cụ thể từng mục** đã bịa → hỏi nguồn chuẩn → chạy lại **toàn bộ** quy trình (không vá từng chỗ) → trình bảng đối chiếu **"đã ghi ⟷ thực tế"** trước khi viết lại.
