---
name: spec-check
description: Use before handing over, committing or publishing any 4-view app spec in apps/<name>/index.html + README.md (RESEARCH or CLONE). Use when the user asks whether a spec is ready, says "kiểm tra spec", "soi spec", after spec-build finishes, or after editing any spec page. Never answer "spec ổn chưa?" without running it.
---

# Spec Check — Cổng máy trước khi giao spec

Rule chuẩn: [`.claude/rules/spec-standard.md`](../../rules/spec-standard.md). Skill này chỉ chạy phần **máy kiểm được**; phần nội dung có bịa hay không là việc của `brief-audit` + luật [`evidence-standard.md`](../../rules/evidence-standard.md).

## 1. Chạy script

```bash
python .claude/skills/apk-research/tools/bin/speccheck.py apps/<app-name>
python .claude/skills/apk-research/tools/bin/speccheck.py --all
```

Mã thoát `1` = có `FAIL`. `WARN` không chặn nhưng phải báo PO.

| Mục | FAIL / WARN khi |
| :--- | :--- |
| cân tag `div` `table` `tr` `section` `script` | số mở ≠ số đóng |
| 4 view | thiếu `view-all` / `view-po` / `view-dev` / `view-tester` (chấp nhận hậu tố `-container`) |
| `spec-export.js`, `spec-prototype.js` | chưa nhúng, hoặc có `defer`/`async` |
| `spec-theme.css` | WARN — chưa link theme chung |
| Mermaid | WARN — `startOnLoad` không phải `false` |
| `README.md` | không có file |
| `CẦN XÁC MINH` | WARN — đếm ra 0 (chưa soi kỹ, không phải đã xong) |
| `spec_mode` | WARN — `_state.json` chưa khai `research`/`clone` (tự nhận `clone` nếu có `clone-of` / `clone-delta.md`) |
| RESEARCH: `screen-catalog.md` | thiếu catalog, còn dòng `CHƯA CHỤP`; WARN nếu số ảnh trong `03-survey/screens/` < số dòng đã chụp. Spec cũ chưa khai mode → chỉ WARN |
| CLONE: Figma | thiếu link trong `00-input/figma.md`, thiếu `clone-delta.md`, `03-design/frame-map.md`, ảnh `03-design/frames/*.png`, hoặc prototype; WARN nếu còn màn chưa có frame |
| portal / `INDEX.md` | app chưa có thẻ trong `index.html` gốc / chưa có dòng trong `INDEX.md` |

## 2. Phần máy không kiểm được — làm tay, ghi kết quả

1. **Mở thử** — `preview_start` cấu hình `portal` (`.claude/launch.json`), vào `apps/<app>/index.html`, chuyển đủ 4 view, mở mọi tab ERD: không sơ đồ nào 0×0 hay hiện icon lỗi.
2. **Xuất thử** — nút **⬇ Xuất**: `.md` toàn bộ (Mermaid còn mã nguồn, `rowspan` bung đúng) và `.xlsx` toàn bộ (có sheet `Mục lục`, mỗi sheet một bảng phẳng).
3. **Chạy ▶ Demo** mọi luồng — mỗi `data-goto` dẫn tới khung có thật và có bằng chứng (event / khoá Remote Config).
4. **Đồng bộ HTML ↔ README** — số feature, số `TC-xx`, bảng phân rã 3 cột khớp nhau.
5. **Ranh giới đối thủ** — spec đem ra ngoài team không chứa ad-unit **ID thật**, không chứa khoá bí mật (xem `knowledge/patterns/secret-in-remote-config.md`).

## 3. Báo cáo cho PO

Một bảng: mục · kết quả · cần làm gì. Kết thúc bằng một dòng: **giao được / chưa giao được, vì sao**.
Không có `FAIL` nhưng chưa làm phần 2 → nói rõ "máy qua, chưa kiểm tay", đừng nói "đã xong".
