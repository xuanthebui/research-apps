# App Research Workspace

Bộ công cụ để **bóc một app Android ra thành tài liệu dùng được**: từ file APK → bằng chứng cứng → brief → spec 4 view giao cho dev.

Một app = một thư mục trong `apps/`. Những gì rút ra được từ nhiều app tích vào `knowledge/`, dày lên sau mỗi lần dùng.

> **Luật số 1 — không bịa.** Mọi con số, tên màn, tên tính năng, tên thư viện phải truy ngược được về một artifact cụ thể trong bản build, hoặc một dòng ghi chép khảo sát. Không truy ngược được → `CẦN XÁC MINH` kèm đủ 3 phần: *cái gì chưa biết · vì sao không đọc được · ai cần trả lời*. Chi tiết: [`.claude/rules/evidence-standard.md`](.claude/rules/evidence-standard.md)

---

## Repo này chứa gì — và không chứa gì

| Trên git (push được) | Chỉ nằm local (**không** push) |
| :--- | :--- |
| 5 rule ở `.claude/rules/` | `apps/` — toàn bộ dữ liệu research từng app |
| 16 skill ở `.claude/skills/` | `comparisons/` — so sánh chéo |
| Plugin `research-apps` + `install.sh` | APK gốc, evidence pack, screenshot, log runtime |
| Server nội bộ (`server.py`, `server/`) | Spec `index.html` + `README.md` của từng app |
| `knowledge/`, `templates/`, `assets/` | `.tmp/`, `.scripts/`, `.tools/`, `dist/` |

**Vì sao không push `apps/`:** nó chứa APK của bên thứ ba, ad-unit ID thật, token bắt được lúc chạy, và screenshot app đối thủ — những thứ không nên nằm trên một repo git. Nó cũng rất nặng (hàng trăm MB mỗi app).

**Chia sẻ spec cho team bằng cách nào:** bật [server nội bộ](#chia-sẻ-spec-trong-mạng-công-ty) (đồng nghiệp mở bằng IP/QR trong cùng LAN), hoặc click `server/build_hosting_zip.bat` để đóng gói mọi spec HTML thành một file zip — giải nén lên hosting là chạy.

> Đang có `apps/` trong clone cũ và muốn gỡ khỏi git: xem [Dọn khi đã lỡ commit](#dọn-khi-đã-lỡ-commit).

---

## Cài đặt — 1 lệnh

Cần `git`, `python` 3.9+, `java` 17+. Windows: chạy trong **Git Bash**.

```bash
curl -fsSL https://raw.githubusercontent.com/xuanthebui/research-apps/main/install.sh | bash
```

Đã clone repo thì chạy `bash install.sh`. Script hỏi 2 câu (dùng tool nào · workspace ở đâu) rồi tự: cài plugin → chép rules/knowledge/templates/tools vào workspace → tải `apktool` + `jadx`. Không ghi đè file đã có, chạy lại để cập nhật.

| Muốn | Lệnh |
| :--- | :--- |
| Chỉ Claude Code | `bash install.sh --tool claude` |
| Nhiều tool | `bash install.sh --tool claude,gemini,cursor,codex` (hoặc `--tool all`) |
| Workspace riêng | thêm `--workspace ~/research` |
| Không hỏi gì | thêm `-y` · bỏ tải apktool/jadx: `--no-tools` |
| Gỡ | `bash install.sh --uninstall` (giữ `apps/`, `knowledge/`) |

Dùng app Claude Desktop, không có lệnh `claude`? Dán vào ô chat:

```
/plugin marketplace add https://github.com/xuanthebui/research-apps
/plugin install research-apps@research-apps-marketplace
```

Cài công cụ thủ công (không qua `install.sh`): `python setup_tools.py` *(Windows: click đúp `setup_tools.bat`)* — cài `openpyxl`, tải `apktool.jar` v2.11.1 + `jadx` v1.5.1 về `.claude/skills/apk-research/tools/`, kiểm tra Java và `aapt2`.

Hướng dẫn chi tiết từng tool + xử lý lỗi: **[`docs/PLUGIN.md`](docs/PLUGIN.md)**. Người mới hoàn toàn: **[`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md)**.

---

## Bắt đầu — PO chỉ cần nhớ một lệnh

Mở workspace, kéo file APK (hoặc dán link Play Store) vào, rồi gõ:

| Claude Code / Gemini CLI | Cursor | Codex |
| :--- | :--- | :--- |
| `/research-apps:apk-research` | `/research-apps-apk-research` | `/prompts:research-apps-apk-research` |

Nó tự chạy cả pipeline: đọc kho kiến thức → hỏi phần còn thiếu → trích bằng chứng từ APK → hướng dẫn khảo sát tay → viết brief → soi lại brief → cập nhật kho. Trong Claude Code, skill còn **tự kích hoạt** khi bạn nói "research app này".

Dừng ở bất kỳ bước nào cũng được; hôm sau gõ `/research-apps:status` để xem đang dở ở đâu.

---

## Bảng lệnh `/research-apps:`

| Bước | Lệnh | Dùng khi |
| :--- | :--- | :--- |
| ★ | `/research-apps:apk-research` | **Cửa trước** — chạy cả pipeline, dừng hỏi ở mỗi checkpoint |
| — | `/research-apps:guide` | Người mới / không biết làm gì tiếp |
| — | `/research-apps:help` | Xem bảng lệnh |
| — | `/research-apps:init` | Biến thư mục hiện tại thành workspace research |
| — | `/research-apps:setup` | Cài openpyxl + tải apktool/jadx, kiểm tra Java · ADB · Frida |
| — | `/research-apps:status` | App nào đang dở, bước tiếp theo |
| 0 · 6 | `/research-apps:research-memory` | Nạp kho đầu phiên / ghi kho cuối app |
| 0b | `/research-apps:apk-fetch` | Chỉ có link Play / package name |
| 1 | `/research-apps:apk-evidence` | Quét 12 pass bản build → evidence pack |
| 1b | `/research-apps:remote-config` | Firebase Remote Config **production** |
| 1c | `/research-apps:runtime-probe` | Soi động bằng Frida trên máy root (API, giá gói, prefs) |
| 2 | `/research-apps:app-survey` | Sắp cầm máy khảo sát / có ghi chép thô |
| 3 | `/research-apps:research-brief` | Phiếu Phần 1 + brief 8 mục |
| 4 | `/research-apps:brief-audit` | Soi ngược brief trước khi giao |
| 5 | `/research-apps:spec-build` | Spec 4 view app mẫu · `.xlsx` · `.pptx` |
| 5 | `/research-apps:clone-spec` | Spec app **của mình**, clone từ app mẫu (UI lấy từ Figma) |
| 5 | `/research-apps:apk-spec-research` | Viết lại / sửa / audit spec khi đã có build |
| 5 | `/research-apps:spec-check` | Cổng kiểm tra cơ học trước khi giao spec |
| + | `/research-apps:ui-redesign` | Thiết kế UI/UX mới cho app đã research |
| + | `/research-apps:ui-ux-pro-max` | Tra style, palette, font, UX guideline |

`guide` · `help` · `init` · `setup` · `status` chỉ có trên Claude Code; các lệnh còn lại có trên mọi tool (đổi cú pháp theo bảng ở trên).

---

## Chia sẻ spec trong mạng công ty

Cho PO, Dev, QA tra cứu spec, kiến trúc và UI prototype trong cùng LAN / Wi-Fi công ty, **không cần public ra internet**.

### File 1-click trên Windows

| File | Chức năng |
| :--- | :--- |
| [`server/start_server.bat`](server/start_server.bat) | Bật server kèm cửa sổ console (hiện link và log truy cập) |
| [`server/start_background.bat`](server/start_background.bat) | Bật server chạy ngầm, không hiện cửa sổ CMD |
| [`server/status_server.bat`](server/status_server.bat) | Kiểm tra server có chạy không, tự mở trình duyệt |
| [`server/stop_server.bat`](server/stop_server.bat) | Tắt server ở cổng 8899 |
| [`server/install_startup.bat`](server/install_startup.bat) | Tự bật server mỗi lần khởi động Windows |
| [`server/uninstall_startup.bat`](server/uninstall_startup.bat) | Gỡ tự bật khỏi Windows Startup |
| [`server/build_hosting_zip.bat`](server/build_hosting_zip.bat) | **Đóng gói → `dist/research-apps-<ngày-giờ>.zip`** chứa mọi spec HTML (portal + research-index + assets + file liên kết, kể cả spec CLONE); giải nén lên hosting là chạy |
| [`server/allow_firewall.bat`](server/allow_firewall.bat) | Mở cổng `8899` trên Windows Firewall (**Run as administrator**) |

### Hoặc bằng Python

```bash
python server.py                     # bật bình thường (mở trình duyệt)
python server.py --background        # chạy ngầm
python server.py --status            # kiểm tra trạng thái
python server.py --stop              # tắt
python server.py --install-startup   # tự bật khi mở máy
python server.py --uninstall-startup # gỡ tự bật
```

Server tự: lắng nghe cổng `8899` (`0.0.0.0`, đa luồng), phát hiện IP nội bộ của máy (ví dụ `http://192.168.1.10:8899/`), mở trình duyệt, và hiện nút **"Mạng Nội Bộ / QR"** trên header — đồng nghiệp quét QR bằng camera điện thoại là mở được spec, không cần gõ IP.

> **Không tải được trang?** Chuột phải [`server/allow_firewall.bat`](server/allow_firewall.bat) → **Run as administrator** để mở cổng `8899` trên Windows Defender Firewall.

Xem nhanh trong Claude Desktop: `preview_start` cấu hình `portal` trong [`.claude/launch.json`](.claude/launch.json) (cổng 8899).

---

## Git — cái gì được push

`.gitignore` đã chặn sẵn:

| Bị chặn | Vì sao |
| :--- | :--- |
| `apps/` · `comparisons/` | Dữ liệu research: APK bên thứ ba, ad-unit ID, token runtime, screenshot đối thủ. Nặng và không nên lên git |
| `.tmp/` · `.scripts/` · `.tools/` · `scratch/` | Thư mục làm việc tạm của phiên research |
| `dist/` | Zip hosting sinh ra từ `build_hosting_zip.bat` |
| `*.jar`, `jadx/`, `apktool.jar` | `jadx-1.5.1-all.jar` nặng ~127 MB, vượt hạn mức 100 MB/file của GitHub. Tải lại bằng `python setup_tools.py` |
| `server.log`, `.server.pid` | File runtime của server nội bộ |

Mã nguồn engine (`apkr.py`, `apkget.py`, `screens.py`…) chỉ ~115 KB và luôn nằm trên git.

**Hệ quả:** GitHub Pages / Netlify không còn phục vụ được portal — portal link sang `apps/<app>/index.html` mà thư mục đó không lên git. Chia sẻ spec bằng server nội bộ hoặc zip hosting (mục trên).

### Dọn khi đã lỡ commit

```bash
git rm -r --cached apps comparisons
git add .gitignore
git commit -m "chore: keep research data local, out of git"
```

File vẫn nguyên trên ổ đĩa — chỉ gỡ khỏi git index. (Bản đã push trước đó vẫn nằm trong lịch sử commit; muốn xoá hẳn khỏi lịch sử phải rewrite history.)

---

## Cấu trúc

| Thư mục / File | Chứa gì |
| :--- | :--- |
| [`.claude/rules/`](.claude/rules/) | 5 rule phải đọc trước khi làm việc |
| [`.claude/skills/`](.claude/skills/) | 16 skill — **nguồn chuẩn duy nhất**, plugin trỏ thẳng vào đây |
| [`.claude-plugin/`](.claude-plugin/) | Manifest plugin `research-apps` + marketplace `research-apps-marketplace` |
| [`commands/`](commands/) | Lệnh tiện ích `help` · `init` · `setup` · `status` |
| [`install.sh`](install.sh) | Trình cài đặt đa tool |
| [`knowledge/`](knowledge/) | Kho tích luỹ — hồ sơ PO, phản hồi, quyết định, mẫu lặp lại, đặc thù thể loại |
| [`templates/`](templates/) | Khuôn thư mục app mới |
| [`assets/`](assets/) | `spec-theme.css` · `spec-export.js` · `spec-prototype.js` dùng chung cho mọi spec |
| [`server.py`](server.py) · [`server/`](server/) | Server portal nội bộ + file 1-click |
| [`index.html`](index.html) | Portal viết tay liệt kê mọi spec |
| [`INDEX.md`](INDEX.md) | Danh mục mọi app đã research |
| [`docs/`](docs/) | [`GETTING-STARTED.md`](docs/GETTING-STARTED.md) người mới · [`PLUGIN.md`](docs/PLUGIN.md) cài đặt từng tool |
| `apps/<app-name>/` | Một app đã research — **local, không push** |
| `comparisons/` | So sánh chéo nhiều app — **local, không push** |

Một thư mục app:

```
apps/<app-name>/
├── 00-input/        file APK gốc
├── 01-extracted/    apktool + dex string pool  (nặng — dọn được)
├── 02-evidence/     pass01…pass12 + evidence-pack.md
├── 03-survey/       phiếu khảo sát tay + screenshot
├── 04-brief/        research-brief.md        ← đầu ra chính
├── 05-export/       .xlsx · .pptx
├── index.html       spec 4 view
├── README.md        spec dạng Markdown
└── _state.json      dừng giữa chừng, hôm sau chạy tiếp
```

Thêm app mới vào portal: thêm một thẻ `product-card` trong [`index.html`](index.html) gốc **và** một dòng vào [`INDEX.md`](INDEX.md). Trước khi giao spec chạy `python .claude/skills/apk-research/tools/bin/speccheck.py apps/<app>`.

---

## Vì sao đọc được APK dù code bị R8 làm rối

R8 chỉ làm rối **tên class / method / field**. Nó không đụng tới `AndroidManifest.xml`, `res/`, file `*.properties`, và — quan trọng nhất — **string pool trong `.dex`**, nơi chứa nguyên vẹn tên sự kiện analytics, endpoint API, khoá Remote Config và DDL SQL.

Vùng mù thật sự: logic điều kiện, công thức, ngưỡng hard-code, bố cục màn Compose, và **toàn bộ phần trải nghiệm**. Những cái đó chỉ khảo sát tay hoặc soi động (`runtime-probe`) mới ra.

---

## Quy ước ngôn ngữ

**Tên thư mục và file: tiếng Anh kebab-case.** Tên feature, màn hình, khoá cấu hình, endpoint: giữ nguyên như trong build. **Nội dung, mô tả, quy tắc nghiệp vụ: tiếng Việt.**

---

## Liên quan

Spec 4 view nằm ở `apps/<app>/index.html` + `README.md`, portal ở `index.html` gốc, module dùng chung ở `assets/`. Danh mục: [`INDEX.md`](INDEX.md).
