---
name: apk-spec-research
description: Use when rewriting, auditing or extending an EXISTING app specification (apps/<name>/index.html + README.md) and a real build exists — APK, AAB, decompiled folder, source tree, or a remote-config JSON. Also use when the user says a spec is wrong, inaccurate, or fabricated ("spec bịa", "sai số liệu"). For a brand-new spec use spec-build or clone-spec instead.
---

# APK Spec Research — sửa / audit spec đã có, bám bản build

Skill này không có quy trình riêng: nó ghép ba thứ đã có và thêm một luật — **spec đã tồn tại thì đối chiếu từng dòng với build trước khi sửa chữ nào**.

| Cần | Ở đâu |
| :--- | :--- |
| Sự thật nào được viết, Tầng A/B/C, nhãn `CẦN XÁC MINH` 3 phần | `.claude/rules/evidence-standard.md` |
| Lấy bằng chứng (12 pass) | skill `apk-evidence` · chi tiết [`../apk-research/references/apk-research-protocol.md`](../apk-research/references/apk-research-protocol.md) |
| Trình bày 4 view, module dùng chung, bẫy Mermaid/grid | `.claude/rules/spec-standard.md` · bản đầy đủ (Excel, prototype, ERD) [`../apk-research/references/app-spec-standard.md`](../apk-research/references/app-spec-standard.md) |
| Cổng máy trước khi giao | skill `spec-check` |

Chưa có build trong tay → **hỏi nguồn trước khi viết**, đừng viết theo trí nhớ về dòng app đó.

## Quy trình

1. Có evidence pack chưa? Chưa → chạy `apk-evidence` đủ 12 pass. Có rồi nhưng cũ hơn build đang cầm → chạy lại.
2. **Bảng đối chiếu** `apps/<app>/02-evidence/spec-audit.md`: mỗi con số, tên màn, tính năng, thư viện trong spec → nguồn (pass + dòng) hoặc `KHÔNG CÓ NGUỒN`. Ba chỗ hay bịa nhất: **con số** (số style, giá credit, ngưỡng) · **luồng/tính năng** "theo thông lệ" · **công nghệ** (thư viện, vendor AI).
3. Trình bảng cho PO **trước khi** sửa. Dòng `KHÔNG CÓ NGUỒN` → tìm lại nguồn, hoặc xoá, hoặc đổi thành `CẦN XÁC MINH` đủ 3 phần.
4. Sửa bằng `Edit` từng section — không `Write` lại cả file. Đồng bộ `index.html` ⟷ `README.md`.
5. `spec-check`.

## Khi bị nói là bịa

Dừng → thừa nhận **cụ thể từng mục** → hỏi nguồn chuẩn → chạy lại **toàn bộ 12 pass** (không vá từng chỗ) → bảng **"đã ghi ⟷ thực tế"** trước khi viết lại → một dòng luật vào `knowledge/feedback-log.md`.
