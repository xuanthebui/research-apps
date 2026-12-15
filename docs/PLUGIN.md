# Plugin `research-apps` — Cài đặt & Hướng dẫn dùng

Toàn bộ skill research app (APK → bằng chứng → khảo sát → brief → spec 4 view) đóng gói thành **một plugin**. Cài một lần, mọi workspace đều dùng được.
> **Người mới?** Gõ `/research-apps:guide` hoặc đọc [`GETTING-STARTED.md`](GETTING-STARTED.md) — workflow từng bước cho 2 loại spec (RESEARCH / CLONE).


---

## 1. Cài đặt — 1 lệnh

**Cần có:** `git`, `python` 3.9+, `java` 17+ (cho apktool/jadx). Windows: chạy trong **Git Bash**.

```bash
curl -fsSL https://raw.githubusercontent.com/xuanthebui/research-apps/main/install.sh | bash
```

Hoặc đã clone repo về rồi:

```bash
bash install.sh
```

Script sẽ hỏi 2 câu (dùng tool nào · workspace ở đâu) rồi tự làm hết: cài plugin, chép rules/knowledge/templates vào workspace, tải apktool + jadx. Không ghi đè file bạn đã có.

### Tuỳ chọn hay dùng

| Muốn | Lệnh |
| :--- | :--- |
| Chỉ Claude Code | `bash install.sh --tool claude` |
| Nhiều tool cùng lúc | `bash install.sh --tool claude,gemini,cursor` |
| Tất cả tool, workspace riêng | `bash install.sh --tool all --workspace ~/research` |
| Không hỏi gì (CI/script) | `bash install.sh --tool claude -y` |
| Bỏ qua tải apktool/jadx (~150MB) | thêm `--no-tools` |
| Cài plugin chỉ cho project này | thêm `--scope project` |
| Gỡ cài đặt | `bash install.sh --uninstall` (giữ nguyên `apps/`, `knowledge/`) |
| Cập nhật bản mới | chạy lại lệnh cài — idempotent |

---

## 2. Hướng dẫn theo từng công cụ

### 🟠 Claude Code (CLI · Desktop · VS Code / JetBrains)

Cài: `bash install.sh --tool claude`. Nếu máy không có lệnh `claude` (chỉ dùng app Desktop), dán 2 dòng vào ô chat:

```
/plugin marketplace add https://github.com/xuanthebui/research-apps
/plugin install research-apps@research-apps-marketplace
```

Dùng: mở workspace → kéo file APK vào → gõ `/research-apps:apk-research`. Skill cũng **tự kích hoạt** khi bạn nói "research app này", không cần nhớ lệnh.
Workspace mới tinh: chạy `/research-apps:init` rồi `/research-apps:setup` trước.

### 🔵 Gemini CLI / Antigravity

Cài: `bash install.sh --tool gemini --workspace <thư-mục>` → tạo `.gemini/commands/research-apps/*.toml`.
Dùng: `cd <thư-mục> && gemini` → gõ `/research-apps:apk-research path/to/app.apk`. `GEMINI.md` tự nạp luật.

### 🟣 Cursor

Cài: `bash install.sh --tool cursor --workspace <thư-mục>` → tạo `.cursor/commands/research-apps-*.md` + rule luôn bật `.cursor/rules/research-apps.mdc`.
Dùng: mở thư mục trong Cursor → khung Agent → gõ `/research-apps-apk-research` (Cursor dùng dấu `-` thay `:`).

### ⚫ Codex CLI (OpenAI)

Cài: `bash install.sh --tool codex --workspace <thư-mục>` → tạo prompt ở `~/.codex/prompts/research-apps-*.md`.
Dùng: `cd <thư-mục> && codex` → gõ `/prompts:research-apps-apk-research app.apk`. `AGENTS.md` tự nạp luật.

### Bảng quy đổi cú pháp lệnh

| Claude Code | Gemini CLI | Cursor | Codex |
| :--- | :--- | :--- | :--- |
| `/research-apps:<skill>` | `/research-apps:<skill>` | `/research-apps-<skill>` | `/prompts:research-apps-<skill>` |

---

## 3. Tổng hợp lệnh `/research-apps:`

Theo đúng thứ tự quy trình 7 bước. **PO chỉ cần nhớ dòng đầu tiên.**

| Bước | Lệnh | Dùng khi | Ví dụ |
| :--- | :--- | :--- | :--- |
| ★ | `/research-apps:apk-research` | **Cửa trước** — có APK / link Play / "research app này". Tự chạy cả pipeline, dừng hỏi ở mỗi checkpoint | `/research-apps:apk-research ~/Downloads/app.apk` |
| — | `/research-apps:guide` | **Người mới** — dẫn từng bước workflow RESEARCH / CLONE | |
| — | `/research-apps:help` | Xem bảng lệnh | |
| — | `/research-apps:init` | Biến thư mục hiện tại thành workspace research | |
| — | `/research-apps:setup` | Cài openpyxl + tải apktool/jadx, kiểm tra Java · ADB · Frida | `/research-apps:setup --force` |
| — | `/research-apps:status` | App nào đang dở, bước tiếp theo là gì | |
| 0 | `/research-apps:research-memory` | Nạp kho kiến thức đầu phiên / ghi lại cuối app | |
| 0b | `/research-apps:apk-fetch` | Chỉ có link Play / package name | `/research-apps:apk-fetch com.example.app` |
| 1 | `/research-apps:apk-evidence` | Trích bằng chứng 12 pass từ bản build | |
| 1b | `/research-apps:remote-config` | Lấy Firebase Remote Config production | |
| 1c | `/research-apps:runtime-probe` | Soi động bằng Frida trên máy root (API, giá gói, prefs) | |
| 2 | `/research-apps:app-survey` | Sắp cầm máy khảo sát / có ghi chép thô | |
| 3 | `/research-apps:research-brief` | Gom thành brief 8 mục | |
| 4 | `/research-apps:brief-audit` | Soi brief trước khi giao | |
| 5 | `/research-apps:spec-build` | Spec **RESEARCH** app mẫu — bắt buộc capture emulator đủ mọi màn + giải thích flow từng màn | |
| 5 | `/research-apps:clone-spec` | Spec **CLONE** app mình (giống app mẫu trừ onboarding / flow nhẹ) — UI từ Figma, chưa có Figma thì xuất yêu cầu cho designer; có prototype | `/research-apps:clone-spec apps/<app-mẫu>` |
| 5 | `/research-apps:apk-spec-research` | Viết lại / sửa / audit spec khi đã có build | |
| 5 | `/research-apps:spec-check` | Cổng kiểm tra cơ học trước khi giao spec | `/research-apps:spec-check apps/pdf-reader-editor` |
| + | `/research-apps:ui-redesign` | Thiết kế UI/UX mới cho app đã research | |
| + | `/research-apps:ui-ux-pro-max` | Tra style, palette, font, UX guideline | |

`help`, `init`, `setup`, `status` là lệnh tiện ích (thư mục `commands/`, chỉ có trên Claude Code). Các lệnh còn lại là skill — có trên mọi tool.

---

## 4. Lỗi hay gặp

| Triệu chứng | Cách sửa |
| :--- | :--- |
| `/research-apps:...` không hiện | Claude Code: `/plugin` → kiểm tra `research-apps` đang *enabled*; khởi động lại phiên |
| `apkr.py: No such file` | Chưa có tools trong workspace → `/research-apps:init` |
| `java: command not found` | Windows `winget install EclipseAdoptium.Temurin.17.jre` · macOS `brew install --cask temurin` · Linux `sudo apt install openjdk-17-jre` |
| `runtime-probe` không thấy thiết bị | Cần máy/emulator **root** + `adb` + `pip install frida-tools` |
| Windows báo `bash` không có | Cài Git for Windows, chạy trong Git Bash |
| Skill xuất hiện 2 lần trong Claude Code | Workspace có cả bản copy `.claude/skills/` (cho Codex/Gemini/Cursor) lẫn plugin — vô hại; xoá bản copy nếu chỉ dùng Claude |

## 5. Cấu trúc plugin

```
.claude-plugin/plugin.json        manifest (skills → .claude/skills/, commands → commands/)
.claude-plugin/marketplace.json   marketplace "research-apps-marketplace" → plugin source ./
.claude/skills/<16 skill>/        nguồn chuẩn duy nhất — sửa ở đây
commands/                         help · init · setup · status
install.sh                        cài cho claude/codex/gemini/cursor + khởi tạo workspace
```
