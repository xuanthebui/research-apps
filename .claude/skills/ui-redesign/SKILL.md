---
name: ui-redesign
description: Use when the PO asks to design a NEW UI/UX for an app already researched in apps/<app>/ — redesign, "design UI mới", "làm lại giao diện", "design system cho app này" — or asks for a redesigned prototype/handoff HTML of that app.
---

# UI Redesign — từ research → Claude Design → 1 file HTML

Mẫu chuẩn đã được PO duyệt: `apps/pdf-reader-editor/redesign/` (canvas Claude Design "Folio PDF Reader Redesign"; nguồn + script dựng ở `redesign/source/`).

## Trình tự bắt buộc

1. **Nạp research trước**: `apps/<app>/README.md`, `03-survey/screen-flow-and-ads.md`, `03-survey/screens/` (screenshot crawl), Remote Config (tên khoá ad). Liệt kê **mọi tính năng + mọi màn + mọi vị trí ad** của app gốc → đây là danh sách phải phủ, không được thiếu.
2. **Thiết kế trên Claude Design** (`Artifact` quickstart `intent: "design"` → type Design). **Không** viết HTML spec trước khi PO duyệt canvas. Mỗi màn = 1 artboard 390×844; màn con / edge case gom thành artboard rộng (nhiều phone trên 1 board).
3. **Lặp với PO trên canvas** đến khi PO nói "duyệt".
4. **Xuất 1 file HTML duy nhất**: kéo bản mới nhất mọi `project/*.dc.html` + `canvas.json` (PO có thể đã sửa tay trên canvas) → chạy `source/build_folio.py <project_dir> <out.html> <template.html>` (copy và đổi dữ liệu event/desc cho app mới). File chạy lại đúng artboard (runtime mini, shadow DOM) — **không** vẽ lại bằng tay, không chụp ảnh.
5. **Kiểm tra trong browser pane**: 0 lỗi console, Prototype bấm được, tab Flow vẽ ra sơ đồ (không "Syntax error"), artboard rộng co đúng.

## Luật thiết kế PO đã chốt (tuân thủ cho mọi sản phẩm sau)

| Nhóm | Luật |
| :--- | :--- |
| Bố cục | **Không giống app gốc quá nhiều** — đổi IA, điều hướng, cách đặt khối. Giữ bài toán, đổi lời giải. |
| Màu | Nền **sáng** (≈ `#FBFBFA`), 1 màu primary hợp thể loại app (PDF → đỏ san hô `#D9342B`). **Tránh tím** trừ khi PO yêu cầu. Màu tag theo loại nội dung khác nhau cả độ sáng. |
| Bottom nav | Thanh **sáng**, có nhãn chữ, tab active = nền pill nhạt; nút ＋ tròn nổi giữa. **Không** dùng thanh đen nổi. |
| Banner ad | Nằm **dưới** bottom navigation. |
| Hiệu ứng | Bắt buộc có animation: vào màn (rise/stagger), nhấn nút (scale), sheet trượt, shimmer khi ad load, ít nhất 1 điểm nhấn riêng mỗi màn (tia quét, chữ ký tự vẽ, chữ gõ…). |
| Native ad | Theo pattern app AI Video (app nội bộ AI Video, màn `language`/`intro` — code không nằm trong repo): medium native ghim đáy, nhãn **Ad** vàng góc trái trên, icon + headline + media + CTA full-width; luôn hiện tên khoá RC trên slot. |
| Language | Overlay loading lúc load ad → chọn ngôn ngữ (tiêu đề đổi live theo ngôn ngữ chọn) → spinner → pill **Next** mới hiện; native đổi `native_language` → `native_language_selected`. |
| Onboarding | Không có Skip. Trang có native: dots trái + nút chữ "Next" phải. Trang không ad: dots giữa + nút gradient full-width. Có trang native toàn màn (X sau đếm ngược, tự bỏ qua khi không fill 5s) và trang **In-app review** (Play Review API, khoá Next ≤5s). **Không** làm màn Feedback form riêng khi đã có trang review. |
| Copy | Chữ viết mới, không chép chuỗi/icon/ảnh của app gốc; nội dung ad dạng `[Advertiser]`, giá `[PRICE]`. |

## Checklist màn bắt buộc (thiếu là PO bắt bổ sung)

- Splash · Language · Intro (đủ biến thể ad/no-ad/review/full native) · primer quyền (storage, notification…) · **Welcome back** (mở lại app, `native_resume`)
- Home · Search (có empty) · danh sách chính + sort/filter · **sheet thao tác + dialog Rename/Delete** (validate, Undo)
- Mỗi tính năng: màn chính **+ mọi màn con / sheet chọn tham số** (ví dụ AI: chọn file, chọn trang, chọn ngôn ngữ, đang xử lý, lịch sử, kết quả)
- **Edge case dialog** của từng tính năng có phần cứng/quyền (camera bị từ chối, từ chối vĩnh viễn → Settings, ảnh mờ/thiếu sáng, thoát khi chưa lưu, hết bộ nhớ…)
- **Layout trống** cho mọi danh sách (chưa có dữ liệu, chưa cấp quyền, chưa đánh dấu, chưa dùng tính năng)
- **Premium/paywall** (kể cả khi app gốc tắt IAP — giá `[PRICE]`) · Me/Settings · Exit sheet · Offline/error
- Board **Design System** + board **Ad formats** (mọi loại ad, vị trí, khoá RC, state loading/no-fill)

## HTML spec phải có

Tổng quan (so sánh app gốc) · **Prototype** bấm thử · **Flow** Mermaid (render từ nguồn chữ trong `<script type="text/plain">`, không để trong `<pre>`) · **Màn hình & Event** (mọi phần tử tương tác → event `<screen>_<element>_<action>`, trigger, params, kết quả) · Event catalog (cùng nguồn, có lọc) · Design System · Ads · Dev handoff (kiến trúc, DDL, API, state mỗi màn, `CẦN XÁC MINH` đủ 3 phần cho mọi đề xuất mới).

## Bẫy đã gặp

| Bẫy | Cách phòng |
| :--- | :--- |
| Mermaid "Syntax error" | `<br/>` trong `<pre>` bị parse thành thẻ → giữ mã trong `<script type="text/plain">`, gọi `mermaid.render` |
| Bảng rộng scale 1 ở tab ẩn | Gọi lại fit sau mỗi lần đổi tab |
| Ghi đè chỉnh tay của PO trên canvas | Luôn `read` lại file trước khi publish; refusal → đọc bản mới, áp lại thay đổi |
| `localStorage` lỗi trong preview `data:` | Bọc try/catch |
