---
description: Liệt kê toàn bộ lệnh /research-apps:* và nên dùng lệnh nào lúc nào
---
In ra nguyên văn bảng dưới cho người dùng (không thêm bớt), rồi hỏi họ đang ở bước nào.

| Lệnh | Dùng khi |
| :--- | :--- |
| `/research-apps:apk-research` | **Cửa trước** — có file APK / link Play / "research app này". Chạy cả pipeline |
| `/research-apps:init` | Biến thư mục hiện tại thành workspace research (rules, knowledge, templates, tools) |
| `/research-apps:setup` | Cài openpyxl + tải apktool/jadx, kiểm tra Java/ADB/Frida |
| `/research-apps:status` | Xem các app đang dở (`_state.json`) và bước tiếp theo |
| `/research-apps:apk-fetch` | Chỉ có link Play / package, chưa có file APK |
| `/research-apps:apk-evidence` | Trích bằng chứng 12 pass từ bản build |
| `/research-apps:remote-config` | Lấy Firebase Remote Config production |
| `/research-apps:runtime-probe` | Soi động bằng Frida trên máy root (API, billing, prefs) |
| `/research-apps:app-survey` | Sắp cầm máy khảo sát tay / có ghi chép thô |
| `/research-apps:research-brief` | Gom evidence + khảo sát thành brief 8 mục |
| `/research-apps:brief-audit` | Soi brief trước khi giao |
| `/research-apps:spec-build` | Spec **RESEARCH** app mẫu (cần capture emulator đủ mọi màn) · `.xlsx` · `.pptx` |
| `/research-apps:clone-spec` | Spec **CLONE** app mình từ app mẫu — UI từ Figma (chưa có thì yêu cầu làm) + prototype |
| `/research-apps:apk-spec-research` | Viết / sửa / audit spec khi đã có build |
| `/research-apps:spec-check` | Cổng kiểm tra cơ học trước khi giao spec |
| `/research-apps:ui-redesign` | Thiết kế UI/UX mới cho app đã research |
| `/research-apps:research-memory` | Nạp kho kiến thức (đầu phiên) / ghi lại (cuối app) |
| `/research-apps:ui-ux-pro-max` | Tra cứu style, palette, font, UX guideline |
| `/research-apps:guide` | **Người mới** — dẫn từng bước hết workflow, kiểm máy + đưa lệnh tiếp theo |
| `/research-apps:help` | Bảng này |
