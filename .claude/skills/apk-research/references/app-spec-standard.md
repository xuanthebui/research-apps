# Antigravity Workspace Rule: App Specification Standard (Tiêu Chuẩn Đặc Tả Ứng Dụng)

Tất cả các tài liệu đặc tả ứng dụng trong repository này (và các app tương lai được tạo mới) PHẢI tuân thủ 100% bộ quy chuẩn kỹ thuật và định dạng dưới đây:

---

## 🏛️ 1. Cấu Trúc 4 Chế Độ Xem Độc Lập (4-View Modes Container Architecture)

Mỗi file `index.html` của ứng dụng trong thư mục `apps/<app-name>/` phải được tổ chức thành **4 View Containers độc lập**, chuyển đổi tức thì thông qua thanh Role Switcher trên Top Header:

1. **`view-all` (Master Overview):**
   * **Executive Summary Dashboard:** Metrics KPI, Target Audience, Core Value Proposition, Tech Highlights. Trạng thái luôn để `<span class="badge-pill badge-cyan">In Development</span>`.
   * **Bảng Phân Rã Chi Tiết Tính Năng (Feature Breakdown Matrix):** Bảng 3 cột phân rã toàn bộ tính năng và sub-features.
   * **Sơ đồ Room DB ERD:** Sơ đồ quan hệ thực thể SQLite/Room DB viết bằng Mermaid.js.
   * **Sơ đồ Screen Flow & Sitemap:** Luồng điều hướng giữa các màn hình.

2. **`view-po` (Product Owner & Functional Specs):**
   * Phân rã từ 8 đến 11 Features chính (`FEAT-01` đến `FEAT-11`).
   * Mỗi Feature bắt buộc có **Phone Mockup Wireframe (CSS thuần)** mô phỏng giao diện màn hình thật (Status bar, Dynamic Island / Notch, TopBar, Body Widget, Bottom Action Button, Nav Bar).
   * Bảng chi tiết từng Sub-feature của Feature đó với mã định danh chuẩn (`SF-XX.1`, `SF-XX.2`, v.v.).

3. **`view-dev` (DEV Technical Blueprint & Architecture):**
   * **Tech Stack & Libraries Manifest:** Bảng kê thư viện sản xuất kèm version cụ thể (`room-runtime`, `media3-exoplayer`, `camera2`, `coroutines`, `workmanager`, v.v.).
   * **Architecture & Data Flow:** Clean Architecture / MVVM Reactive Data Flow (UI Compose → ViewModel → UseCase → Repository → Room DB / Retrofit2).
   * **Room SQLite DDL Schema:** Mã SQL `CREATE TABLE` hoàn chỉnh, 100% executable với Primary Key, Foreign Key và Indexes.
   * **Preferences DataStore Keys:** Danh mục hằng số `PreferencesKey` quản lý cấu hình và trạng thái app.
   * **Proprietary Algorithms:** Code mẫu Kotlin thuật toán lõi (Physics Canvas, Blending PorterDuff, TDEE, AI Processing).

4. **`view-tester` (Tester QA Suite & Test Matrix):**
   * **Master Test Cases Matrix:** Bảng 25-35+ Test Cases (TC-01 đến TC-35+) với phân loại mức độ nghiêm trọng (`P0 Blocker`, `P1 Critical`, `P2 Major`).
   * **Gherkin BDD Scenarios:** Kịch bản kiểm thử hành vi `Feature` / `Scenario` / `Given-When-Then` cho toàn bộ các features.
   * **Resiliency, Process Death & Edge Cases:** Ma trận kiểm thử chống sập app khi mất mạng (Airplane mode), hủy tiến trình nền (`Don't keep activities`), thiếu quyền Camera/Mic, xoay màn hình và bộ nhớ đầy.

---

## 📋 2. Định Dạng Chuẩn Bảng Phân Rã Tính Năng (Feature Breakdown Matrix)

Bảng phân rã tính năng trong cả `index.html` và `README.md` PHẢI sử dụng đúng định dạng **3 Cột Tiêu Chuẩn**:

| Cột | Tên Cột | Nội Dung Quy Định |
| :--- | :--- | :--- |
| **Cột 1** | **Tính Năng (Feature)** | Tên nhóm tính năng lớn kèm phân loại / mã (ví dụ: `Origami (Gấp giấy truyền thống)`, `Onboarding & TDEE (Khởi tạo hồ sơ)`). Dùng `rowspan` gom nhóm các sub-features. |
| **Cột 2** | **Phân Hệ / Nhu Cầu (Sub-Feature / Need)** | Tên phân hệ hoặc nhu cầu cụ thể (ví dụ: `Profile Survey (Khảo sát 5 bước)`, `Multi-Item Vision`, `Tutorial (Step-by-step)`, `Shop (Virtual Items)`). |
| **Cột 3** | **Mô Tả Chi Tiết & Quy Tắc Nghiệp Vụ (Detailed Description & Business Logic)** | Mô tả chi tiết từng trường dữ liệu, công thức toán học, hành vi tương tác, thông số kỹ thuật (ví dụ: `5-Step Health Wizard: Giới tính (+5 nam / -161 nữ), Tuổi (12-99), Cân nặng (30-300kg ±0.1kg)...`). |

> [!IMPORTANT]
> **Quy Tắc Tinh Gọn:** Tuyệt đối **KHÔNG** đưa vào các cột như `EST (Dev)`, `Comparison / Trạng thái sẵn sàng`, hoặc các cột phân kỳ `MVP / V2 / V3` vào bảng phân rã tính năng trừ khi người dùng yêu cầu rõ ràng. Tập trung toàn bộ vào định nghĩa tính năng, logic và phân rã dữ liệu.

---

## ⚡ 3. Dynamic Sidebar Navigation & ScrollSpy Engine

JavaScript trong file `index.html` phải bao gồm:
1. **Dynamic Sidebar Injection:** Object `sidebarMenus` chứa HTML menu riêng biệt cho từng mode (`all`, `po`, `dev`, `tester`).
2. **ScrollSpy `IntersectionObserver`:** Tự động lắng nghe vị trí cuộn trang để gán class `active` cho mục menu sidebar tương ứng.
3. **Selected Highlight:** Khi người dùng click vào bất kỳ item nào trên Sidebar hoặc thẻ Feature, mục đó phải được thêm class `active` / `selected` ngay lập tức.

---

## 🎨 4. Design Aesthetics & Visual Excellence

- **Dark Theme Cao Cấp:** Nền tối hiện đại `#090d16`, `#0f172a`, card `#1e293b`, viền `#334155`.
- **Hệ Thống Badge Pills:** Đầy đủ màu sắc theo ngữ cảnh (`badge-cyan`, `badge-emerald`, `badge-indigo`, `badge-pink`, `badge-amber`, `badge-violet`).
- **Typography:** Font Google Fonts hiện đại (`Inter`, `Outfit`).
- **Status Badge:** Luôn hiển thị `In Development` cho các app đang trong quá trình phát triển đặc tả.

---

## 📄 5. Đồng Bộ Hóa Song Song (HTML ↔ Markdown)

Mỗi ứng dụng luôn có 2 file tài liệu:
1. `apps/<app-name>/index.html`: Giao diện Web tương tác 4 view modes, phone wireframes, dynamic sidebar.
2. `apps/<app-name>/README.md`: Tài liệu kỹ thuật Markdown hoàn chỉnh, có bảng 3 cột Feature Breakdown và mã nguồn chi tiết.
Cả 2 file phải luôn được đồng bộ nhất quán về mặt nội dung và cấu trúc.

---

## 📤 6. Xuất Tài Liệu (.md / .xlsx) — BẮT BUỘC CÓ

Mỗi `apps/<app>/index.html` **phải** nhúng module xuất dùng chung, đặt **ngay trước `</body>`**:

```html
<script src="../../assets/spec-export.js"></script>
```

> [!WARNING]
> **Không được thêm `defer` hay `async`.** Script phải chạy đồng bộ sau khi DOM parse xong nhưng **trước `DOMContentLoaded`**, để kịp chụp lại mã nguồn Mermaid — thư viện Mermaid sẽ thay `textContent` bằng SVG ngay khi render, chụp trễ là mất luôn mã nguồn sơ đồ.

Không cần sửa gì thêm trong app. Module tự dò cấu trúc chuẩn và tự chèn nút **⬇ Xuất** vào header.

| Lựa chọn | Kết quả |
| :--- | :--- |
| **Markdown — view hiện tại** | `.md` của đúng view đang xem |
| **Markdown — toàn bộ** | `.md` cả 4 view, giữ nguyên bảng, code block, Gherkin và **mã nguồn Mermaid** |
| **Excel — view hiện tại** | `.xlsx`, mỗi mục một sheet |
| **Excel — toàn bộ** | `.xlsx` tất cả bảng + **sheet MỤC LỤC** dẫn tới từng sheet |

### Bố cục file Excel — mỗi sheet là **một bảng dữ liệu phẳng**

Workbook **không** dán lại từng bảng HTML. Nguyên tắc: **một sheet = một bảng, một dòng header, lọc / sắp xếp / pivot được ngay**.

| Nguyên tắc | Vì sao |
| :--- | :--- |
| Bảng **cùng chữ ký cột** trên khắp tài liệu được **gom làm một** | Bảng "Buttons & Actions" lặp ở 11 feature → 1 sheet 123 dòng thay vì 11 header rời |
| Thêm cột đầu **`Mục`** ghi section gốc | Không mất ngữ cảnh sau khi gom; lọc theo feature bằng AutoFilter |
| Chữ ký cột được **chuẩn hoá** (bỏ phần trong ngoặc, bỏ dấu câu) | `Quy tắc nghiệp vụ` và `Quy tắc nghiệp vụ (trích từ build)` phải cùng một nhóm |
| Ô gộp `rowspan` được **lặp giá trị**, không merge | Merge làm hỏng AutoFilter và PivotTable |
| **Ghi chú** và **code block** tách sang sheet riêng | Chèn giữa bảng sẽ cắt đứt vùng lọc |

**Cách chia sheet:**

| Sheet | Gom từ |
| :--- | :--- |
| `Mục lục` | Tên sheet · nội dung · số dòng · số cột |
| `Overview` | View `all` — executive summary, metrics |
| `DEV Specs` | **Toàn bộ view PO** — nhóm cột lớn nhất (Buttons & Actions) |
| `List Feature` · `Sub-features` · `Dialogs` · `Dialog Catalog` · `Backend API` · `Remote config` · `Tech Stack` · `Manifest components` · `Assets` · `QA Test Cases` … | Theo tiêu đề section, rồi theo nội dung cột |
| `<bucket> — khác` | Nhóm nhỏ (**< 8 dòng** hoặc ngoài **top-3** của bucket) xếp chồng trong một sheet, mỗi bảng một caption vàng |
| `Ghi chú` | Mọi callout / note, kèm cột `Mục` |
| `Mã & Cấu hình` | Mọi `<pre>` / code block, kèm cột `Mục` |

> Ngưỡng `MIN_ROWS = 8` · `TOP_N = 3` giữ workbook ở mức đọc được — GlimAI ra **21 sheet** thay vì 33 sheet vụn.

**Định dạng ô:**

| Thành phần | Định dạng |
| :--- | :--- |
| Dòng 1 — tên bảng | Đậm size 12, nền xanh lá `D9EAD3`, merge hết chiều ngang |
| Dòng 2 — header cột | Đậm, chữ trắng trên nền xanh đậm `0B5394`, canh giữa, cao 28 |
| Cột `Mục` | Đậm, nền xám `EFEFEF` |
| Dòng chẵn | Nền `F7FAFD` (zebra) |
| Caption trong sheet `— khác` | Đậm, nền vàng `FFF2CC` |
| Toàn bộ ô | Wrap text, canh trên, viền mảnh `D0D7E2` |
| Mỗi sheet | **AutoFilter** trên dòng header + **freeze panes** tại `B3` (khoá cột `Mục` và 2 dòng đầu) |

**Hành vi đã xử lý sẵn:**
* `rowspan` / `colspan` bung thành lưới đầy đủ — Markdown dùng ký hiệu `^`, Excel lặp giá trị.
* `<br>` trong ô bảng đổi thành ` · ` khi xuất Excel (không xử lý sẽ dính chữ: *"FEAT-01First Open Flow"*).
* Độ rộng cột tính theo **phân vị 85** của độ dài nội dung, trần tăng dần theo vị trí cột (`5 · 26 · 34 · 46 · 62 · 70`). Lấy giá trị lớn nhất thì chỉ một ô mô tả dài là kéo mọi cột lên kịch trần, nhìn như nhau hết.
* Chiều cao dòng ước theo số dòng chữ sau khi wrap, trần 160.
* Tên sheet cắt theo **ranh giới từ** (28 ký tự), trùng thì thêm số thứ tự; không có caption thì suy từ nội dung cột.
* **ExcelJS** (không phải SheetJS — bản cộng đồng của SheetJS không hỗ trợ định dạng ô) **chỉ tải khi bấm xuất Excel**; không tải được thì **tự lùi về CSV**.
* Gọi được từ console: `SpecExport.md('full')` · `SpecExport.xlsx('current')` · `SpecExport.plan('full')`.

---

## 🎬 7. Prototype Tương Tác (Figma-style) — BẮT BUỘC CÓ

Nhúng module thứ hai, ngay sau module xuất:

```html
<script src="../../assets/spec-prototype.js"></script>
```

Module biến wireframe tĩnh thành **bản demo bấm được**: mở overlay, phóng to khung, bấm nút trong khung để nhảy sang khung kế, có thanh bước, phím `←` `→` `Esc`, và ô chọn luồng theo từng feature.

**Tự dò, không cần khai báo:**

| DOM có sẵn | Được hiểu là |
| :--- | :--- |
| `.wf-flow` hoặc `.wireframe-container` | Một **luồng** (flow) |
| `.phone-mockup` | Một **khung** (frame) |
| `.wf-step-label` · `.wf-step-caption` | Nhãn và chú thích của khung |
| `.wf-btn-primary` · `.wf-btn-gold` · `.wf-btn-outline` · `.wf-list-item.sel` · `.wf-chip.active` · `.wf-nav-item` | **Hotspot** — bấm để sang khung kế |

Nút **▶ Chạy demo luồng này** tự chèn phía trên mỗi wireframe; nút **▶ Demo** trên header mở từ luồng đầu tiên.

### Liên kết chéo giữa các luồng — `data-goto`

```html
<div class="wf-box"
     data-goto="po-feat-03#1"
     data-goto-label="home_scr_tool_click">🎬 AI Video</div>
```

* Cú pháp: `"<id-của-spec-section>#<số-thứ-tự-khung-tính-từ-1>"`. Bỏ phần `#n` thì nhảy vào khung đầu.
* `data-goto-label` hiện thành nhãn nhỏ trên hotspot khi bật *Hiện vùng bấm*.

> [!CAUTION]
> **Luật không bịa áp dụng cho cả prototype.**
> Chỉ thêm `data-goto` khi điều hướng đó **có bằng chứng trong bản build** — một sự kiện analytics (`home_scr_tool_click`), một khoá Remote Config (`rc_premium_onboarding_first`), hoặc một `startActivity` đọc được.
> `data-goto-label` **nên đặt đúng tên sự kiện thật**, không đặt tên tự nghĩ.
> Điều hướng chưa xác minh được thì **để nguyên luồng tuyến tính**, đừng vẽ mũi tên tưởng tượng.

### Module cũng sửa một lỗi có sẵn của bộ template

Header thật cao hơn giá trị `65px` mà CSS neo cứng cho `aside.sidebar` (thực tế 79–137px tuỳ số nút và độ rộng màn hình), làm phần đầu sidebar bị header che khi cuộn. Module tự đo chiều cao header và đồng bộ lại `top` / `height` của sidebar cùng `scroll-margin-top` của mọi section, theo dõi bằng `ResizeObserver`.
