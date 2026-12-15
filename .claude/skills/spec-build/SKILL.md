---
name: spec-build
description: Use when a research brief or APK evidence pack of a reference/competitor app (RESEARCH mode) must become a deliverable for other people — the 4-view app specification (apps/<name>/index.html + README.md), an Excel workbook of the survey and brief tables, or a slide deck for a meeting. Use when the user asks to hand research to dev, write a spec, export to xlsx, or make slides from a brief.
---

# Spec Build — Biến brief thành thứ giao được

Ba đầu ra, chọn theo người nhận:

| Người nhận | Đầu ra | Cách làm |
| :--- | :--- | :--- |
| Dev / Tester | Spec 4 view `index.html` + `README.md` | Mục A |
| Team / lưu trữ | `.xlsx` bảng phẳng | Mục B |
| Họp / báo cáo | `.pptx` | Mục C |

**Bước −1 — xác định loại spec** ([`spec-standard.md`](../../rules/spec-standard.md) §0):
- Spec **app mình clone từ app mẫu** → dừng skill này, chuyển sang **`clone-spec`** (UI lấy từ Figma + prototype).
- Spec **app mẫu (RESEARCH)** → tiếp tục, nhưng phải qua **cổng capture**: `03-survey/screen-catalog.md` đủ mọi màn chụp từ emulator, mỗi màn có giải thích flow (vào bằng gì · làm gì · nút đi đâu · ad). Còn `CHƯA CHỤP` chưa được PO chấp nhận → quay lại crawl, không dựng spec.

**Điều kiện vào:** đã có `02-evidence/evidence-pack.md` và `04-brief/research-brief.md` đã qua `brief-audit`. Chưa qua audit thì đừng dựng spec — sai sót sẽ nhân lên.

---

## A · Spec 4 view

Viết vào `apps/<tên-app>/` của chính workspace này gồm `index.html` + `README.md`, **hai file phải luôn đồng bộ**. Spec nằm cạnh evidence và brief của cùng app — không còn repo riêng.

**Bước 0 — bắt buộc: sinh khung bằng script trước, AI chỉ viết phần còn trống** (tiết kiệm token đầu ra — phần lớn spec là bảng số liệu máy điền được):

```bash
python .claude/skills/apk-research/tools/bin/specgen.py app apps/<tên-app>
grep -n 'CẦN VIẾT TIẾP' apps/<tên-app>/index.html     # danh sách đúng những ô Claude cần viết
```

Sau đó **chỉ `Edit` từng section `CẦN VIẾT TIẾP`** (xem mục A2) — không `Write` lại cả file, không chép lại phần script đã điền. Spec viết tay đã có sẵn (không có dấu `generated-by: specgen`) → giữ nguyên, sửa bằng `Edit`, không chạy `--force` nếu PO chưa đồng ý.

Đọc trước khi viết, đừng viết lại từ đầu:
- [`.claude/rules/spec-standard.md`](../../rules/spec-standard.md) — chuẩn **trình bày** (bản bắt buộc)
- [`references/app-spec-standard.md`](../apk-research/references/app-spec-standard.md) — bản đầy đủ: bố cục Excel, prototype, ERD
- Spec mẫu đã hoàn chỉnh (nếu workspace có — `apps/` không nằm trong git): `apps/ai-video-studio/`, `apps/vivago-ai/` — học **cấu trúc**, đừng chép nội dung

Xong spec → thêm một thẻ app vào portal `index.html` ở gốc, rồi chạy skill `spec-check`.

### Bốn view · bảng phân rã 3 cột · 5 tầng mỗi feature

Theo `spec-standard.md` §1–§3 (view-all · view-po · view-dev · view-tester; số lượng là khung, không phải chỉ tiêu; không thêm cột `EST`/`MVP` khi PO chưa yêu cầu).

### Evidence pack đổ vào đâu

| Pass | Đổ vào |
| :--- | :--- |
| 2, 3 | `view-dev` — bảng thư viện, quyền, component |
| 4 | `view-all` screen flow · `view-po` danh sách màn và nút mỗi wireframe |
| 5 | Chữ hiển thị trong wireframe — **lấy nguyên văn `strings.xml`**, không tự đặt |
| 6 | Bảng Dialogs dưới mỗi wireframe |
| 7 | `view-dev` — endpoint |
| 8 | `view-dev` DDL + `view-all` ERD |
| 9, 10 | `view-po` — luồng kiếm tiền, vị trí quảng cáo (**tên vị trí, không phải ID**) |
| 11 | Số đếm thật: shader, font, ngôn ngữ |
| 12 | Bảng tổng hợp `CẦN XÁC MINH` cuối tài liệu |

Mỗi wireframe kèm ngay dưới **bảng Buttons & Actions** (nút → màn → event → hành vi) và **bảng Dialogs**. Nút không có event → ghi `không có event`, **không bịa**.

### Module dùng chung, `data-goto`, bẫy kỹ thuật

`spec-export.js` + `spec-prototype.js` ngay trước `</body>`, **không** `defer`/`async`; `data-goto` chỉ khi có bằng chứng điều hướng; bẫy Mermaid 0×0 / grid blowout — tất cả ở `spec-standard.md` §4–§6.

### Kiểm tra trước khi giao

Chạy skill **`spec-check`** — cân tag, 4 view, module, portal, `INDEX.md`, cộng phần kiểm tay (xuất thử, ▶ Demo).

---

## A2 · Chi tiết `specgen.py` (bước 0 của mục A)

Sinh khung spec 4 view từ evidence pack bằng script (điểm xuất phát cho mục A):

```bash
python .claude/skills/apk-research/tools/bin/specgen.py app   apps/<app-name>   # -> apps/<app-name>/index.html
python .claude/skills/apk-research/tools/bin/specgen.py index .                 # -> research-index.html (portal index.html viết tay giữ nguyên)
python -m http.server 8899 --bind 127.0.0.1                                     # mở xem
```

**Script điền sẵn phần có bằng chứng** — KPI, screen flow, quyền, endpoint, bảng Room, vị trí quảng cáo, Remote Config production, bảng vùng mù.

**Script để trống phần cần đọc hiểu**, đánh dấu `CẦN VIẾT TIẾP` kèm 3 dòng *cần gì · vì sao script không sinh được · ai lấp được*:

| Section | Vì sao script không tự sinh |
| :--- | :--- |
| `sec-features` — phân rã tính năng 3 cột | phân rã là đọc hiểu, script chỉ đếm được chuỗi |
| `sec-wireframe` — phone mockup + Buttons & Actions | phải ghép tên màn (pass 4) với chữ thật (pass 5) và bố cục quan sát được |
| `sec-qa` — test case TC-01… + Gherkin | bám luồng nghiệp vụ, cần có phân rã tính năng trước |
| `sec-resiliency` — ma trận lỗi | hành vi khi lỗi chỉ quan sát được trên máy thật |

Đây là ranh giới cố ý: **máy điền cái chứng minh được, Claude viết cái cần phán đoán.** Đừng để script bịa.

Chạy `specgen.py index .` lại mỗi khi thêm app mới.

> Script **từ chối ghi đè** `index.html` viết tay (không có dấu `<!-- generated-by: specgen -->` ở cuối file). Chỉ thêm `--force` khi PO đồng ý bỏ bản viết tay.

---

## B · Excel

Từ brief / phiếu khảo sát:

```bash
python .claude/skills/apk-research/tools/bin/md2xlsx.py 04-brief/research-brief.md 05-export/research.xlsx
```

Mỗi bảng Markdown thành một sheet, có AutoFilter + freeze panes. Bảng cùng chữ ký cột được gom làm một, thêm cột `Mục` ghi section gốc.

Từ spec 4 view: dùng nút **⬇ Xuất** sẵn có trên trang (ExcelJS) — đừng viết lại bộ xuất.

---

## C · Slide

Dùng skill `pptx` (hoặc `slides` nếu muốn HTML). Cấu trúc 8 slide bám đúng 8 mục của brief:

app tham khảo · bài toán họ giải · tính năng cốt lõi · mô hình kiếm tiền **+ đánh đổi cụ thể** · 3 điều nên học · 3 điều không bắt chước · 3 khoảng trống · **câu chưa trả lời được**.

Slide cuối đừng bỏ. Đó là slide người nghe sẽ hỏi.

---

## Ranh giới

Spec của **app bên mình** → trích thoải mái từ build.

Spec / slide về **app đối thủ** → mô tả cơ chế, không nhúng nguyên văn chữ hiển thị, icon, ảnh. Không paste ad-unit ID thật vào tài liệu sẽ chia sẻ.

## Luật không bịa vẫn áp dụng nguyên vẹn

Spec dài hơn brief nên cám dỗ lấp chỗ trống cũng lớn hơn. Ô nào không có bằng chứng → `CẦN XÁC MINH` kèm đủ 3 phần, và gom hết vào bảng tổng hợp cuối tài liệu.

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
