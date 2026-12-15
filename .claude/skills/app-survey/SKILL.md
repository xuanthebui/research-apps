---
name: app-survey
description: Use when a Product Owner is about to install and hand-test a mobile app (theirs or a competitor's) and needs a survey plan, or has just finished a session and has messy raw notes to turn into structured tables (screen list, error/empty states, ad touchpoints). Use when the user says they are about to open the app, pastes rough notes about onboarding or screens, or asks what to look for while using an app.
---

# App Survey — Khảo sát tay có hệ thống

Phần mà evidence pack **không** đọc được: trải nghiệm thật, độ khó chịu của quảng cáo, app xử lý lỗi ra sao, giá trên chợ.

> **Vai của bạn:** giúp PO khảo sát có hệ thống và biến ghi chép thô thành dữ liệu dùng được.
> **Không phải vai của bạn:** điền hộ những ô PO chưa quan sát. PO thiếu → ghi `thiếu`, tuyệt đối không đoán thay.

## Nếu đã có evidence pack — dùng nó để cá nhân hoá kế hoạch

Đây là điểm mạnh lớn nhất. Đọc `02-evidence/evidence-pack.md` + `pass04-registry.md` trước khi viết kế hoạch, rồi nói với PO những câu **cụ thể** thay vì checklist chung:

- *"Registry lộ ra 47 màn. Danh sách đây — bạn đi hết app rồi đối chiếu, màn nào không tìm thấy nghĩa là nó nằm sau điều kiện nào đó, đấy mới là chỗ đáng đào."*
- *"Có 6 màn 0 sự kiện click — `premium_scr`, `exit_scr`… Analytics của họ mù ở đây. Bạn bấm kỹ mấy màn này, ghi lại từng nút."*
- *"Pass 10 thấy `native_uni_question` / `_confirm` / `_thankyou` → nhiều khả năng luồng gỡ app có 3 bước. Thử gỡ app xem có đúng không."*
- *"Pass 9 có khoá `distance_time_show_ads = 30` → nghi là 30 giây giữa hai lần quảng cáo. Bấm đồng hồ đo thử."*

Chưa có evidence pack → chạy `apk-evidence` trước. Không có APK → vẫn khảo sát tay được, nhưng nói rõ với PO là sẽ thiếu phần kỹ thuật.

## Kế hoạch ba phiên

| Phiên | Ghi lại gì | Lưu ý sống còn |
| :--- | :--- | :--- |
| **1 · Mở lần đầu** | Onboarding, màn xin quyền, ưu đãi người mới, popup ngày đầu, trạng thái rỗng khi chưa có dữ liệu | **Chỉ xem được một lần.** Bật quay màn hình **trước khi** mở app. Muốn xem lại phải gỡ + xoá data |
| **2 · Dùng bình thường** | Mọi màn, mọi nút, thứ tự vào ra, quảng cáo hiện lúc nào | Đi hết luồng chính trước, luồng phụ sau |
| **3 · Cố tình phá** | Tắt mạng, mạng chậm, từ chối quyền, thoát giữa chừng, bấm liên tục, xoay màn hình, để app chạy nền lâu rồi quay lại | Nguồn chính cho bảng trạng thái & lỗi |

Ghi rõ **thiết bị · hệ điều hành · mạng** — app hiển thị khác nhau giữa máy mạnh và máy yếu, giữa Wi-Fi và 3G.

Cuối kế hoạch luôn thêm một mục: **với app thể loại này thì người khảo sát hay bỏ sót chỗ nào?** — trả lời cụ thể theo thể loại, không nói chung chung.

## Sắp ghi chép thô → bảng

PO dán ghi chép lộn xộn, bạn sắp thành bảng. **Chỉ dùng cái PO viết.**

**Onboarding:** thứ tự · tên màn PO tạm đặt · mục đích của màn với nhà phát triển · thông tin họ lấy từ user · chỗ có thể làm user bỏ cuộc · có nút bỏ qua không.

**Danh sách màn:** ID tạm (S1.1…) · tên màn · thuộc nhóm tính năng nào · vào từ đâu · đi ra đâu · ghi chú.

**Bảng trạng thái & lỗi:** tình huống · app xử lý thế nào · tốt hay tệ · bên mình nên làm gì.

Tám tình huống bắt buộc có: mất mạng khi tải lần đầu · mất mạng giữa chừng · mạng chậm · chưa có dữ liệu · từ chối quyền · thoát giữa chừng rồi quay lại · bấm liên tục một nút · app vào nền lâu rồi mở lại.

## Bảng phụ — màn chưa ghi nhận được

**Đây là bảng có giá trị nhất, và là bảng hay bị bỏ qua nhất.** Sau bảng danh sách màn, luôn liệt kê riêng những màn app loại này thường có mà PO chưa ghi nhận:

| Màn thường có | Đã tìm chưa | Kết quả |
| :--- | :--- | :--- |
| Lỗi mạng · lỗi server · trạng thái rỗng · cài đặt · hết phiên đăng nhập · quyền riêng tư / điều khoản | | |

Có evidence pack thì bảng này **không phải phỏng đoán** — lấy thẳng danh sách màn từ pass 4 trừ đi những màn PO đã ghi.

> Đây là danh sách để PO **quay lại đào**, không phải để bạn điền hộ. Và chính những màn này sau đó cũng sẽ là chỗ spec của PO bị thiếu.

## Khi bị đẩy lại

| Triệu chứng | Chữa |
| :--- | :--- |
| Bạn tự thêm màn PO không nhắc | Bỏ ngay, viết lại. Chỉ giữ cái PO nói |
| Kế hoạch ra chung chung kiểu "xem UI, xem UX" | Hỏi lại: app thể loại này khác app thường ở chỗ nào? Rồi viết theo đặc thù đó |
| Ghi chép PO mỏng | Không lấp bằng suy đoán — chỉ ra chính xác ô nào thiếu và cần quan sát gì để điền |

## Ranh giới

Ảnh chụp màn hình app đối thủ lưu ở `03-survey/screens/` là **bằng chứng local** (gitignore, bắt buộc cho spec RESEARCH). Không nhúng ảnh, âm thanh hay chuỗi text của họ vào **brief / tài liệu chia sẻ** — ở đó ghi chép mô tả **cơ chế**, không phải bản sao nội dung (`research-workflow.md` §6).

## Bước tiếp theo

Ghi chép đã sắp xong → chạy skill `research-brief`.

## Rule của workspace

Nguồn chuẩn là `.claude/rules/` (`research-workflow` · `evidence-standard` · `knowledge-base`). Skill và rule lệch nhau → **rule thắng**.
