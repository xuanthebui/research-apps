# Khuôn thư mục một app

Copy thư mục này thành `01-apps/<tên-app>-<YYYY-MM>/` khi bắt đầu app mới, hoặc để skill `apk-research` tự dựng.

| Thư mục | Chứa gì |
|---|---|
| `00-input/` | file APK gốc |
|  `01-extracted/` | apktool + string pool (nặng, **dọn được** sau khi xong) |
| `02-evidence/` | pass01…pass12 + `evidence-pack.md` |
| `02-evidence/runtime/` | log soi động `runtime-probe` (`.jsonl` + `.md`) — **không lên git** (chứa token) |
|  `03-survey/` | phiếu khảo sát tay (`survey-sheet.md`) |
| `04-brief/` | `research-brief.md` |
| `05-export/` | `.xlsx` · `.pptx` |
| `_state.json` | dừng giữa chừng, hôm sau chạy tiếp |
