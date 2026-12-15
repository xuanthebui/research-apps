# Rule: Spec Standard (Chuẩn Trình Bày Spec 4 View)

> **Áp dụng cho:** Claude Code khi viết, sửa hoặc kiểm tra `apps/<app-name>/index.html` + `README.md`.
> **Kích hoạt tự động khi:** chạy `spec-build`, `spec-check`, hoặc sửa bất kỳ spec nào trong `apps/`.
> **Quan hệ với rule khác:** rule này quy định **cách trình bày**. [`evidence-standard.md`](./evidence-standard.md) vẫn quyết định **cái gì được viết** — trình bày đẹp không cứu được một con số bịa.
> **Nguồn gốc:** rút gọn từ `app-spec-standard.md`. Bản đầy đủ — bố cục Excel, định dạng ô, ERD pan/zoom: [`../skills/apk-research/references/app-spec-standard.md`](../skills/apk-research/references/app-spec-standard.md).

## 0. Hai loại spec — xác định trước khi viết dòng nào

| Loại | Khi nào | Nguồn UI | Skill |
| :--- | :--- | :--- | :--- |
| **RESEARCH** | Spec app mẫu / đối thủ | **Screenshot emulator đầy đủ mọi màn** của app mẫu | `spec-build` |
| **CLONE** | Spec app mình, clone từ app mẫu (giống hết trừ onboarding / khác flow nhẹ) | **Figma của team** — chưa có thì yêu cầu designer làm, không tự vẽ | `clone-spec` |

**CLONE — giao diện bám sát app mẫu:** style gần như giống, primary chỉ lệch nhẹ cùng sắc, bố cục đổi nhẹ, cấm restyle hoạt hình. Splash · Onboarding (Language + Intro + đánh giá) · Premium · Welcome back là **khuôn cứng** — luồng và bố cục cố định, app mới chỉ đổi màu primary / ảnh / chữ / khoá ad, đổi khác phải có trong `clone-delta`; theo khuôn origami; Language: System language đầu tiên + cờ tròn, loading khi mới vào màn Language = đang tải native ad, chưa chọn ngôn ngữ nào (chữ hiển thị vẫn là "Loading languages…"); Next → Intro. Intro hai khuôn (có ad / không ad = CTA dưới cùng) + trang đánh giá (ảnh + tiêu đề + CTA → In-App Review API). Paywall đáy: Auto Renewable + disclaimer + Terms · Restore · Privacy. Chi tiết: skill `clone-spec` §Luật.

**CLONE — sườn đầu ra là bắt buộc, không phải gợi ý.** Một trang HTML tự chứa theo khuôn `pdf_specs.html`, sườn chuẩn ở [`../skills/clone-spec/template/spec-body.skeleton.html`](../skills/clone-spec/template/spec-body.skeleton.html): 8 tab đúng thứ tự `overview · proto · flow · screens · events · ds · ads · dev`, 16 anchor id cho JS, tab Dev đủ 5 mục (Kiến trúc · DDL · API · Trạng thái mỗi màn · CẦN XÁC MINH), header khai báo `clone-of:`, tab Tổng quan có bảng `clone-delta`. `build_clone_spec.py` **chặn build** khi thiếu — không được viết tay `index.html` hay tự dựng khung khác. Khởi tạo: `build_clone_spec.py apps/<app> --init`; kiểm: `--check`.

Không rõ loại → hỏi PO. Ghi loại vào `_state.json` (`"spec_mode": "research" | "clone"`).

### Cổng bắt buộc cho RESEARCH — capture đủ mới được viết spec

#### Bước A — Phân tích trước khi capture: lập danh sách màn/view/case DỰ KIẾN

Trước khi chạm emulator, dựng `03-survey/screen-expected.md` từ evidence. Mỗi nguồn dưới đây sinh ra các dòng dự kiến, **kể cả nhánh phụ**:

| Nguồn trong build | Sinh ra case gì |
| :--- | :--- |
| Activity trong Manifest (đã lọc SDK) | mỗi Activity ≥ 1 màn |
| Registry analytics `*_scr` (pass 4) | mỗi màn một dòng |
| `res/layout/dialog_*`, `*bottom_sheet*`, `layout_*` | mỗi dialog / sheet một dòng |
| Chuỗi theo tiền tố trong `strings.xml` (pass 5) | toast, validate (`*_required`, `at_least_*`), empty (`empty_*`, `no_*`), lỗi (`*_failed`, `oops`, `no_internet`, `cannot_open_*`), xác nhận xoá/đổi tên, giới hạn (`*_limit_*`) |
| Remote Config (`enable_*`, `rc_*`, `*_ads_*`) | mỗi cờ bật/tắt → một biến thể màn; mỗi placement ad → một lần bung |
| Quyền trong Manifest | popup xin quyền + nhánh **từ chối** + nhánh **từ chối vĩnh viễn → Cài đặt** |
| Notification / alarm / receiver | mỗi mẫu thông báo + màn mở ra khi bấm |
| Luồng gỡ app / feedback / rate | mỗi nhánh (sao cao / sao thấp) |
| Endpoint backend (pass 7) | mỗi endpoint có màn hiển thị hay không |

Với **mỗi màn chính**, liệt kê đủ 8 trạng thái: lần đầu · có dữ liệu · rỗng · loading · lỗi mạng · lỗi xử lý · đang bị khoá (ad/premium) · sau khi mở khoá. Trạng thái không áp dụng → ghi `không áp dụng` + lý do, không bỏ trống.

Mỗi dòng dự kiến ghi luôn **cách ép ra trạng thái đó** trên emulator:

| Cần ép | Cách |
| :--- | :--- |
| Lần đầu | `pm clear <pkg>` |
| Có dữ liệu / đủ điều kiện | tạo dữ liệu qua UI, `adb push` file mẫu (ảnh có mặt + không có mặt, PDF…) |
| Rỗng | `pm clear` rồi vào thẳng màn |
| Mất mạng | **Tự động, chặn riêng app theo UID** (máy root, adb không rớt): `U=$(dumpsys package <pkg> \| grep -m1 -o 'userId=[0-9]*')` → `su -c 'iptables -I OUTPUT -m owner --uid-owner $U -j REJECT'` (lặp lại cho `ip6tables`); bật lại bằng `-D`. Không dùng `svc wifi disable` trên LDPlayer (adb đi qua mạng ảo → rớt) |
| Từ chối quyền | `pm revoke <pkg> <perm>` rồi mở lại luồng |
| Biến thể cờ RC | sửa file `files/frc_*` trong data app (root) hoặc ghi rõ không ép được |
| Thông báo | `cmd alarm` / đổi giờ máy để kích alarm |
| Lần mở thứ 2 / resume | `am force-stop` rồi mở lại · HOME rồi quay lại |

#### Bước B — Crawl tới khi đủ 100%

Crawl (crawl có hỗ trợ, `runtime-probe` §Crawl) **đối chiếu từng dòng** của `screen-expected.md`, ghi kết quả vào `03-survey/screen-catalog.md` — **một dòng một màn/trạng thái**:

| # | screen-id | Ảnh | Vào bằng cách nào | Màn này làm gì | Mỗi nút → đi đâu | Ad trên màn (khoá RC) | Ghi chú |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

- Phủ: mọi Activity trong Manifest có thể mở được, mọi tab/sheet/dialog, mọi popup xin quyền, mọi lần bung ad, empty/loading/error, luồng lần đầu (`pm clear`) **và** lần mở thứ hai.
- **Độ phủ = số dòng dự kiến đã chụp ÷ tổng dòng dự kiến. Chưa đạt 100% thì chưa dừng crawl** — quay lại ép trạng thái theo bảng ở Bước A. Báo PO độ phủ sau mỗi lượt crawl.
- Chỉ được ghi `CHƯA CHỤP` khi **đã thử hết cách ép** trong Bước A mà vẫn không ra (ví dụ cần server bật cờ, cần WhatsApp/máy thật, cần tài khoản Play). Dòng đó phải ghi: đã thử những cách nào · vì sao không ra · ai/thiết bị nào mở giúp. Còn dòng `CHƯA CHỤP` mà chưa được PO chấp nhận từng dòng → **không dựng spec**.
- Thấy màn mới lúc crawl mà không có trong danh sách dự kiến → thêm vào `screen-expected.md` (đánh dấu `phát hiện khi crawl`) và tìm nguồn của nó trong build — đó là dấu hiệu Bước A còn sót nguồn.
- **Mỗi màn: cuộn tới cuối và test hết mọi view** (từng section, carousel, list, tab con, nút) — không dừng ở phần nhìn thấy đầu tiên. Màn có **native/banner collapse** che nội dung → đóng/thu ad trước, rồi chụp + test tiếp phần bị che.
- **Lượt offline bắt buộc**: tắt mạng rồi đi lại **mọi màn chính** (home, search, các feature gọi API, paywall, cài đặt…), chụp UI lỗi mạng / nút thử lại / ad không load; mỗi màn thành một TC offline trong `view-tester` (bảng Resiliency). Trên LDPlayer **không dùng `svc wifi disable`** — adb đi qua mạng ảo nên rớt kết nối; dùng chặn iptables theo UID ở bảng Bước A — tự động, không cần PO bấm. Lưu ý: Play Store vẫn có mạng → sheet billing vẫn bung khi app offline, **không bấm mua**.
- **Thao tác như người thật, chọn theo loại view** — chụp trạng thái *sau khi* thao tác, không chỉ màn tĩnh:

  | Loại view | Thao tác bắt buộc (adb) |
  | :--- | :--- |
  | Canvas vẽ / cọ | `input swipe` nhiều nét (đường cong ghép nhiều đoạn), đổi cọ/màu/cỡ rồi vẽ tiếp, tẩy, undo/redo |
  | Layer kéo thả / sticker trên canvas | kéo (`swipe` chậm), xoay/scale bằng handle, xoá, nhân bản, đổi thứ tự layer |
  | Ô nhập chữ | gõ chữ thật, chữ dài, để rỗng rồi bấm xác nhận (validate) |
  | List / grid / carousel | cuộn tới cuối, vuốt ngang carousel, mở 1 item |
  | Slider / bộ chọn | kéo tới min, max, giữa |
  | Crop / chọn vùng | kéo góc khung, xác nhận |
  | Nút có trạng thái | bấm 1 lần, bấm nhanh liên tiếp (spam), giữ lâu |

  Mỗi thao tác một ảnh, tên ghi rõ hành động (`<n>-draw-after-strokes.png`).
- Cột "Màn này làm gì" + "Mỗi nút → đi đâu" là **giải thích flow từng màn** — viết từ quan sát, không từ suy đoán.
- `view-po` của spec RESEARCH dùng catalog này làm khung: mỗi feature trỏ tới các dòng catalog của nó.

### Luật design cho spec CLONE

| Luật | Chi tiết |
| :--- | :--- |
| Ngôn ngữ design | Toàn bộ chữ trong design **tiếng Anh** (artboard, tiêu đề, ghi chú, legend) |
| Font | Lấy font UI từ `res/font` của app mẫu; fallback Google Font gần nhất |
| Vị trí ad | Giữ y app mẫu (banner **dưới** bottom nav, dùng chung mọi tab) trừ khi có trong `clone-delta`. Language + Intro luôn native **medium** |
| Gói Premium | Luôn 2 gói **Weekly + Yearly** |
| Hình ảnh | Ảnh Intro · Premium · trang đánh giá = PNG tạo bằng Gemini `nanobanana` (`03-design/images/`); cờ ngôn ngữ = icon cờ tròn thật (`flag-icons`); Welcome back có Lottie (`03-design/lottie/`). Cấm để SVG vẽ tạm ở các màn này |
| Design token | Canvas có artboard bảng token (màu, chữ, radius, spacing, component) |

## 1. Hai file, một nội dung

| File | Vai trò |
| :--- | :--- |
| `apps/<app>/index.html` | Web 4 view, wireframe, sidebar, prototype |
| `apps/<app>/README.md` | Cùng nội dung dạng Markdown, cùng bảng phân rã 3 cột |

Sửa một file mà không sửa file kia = spec lệch. Hai file **luôn đồng bộ**.

## 2. Bốn view

| View | Bắt buộc có |
| :--- | :--- |
| `view-all` | Dashboard KPI · bảng phân rã 3 cột · ERD Room (Mermaid, tab theo domain) · screen flow |
| `view-po` | 8–11 feature `FEAT-01…` · mỗi feature một **phone mockup CSS thuần** · bảng `SF-XX.n` · bảng **Buttons & Actions** + **Dialogs** dưới mỗi wireframe |
| `view-dev` | Thư viện **kèm version thật** · kiến trúc · DDL `CREATE TABLE` chạy được · DataStore keys · endpoint |
| `view-tester` | 25–35+ `TC-xx` mức `P0/P1/P2` · Gherkin · ma trận resiliency & process death |

Số lượng ở trên là **khung trình bày**, không phải chỉ tiêu: app chỉ có 5 feature trong build thì ghi 5, đừng độn cho đủ 8.

## 2b. Mỗi feature đủ 5 tầng — cấm viết sơ sài

Mỗi `FEAT-XX` phải đi qua đủ 5 tầng. Cấm từ mơ hồ kiểu *"mượt mà"*, *"tải nhanh"*, *"hiện popup"* — thay bằng con số, tên màn, tên event.

| Tầng | Nội dung | Lấy từ đâu |
| :--- | :--- | :--- |
| 1 · PO business rules | User story, tham số số liệu, cơ chế thưởng / kinh tế | Pass 5, 9, 10 + khảo sát tay |
| 2 · UI wireframe | Phone mockup + trạng thái loading / empty / error | Pass 4, 5, 6 + `03-survey/` |
| 3 · Dev | Class thật, bảng Room, endpoint, thuật toán | Pass 2, 7, 8 |
| 4 · QA Gherkin | Given-When-Then, positive / negative, mức P0–P2 | Suy từ tầng 1–3 |
| 5 · Resiliency | Mất mạng, từ chối quyền, spam click, process death | Chỉ khảo sát tay mới ra |

> **Đủ tầng ≠ được lấp tầng.** Tầng nào không có bằng chứng thì ô đó ghi `CẦN XÁC MINH` đủ 3 phần — chi tiết bịa còn tệ hơn sơ sài. Đặc biệt tầng 5 và trạng thái lỗi ở tầng 2: chưa khảo sát tay thì để trống có nhãn.

## 2c. Bắt buộc có: screenshot thật + screen-flow kèm kịch bản ad + data model

Spec app quảng cáo (IAA) chỉ "đủ" khi có **4 thành phần runtime** này (dựng từ `runtime-probe` + crawl có hỗ trợ, xem [`research-workflow.md`](./research-workflow.md) §1 bước 1c/2):

| Thành phần | Nguồn | Yêu cầu |
| :--- | :--- | :--- |
| **Screenshot inventory** | `03-survey/screens/*.png` chụp bằng `adb exec-out screencap` | Mỗi màn + **mỗi popup xin quyền** + **mỗi lần bung ad** một ảnh, đặt tên theo thứ tự luồng. Gồm cả empty/loading/error state |
| **Screen flow** (Mermaid) | Manifest (danh sách Activity) + luồng quan sát | Vẽ cạnh chuyển màn; **chú thích ad trên mỗi node** (vị trí nào bung ở đâu) |
| **Bản đồ kịch bản ad** | Remote Config production (`item_config`/`placement_config`/`ads_config`) | Bảng: loại (open/inter/native/banner/reward) × vị trí × khi nào bung × bật/tắt. **Trích nguyên văn khoá RC**, không đoán |
| **Data model** | `02-evidence/local-data/` (root pull) + `runtime/*.jsonl` (API) | DB/prefs local app thực ghi gì + API thật app gọi (SDK vs backend riêng) |

Luật quan trọng cho app chạy trên **emulator**: AdMob ra **"Test Ad"** → ghi rõ "nội dung ad là test, vị trí/kịch bản là thật (đọc từ RC)". App bọc **PairIP** → Frida spawn bị chặn, dùng `--attach`; nêu rõ chỗ nào chưa trace được là `CẦN XÁC MINH`.

## 3. Bảng phân rã đúng 3 cột

`Tính Năng` · `Phân Hệ / Nhu Cầu` · `Mô Tả Chi Tiết & Quy Tắc Nghiệp Vụ` — dùng `rowspan` gom nhóm.
**Không** thêm cột `EST`, `Trạng thái`, `MVP/V2/V3` trừ khi PO yêu cầu rõ.

## 4. Tài nguyên dùng chung — không chép, không viết lại

| File | Nhúng thế nào |
| :--- | :--- |
| `assets/spec-theme.css` | `<link rel="stylesheet" href="../../assets/spec-theme.css">` |
| `assets/spec-export.js` | Ngay trước `</body>`, **không** `defer`/`async` (phải chụp mã Mermaid trước khi render) |
| `assets/spec-prototype.js` | Ngay sau `spec-export.js` |

`assets/spec-theme-standalone.css` là bản gộp theme + style inline, dành cho trang **không** dùng bộ template (ví dụ trang do `specgen.py` sinh) — spec viết tay dùng `spec-theme.css`.

## 5. Luật không bịa áp dụng cả cho phần trình bày

- Chữ trong wireframe lấy **nguyên văn** từ `strings.xml` (trong evidence pack). Khi đưa ra ngoài team thì thay bằng mô tả chức năng — xem ranh giới ở `research-workflow.md` §6.
- Nút không có sự kiện analytics → ghi `không có event`.
- `data-goto` chỉ thêm khi có bằng chứng điều hướng (event, khoá Remote Config, `startActivity` đọc được). Không có → luồng tuyến tính.
- Cuối tài liệu luôn có **bảng tổng hợp** mọi `CẦN XÁC MINH`.

## 6. Bẫy kỹ thuật đã gặp

| Bẫy | Cách phòng |
| :--- | :--- |
| Mermaid render 0×0 / bị dính chùm trong tab ẩn | `startOnLoad: false`; lưu `data-mermaid-raw`; chỉ `mermaid.run({nodes})` trên pane đang hiện; `setTimeout` 30–50ms, không `requestAnimationFrame` |
| Grid blowout khi bảng/code rộng | `grid-template-columns: <sidebar> minmax(0, 1fr)` |
| Sidebar bị header che | Đã sửa sẵn trong `spec-prototype.js` (đo header bằng `ResizeObserver`) — đừng neo cứng `top: 65px` |
| `specgen.py` ghi đè spec viết tay | Script tự từ chối nếu file không có dấu `<!-- generated-by: specgen -->`; chỉ dùng `--force` khi PO đồng ý |

## 7. Portal

`index.html` ở gốc là portal viết tay liệt kê mọi spec. Thêm app mới → thêm một thẻ `product-card` vào portal **và** một dòng vào `INDEX.md`. Xem thử: `preview_start` cấu hình `portal` trong `.claude/launch.json` (cổng 8899).
