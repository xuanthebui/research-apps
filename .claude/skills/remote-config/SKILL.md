---
name: remote-config
description: Use when the production Firebase Remote Config of an Android app is needed — the live values the app is actually running with, not the defaults baked into the APK. Use when asked what config keys an app uses, what a feature flag or ad threshold is set to, whether a feature is enabled in production, or when Pass 9 of the evidence pack shows defaults but no production values.
---

# Remote Config — lấy giá trị đang chạy thật

Pass 9 của evidence pack đọc được `res/xml/remote_config_defaults.xml` — đó là giá trị **đóng gói trong APK**, app dùng khi chưa fetch được. Giá trị **thật đang chạy** nằm trên server Firebase.

Skill này lấy phần còn lại. Có nó thì pass 9 mới đối chiếu được hai cột, và đó là chỗ lộ ra nhiều sự thật nhất.


## Hai đường, chọn theo app

| Đường | Dùng cho | Điều kiện |
| :--- | :--- | :--- |
| **A · Firebase REST API** | **App bất kỳ, kể cả đối thủ** | APK có đủ 4 định danh trong `strings.xml` |
| **B · ADB pull** | Chỉ app của bên mình | App đã tích hợp code ghi `firebase_current.json` |

Mặc định dùng **A**. Đường B chỉ dùng khi A thất bại và đó là app bên mình.

## Đường A — qua Firebase REST API

```bash
W=apps/<app-name>
python .claude/skills/apk-research/tools/bin/rcfetch.py ids   "$W"   # xem 4 định danh
python .claude/skills/apk-research/tools/bin/rcfetch.py fetch "$W"   # lấy config thật
```

Bốn định danh nằm nguyên văn trong `res/values/strings.xml` — đây là giá trị **public** mà chính app dùng để gọi Firebase, không phải secret:

| Khoá trong `strings.xml` | Vai trò |
| :--- | :--- |
| `google_api_key` | api_key |
| `google_app_id` | app_id |
| `project_id` | project_id |
| `gcm_defaultSenderId` | project_number |

Script làm hai bước đúng như SDK Firebase làm: đăng ký một Firebase Installation để lấy `authToken` + `fid`, rồi gọi `firebaseremoteconfig.googleapis.com` để nhận `entries`.

Kết quả ghi ra `02-evidence/data/remote-config-production.json`.

### Rồi chạy lại pass 9 để đối chiếu

```bash
python .claude/skills/apk-research/tools/bin/apkr.py passes "$W" "$W/02-evidence/data/remote-config-production.json"
```

`pass09-remote-config.md` giờ có đủ 4 cột: khoá · default trong APK · production · ghi chú lệch.

## Đường B — ADB pull từ máy thật

```bash
python .claude/skills/apk-research/tools/bin/rcfetch.py adb "$W" [package]
```

Kéo `/sdcard/Android/data/<package>/files/firebase_current.json`. Không truyền `package` thì script tự dò app đang chạy foreground.

**Chỉ chạy được nếu app đã có code ghi file đó.** App đối thủ gần như chắc chắn không có → dùng đường A.

Bật app trên máy, chờ qua splash vài giây rồi mới kéo — file được ghi lúc app fetch config xong.

## Đọc kết quả — bốn chỗ đáng soi nhất

1. **Khoá có ở defaults nhưng không có ở production** → app đang chạy bằng giá trị mặc định. Đây là cách tìm ra ngưỡng "tưởng như không tồn tại", ví dụ `distance_time_show_ads = 30`.
2. **Khoá lệch giá trị** → họ đã chỉnh sau khi phát hành. Chỗ nào chỉnh là chỗ họ quan tâm.
3. **Khoá bật/tắt tính năng** (`enable_*`, `show_*`, `is_*`) → tính năng nào đang tắt trong production. Tính năng có trong build nhưng tắt = thứ họ đang thử hoặc đã bỏ.
4. **Khoá quảng cáo và paywall** (`*_ads_*`, `*premium*`, `*paywall*`, `*credit*`) → ghép với pass 10 ra bức tranh kiếm tiền đầy đủ.

Đối chiếu tiếp với pass 4: khoá bật một màn mà registry không có màn đó → **tính năng sắp ra**. Đây là loại phát hiện brief thường thiếu.

## Khi không lấy được

Script báo thiếu định danh → **đừng đoán**. Kết luận đúng là một trong ba:

- App không dùng Firebase Remote Config, mà dùng cơ chế cấu hình khác (API riêng — soi pass 7).
- App dùng Firebase nhưng bản build này không nhúng đủ định danh.
- Định danh nằm ở chỗ khác `strings.xml` (hiếm).

Ghi `CẦN XÁC MINH` đủ 3 phần, nêu rõ đã thử đường nào và thất bại ở đâu.

API trả lỗi mạng hoặc `NO_TEMPLATE` → ghi lại nguyên văn lỗi, **không** viết "app không có remote config".

## Ranh giới

Đây là đọc **cấu hình của chính app** qua API public của Firebase, bằng đúng định danh app phát ra — tương đương việc cài app rồi xem nó nhận gì. Không chạm tới dữ liệu người dùng, không ghi, không sửa gì trên server của họ.

Vẫn giữ các luật cũ: **không paste ad-unit ID thật** vào tài liệu chia sẻ, không đưa `google_api_key` vào brief hay spec. Trong tài liệu chỉ ghi **tên khoá và giá trị nghiệp vụ**.

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
