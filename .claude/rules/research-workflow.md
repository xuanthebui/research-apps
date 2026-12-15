# Rule: Research Workflow (Quy Trình Research App)

> **Áp dụng cho:** Claude Code khi làm việc trong workspace này.
> **Kích hoạt tự động khi:** người dùng đưa file APK, hỏi về một app đã research, hoặc yêu cầu làm research brief — **kể cả khi họ không nhắc tới rule này**.
> **Quan hệ với rule khác:** rule này quy định **trình tự làm việc**. [`evidence-standard.md`](./evidence-standard.md) quy định **cách tìm ra sự thật**. [`knowledge-base.md`](./knowledge-base.md) quy định **cách tích luỹ**. Phải tuân thủ cả ba.

---

## 1. Bảy bước, không bỏ bước

| # | Bước | Skill | Đầu ra | Bắt buộc |
| :--- | :--- | :--- | :--- | :--- |
| 0 | Nạp trí nhớ | `research-memory` | Biết bên mình là ai trước khi hỏi | ✅ |
| 0b | Lấy file APK | `apk-fetch` | `apps/<app>/00-input/` | ✅ khi chỉ có link |
| 1 | Trích bằng chứng | `apk-evidence` | `apps/<app>/02-evidence/` | ✅ khi có APK |
| 1b | Lấy config production | `remote-config` | `02-evidence/data/remote-config-production.json` | ✅ rất nên |
| 1c | Soi động (runtime) | `runtime-probe` | `02-evidence/runtime/*.jsonl` + `.md` | khi cần API thật / billing / logic ẩn, có máy root |
| 2 | Khảo sát tay | `app-survey` | `apps/<app>/03-survey/` | khi PO cầm máy |
| 3 | Viết brief | `research-brief` | `apps/<app>/04-brief/` | ✅ |
| 4 | Soi brief | `brief-audit` | Bảng lỗi + bản sửa | ✅ |
| 5 | Giao hàng | `spec-build` (RESEARCH) · `clone-spec` (CLONE) · `apk-spec-research` (sửa spec cũ) | Spec 4 view · `.xlsx` · `.pptx` | khi cần giao dev |
| 6 | Ghi nhớ | `research-memory` | `knowledge/` + `INDEX.md` dày thêm | ✅ |

**Bước 0 và bước 6 là hai bước hay bị bỏ nhất, và là hai bước làm workspace này khác một đống thư mục rời.**

Không có APK → bỏ bước 1, brief vẫn ra được nhưng phần kỹ thuật toàn `CẦN XÁC MINH`.
PO không cầm máy → bỏ bước 2, **nói trước** rằng phần trải nghiệm và độ khó chịu của quảng cáo sẽ trống, đừng lấp bằng suy đoán.
Không có máy root → bỏ bước 1c; giá gói, API payload thật và logic ẩn để `CẦN XÁC MINH`, đừng đoán từ tên endpoint. Bước 1c giải đúng những vùng mù Tầng C mà bước 1 (tĩnh) không với tới được.

**Khi có emulator root + app đã cài từ Play**, bước 1c/2 làm thêm ba việc (xem `runtime-probe` + `spec-standard` §2c):
- **Pull data local**: `adb shell "su -c 'cd /data/data && tar -cf /sdcard/d.tar <pkg>'"` → `adb pull` → `02-evidence/local-data/` (DB, shared_prefs, Remote Config production trong `files/frc_*`). Dùng `MSYS_NO_PATHCONV=1` trên Git Bash.
- **Phân tích trước khi crawl**: lập `03-survey/screen-expected.md` — mọi màn / view / dialog / toast / empty / lỗi / biến thể cờ RC / nhánh quyền suy ra từ evidence, kèm cách ép từng trạng thái (`spec-standard.md` §0 Bước A). **Crawl tới khi phủ 100% danh sách này**; `CHƯA CHỤP` chỉ hợp lệ khi đã thử hết cách ép và PO chấp nhận từng dòng.
- **Crawl có hỗ trợ**: `pm clear <pkg>` để reset về lần đầu, rồi lặp `screencap` + tap như người dùng, lưu `03-survey/screens/` — chụp **mọi màn, mọi popup xin quyền, mọi lần bung ad**. App IAA chèn native-full ad giữa các bước onboarding → tap tự động hay trượt, dừng nhờ PO bấm tiếp ở màn khó. **AN TOÀN: khóa cứng `adb -s <emulator-serial>` ở mọi lệnh** — emulator có thể tắt giữa chừng, nếu có điện thoại thật cắm USB thì lệnh không serial nhảy sang máy thật (suýt bấm/gửi nhầm). Bài học vận hành đầy đủ ở `runtime-probe` §Crawl có hỗ trợ.
- **Screen flow + bản đồ ad**: dựng Mermaid từ Manifest + luồng quan sát, chú thích vị trí ad từ Remote Config. Mẫu: `apps/pdf-reader-editor/03-survey/screen-flow-and-ads.md`.

---

## 2. Cấu trúc thư mục một app

Mỗi app khảo sát = một thư mục `apps/<app-name>/`, tên **kebab-case tiếng Anh**, không dấu.

```
apps/<app-name>/
├── 00-input/        file APK gốc
├── 01-extracted/    apktool + dex string pool  (nặng — dọn được sau khi xong)
├── 02-evidence/     pass01…pass12 + evidence-pack.md
├── 03-survey/       phiếu khảo sát tay
├── 04-brief/        research-brief.md
├── 05-export/       .xlsx · .pptx
└── _state.json      dừng giữa chừng, hôm sau chạy tiếp
```

Khuôn có sẵn ở [`templates/app-folder/`](../../templates/app-folder/README.md).

---

## 3. Quy ước đặt tên

| Đối tượng | Quy ước | Ví dụ |
| :--- | :--- | :--- |
| Thư mục app | kebab-case tiếng Anh | `apps/photo-ai-editor/` |
| File tài liệu | kebab-case tiếng Anh | `research-brief.md`, `feedback-log.md` |
| File so sánh | `<chủ-đề>-comparison.md` | `comparisons/paywall-comparison.md` |
| File mẫu lặp lại | `<tên-mẫu>.md` | `knowledge/patterns/trial-then-paywall.md` |
| File theo thể loại | `<thể-loại>.md` | `knowledge/categories/photo-ai.md` |

**Nội dung bên trong: tiếng Việt.** Tên feature, màn hình, khoá cấu hình, endpoint giữ **nguyên văn tiếng Anh** như trong build.

---

## 4. Checkpoint — PO được quyền dừng ở bất kỳ bước nào

Sau mỗi bước: báo kết quả, hỏi có đi tiếp không. Ghi trạng thái vào `_state.json`.

Hôm sau PO quay lại → đọc `_state.json`, nói rõ đang dừng ở đâu và còn thiếu gì, **đừng chạy lại từ đầu**.

---

## 5. Giao hàng

Tóm tắt 5 dòng cho PO: app tên gì · bao nhiêu màn · kiếm tiền bằng gì · ba điều đáng học · **còn bao nhiêu câu chưa trả lời được**.

Dòng thứ 6: **kho kiến thức dày thêm cái gì** sau app này.

> Brief không còn câu hỏi nào nghĩa là chưa soi kỹ, không phải đã xong.

---

## 6. Ranh giới khi khảo sát app đối thủ

| Được | Không được |
| :--- | :--- |
| Trích chuỗi, tên màn, ad-unit vào **evidence pack** (nằm trong máy, là bằng chứng) | Nhúng nguyên văn chữ hiển thị, icon, ảnh, âm thanh vào **brief · spec · sản phẩm** |
| Mô tả **cơ chế** họ dùng để giải một bài toán | Dựng lại giao diện gần y hệt, sao chép cách đặt chữ |
| Ghi ad-unit **tên vị trí** | Paste ad-unit **ID thật** vào tài liệu chia sẻ |

Khảo sát để hiểu cách đối thủ giải bài toán là bình thường. Sao chép thì không.

---

## 7. Khi PO nói brief sai / bịa

Dừng ngay → thừa nhận **cụ thể từng mục** → hỏi nguồn chuẩn → chạy lại **toàn bộ** chứ không vá từng chỗ → trình bảng đối chiếu *"đã ghi ⟷ thực tế"* trước khi viết lại → ghi một dòng luật vào [`knowledge/feedback-log.md`](../../knowledge/feedback-log.md).
