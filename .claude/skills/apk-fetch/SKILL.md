---
name: apk-fetch
description: Use whenever an Android app must be obtained as a file before it can be analysed — the user pastes a Google Play link, names a package like com.example.app, says "research app này", or asks to tear down an app they have not supplied a file for. Also use when a download failed earlier and must be retried, when an app is region-locked on Play, or when the user asks where to put an APK they downloaded themselves.
---

# APK Fetch — có file rồi mới nói chuyện phân tích

Không có file APK thì **không viết một chữ nào** về app đó. Đây là luật, không phải lời khuyên.

## Chạy

```bash
python .claude/skills/apk-research/tools/bin/apkget.py auto "<link hoặc package>" apps/<app-name>/00-input
```

Nhận cả hai dạng:
- Link đầy đủ `https://play.google.com/store/apps/details?id=com.example.photoeditor&hl=vi`
- Package trần `com.example.photoeditor`

## Bốn nguồn, thử theo thứ tự

| # | Nguồn | Khi nào được | Vì sao xếp thứ tự này |
| :--- | :--- | :--- | :--- |
| 1 | **Máy thật qua ADB** | Có thiết bị cắm USB, đã bật USB debugging, app đã cài | **Chính xác nhất** — đúng bản user đang chạy, không qua trung gian nào |
| 2 | APKCombo | Luôn thử | Có bản mới nhất — **nhưng thường trả `403`** vì bot protection. Vẫn giữ trong chuỗi vì có lúc qua được |
| 3 | APKPure CDN | Luôn thử | **Nguồn ăn thật trong thực tế.** Ưu tiên `.xapk` nên có đủ split |
| 4 | Aptoide | Luôn thử | API trước, rồi đọc `__NEXT_DATA__` từ trang chi tiết |

Script in rõ **lý do thất bại của từng nguồn** (`403 Forbidden`, `404`, `không có thiết bị`…) chứ không nuốt lỗi — nhìn log là biết nên chữa ở đâu.

### Ba chi tiết khiến tải được hay không (script đã làm sẵn — đọc khi phải sửa script)

1. **`Referer` theo từng host.** Thiếu là bị `403` hoặc nhận về trang HTML thay vì file: APKPure cần `Referer: https://apkpure.com/` + `Origin`, Aptoide cần `en.aptoide.com`, APKCombo cần `apkcombo.com`.
2. **Link CDN của APKPure hết hạn nhanh.** Gặp `403` giữa chừng thì xin link mới qua `d.apkpure.com/b/XAPK/<pkg>?version=latest` rồi tải lại — script tự làm.
3. **Kiểm `Content-Type`.** Trả về `text/html` nghĩa là trang lỗi, không phải APK — huỷ ngay, đừng lưu.

Được ở bước nào thì dừng ngay ở bước đó, ghi `play-info.json` kèm `source` để sau này biết file đến từ đâu.

### Đặt tên thư mục app

`apps/<app-name>/` — kebab-case tiếng Anh, ngắn gọn, **không phải package name đầy đủ**.
Ví dụ `com.example.photoeditor` → `apps/photo-editor/`.

## Không ra file từ bảng trên, hoặc cần billing chạy thật

→ **Phương án 3: cài từ Google Play trên emulator có root** (dưới đây). Vẫn không ra → **hỏi người dùng** (mục cuối).

> **KHÔNG dùng Aurora Store để lấy app đem soi billing.** App cài qua Aurora (sideload) bị **lỗi Play Billing**: `BillingClient` trả `SERVICE_UNAVAILABLE`/`ITEM_UNAVAILABLE` vì license check yêu cầu app do **chính Play Store cài** với tài khoản đăng nhập. Muốn soi productId/giá/luồng mua thì bắt buộc cài từ Play Store thật.

## Phương án 3 — Cài từ Google Play trên emulator có root

Đây là cách **duy nhất giữ được billing hợp lệ** mà vẫn root được để chạy Frida. Việc dựng emulator root thuộc [`runtime-probe`](../runtime-probe/SKILL.md) — ở đó có **2 lựa chọn (LDPlayer sẵn root / tự dựng AVD + Magisk) kèm ước lượng thời gian**; đọc skill đó để setup, rồi:

1. Emulator đã có **Play Store + root** và người dùng đã **đăng nhập tài khoản Google (test)** của họ (Claude không gõ mật khẩu).
2. Mở trang app: `adb shell am start -a android.intent.action.VIEW -d "market://details?id=<pkg>"`.
3. Bấm **Install** (chụp màn `adb exec-out screencap -p` để lấy toạ độ, đừng hard-code). Play tự tải + cài, billing hợp lệ.
4. Lưu lại bản APK để soi tĩnh: `adb shell pm path <pkg>` → `adb pull` từng split về `apps/<app>/00-input/`.

### Ranh giới: app giới hạn quốc gia

Nếu app bị **khóa theo quốc gia** thì chỉ tài khoản/thiết bị thuộc đúng nước đó mới cài được:

- **VPN KHÔNG giải quyết được.** Đã kiểm chứng: IP đã là Việt Nam (nơi app có bán) vẫn bị chặn → Play xét availability theo **quốc gia của TÀI KHOẢN**, không theo IP (xem `knowledge/patterns/vpn-khong-vuot-duoc-khoa-quoc-gia-tren-play.md`).
- Cách đúng: dùng **tài khoản Google thuộc nước có app** để đăng nhập Play trên emulator, hoặc **pull từ máy** người dùng đã cài sẵn.

## Khi mọi nguồn đều hỏng

**Dừng lại và hỏi.** Không suy đoán về app, không viết brief từ mô tả trên chợ ứng dụng, không nói "theo thông lệ app loại này thường…".

Đưa người dùng đúng ba lựa chọn:

1. **Cắm máy Android đã cài app** → bật USB debugging → chạy lại lệnh. Đây là cách nhanh nhất và cho file đúng nhất.
2. **Tải tay** từ `apkcombo.com` / `apkpure.com` / `aptoide.com` rồi bỏ file `.apk` hoặc `.xapk` vào `apps/<app-name>/00-input/`.
3. **Xin file từ dev** của app đó — nếu là app của chính bên mình thì đây mới là đường đúng, đỡ phải dịch ngược.

Nói rõ đường dẫn thư mục cần bỏ file vào. Đừng bắt người dùng tự đoán.

## Sau khi có file

```bash
python .claude/skills/apk-research/tools/bin/apkr.py extract "apps/<app>/00-input/<file>" apps/<app>
python .claude/skills/apk-research/tools/bin/apkr.py passes apps/<app>
```

`.xapk` / `.apks` / `.apkm` là zip chứa nhiều split APK — `apkr.py` tự bóc lấy `base.apk`, không cần làm gì thêm.

## Kiểm tra file trước khi tin

| Dấu hiệu | Nghĩa là |
| :--- | :--- |
| File < 1 MB | Không phải APK — thường là trang HTML lỗi. Script tự loại, nhưng nếu tải tay thì phải tự kiểm |
| `aapt2 badging` báo lỗi | File hỏng hoặc không phải APK hợp lệ |
| Package trong file ≠ package yêu cầu | **Tải nhầm app.** Dừng, báo người dùng, đừng phân tích tiếp |
| Version thấp hơn bản trên chợ | Mirror có độ trễ. Ghi rõ version đang phân tích, đừng nói "bản mới nhất" |

Pass 2 in ra package + version — **đối chiếu luôn với link người dùng đưa** trước khi đi tiếp.

## Ranh giới

File lấy từ **mirror** chỉ để **phân tích tĩnh** — không cài, không chạy. Muốn chạy app (runtime-probe, crawl màn) thì cài **từ Play Store** theo Phương án 3, không sideload file mirror.

Với app của đối thủ: đọc file là bình thường, nhưng mọi luật ở [`.claude/rules/research-workflow.md`](../../rules/research-workflow.md) mục 6 vẫn áp dụng — không chép nội dung, không dựng lại giao diện, không đưa ad-unit ID thật vào tài liệu chia sẻ.

## Bước tiếp theo

Có file rồi → `apk-evidence` (12 pass) → `remote-config` (cấu hình đang chạy thật).

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
