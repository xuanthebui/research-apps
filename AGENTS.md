# AGENTS.md — Cửa vào cho agent không phải Claude Code

> Áp dụng cho Codex, Gemini / Antigravity, Cursor… Nguồn chuẩn duy nhất là `.claude/` — file này chỉ trỏ đường, **không** chép lại nội dung (chép lại là sinh hai bản lệch nhau).

Đây là kho research app: mỗi app ở `apps/<app-name>/` (evidence → brief → spec 4 view `index.html` + `README.md`), kiến thức tích luỹ ở `knowledge/`, danh mục ở `INDEX.md`.

`apps/` và `comparisons/` nằm trong `.gitignore` — **không commit, không push dữ liệu research**. Chia sẻ spec bằng server nội bộ (`python server.py`) hoặc `server/build_hosting_zip.bat`.

## Đọc trước khi làm bất cứ việc gì

1. [`.claude/rules/research-workflow.md`](.claude/rules/research-workflow.md) — trình tự 7 bước
2. [`.claude/rules/evidence-standard.md`](.claude/rules/evidence-standard.md) — thang bằng chứng, luật không bịa
3. [`.claude/rules/knowledge-base.md`](.claude/rules/knowledge-base.md) — đọc gì trước, ghi gì sau
4. [`.claude/rules/spec-standard.md`](.claude/rules/spec-standard.md) — chuẩn trình bày spec 4 view
5. [`.claude/rules/html-to-figma.md`](.claude/rules/html-to-figma.md) — chuẩn file HTML xuất sang Figma (plugin html.to.design)

Quy trình chi tiết từng bước nằm trong `.claude/skills/<tên>/SKILL.md` — agent khác đọc như tài liệu hướng dẫn. Công cụ: `.claude/skills/apk-research/tools/bin/*.py`.

## Luật quan trọng nhất

> **Không bịa.** Mọi con số, tên màn, tên tính năng, tên thư viện phải truy ngược được về một artifact trong bản build hoặc một dòng ghi chép khảo sát. Không truy ngược được → `CẦN XÁC MINH` kèm: cái gì chưa biết · vì sao không đọc được · ai cần trả lời.

## Trước khi giao một spec

```bash
python .claude/skills/apk-research/tools/bin/speccheck.py apps/<app-name>
```
