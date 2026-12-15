# Bắt đầu với plugin `research-apps` — dành cho người mới

> Đọc 10 phút, làm theo từ trên xuống. Cài đặt chi tiết + bảng lệnh đầy đủ: [`PLUGIN.md`](PLUGIN.md).
> **Luật số 1 của cả bộ: không bịa.** Thứ gì không có bằng chứng thì ghi `CẦN XÁC MINH` (cái gì chưa biết · vì sao · ai trả lời).

---

## 1. Hiểu trước: plugin làm ra 2 loại spec

| | **RESEARCH** — spec app mẫu | **CLONE** — spec app mình |
| :--- | :--- | :--- |
| Là gì | Mổ xẻ app đối thủ / app mẫu | App mình làm lại từ app mẫu: giống hết, **chỉ khác onboarding / flow nhẹ** |
| UI lấy từ | Screenshot **emulator**, chụp **đủ mọi màn** | **Figma** của designer team |
| Bắt buộc có | `03-survey/screen-catalog.md` — giải thích flow từng màn | Link Figma + bảng khác biệt + prototype bấm được |
| Lệnh | `/research-apps:apk-research` → `spec-build` | `/research-apps:clone-spec` |
| Thứ tự | Làm **trước** | Chỉ làm được khi app mẫu đã xong RESEARCH |

```
APK app mẫu ──► RESEARCH (emulator, đủ màn) ──► spec app mẫu
                                                     │
                       Figma của team + bảng khác biệt ┘──► CLONE ──► spec + prototype app mình
```

---

## 2. Chuẩn bị (làm một lần)

| Cần | Kiểm tra | Dùng cho |
| :--- | :--- | :--- |
| Git Bash (Windows), `python` 3.9+, `java` 17+ | `java -version` | Bóc APK |
| Plugin + workspace | `bash install.sh --tool claude` | Mọi thứ |
| `adb` + emulator **đã root** (Android Studio AVD bản *Google APIs*, không phải *Play Store*) | `adb devices` | Chụp màn RESEARCH, soi runtime |
| `frida-tools` | `frida --version` | Soi API, giá gói (`runtime-probe`) |
| Figma MCP đã kết nối trong Claude | Claude đọc được link figma.com | CLONE |
| Gemini CLI + extension `nanobanana` + `GEMINI_API_KEY` | `gemini extensions list` | Ảnh PNG Intro / Premium cho CLONE, `ui-redesign`. Cài: `powershell -ExecutionPolicy Bypass -File .claude/skills/apk-research/tools/setup_gemini.ps1` (tự cài Node portable, hỏi API key, lưu vào biến môi trường User — không ghi vào repo) |

Sau khi cài, mở workspace trong Claude Code rồi gõ:

```
/research-apps:setup
```

Nó báo bảng ✅/❌ và lệnh cài cho chỗ còn thiếu.

---

## 3. Luồng RESEARCH — spec app mẫu, từng bước

Chỉ cần nhớ một lệnh; Claude tự đi qua các bước và **dừng hỏi bạn sau mỗi bước**.

```
/research-apps:apk-research ~/Downloads/app.apk
```

(Chỉ có link Play? Dán link vào, Claude sẽ tự tải bằng `apk-fetch`.)

| # | Chuyện gì xảy ra | Bạn cần làm | Ra file |
| :--- | :--- | :--- | :--- |
| 0 | Claude đọc `knowledge/` để biết team đã biết gì | Không | — |
| 0b | Claude hỏi gộp một lần | Chọn **RESEARCH**; trả lời kỹ câu "user mình khác user app này chỗ nào" | — |
| 1 | Bóc APK 12 pass | Chờ 2–10 phút | `02-evidence/evidence-pack.md` |
| 1b | Lấy Remote Config production (vị trí ad, cờ tính năng) | Không | `02-evidence/data/remote-config-production.json` |
| 1c | Cài app lên emulator root, soi API / giá gói | Mở emulator | `02-evidence/runtime/` |
| **2** | **Crawl chụp mọi màn** — Claude tap như người dùng, chụp từng màn / popup quyền / lần bung ad | **Ngồi cạnh**: khi Claude báo kẹt (ad toàn màn, captcha, đăng nhập) thì bấm giúp | `03-survey/screens/*.png` + **`screen-catalog.md`** |
| 3 | Viết brief 8 mục | Đọc | `04-brief/research-brief.md` |
| 4 | Tự soi brief, sửa chỗ bịa / chung chung | Duyệt | brief đã sửa |
| 5 | Dựng spec 4 view (PO · Dev · Tester · Tổng quan) | Duyệt | `index.html` + `README.md` |
| 5b | `spec-check` — cổng kiểm máy | Đọc bảng FAIL/WARN | — |
| 6 | Ghi lại bài học vào kho | Không | `knowledge/`, `INDEX.md` |

### Bước 2 là bước quyết định — `screen-catalog.md` trông thế nào

Mỗi màn / trạng thái một dòng:

| # | screen-id | Ảnh | Vào bằng cách nào | Màn này làm gì | Mỗi nút → đi đâu | Ad trên màn (khoá RC) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 01 | splash | `01-splash.png` | Mở app lần đầu | Load config + ad mở app | — (tự chuyển) | `open_splash` |
| 02 | language | `02-language.png` | Sau splash, lần đầu | Chọn ngôn ngữ | Next → onboarding | `native_language` |

Phải phủ: mọi màn mở được, tab, bottom sheet, dialog, **popup xin quyền**, **mỗi lần bung ad**, trạng thái rỗng / loading / lỗi, mở lần đầu (`pm clear`) **và** mở lần hai.

Màn không mở được → dòng ghi `CHƯA CHỤP` + lý do. **Còn `CHƯA CHỤP` mà bạn chưa chấp nhận thì Claude không dựng spec** (và `spec-check` báo FAIL).

> ⚠️ An toàn: nếu có điện thoại thật cắm USB, nhắc Claude khoá `adb -s <emulator-serial>` — nếu không lệnh tap có thể nhảy sang máy thật.

---

## 4. Luồng CLONE — spec app mình, từng bước

```
/research-apps:clone-spec apps/<app-mẫu>
```

| # | Chuyện gì xảy ra | Bạn cần làm | Ra file |
| :--- | :--- | :--- | :--- |
| 1 | Kiểm app mẫu đã RESEARCH đủ màn chưa | Nếu chưa → quay lại mục 3 | — |
| 2 | Hỏi link Figma | Dán link file Figma | `00-input/figma.md` |
| 2′ | **Chưa có Figma?** Claude **không tự vẽ UI** — nó xuất danh sách mọi màn + trạng thái designer cần vẽ, rồi dừng | Gửi file cho designer, chờ Figma xong rồi chạy lại lệnh | `00-input/figma-request.md` |
| 3 | Hỏi bảng khác biệt | Ghi rõ onboarding mới, flow đổi, ad thêm/bớt. **Không ghi = giống hệt app mẫu** | `00-input/clone-delta.md` |
| 4 | Đọc Figma, xuất ảnh từng frame, ghép frame ↔ màn app mẫu | Trả lời nếu Claude hỏi frame lạ thuộc màn nào | `03-design/frames/`, `frame-map.md` |
| 5 | Dựng spec theo **sườn 8 tab bắt buộc** (`--init` chép sườn, build chặn nếu thiếu tab / anchor / mục Dev); wireframe = frame Figma; phần khác đánh dấu `ĐỔI` / `MỚI` | Duyệt | `03-design/spec-body.html` → `index.html` + `README.md` |
| 6 | Dựng prototype bấm được từ frame Figma, tự bấm thử mọi luồng | Mở bấm thử | `03-design/prototype.html` |
| 7 | `spec-check` + ghi `INDEX.md` | — | — |

Figma đổi → chạy lại lệnh, Claude cập nhật đúng frame đổi.

---

## 5. Lệnh tiện ích

| Lệnh | Khi nào |
| :--- | :--- |
| `/research-apps:help` | Quên lệnh |
| `/research-apps:status` | Hôm sau quay lại — xem app nào đang dở, bước nào tiếp |
| `/research-apps:spec-check apps/<app>` | Trước khi gửi spec cho dev |
| `/research-apps:ui-redesign` | Muốn thiết kế UI mới (Claude Design) khi chưa có designer |

Dừng giữa chừng không sao — trạng thái lưu ở `apps/<app>/_state.json`, gõ lại lệnh là Claude chạy tiếp, không làm lại từ đầu.

---

## 6. Lỗi người mới hay mắc

| Sai | Đúng |
| :--- | :--- |
| Bảo Claude "viết spec app X" khi chưa có APK | Đưa APK / link Play trước — không có build thì spec toàn `CẦN XÁC MINH` |
| Làm CLONE trước RESEARCH | RESEARCH app mẫu trước, chụp đủ màn |
| Để Claude tự vẽ UI cho app mình | UI app mình chỉ từ Figma; chưa có thì gửi `figma-request.md` cho designer |
| Bỏ ngồi cạnh lúc crawl | Ad toàn màn, đăng nhập… cần bạn bấm giúp, nếu không sẽ thiếu màn |
| Thấy `CẦN XÁC MINH` là lo | Đó là chỗ cần người trả lời — đếm ra 0 mới đáng lo |
| Chép chữ / ảnh / icon app đối thủ vào spec app mình | Chỉ học cơ chế, chữ và hình phải làm mới |
| Spec ad trên emulator hiện "Test Ad" → tưởng sai | Bình thường: nội dung ad là test, **vị trí** ad là thật (đọc từ Remote Config) |

---

## 7. Checklist trước khi giao spec

- [ ] `spec-check` không còn FAIL
- [ ] RESEARCH: `screen-catalog.md` không còn `CHƯA CHỤP` (hoặc đã chấp nhận có lý do)
- [ ] CLONE: mọi màn có frame Figma, prototype bấm hết luồng
- [ ] Mở trang, chuyển đủ 4 view, bấm **⬇ Xuất** thử `.xlsx`
- [ ] App đã có trong portal `index.html` và `INDEX.md`
