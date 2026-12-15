---
name: clone-spec
description: Use when the PO wants the spec for OUR OWN app that is cloned from an already-researched reference app — "spec app mình", "clone app X", "làm app giống app mẫu nhưng đổi onboarding", "spec bản clone" — same features as the reference except onboarding and light flow changes. Do NOT use for researching a competitor app (that is spec-build, RESEARCH mode).
---

# Clone Spec — Spec app mình, clone từ app mẫu

Hai loại spec trong workspace (chi tiết: [`spec-standard.md`](../../rules/spec-standard.md) §0):

| | **RESEARCH** — app mẫu | **CLONE** — app mình (skill này) |
| :--- | :--- | :--- |
| Nguồn UI | Screenshot emulator của app mẫu | **Figma của team** — không lấy UI app mẫu |
| Nguồn nghiệp vụ | Evidence build + crawl | Kế thừa spec RESEARCH + **bảng khác biệt** |
| Prototype | Wireframe CSS từ screenshot | **Bấm được, dựng từ frame Figma** |
| Thư mục | `apps/<app-mẫu>/` | `apps/<app-mình>/` có `clone-of` trỏ về app mẫu |

## Cổng vào — thiếu cái nào thì DỪNG, không viết spec

1. **App mẫu đã có spec RESEARCH đủ capture.** Kiểm `apps/<app-mẫu>/03-survey/screen-catalog.md` tồn tại và không còn dòng `CHƯA CHỤP`. Chưa có → chạy `apk-research` mode RESEARCH cho app mẫu trước.
2. **Link Figma.** Hỏi PO bằng `AskUserQuestion`: có link file Figma chưa?
   - **Chưa có** → *không* tự vẽ UI thay designer. Sinh `apps/<app-mình>/00-input/figma-request.md`: danh sách mọi màn cần thiết kế (lấy từ `screen-catalog.md` của app mẫu, trừ màn bị bỏ, cộng màn mới trong bảng khác biệt), mỗi màn ghi trạng thái cần vẽ (default / loading / empty / error / popup quyền / slot ad + kích thước). Giao PO file đó, ghi `_state.json` = `waiting_figma`, dừng.
   - **Có** → ghi link vào `00-input/figma.md`, đi tiếp.
3. **Bảng khác biệt** — hỏi PO (gộp một lần) và ghi `00-input/clone-delta.md`:

| Hạng mục | App mẫu | App mình | Lý do |
| :--- | :--- | :--- | :--- |
| Onboarding (số trang, có ad không, có review không) | … | … | … |
| Luồng X đổi thứ tự / bỏ bước | … | … | … |
| Vị trí ad thêm / bớt | … | … | … |

Mặc định: **mọi thứ không có trong bảng = giống hệt app mẫu**. Không tự sáng tác khác biệt.

## Trình tự

1. **Nạp:** `research-memory` (đọc) + spec RESEARCH của app mẫu (`README.md`, `screen-catalog.md`, `screen-flow-and-ads.md`, Remote Config).
2. **Đọc Figma qua Figma MCP** (load skill `figma-use` nếu cần ghi; chỉ đọc thì không cần):
   - `get_metadata` cả file → danh sách frame.
   - Mỗi frame: `get_screenshot` → lưu `apps/<app-mình>/03-design/frames/<NN>-<screen-id>.png`; `get_design_context` cho nút/chữ/token; `get_variable_defs` một lần cho design token.
   - Lập `03-design/frame-map.md`: frame Figma (node-id) ⟷ `screen-id` của app mẫu ⟷ trạng thái. Màn trong catalog không có frame → `CẦN XÁC MINH` (*thiếu frame · designer chưa vẽ · designer trả lời*). Frame không khớp màn nào → hỏi PO, không tự gán.
3. **Dựng spec** `apps/<app-mình>/index.html` + `README.md` theo `spec-standard.md`, với khác biệt:
   - Đầu trang: `clone-of: <app-mẫu>` + link Figma + bảng `clone-delta`.
   - `view-po`: wireframe **là ảnh frame Figma** (không vẽ lại CSS, không dùng screenshot app mẫu). Bảng Buttons & Actions lấy nút từ `get_design_context`; event/hành vi kế thừa từ spec mẫu, dòng nào thuộc delta thì đánh dấu `ĐỔI`/`MỚI`.
   - `view-dev`: kế thừa kiến trúc/DDL/RC của app mẫu làm **đề xuất** (nhãn `Đề xuất (từ app mẫu)`), cộng design token từ Figma.
   - `view-tester`: TC kế thừa + TC riêng cho mọi dòng delta (ưu tiên onboarding = `P0`).
4. **Prototype bấm được** — `03-design/prototype.html` (và nhúng vào `view-po`): mỗi frame Figma là một màn, hotspot `<a data-goto>` đặt theo toạ độ nút trong `get_design_context`; luồng theo screen-flow của app mẫu đã áp delta; slot ad hiện ô giả có tên khoá RC. Dùng `assets/spec-prototype.js`. Kiểm trong browser pane: bấm hết mọi luồng, 0 lỗi console.
   - **Template 1 file HTML** (style + ảnh + prototype nhúng sẵn, mở thẳng không cần file nào khác) — xem §Sườn bắt buộc bên dưới. Không sửa tay `index.html` — sửa nguồn rồi build lại.
   - **Full screen để chạy**: nút `⛶ Full screen` trên thanh prototype, hoặc mở `index.html#run`. Esc thoát · ←/Backspace = Back.
5. **`spec-check`** → thêm thẻ portal + dòng `INDEX.md` (cột thể loại ghi `clone of <app-mẫu>`) → `research-memory` (ghi).

## Sườn bắt buộc — không được chế khung khác

Đầu ra spec CLONE là **một trang HTML tự chứa**, sườn cố định (rút từ khuôn `pdf_specs.html`). Sườn nằm ở [`template/spec-body.skeleton.html`](template/spec-body.skeleton.html) — **đây là nguồn chuẩn, không phải gợi ý**.

```bash
# 1. chép sườn vào app (chỉ chạy một lần, không ghi đè file đã có)
python .claude/skills/clone-spec/template/build_clone_spec.py apps/<app-mình> --init
# 2. điền mọi chỗ <!-- FILL --> trong 03-design/spec-body.html, soạn spec.json + boards/
# 3. kiểm sườn bất cứ lúc nào
python .claude/skills/clone-spec/template/build_clone_spec.py apps/<app-mình> --check
# 4. build
python .claude/skills/clone-spec/template/build_clone_spec.py apps/<app-mình>
```

Nguồn trong `apps/<app>/03-design/`: `spec.json` (mẫu `template/spec.example.json`) · `spec-body.html` (sườn + nội dung; bản đã điền đầy đủ để tham khảo: `template/spec-body.example.html`) · `boards/` (export Claude Design: `canvas.json` + `*.dc.html`) · `frame-map.md`.

**Cổng build.** `build_clone_spec.py` kiểm sườn **trước khi** ghi `index.html`. Thiếu bất cứ thứ gì dưới đây → build dừng, **không có file đầu ra**:

| Bắt buộc | Chi tiết |
| :--- | :--- |
| 8 tab đúng thứ tự | `overview · proto · flow · screens · events · ds · ads · dev` — cả nút `data-p` lẫn `<section class="page" id>` |
| 16 anchor id | `kpis` · `protoList` `pBack` `pRestart` `pReplay` `protoPhone` `protoInfo` · `flowSrc` `flowMmd` · `scrIdx` `scrList` · `evCount` `evFilter` `evTable` · `dsHost` · `adsHost` — JS của template bám vào, thiếu là trang vỡ |
| 5 mục trong tab Dev | `<h2>` Kiến trúc · DDL · API · Trạng thái mỗi màn phải có · CẦN XÁC MINH |
| Khai báo clone | `clone-of: <app-mẫu>` trong header + bảng `clone-delta` ở tab Tổng quan |
| ≥ 1 `CẦN XÁC MINH` | Đếm ra 0 nghĩa là chưa soi kỹ, không phải đã xong |

Được phép: thêm `<h2>`/bảng/ghi chú **bên trong** một tab, đổi mọi chữ tiếng Việt, thêm tab mới **sau** `dev`. Không được: xoá tab, đổi/xoá id, đổi thứ tự 8 tab, tự dựng khung HTML khác.

Còn chữ `FILL` sót lại → build vẫn chạy nhưng in cảnh báo: nội dung chưa điền xong, **chưa được giao**.

## Luật

- **Sườn 8 tab là bắt buộc** (§Sườn bắt buộc). Không tự thiết kế bố cục trang khác, không viết tay `index.html`.
- UI chỉ từ Figma. Figma mâu thuẫn spec mẫu → **Figma thắng về giao diện**, spec mẫu thắng về nghiệp vụ; ghi mâu thuẫn vào bảng tổng hợp cuối.
- Không chép chữ/ảnh/icon app mẫu vào spec app mình (ranh giới `research-workflow.md` §6).
- **Giao diện bám sát app mẫu, không restyle.** Style (nền, thẻ, nút, mật độ, kiểu icon) gần như giống app mẫu; **màu primary chỉ lệch nhẹ cùng sắc** (ví dụ xanh lá `#12AD82` → `#0FA98A`), **bố cục chỉ đổi nhẹ** (thứ tự / khoảng cách / bo góc). Cấm phong cách hoạt hình, đổi bảng màu, xoay nghiêng, bóng offset. Khác biệt chỉ cần đủ để không trùng chữ/ảnh/icon, không phải để "làm mới".
- **Splash · Intro · Language · Premium theo khuôn origami** (app nội bộ `learnorigami3d`, màn `splash/ intro/ language/ paywall/ rating/ feedback/` — code không nằm trong repo; mô tả dưới đây là đủ): splash nền + logo + thanh tiến trình pill; language: **System language luôn là mục đầu tiên**, các ngôn ngữ khác có cờ tròn, thẻ bo 16 + radio, native đổi slot sau khi chọn, **loading (scrim + animation như origami) khi mới vào màn Language — thực chất là chờ native ad, danh sách bên dưới chưa chọn mục nào, slot ad ở trạng thái đang tải**, bấm Next → Intro (không có màn tải ad riêng); intro **hai khuôn khác nhau**: *có ad* = chấm trang trái + chữ Next phải + native sát đáy, native full giữa trang; *không ad* (premium / tắt ad) = chấm giữa + **CTA pill dưới cùng**, không chừa chỗ ad; native ad (medium/full) theo UI native của origami; paywall hero + quyền lợi + thẻ gói (tuần mặc định, ribbon) + CTA pill, X hiện trễ, **đáy trang bắt buộc**: Auto Renewable · Cancel Anytime + disclaimer gia hạn + link Terms · Restore · Privacy.
- **Khuôn cứng — Splash · Onboarding (Language + Intro + trang đánh giá) · Premium · Welcome back:** luồng và bố cục UI của bốn cụm này **cố định** như bản sticker-maker-clone đã chốt (Splash → loading ad ở Language, chưa chọn mục nào → chọn ngôn ngữ, slot đổi → Next → Intro 3 trang hai khuôn có ad / không ad → trang đánh giá → Paywall; mở lần 2+ → Welcome back (Lottie) → Paywall). App clone mới chỉ đổi **màu primary, ảnh PNG theo chủ đề, chữ, khoá ad** — không thêm/bớt/đổi thứ tự màn, không đổi bố cục, trừ khi PO ghi rõ trong `clone-delta`.
- **Intro có thêm trang đánh giá (MỚI)** ở cuối: bố cục **chỉ có** ảnh + tiêu đề về đánh giá + CTA dưới cùng — không chọn sao, không form góp ý. CTA gọi **Google Play In-App Review API** (sheet hệ thống, không vẽ) rồi sang Paywall. Ghi dòng `MỚI` trong clone-delta + TC P0.
- **Hình ảnh & icon thật, không SVG vẽ tạm:** ảnh hero Intro (mỗi trang) · Premium · trang đánh giá là **PNG tạo bằng Gemini CLI + extension `nanobanana`** (`gemini -y -p '/generate "..."'`, setup: `tools/setup_gemini.ps1`), phong cách đồng bộ bảng màu app, **minh hoạ đúng chủ đề app** (vd app sticker → sticker die-cut viền trắng), **nền trong suốt, không bo góc, không khung/đổ bóng** (nhúng PNG, không JPEG), **không chữ trong ảnh**, lưu `03-design/images/*.png`; cờ ngôn ngữ = **icon cờ tròn thật** (SVG `flag-icons`, MIT), System language vẫn đầu tiên (icon quả cầu); màn **Welcome back** (resume / app-open ad) có **Lottie** loop lưu `03-design/lottie/*.json`, ghi rõ cho dev phát bằng `lottie-android`.
- **Chữ trong design: tiếng Anh 100%** — mọi artboard, tiêu đề frame, tiêu đề hàng, ghi chú ad, legend. Tài liệu spec vẫn tiếng Việt.
- **Font giống app mẫu**: đọc `apps/<app-mẫu>/01-extracted/*/res/font` lấy font UI chính (ví dụ `sfprod_*` = SF Pro Display); không có trên Google Fonts thì dùng font gần nhất (Inter) làm fallback, ghi cả hai vào token.
- **Vị trí ad giữ y app mẫu** (đặc biệt banner luôn nằm **dưới** bottom navigation bar và **dùng chung cho mọi tab** của bottom nav, không riêng Home); chỉ đổi khi có dòng trong `clone-delta`.
- **Khuôn cứng ad/gói:** Language + Intro luôn native **medium** (icon · 2 dòng chữ · media · CTA), không dùng small. Premium luôn **2 gói: Weekly + Yearly** (gói năm ghi quy đổi theo tuần), giá lấy từ Play lúc chạy.
- **Prototype tự chạy logic theo thời gian.** Màn chờ (splash, chờ native ad ở Language, đang xử lý, toast) phải **tự đi tiếp**, không bắt người xem bấm: khai báo trong `03-design/spec.json` → `"auto": {"Board": ["BoardTiếp", ms, "lý do"]}`; template tự hẹn giờ, hiện đếm ngược và nút **▶ Tự chạy** để tắt. Thời lượng chưa đo trên app mẫu thì ghi một dòng `CẦN XÁC MINH`, và tab Dev phải có bảng *Chuyển màn tự động*.
- **Artboard không tự tắt animation theo `prefers-reduced-motion`** — máy tắt "Animation effects" là mất sạch chuyển động của prototype. Muốn tắt thì bấm nút **🎬 Animation** trên thanh prototype.
- **Màn đang mở dialog / bottom sheet thì đứng yên hoàn toàn** — hộp thoại, sheet, scrim hiện ngay; ảnh và icon trong lớp phủ lẫn màn nền phía sau không nảy/không lấp lánh. Ngoại lệ duy nhất là vòng quay loading. Chốt bằng luật CSS cuối file board (`.scr *{animation:none!important}` + `.spin` bật lại), đừng gỡ lẻ từng chỗ.
- **Designer cần file Figma** → skill [`html-to-figma`](../html-to-figma/SKILL.md). File spec build ra **không nhập thẳng được** (artboard nằm trong shadow DOM).
- **Canvas luôn có bảng design token** ở hàng cuối (màu · typography · radius · spacing · component rules) và `view-dev` chép lại bảng đó.
- **Đầu ra = một trang HTML tự chứa theo sườn 8 tab** (§Sườn bắt buộc): mọi artboard nhúng chạy thật + bấm được, mỗi màn kèm bảng event, flow Mermaid + bảng luật ad theo RC key, DDL + API + `CẦN XÁC MINH` ở Dev. `README.md` đồng bộ nội dung.
- Figma cập nhật → chạy lại bước 2 cho frame đổi, không vá ảnh tay.
