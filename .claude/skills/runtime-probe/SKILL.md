---
name: runtime-probe
description: Use when static APK evidence is not enough and the app's real runtime behaviour must be observed on a rooted device/emulator (Frida) — live API/HTTPS traffic, Play Billing productId/prices/purchase flow, SharedPreferences, gated logic. Use when the user asks what API an app really calls, what its real IAP prices are, how a feature flag behaves live, "soi động", "chạy thật xem nó gọi gì", when a Tier C blind spot can only be resolved by running the app, or when crawling/screenshotting every screen on an emulator for a RESEARCH spec.
---

# Runtime Probe — Soi Động App Đang Chạy (Frida, máy đã root)

Bổ sung cho `apk-evidence`: `apk-evidence` đọc **tĩnh** (Tầng A), skill này quan sát **động** — thứ chỉ lộ ra khi app chạy thật. Đây là **nguồn bằng chứng Tầng runtime** mới: xem [`evidence-standard.md`](../../rules/evidence-standard.md) §Thang bằng chứng.

> **Chỉ soi app nội bộ hoặc app được phép kiểm thử.** Frida cần máy root → dùng emulator/thiết bị test của team, không soi trên máy cá nhân có tài khoản thật.

## Khi nào dùng

| Cần gì | Lệnh | Giải được vùng mù nào của evidence pack |
| :--- | :--- | :--- |
| App thật gọi API nào (endpoint, header, token, body, response) | `api` | Pass 7 chỉ thấy đường dẫn; runtime thấy **payload thật + response** |
| Cấu hình billing: productId, giá, luồng mua | `billing` | Giá gói là Tầng C (Google Play trả lúc chạy) → đây là cách đọc ra |
| Một logic/điều kiện đặc biệt (gate, công thức, thứ tự) | `trace` / `force_*` | Logic trong bytecode R8 — chỉ chạy thật mới thấy |
| App đọc/ghi gì vào SharedPreferences | `prefs` | Trạng thái lưu cục bộ, cờ đã-trả-phí, số lần mở |

Không thay thế khảo sát tay (`app-survey`) — cái đó đo **trải nghiệm** (quảng cáo khó chịu tới đâu). Skill này đo **dữ liệu kỹ thuật lúc chạy**.

## Điều kiện: máy đã root — HỎI NGƯỜI DÙNG chọn cách

Frida cần `su`. Trước khi dựng, **hỏi người dùng chọn một trong hai** (nêu rõ ước lượng thời gian + ai làm gì):

| | **A — LDPlayer (người dùng tự dựng, sẵn root)** | **B — Claude tự dựng AVD + Magisk** |
| :--- | :--- | :--- |
| Ai làm | Người dùng cài LDPlayer trên PC của họ | Claude làm gần hết bằng `adb`/`sdkmanager` |
| Thời gian | ~10–15 phút (họ tải+cài LDPlayer rồi bật 1 toggle) | ~15–30 phút (phần lớn là tải ảnh ~3 GB) |
| Root | Bật sẵn: **Settings (⚙) → Other settings → Root → ON → khởi động lại** | Claude root bằng rootAVD/Magisk |
| Play Store + billing | Có sẵn | Có (ảnh `google_apis_playstore`) |
| Kết nối | `adb connect 127.0.0.1:5555` (cổng mặc định LDPlayer) | tự nhận qua `adb` |

Cả hai đều cần người dùng **đăng nhập một tài khoản Google (test) vào Play Store** nếu muốn cài app từ Play / soi billing. Claude **không gõ mật khẩu** — dừng ở màn Google cho họ nhập.

### Cách B — các bước Claude tự chạy (đã kiểm chứng, Android 14 / x86_64)

```bash
SDK=$ANDROID_SDK_ROOT               # vd C:\Users\<u>\AppData\Local\Android\Sdk
sdkmanager "system-images;android-34;google_apis_playstore;x86_64"   # ~3GB, timeout nền dài
avdmanager create avd -n research-play -k "system-images;android-34;google_apis_playstore;x86_64" -d pixel_6
emulator -avd research-play -no-snapshot -no-boot-anim -gpu swiftshader_indirect &
# Root bằng rootAVD (tải: gitlab.com/newbit/rootAVD): patch ramdisk + cài Magisk, tự reboot
#   Windows:  rootAVD.bat system-images\android-34\google_apis_playstore\x86_64\ramdisk.img
# Sau reboot: mở Magisk → nó xin "Requires Additional Setup" → OK → reboot lần nữa
```

Ảnh **`google_apis_playstore`** là bản production (`ro.build.type=user`) nên `adb root` KHÔNG chạy — phải root bằng Magisk. `su` của Magisk **hỗ trợ `su -c`** (khác `su` AOSP của ảnh `google_apis` thường).

**Cấp root cho adb shell (bước hay quên):** sau khi Magisk setup xong, `su -c id` vẫn bị *Permission denied* cho tới khi bật policy: mở **Magisk → tab Superuser → bật toggle cho `[SharedUID] Shell · com.android.shell`**. Xong thì `adb shell su -c id` trả `uid=0`.

> Ảnh `google_apis` thường (không playstore) có `adb root` nhưng `su` AOSP **không nhận `-c`** → `fridaprobe` tự dùng đường vòng adbd-root. Dùng ảnh này chỉ khi KHÔNG cần billing (không có Play Store).

Kiểm tra cuối: `adb shell su -c id` → `uid=0(root)`.

> Engine Frida (frida-server) **tự tải và cài** ở lần chạy đầu (khớp ABI + version), cache tại `~/.cache/research-apps/frida-server/`. Cần internet lần đầu. Không cài tay.

## Phụ thuộc

- Gói Python **`frida` dòng 16.x** (`pip install "frida>=16,<17"` — Frida 17 bỏ cầu nối Java, recipe sẽ lỗi).
- `adb` trong PATH, một thiết bị/emulator online.

Script: [`.claude/skills/apk-research/tools/bin/fridaprobe.py`](../apk-research/tools/bin/fridaprobe.py). Tự chứa: tự tải frida-server, hook OkHttp 3/4 + `HttpURLConnection` (API), Play Billing, `SharedPreferences`, và class/hàm bất kỳ (`trace`). **Không bắt** Cronet, gRPC hay OkHttp bị R8 đổi tên — khi đó `classes --filter http` tìm client thật rồi `trace`.

## Quy trình

Ghi mọi thứ vào thư mục runtime của app đang research:

```bash
A=apps/<app-name>; OUT=$A/02-evidence/runtime
P=.claude/skills/apk-research/tools/bin/fridaprobe.py

python $P doctor                              # 0) kiểm máy/root/engine + lấy package name
python $P api     com.example.app --out $OUT --seconds 120
python $P billing com.example.app --out $OUT --seconds 150
python $P prefs   com.example.app --out $OUT
python $P classes com.example.app --filter billing --out $OUT   # tìm tên class cho trace
python $P trace   com.example.app com.example.PaywallManager --out $OUT
```

Trong lúc script đếm giờ, **thao tác trên máy**: mở đúng màn, bấm mua gói, kích hoạt tính năng cần soi — không chạm thì không có gì để bắt.

Mỗi lần chạy sinh hai file trong `$OUT`:
- `<pkg>-<recipe>-<thời-gian>.jsonl` — bản ghi thô (có cả token, body đầy đủ).
- `<pkg>-<recipe>-<thời-gian>.md` — tóm tắt đọc được (bảng API, danh sách class, các lần gọi hàm).

## Crawl có hỗ trợ — bài học vận hành (đã kiểm chứng, app PDF Reader)

Khi crawl màn + chụp screenshot bằng `adb` trên emulator, tuân thủ các luật này — mỗi cái đổi bằng một lần vấp thật:

1. **KHÓA CỨNG `-s <serial>` ở MỌI lệnh adb.** Emulator có thể tắt giữa chừng; nếu có điện thoại thật cắm USB, lệnh không serial **nhảy sang máy thật** → suýt bấm/gửi nhầm trên máy người dùng. Luôn `adb -s emulator-5554 ...`. Trước mỗi loạt lệnh, kiểm `adb devices` chỉ có đúng emulator.
2. **Đóng quảng cáo đúng kiểu.** Inter của AdMob có 2 kiểu đóng: nút **X góc phải trên** (≈ `tap 1037 74` ở 1080×2400) *hoặc* nút **CLOSE góc trái dưới** (≈ `tap 286 2088`). Chụp màn để biết kiểu nào; nút chỉ active sau 1–3s. App bọc ad dày → mỗi cold start lại bung open/inter ad.
3. **Toạ độ nút theo ảnh, không hard-code mù.** Ảnh app dạng Compose → `uiautomator dump` thường rỗng; phải chụp `screencap` rồi nhân toạ độ hiển thị × (độ phân giải thật / độ rộng ảnh). Nút "Next"/CTA mỗi màn một chỗ.
4. **Reset về lần đầu**: `adb -s E shell pm clear <pkg>` để bắt trọn onboarding/permission.
5. **Cấp quyền nhanh qua adb** (khỏi lặn system settings): `appops set <pkg> MANAGE_EXTERNAL_STORAGE allow`, `pm grant <pkg> android.permission.POST_NOTIFICATIONS`. Nhưng vẫn chụp **màn xin quyền thật** (notification, camera, all-files) trước khi grant — đó là case cần có trong spec.
6. **Đẩy file thật để mở khoá luồng**: app PDF/office cần file hợp lệ. `adb push` một PDF thật vào `/sdcard/Download/` + broadcast `MEDIA_SCANNER_SCAN_FILE` (dùng `MSYS_NO_PATHCONV=1` trên Git Bash) → mở được viewer, AI, sign.
7. **App có màn chèn giữa**: native-full ad giữa onboarding, popup "Set As Default", popup Rate, dialog "Quit …?", màn giữ chân Uninstall — chụp hết, đó là các *case* spec cần.
8. **Magisk: policy shell reset sau mỗi reboot** → bật lại toggle `[SharedUID] Shell` trong tab Superuser; `su` của Magisk hỗ trợ `-c`.
9. **PairIP chặn Frida spawn** → dùng `--attach` vào app đang chạy (mở app bằng `am start -n <pkg>/<Activity>` trước — LDPlayer không có `monkey`), đừng spawn.

## Billing — đọc gì

> **Bắt buộc: app phải được cài từ Google Play Store thật** (không phải Aurora/sideload). Nếu không, `BillingClient` trả `SERVICE_UNAVAILABLE`/`ITEM_UNAVAILABLE` (license check fail) và `billing` bắt được rỗng. Xem cách cài từ Play trên emulator root ở [`apk-fetch`](../apk-fetch/SKILL.md) §Phương án 3.

`billing` trace các class công khai của Play Billing (`com.android.billingclient.api.*` — library giữ nguyên tên, R8 không đổi). Từ các lần gọi `queryProductDetailsAsync` / `launchBillingFlow` và object `ProductDetails` / `Purchase`, rút ra **productId thật, giá, chu kỳ, luồng mua**. App dùng SDK billing khác (RevenueCat…) → chạy `classes --filter purchase|billing|paywall` tìm tên rồi `trace`.

## Can thiệp (force) — dùng dè dặt, luôn ghi rõ

`trace <pkg> <class> <method>` chỉ **quan sát**. Để kiểm một gate (ví dụ "hàm `isPremium()` chặn gì"), phải viết thêm một script Frida nhỏ ép giá trị trả về (`fridaprobe.py` không có sẵn lệnh ép). Ép giá trị là **thí nghiệm**, không phải quan sát: kết quả ghi nhãn `suy ra từ thí nghiệm ép <method>=<giá trị>`, không ghi thành sự thật của app.

## Đưa vào evidence pack — luật không bịa vẫn áp

- Mỗi con số / endpoint / productId truy ngược về **một dòng trong file `.jsonl` cụ thể** (ghi tên file + số dòng). Không bắt được → `CẦN XÁC MINH` đủ 3 phần (cái gì chưa biết · vì sao không bắt được, ví dụ *Cronet*, *OkHttp bị đổi tên* hoặc *body nhị phân* · ai/làm sao lấy được).
- Không suy từ tên API ra giá trị không thấy trong capture. Tên là Tầng B, giá trị bắt được là Tầng runtime.
- **Ranh giới đối thủ** ([`research-workflow.md`](../../rules/research-workflow.md) §6): file `.jsonl` (có token, ad-unit ID thật) là bằng chứng **giữ trong máy** — `apps/*/02-evidence/runtime/*.jsonl` đã bị `.gitignore`. Khi đưa vào brief/spec: bỏ token, bỏ ad-unit ID thật, chỉ giữ cơ chế và giá trị cấu hình.

## Khi không soi được

- `doctor` báo chưa root → xem mục "máy đã root" trên, đừng cố chạy tiếp.
- Bắt được 0 record → app chưa phát sinh hành động trong thời gian theo dõi (thao tác lại, tăng `--seconds`), hoặc tầng hook không trúng (Cronet / OkHttp bị đổi tên / body nhị phân) → ghi `CẦN XÁC MINH`, đừng lấp bằng suy đoán.
- Cần xem traffic trực quan kiểu DevTools → dùng proxy như mitmproxy/HTTP Toolkit (kèm gỡ SSL pinning); ghi rõ nguồn khi trích vào evidence.
