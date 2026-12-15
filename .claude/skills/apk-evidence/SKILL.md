---
name: apk-evidence
description: Use when an APK/AAB/XAPK file must be turned into hard evidence — manifest, analytics screen registry, UI strings, backend endpoints, Room DDL, remote-config keys, ad placements, resource counts. Use when the user asks what is inside an APK, how many screens an app has, what SDKs or ad networks it uses, what its API looks like, or when any spec/brief needs a factual base. Also use when someone claims a number about an app and it must be verified against the build.
---

# APK Evidence — 12 pass quét bản build

Ra **evidence pack**: mọi dòng truy ngược được về một artifact. Không diễn giải, không suy đoán — phần suy luận để dành cho `research-brief`.

## Vì sao đọc được dù code bị R8 làm rối

R8 chỉ đổi tên class/method/field; Manifest, `res/`, `*.properties` và **string pool của `.dex`** (event analytics, endpoint, khoá RC, DDL, URL) còn nguyên — nên pass 4 đọc ra mọi màn kể cả UI Compose. Bảng đầy đủ Tầng A/B/C: `.claude/rules/evidence-standard.md`. Vùng mù Tầng C (logic điều kiện, công thức, ngưỡng hard-code, bố cục/chữ Compose) — **cấm đoán**.

## Chạy

```bash
PY=python
T=.claude/skills/apk-research/tools/bin/apkr.py
W=apps/<app-name>                            # kebab-case, không kèm ngày (research-workflow §2)

$PY "$T" extract "<duong-dan.apk>" "$W"     # giải nén + đọc string pool
$PY "$T" passes  "$W"                        # 12 pass → 02-evidence/
$PY "$T" passes  "$W" "<production-config.json>"   # nếu có config production
```

`.xapk` / `.apks` / `.apkm`: `extract` tự bóc `base.apk`. `.aab`: giải nén trước, lấy `base` module.

apktool + jadx **không nằm trong git** (~150MB) — lần đầu chạy `/research-apps:setup` (hoặc `python setup_tools.py`). `aapt2` dò tự động từ Android SDK.

## Đọc kết quả — làm gì sau khi script chạy xong

Script lo phần cơ học. **Bạn lo phần đọc hiểu**, và đây là phần script không làm thay được:

> **Tiết kiệm token — đọc theo tầng, không mở cả 12 file một lúc.**
> 1. Luôn đọc `evidence-pack.md` trước (~2KB, có số tổng quan + chỗ trỏ tới từng pass).
> 2. Chỉ mở `pass04` · `pass09` · `pass10` · `pass12` — bốn pass dựng luồng, kiếm tiền và phát hiện.
> 3. Các pass còn lại (`01–03`, `05–08`, `11`) chỉ mở **khi cần trả lời một câu cụ thể**; ưu tiên `grep` từ khoá trong file thay vì đọc cả file. Không bao giờ đọc `01-extracted/` (hàng trăm MB) — chỉ `grep` có giới hạn (`| head`).
> 4. Brief/spec trích số **từ evidence pack**, không đọc lại APK hay smali.

1. **Mở `02-evidence/evidence-pack.md`** — lấy số tổng quan.
2. **Pass 4 là pass quan trọng nhất.** Đọc `pass04-registry.md`, nhóm màn thành **luồng**: mở app (`splash` → `language` → `onboarding` → `home`), luồng chính, luồng kiếm tiền, luồng cài đặt. Script chỉ liệt kê, **bạn mới dựng được luồng**.
3. **Đối chiếu tên màn với `pass05-strings.md`** để lấy **chữ hiển thị thật** của tính năng — tên event là `photo_enhance_scr`, nhưng chữ user thấy nằm ở `strings.xml`.
4. **Pass 9 + pass 10 ghép lại** ra bức tranh kiếm tiền: khoá bật/tắt + ngưỡng + vị trí quảng cáo.
5. **Pass 12** — đọc kỹ, đây là chỗ tìm ra thứ người khác bỏ sót.

## Mẹo đã kiểm chứng

- **Khoá có ở `remote_config_defaults.xml` nhưng không có ở production** → app đang chạy bằng giá trị mặc định. Cách tìm ra ngưỡng "tưởng như không tồn tại".
- **Tên ad-unit lộ luồng ẩn**: `native_uni_question` / `_confirm` / `_thankyou` → luồng gỡ app có 3 bước.
- **Tên nhánh endpoint lộ vendor AI**: `/api/v1/runware/`, `/api/v1/ailab/`.
- **Đếm chuỗi theo tiền tố** để biết khối tính năng nào lớn nhất — 338 chuỗi `photo_editor_*` = trình chỉnh ảnh đầy đủ, không phải bộ filter.
- **Màn có trong registry nhưng 0 sự kiện click** = vùng mù analytics của chính app đó. Đây là **phát hiện có giá trị**, phải nêu, không được lờ đi.
- **`res/raw` cho số đếm thật** của shader / hiệu ứng / video — thay cho ước lượng "70+".

## Quy ước tên sự kiện khác nhau giữa app

Script đã thử `_scr` `_screen` `_view` `_page` `scr_*` `_show` và `_click` `_btn` `_tap` `_clicked` `click_*` `_select`.

Nếu pass 4 ra **0 màn**, đừng kết luận app không có analytics. Mở `01-extracted/dex-strings.json`, tự tìm mẫu đặt tên của app đó (grep các chuỗi lặp lại nhiều, dạng `snake_case`), rồi báo lại — mẫu mới nên được thêm vào `apkr.py`.

## Giới hạn phải nói thẳng với PO

Evidence pack **không** trả lời được: quảng cáo khó chịu tới mức nào, onboarding dài bao nhiêu màn thực tế user đi qua, giá gói trả phí trên chợ, app xử lý mất mạng ra sao. Những cái đó chỉ khảo sát tay mới ra → chạy skill `app-survey`.

## 12 pass — không bỏ pass nào

1 định vị nguồn · 2 Manifest (lọc bỏ activity SDK) · 3 `*.properties` (version thư viện, `billingclient.version`) · **4 registry analytics** ⭐ (`*_scr`/`*_click` → mọi màn, mọi nút) · 5 `strings.xml` (đếm theo tiền tố) · 6 dialog · 7 backend API · 8 Room DDL (tách bảng WorkManager) · **9 Remote Config** (defaults ⟷ production) · 10 bản đồ ad-unit · 11 tài nguyên (`res/raw`, font, `values-*`) · **12 đối soát chéo** + bảng vùng mù.

Chi tiết từng pass: [`../apk-research/references/apk-research-protocol.md`](../apk-research/references/apk-research-protocol.md).

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
