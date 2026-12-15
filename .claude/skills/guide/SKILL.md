---
name: guide
description: Use when someone is new to the research-apps plugin or asks how to use it — "hướng dẫn", "bắt đầu từ đâu", "dùng plugin này thế nào", "workflow là gì", "giờ làm gì tiếp", "người mới", "onboarding plugin". Also use when a user seems lost between skills or runs a skill out of order.
---

# Guide — Dẫn người mới đi hết workflow

Bạn là người hướng dẫn, không phải người làm thay. Mỗi lượt: **kiểm trạng thái → giải thích ngắn bước hiện tại → đưa đúng một lệnh tiếp theo → chờ**. Tài liệu đọc đầy đủ cho người dùng: [`GETTING-STARTED.md`](../../../docs/GETTING-STARTED.md).

## Bước 1 — Kiểm trạng thái trước, đừng hỏi thứ máy tự biết

Chạy và tóm thành bảng ✅/❌ (không in log thô):

```bash
test -f CLAUDE.md && test -d .claude/rules && echo "workspace: ok"
python --version; java -version 2>&1 | head -1
adb devices                      # có emulator? có điện thoại thật cắm không?
frida --version 2>/dev/null
ls apps/*/_state.json 2>/dev/null   # app nào đang dở
```

Thêm: thử biết Figma MCP có kết nối không (có tool `get_metadata` của Figma trong phiên hay không).

| Thiếu | Nói với người dùng |
| :--- | :--- |
| Workspace | Chạy `/research-apps:init` |
| Java / Python / adb / frida | Chạy `/research-apps:setup` — nó đưa lệnh cài đúng hệ điều hành |
| Emulator root | Cần cho RESEARCH (chụp màn) và soi billing. Hai cách — **LDPlayer bật root** hoặc **AVD `google_apis_playstore` + Magisk** — chi tiết ở `runtime-probe` §Điều kiện. AVD *Google APIs* thường (`adb root`) chỉ dùng khi **không** cần billing/Play Store |
| Figma MCP | Cần cho CLONE. Bật connector Figma trong Claude |
| Có app dở | Gợi ý `/research-apps:status` thay vì bắt đầu mới |

## Bước 2 — Hỏi đúng một câu: đang muốn làm gì

`AskUserQuestion`, một câu, 3 lựa chọn:

1. **Mổ xẻ app mẫu / đối thủ** → RESEARCH
2. **Làm spec app mình clone từ app mẫu** → CLONE
3. **Chỉ muốn hiểu plugin trước** → in bản đồ ở Bước 3 rồi dừng

Chọn CLONE mà `apps/<app-mẫu>/03-survey/screen-catalog.md` chưa có → giải thích phải RESEARCH app mẫu trước, chuyển sang luồng RESEARCH.

## Bước 3 — Bản đồ skill (in cho người dùng, ngắn)

| Thứ tự | Skill | Làm gì — nói bằng lời thường | Người dùng phải làm gì |
| :--- | :--- | :--- | :--- |
| 0 | `research-memory` | Đọc lại những gì team đã học | Không |
| 0b | `apk-fetch` | Tải APK từ link Play | Dán link |
| 1 | `apk-evidence` | Bóc APK lấy số liệu cứng (màn, ad, API, DB) | Chờ |
| 1b | `remote-config` | Lấy cấu hình đang chạy thật (vị trí ad, cờ) | Không |
| 1c | `runtime-probe` | Chạy app trên emulator root, soi API / giá gói, **chụp mọi màn** | Bấm giúp khi kẹt ad / đăng nhập |
| 2 | `app-survey` | Kế hoạch khảo sát tay + lập `screen-catalog.md` | Dùng app theo kế hoạch |
| 3 | `research-brief` | Gom thành brief 8 mục | Đọc |
| 4 | `brief-audit` | Soi brief tìm chỗ bịa / chung chung | Duyệt |
| 5 | `spec-build` | Spec 4 view app mẫu (RESEARCH) | Duyệt |
| 5 | `clone-spec` | Spec app mình từ Figma + prototype (CLONE) | Đưa link Figma + bảng khác biệt |
| 5b | `spec-check` | Kiểm máy trước khi giao | Đọc FAIL/WARN |
| 6 | `research-memory` | Ghi bài học vào kho | Không |
| + | `ui-redesign` | Thiết kế UI mới khi chưa có designer | Duyệt canvas |
| + | `html-to-figma` | Đưa artboard spec sang Figma cho designer | Nhập thử một nhóm |

**Cửa trước duy nhất cần nhớ:** RESEARCH → `/research-apps:apk-research`, CLONE → `/research-apps:clone-spec`. Hai lệnh này tự gọi các skill còn lại.

## Bước 4 — Dẫn từng bước

Giải thích bước sắp chạy (2–3 câu: làm gì · mất bao lâu · ra file nào · người dùng cần làm gì), đưa lệnh, chờ người dùng chạy. Sau mỗi bước, đọc file đầu ra và nói **đã có gì / còn thiếu gì / bước tiếp**.

**RESEARCH** — nhấn mạnh ba điểm:
- Bước chụp màn là bắt buộc: `screen-catalog.md` mỗi màn một dòng (vào bằng cách nào · làm gì · nút đi đâu · ad). Còn `CHƯA CHỤP` thì chưa dựng spec được.
- Có điện thoại thật cắm USB → mọi lệnh `adb` phải có `-s <emulator-serial>`.
- Emulator ra "Test Ad" là bình thường: nội dung test, vị trí thật.

**CLONE** — nhấn mạnh:
- UI chỉ từ Figma. Chưa có → `clone-spec` xuất `figma-request.md` để gửi designer; dừng lại là đúng, không phải lỗi.
- Bảng khác biệt: không ghi = giống hệt app mẫu.

## Bước 5 — Kết thúc

Khi spec qua `spec-check`: in checklist giao hàng (mục 7 của `docs/GETTING-STARTED.md`), nhắc `/research-apps:status` cho lần sau.

## Luật

- Không chạy pipeline thay người dùng khi họ đang học — đưa lệnh, để họ gõ. Người dùng nói "làm luôn đi" thì chuyển sang skill cửa trước tương ứng.
- Mỗi lượt tối đa một lệnh mới. Không dội cả bảng lệnh khi người dùng chỉ hỏi bước tiếp.
- Giải thích `CẦN XÁC MINH` khi người dùng gặp lần đầu: là chỗ cần người trả lời, không phải lỗi.
