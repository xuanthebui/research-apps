# Antigravity Workspace Rule: APK Research Protocol (Giao Thức Nghiên Cứu Bản Build)

> **Áp dụng cho:** Antigravity · Codex · Claude · Gemini và mọi agent làm việc trong repository này.
> **Kích hoạt tự động khi:** người dùng yêu cầu viết / sửa / kiểm tra đặc tả (`spec`) cho một app đã có bản build (APK / AAB / thư mục decompile / mã nguồn), **kể cả khi họ không nhắc tới rule này**.
> **Quan hệ với rule khác:** rule này quy định **cách tìm ra sự thật**. [`app-spec-standard.md`](./app-spec-standard.md) quy định **cách trình bày**. Phải tuân thủ cả hai.

---

## 🚫 1. NGUYÊN TẮC BẤT DI BẤT DỊCH — TUYỆT ĐỐI KHÔNG BỊA

> [!CAUTION]
> **Mọi câu trong spec phải truy ngược được về một artifact cụ thể trong bản build.**
> Nếu không truy ngược được thì **không viết**, hoặc viết kèm nhãn `CẦN XÁC MINH`.

### Ba việc bị CẤM tuyệt đối

| # | Hành vi bị cấm | Ví dụ sai đã từng xảy ra |
| :--- | :--- | :--- |
| 1 | **Bịa con số** — số lượng style, số preset, số bước, giá tiền, ngưỡng thời gian | Ghi "28 phong cách Restyle", "50 credit chào mừng", "70+ chuyển cảnh" trong khi build ghi 2 credit / 57 shader |
| 2 | **Bịa tính năng hoặc luồng** — thêm màn hình, thêm bước, thêm cơ chế "theo thông lệ ngành" | Bịa "phân tier thị trường Tier 1/2/3" cho paywall trong khi build không có bất kỳ khoá quốc gia nào |
| 3 | **Bịa công nghệ** — đoán thư viện, vendor, kiến trúc từ tên tính năng | Ghi "Real-ESRGAN, GFPGAN, MediaPipe Face Mesh 468 điểm" trong khi build không hề có |

### Ba việc BẮT BUỘC

1. **Trích nguyên văn.** Chuỗi giao diện, tên khoá cấu hình, tên endpoint, tên sự kiện → copy y hệt, đặt trong `<code>` hoặc *nghiêng*.
2. **Ghi nguồn.** Mỗi bảng/khối phải nói rõ lấy từ đâu: `strings.xml`, `AndroidManifest.xml`, `remote_config_defaults.xml`, registry analytics, DDL…
3. **Đánh dấu chỗ mù.** Không đọc được → gắn nhãn `CẦN XÁC MINH` + nêu **vì sao** không đọc được + **ai** cần trả lời.

### Phân biệt 3 loại nội dung trong spec

| Loại | Nhãn | Nguồn | Ví dụ |
| :--- | :--- | :--- | :--- |
| **Sự thật** | (không cần nhãn) | Trích từ build | "`signup_grant = 1`" |
| **Suy luận có căn cứ** | Nói rõ "suy ra từ…" | Ghép ≥ 2 bằng chứng | "Ad-unit tên `native_uni_question/confirm/thankyou` → suy ra luồng gỡ app có 3 bước" |
| **Đề xuất của agent** | `Đề xuất (chưa có trong build)` | Phân tích | "Nên thêm cột `task_uuid` vào `library_creations`" |

**Không bao giờ để ba loại này lẫn vào nhau.**

---

## 🔍 2. THANG BẰNG CHỨNG — R8 CHE GÌ, KHÔNG CHE GÌ

Đây là kiến thức then chốt: **R8/ProGuard chỉ làm rối tên class, method, field trong bytecode.** Nó **không** đụng tới 6 nhóm artifact dưới đây — và 6 nhóm này đủ để dựng spec đầy đủ.

### ✅ TẦNG A — Bằng chứng cứng (dùng được ngay, không cần diễn giải)

| Artifact | Đường dẫn | Rút được gì | Vì sao R8 không che |
| :--- | :--- | :--- | :--- |
| **`AndroidManifest.xml`** | `resource/AndroidManifest.xml` | package, version, minSdk/targetSdk, **tên class Activity/Service/Receiver/Provider thật**, quyền, meta-data, intent-filter | Hệ điều hành phải khởi chạy được component → tên phải khớp class thật, không thể đổi |
| **`res/values/strings.xml`** | `resource/res/values/` | **Toàn bộ chữ hiển thị**: tên tính năng, nhãn nút, tiêu đề dialog, thông báo lỗi, chuỗi rỗng | Tài nguyên không nằm trong bytecode |
| **`res/` (layout · raw · font · drawable · xml)** | `resource/res/` | Màn hình XML, id view, dialog layout, shader GLSL, font, video, Lottie, file cấu hình | Như trên |
| **String literal trong code** | `source/**/*.java` | **Tên sự kiện analytics, đường dẫn API, khoá Remote Config, DDL SQL, URL** | R8 mặc định **không mã hoá chuỗi** (string encryption là tính năng riêng, hiếm khi bật) |
| **File `*.properties` của thư viện** | `resource/*.properties` | **Phiên bản chính xác** của mọi thư viện Google/Firebase | Là tài nguyên đóng gói kèm, không phải code |
| **File cấu hình do người dùng cung cấp** | ví dụ `*_remote_config.json` | Giá trị production thật của mọi khoá | Nằm ngoài APK |

### ⚠️ TẦNG B — Suy luận có căn cứ (được dùng, phải nói rõ là suy luận)

| Cách suy | Ví dụ |
| :--- | :--- |
| **Tên ad-unit → vị trí trong sản phẩm** | `native_photo_ai_processing` → có quảng cáo native **trong lúc đang xử lý ảnh** |
| **Tên sự kiện → nút có thật trên UI** | `ai_video_scr_duration_click` → màn AI Video **có** bộ chọn thời lượng |
| **Tên endpoint → tính năng có backend** | `api/v1/body-styles` → AI Body là tính năng thật, không phải trang trí |
| **ContentProvider của SDK → SDK thực sự được nhúng** | `com.tomo.videomaker.vungle-provider` → có Vungle |
| **Tên file layout → màn hình XML có thật** | `activity_select_music.xml` → màn chọn nhạc dựng bằng View, không phải Compose |

### ❌ TẦNG C — Vùng mù (KHÔNG được đoán, phải gắn `CẦN XÁC MINH`)

| Không đọc được | Vì sao |
| :--- | :--- |
| Logic điều kiện (khi nào bung dialog, thứ tự ưu tiên, công thức tính) | Nằm trong bytecode đã bị làm rối tên |
| Nội dung UI dựng bằng Compose **không** dùng `strings.xml` (chữ hardcode trong code) | Chuỗi có thể còn nhưng không biết thuộc màn nào |
| Ngưỡng hard-code không qua Remote Config | Chỉ là số nguyên trong bytecode, không phân biệt được với số khác |
| Thứ tự / bố cục màn Compose | Không có file layout để đọc |

> [!IMPORTANT]
> **Quy tắc vàng:** nếu một thông tin chỉ có thể lấy từ Tầng C → **viết là `CẦN XÁC MINH`, không đoán**.
> Ví dụ đúng: *"Màn `question_scr` có thật trong registry; **nội dung câu hỏi** nằm trong Compose đã bị làm rối tên — `CẦN XÁC MINH` với PO."*

---

## 🧭 3. QUY TRÌNH QUÉT — 12 PASS BẮT BUỘC

Chạy **đủ 12 pass**, không bỏ pass nào. Mỗi pass ghi lại kết quả trước khi sang pass sau.

### Pass 1 — Định vị nguồn
```bash
# tìm thư mục build/decompile
ls -d /d/*/ | head -40
# nhận diện: có resource/ + source/ = APK đã decompile
ls <root>            # tìm cả file *_remote_config.json, *.so, *.apk
```

### Pass 2 — Danh tính & thành phần (`AndroidManifest.xml`)
Rút: `package`, `versionName/Code`, `minSdk/targetSdk/compileSdk`, **danh sách Activity/Service/Receiver/Provider của app** (lọc theo tên package), quyền, meta-data, intent-filter, FileProvider authority.
```python
names = re.findall(r'<activity\b[^>]*?android:name="([^"]+)"', manifest, re.S)
own   = [n for n in names if PKG_PREFIX in n or n.startswith('.')]
```
> **Bẫy thường gặp:** một app có thể có 60–70 activity nhưng chỉ 5–10 là của app, còn lại là SDK quảng cáo. **Phải lọc.**

### Pass 3 — Phiên bản thư viện (`*.properties`)
```python
for f in os.listdir(RES):
    if f.endswith('.properties'):
        print(f, dict(re.findall(r'^([\w.-]+)=(.*)$', open(...).read(), re.M)))
```
Cộng thêm meta-data `com.google.android.play.billingclient.version`.
> Thư viện **không** có `.properties` (Kotlin, Compose, Hilt, Room, Retrofit, Media3…) → ghi `CẦN XÁC MINH`, xin `libs.versions.toml`.

### Pass 4 — Registry analytics (**bước quan trọng nhất**)
Đây là cách đọc ra **toàn bộ màn hình và mọi nút bấm** dù UI là Compose bị làm rối tên.
```python
# quét mọi file nhỏ trong thư mục class đã làm rối tên
for f in os.listdir(OBFUSCATED_DIR):
    if size < 400_000 and ('_scr"' in s or '_click"' in s):
        screens |= set(re.findall(r'"([a-z0-9_]{3,45}_scr)"', s))
        events  |= set(re.findall(r'"([a-z0-9_]{3,60}_click)"', s))
# gom sự kiện theo màn
m = re.match(r'([a-z0-9_]+?_scr)_(.+)_click$', event)
```
> Quy ước tên có thể khác app (`_screen`, `_view`, `_page`, `_btn`, `_tap`). **Thử nhiều mẫu**, đừng bỏ cuộc sau một mẫu.

### Pass 5 — Toàn bộ chuỗi giao diện (`strings.xml`)
Lọc bỏ chuỗi của SDK (`abc_`, `mtrl_`, `m3_`, `applovin`, `mbridge`, `tt_`, `common_google`…), giữ chuỗi của app. Lưu ra JSON để tra cứu suốt quá trình.
> Đếm số chuỗi theo tiền tố để tìm ra **khối tính năng lớn nhất** (ví dụ 338 chuỗi `photo_editor_*` → đó là một trình chỉnh ảnh đầy đủ, không phải bộ filter đơn giản).

### Pass 6 — Dialog & bottom sheet
Hai nguồn ghép lại:
- `res/layout/dialog_*.xml`, `*_alert*.xml`, `*popup*.xml` → dialog dựng bằng XML (đọc được id view và nút)
- Nhóm chuỗi trong `strings.xml`: `*_title` + `*_message` + `*_confirm` + `*_cancel` đi cùng nhau → dialog dựng bằng Compose

### Pass 7 — Backend API
```python
# base URL
re.findall(r'"(https?://[^"\s]{6,120})"', src)     # lọc bỏ domain của SDK
# đường dẫn endpoint
re.findall(r'"(/?(?:api|v1|v2)/[A-Za-z0-9/_\-{}.]{2,70})"', src)
# annotation Retrofit
re.findall(r'@(GET|POST|PUT|DELETE|Multipart)\s*(?:\("([^"]*)"\))?', src)
```
> Tên nhánh endpoint thường **lộ ra nhà cung cấp AI** (`/runware/`, `/ailab/`) — thông tin cực giá trị.

### Pass 8 — Room / CSDL
```python
re.findall(r'"(CREATE (?:TABLE|UNIQUE INDEX|INDEX)[^"]{10,1500})"', src)
```
> **Bắt buộc phân biệt** bảng của app với bảng của thư viện (WorkManager sinh `WorkSpec`, `WorkTag`, `SystemIdInfo`, `Preference`…). Đưa bảng thư viện vào ERD sản phẩm là **sai**.

### Pass 9 — Remote Config
Hai nguồn, **phải đối chiếu cả hai**:
- `res/xml/remote_config_defaults.xml` → giá trị **mặc định đóng gói** (app dùng khi chưa fetch được)
- File config production do người dùng cung cấp → giá trị **đang chạy**
> Khoá có ở defaults nhưng **không** có ở production → app đang chạy bằng giá trị mặc định. Đây là cách tìm ra các ngưỡng "tưởng như không tồn tại".

### Pass 10 — Bản đồ ad-unit
Khoá kiểu `admob_ads_key` / `ads_key` chứa map `vị_trí → ad_unit_id`. **Tên vị trí chi tiết hơn nhiều so với bảng bật/tắt.**
> Phân loại: đã gán ID / bỏ trống. Vị trí bỏ trống là biến thể chưa dùng — code vẫn phải xử lý chuỗi rỗng.
> **Không paste ID quảng cáo thật vào spec** nếu spec sẽ public — chỉ ghi tên vị trí.

### Pass 11 — Kho tài nguyên
```bash
ls res/raw/     # shader GLSL, Lottie JSON, video, file cấu hình
ls res/font/    # font cho công cụ Text
ls res/xml/     # network_security_config, backup_rules, file_paths, remote_config_defaults
ls -d res/values-*/   # đếm ngôn ngữ (lọc bỏ biến thể -v21, -sw600dp, -night, -land…)
```
> `res/raw` thường lộ ra **số lượng thật** của các thứ hay bị bịa: hiệu ứng, chuyển cảnh, font, video onboarding.

### Pass 12 — Đối soát chéo & lập bảng vùng mù
Ghép kết quả 11 pass, tìm **mâu thuẫn** và **lỗ hổng**:

| Kiểm tra | Ý nghĩa khi lệch |
| :--- | :--- |
| Màn hình trong registry ↔ chuỗi trong `strings.xml` | Có màn nhưng không có chuỗi → UI hardcode hoặc màn chết |
| Màn hình ↔ sự kiện click | Có màn nhưng **0 sự kiện** → vùng mù analytics, phải nêu rõ |
| Endpoint ↔ màn hình | Có API nhưng không có màn → tính năng sắp ra hoặc đã gỡ |
| Endpoint ↔ bảng giá credit | Có tính năng nhưng không có giá → miễn phí hay thiếu cấu hình? |
| Bảng Room ↔ nhu cầu tính năng | Thiếu cột → tính năng nào đó không thể làm được |

---

## 🗺️ 4. BẢNG TRA: CẦN BIẾT GÌ → QUÉT Ở ĐÂU

| Câu hỏi của spec | Nguồn bằng chứng | Pass |
| :--- | :--- | :--- |
| App tên gì, version bao nhiêu | `strings.xml` → `app_name`; Manifest | 2, 5 |
| Có bao nhiêu màn hình | Registry analytics `*_scr` | 4 |
| Màn X có những nút gì | Sự kiện `<màn>_*_click` | 4 |
| Tính năng tên gì (đúng chữ hiển thị) | `strings.xml` | 5 |
| Có dialog nào | `res/layout/dialog_*` + nhóm chuỗi title/message | 6 |
| Luồng mở app đi qua đâu | Thứ tự màn `splash/language/onboarding/…` + khoá `fo_*` | 4, 9 |
| Paywall hiện ở đâu | Khoá Remote Config `*premium*`, `*paywall*` | 9 |
| Quảng cáo hiện ở đâu, tần suất | Khoá bật/tắt + `admob_ads_key` + `distance_time_*` | 9, 10 |
| Giá credit / gói trả phí | Khoá `credit_*` + chuỗi `premium_*` | 5, 9 |
| Backend gọi gì | URL + đường dẫn endpoint | 7 |
| Dùng thư viện gì, bản nào | `*.properties` + ContentProvider + meta-data | 2, 3 |
| CSDL có gì | DDL trong string literal | 8 |
| Hỗ trợ bao nhiêu ngôn ngữ | Đếm `res/values-*` | 11 |
| Có bao nhiêu hiệu ứng / font | `res/raw`, `res/font` | 11 |
| Quyền và rủi ro chính sách | Manifest `uses-permission` | 2 |

---

## ✍️ 5. QUY TẮC VIẾT SPEC SAU KHI QUÉT

### 5.1 Ngôn ngữ
- **Tên feature / sub-feature / màn hình / khoá cấu hình / endpoint: TIẾNG ANH**, giữ nguyên như trong build.
- **Mô tả, quy tắc nghiệp vụ, ghi chú, caption: TIẾNG VIỆT.**

### 5.2 Mỗi bảng phải ghi nguồn
Ví dụ: *"Bảng giá (nguyên văn `credit_prices`)"*, *"38 vị trí trong `admob_ads_key`"*, *"trích từ registry analytics"*.

### 5.3 Nhãn `CẦN XÁC MINH` phải đủ 3 phần
1. **Cái gì** chưa biết
2. **Vì sao** không đọc được từ build
3. **Ai** cần trả lời (Dev / PO / Design / Legal)

### 5.4 Bắt buộc có mục tổng hợp cuối tài liệu
Một bảng gom **toàn bộ** điểm `CẦN XÁC MINH` để PO/Dev xử lý một lượt.

### 5.5 Wireframe
Chỉ vẽ những thành phần **có bằng chứng**. Mỗi khung phải kèm:
- Mã màn hình thật (`*_scr`)
- Chữ trong khung lấy từ `strings.xml`
- Bảng **Buttons & Actions** ngay dưới: nút → màn → analytics event → hành vi
- Bảng **Dialogs** ngay dưới nếu màn có dialog
- Nút không có event → ghi rõ `không có event`, **không bịa tên sự kiện**

---

## ✅ 6. CHECKLIST TRƯỚC KHI GIAO SPEC

Trả lời **CÓ** cho tất cả, nếu không thì chưa được giao:

- [ ] Đã chạy đủ **12 pass**, không bỏ pass nào
- [ ] Mọi con số trong spec đều **truy ngược được** về một artifact
- [ ] Không có tên thư viện / vendor / model AI nào **không** thấy trong build
- [ ] Không có màn hình nào **không** có trong registry
- [ ] Không có tính năng nào **không** có chuỗi hoặc endpoint hoặc layout làm bằng chứng
- [ ] Số lượng (style, font, shader, ngôn ngữ, endpoint…) là **số đếm thật**, không phải "70+" ước lượng
- [ ] Đã phân biệt bảng CSDL của app với bảng của thư viện
- [ ] Đã đối chiếu Remote Config **production** với **defaults đóng gói**
- [ ] Mọi vùng mù đã gắn `CẦN XÁC MINH` đủ 3 phần
- [ ] Có bảng tổng hợp `CẦN XÁC MINH` ở cuối
- [ ] Tên feature bằng tiếng Anh, mô tả bằng tiếng Việt
- [ ] HTML cân tag (`<div>`/`</div>`, `<table>`/`</table>`, `<tr>`/`</tr>`), không tràn ngang, sơ đồ Mermaid render được
- [ ] `index.html` và `README.md` đồng bộ nội dung
- [ ] Đã nhúng `assets/spec-export.js` và `assets/spec-prototype.js` trước `</body>`, **không** dùng defer/async
- [ ] Thử xuất `.md` và `.xlsx` — bảng có rowspan phải bung đúng, sơ đồ Mermaid phải còn mã nguồn
- [ ] Thử **▶ Demo** — mọi luồng chạy được, `data-goto` (nếu có) đều dựa trên bằng chứng thật

---

## 🧪 7. KIỂM TRA HTML SAU KHI VIẾT

```bash
F=apps/<app>/index.html
echo "div:   $(grep -o '<div' $F|wc -l) / $(grep -o '</div>' $F|wc -l)"
echo "table: $(grep -o '<table' $F|wc -l) / $(grep -o '</table>' $F|wc -l)"
echo "tr:    $(grep -o '<tr>' $F|wc -l) / $(grep -o '</tr>' $F|wc -l)"
python -m http.server 8899 --bind 127.0.0.1   # rồi mở trình duyệt kiểm tra 4 view
```

**Hai lỗi kỹ thuật hay gặp, phải phòng sẵn:**
1. **Mermaid render ra 0×0** khi sơ đồ nằm trong container đang ẩn. Cách sửa: `startOnLoad: false`, chỉ `mermaid.run({nodes})` cho `.mermaid:not([data-processed])` trong view **đang hiện**, và dùng `setTimeout` chứ **không** dùng `requestAnimationFrame` (rAF không chạy khi tab ẩn).
2. **Grid blowout** khi bảng/code block rộng nằm trong CSS Grid. Cách sửa: `grid-template-columns: <sidebar> minmax(0, 1fr)`.

---

## 🚨 8. KHI NGƯỜI DÙNG NÓI "SPEC SAI" HOẶC "BẠN BỊA"

1. **Dừng ngay**, không viết tiếp.
2. **Thừa nhận cụ thể** đã bịa cái gì — liệt kê từng mục, không nói chung chung.
3. **Hỏi nguồn chuẩn**: mã nguồn / APK / ảnh chụp màn hình / Figma / link store.
4. Có nguồn rồi → chạy lại **toàn bộ 12 pass**, không vá từng chỗ.
5. Trình bày **bảng đối chiếu** "tôi đã ghi ⟷ thực tế trong build" trước khi viết lại.
