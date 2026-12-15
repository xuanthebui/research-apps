# Bộ Prompt — Research App qua APK

Dùng kèm `template-research-app.md`. Chạy đúng thứ tự, cùng một chat. Thay hết `[ngoặc vuông]`.

**AI không mở được APK, không cài được app, không tự bấm thử.** Vai của nó: giúp bạn khảo sát có hệ thống và biến ghi chép thô thành dữ liệu dùng được.

**Ranh giới:** khảo sát để hiểu cách đối thủ giải bài toán là bình thường. Không lấy ảnh, âm thanh, chuỗi text, không dựng lại giao diện gần y hệt.

---

## P1 · Kế hoạch khảo sát
*Trước khi mở app.*

> Mình sắp khảo sát app `[tên]` (`[số lượt tải]` tải, hạng `[__]` mục `[category]`) để làm app `[thể loại]` cho thị trường `[nước]`. Bối cảnh bên mình: `[2–3 câu về user và điều muốn làm khác]`.
>
> Dựng cho mình kế hoạch khảo sát chia ba phiên: (1) mở lần đầu, (2) dùng bình thường, (3) cố tình phá. Mỗi phiên ghi rõ cần quay hoặc chụp lại cái gì.
>
> Nhấn mạnh những thứ **chỉ xem được một lần**: onboarding, màn xin quyền, ưu đãi người mới, popup ngày đầu, trạng thái rỗng khi chưa có dữ liệu.
>
> Thêm một mục cuối: với app `[thể loại]` thì người khảo sát hay bỏ sót chỗ nào?

⤷ *Đẩy lại nếu:* ra chung chung kiểu "xem UI, xem UX" → "Cụ thể hơn — app `[thể loại]` khác app thường ở chỗ nào?"

---

## P2 · Sắp lại ghi chép onboarding
*Ngay sau khi đi hết onboarding, ghi chép còn nóng.*

> Ghi chép thô của mình về onboarding `[tên app]`, viết vội nên lộn xộn:
>
> `[dán]`
>
> Sắp thành bảng: thứ tự · tên màn mình tạm đặt · mục đích của màn với nhà phát triển · thông tin họ lấy từ user · chỗ có thể làm user bỏ cuộc · có nút bỏ qua không.
>
> Chỗ nào ghi chép mình thiếu thì ghi "thiếu", đừng đoán thay mình.

⤷ *Đẩy lại nếu:* xuất hiện màn bạn không nhắc → "Màn `[__]` lấy từ đâu? Bỏ mọi thứ mình không nói tới."

---

## P3 · Danh sách màn hình
*Sau khi đi hết app.*

> Toàn bộ màn mình ghi được:
>
> `[dán, kể cả lộn xộn]`
>
> Dựng bảng: ID tạm (S1.1…) · tên màn · thuộc nhóm tính năng nào · vào từ đâu · đi ra đâu · ghi chú.
>
> Sau bảng, liệt kê riêng **những màn app loại này thường có mà mình chưa ghi nhận được** — màn lỗi mạng, lỗi server, trạng thái rỗng, cài đặt, hết phiên đăng nhập, quyền riêng tư.
>
> Đây là danh sách để mình quay lại đào, không phải để bạn điền hộ.

⤷ Danh sách thứ hai thường dài hơn dự đoán — và đó chính là những màn spec của bạn sau này cũng sẽ thiếu.

---

## P4 · Luồng kiếm tiền
*Phần giá trị nhất khi research app free.*

> Ghi chép về monetization của `[tên app]`:
>
> `[ads ở đâu, dạng gì, tần suất, gói trả phí, giá, cái gì bị khoá]`
>
> **Bảng 1 — điểm chạm quảng cáo:** vị trí trong luồng · định dạng · điều kiện kích hoạt · user được gì khi xem · mức khó chịu (1–5).
>
> **Bảng 2 — vật phẩm và giá:** tên · giá · kiếm free được không · nếu có thì mất bao lâu · quy đổi ra bao nhiêu lượt xem ads.
>
> **Bảng 3 — gói trả phí:** gói · giá · gỡ được gì · có dùng thử không.
>
> Rồi trả lời một câu: **nguồn doanh thu chính của họ là gì, và họ đánh đổi trải nghiệm ở đâu để có nó?**

⤷ *Đẩy lại nếu:* câu cuối ra "họ cân bằng giữa doanh thu và trải nghiệm" → "Chỉ ra một đánh đổi cụ thể, ở màn nào."

---

## P5 · Trạng thái và lỗi
*Sau phiên cố tình phá.*

> Mình đã thử: tắt mạng, mạng chậm, từ chối quyền, thoát giữa chừng, bấm liên tục, xoay màn hình, để app chạy nền lâu rồi quay lại. Kết quả:
>
> `[dán]`
>
> Bảng: tình huống · app xử lý thế nào · tốt hay tệ · bên mình nên làm gì.
>
> Rồi liệt kê tình huống mình chưa thử mà đáng thử với app `[thể loại]`, đánh dấu cái quan trọng nhất.

⤷ Output này là nguồn trực tiếp cho phần edge case khi viết spec sau này.

---

## P6 · Thông tin kỹ thuật APK

> Thông tin kỹ thuật APK `[tên app]`: dung lượng `[__] MB` · quyền `[dán]` · SDK nhận diện được `[dán]` · Android tối thiểu `[__]`.
>
> Suy ra giúp mình:
> - Mạng quảng cáo nào → gợi ý gì về quy mô doanh thu
> - Quyền nào cho thấy tính năng mình chưa nhìn thấy khi dùng app
> - Dung lượng đó gợi ý data nằm trong app hay tải từ server
>
> **Tách rõ hai nhóm: cái chắc chắn và cái đang suy đoán.**

---

## P7 · Chốt lấy gì, bỏ gì

> Từ toàn bộ khảo sát trên, chốt ba danh sách:
>
> **Nên học** — cách họ giải vấn đề bên mình cũng gặp. Mỗi mục: học cái gì, và vì sao hợp với user của mình.
> **Không nên bắt chước** — chỗ không hợp bối cảnh mình, kèm lý do nối về user của mình chứ không phải chê app kia.
> **Khoảng trống** — chỗ họ làm chưa tốt hoặc bỏ ngỏ.
>
> Danh sách một chỉ ghi ý tưởng và cách tiếp cận. Không đề xuất sao chép giao diện, nội dung, icon hay cách đặt chữ.

---

## P8 · Research brief
*Output cuối cùng.*

> Gom tất cả thành research brief theo tám mục:
>
> 1. App tham khảo — tên, quy mô, vị thế
> 2. Bài toán họ giải cho user — không mô tả tính năng ở mục này
> 3. Danh sách tính năng, đánh dấu cốt lõi / phụ trợ
> 4. Mô hình kiếm tiền, 3–4 dòng, có chỉ ra một đánh đổi cụ thể
> 5. Ba điều nên học, mỗi điều kèm lý do hợp với user của mình
> 6. Ba điều không nên bắt chước, kèm lý do
> 7. Ba khoảng trống khai thác được
> 8. **Những câu mình vẫn chưa trả lời được sau khảo sát**
>
> Mục 8 đừng bỏ. Khảo sát không ra thì ghi thẳng, đừng đoán.

---

## P9 · Soi lại brief
*Chạy trước khi lưu.*

> Đây là research brief mình vừa làm: `[dán]`
>
> Đọc từng câu và chỉ ra: **câu nào đúng với bất kỳ app nào cùng thể loại?** Những câu đó là nhận xét chung chung, không phải phát hiện.
>
> Sau đó kiểm ba điều: mục 5 có dòng nào chỉ khen app kia mà không nối về user của mình không; mục 4 có chỉ ra đánh đổi cụ thể ở màn cụ thể chưa; có con số nào không truy được về ghi chép gốc không.

⤷ Hỏi "brief này ổn chưa" thì nó khen. Hỏi "câu nào đúng với mọi app" thì nó đi tìm chỗ rỗng.

---

# XỬ LÝ KHI HỎNG

| Triệu chứng | Cách chữa |
|---|---|
| AI tự thêm màn / tính năng bạn không nhắc | "Bạn thêm `[__]` từ đâu? Viết lại, bỏ mọi thứ mình không nói tới." Đừng sửa tay |
| Output nghe hay nhưng rỗng | Bối cảnh ở P1 mỏng — bổ sung user của mình và điều muốn làm khác |
| Toàn nhận xét đúng với mọi app | Chạy P9, bắt nó tự lọc |
| AI khẳng định chắc nịch phần kỹ thuật | "Cái nào chắc chắn, cái nào suy luận? Tách hai nhóm." |
| Chat dài, bắt đầu lạc | Chat mới, dán lại P1 và phần ghi chép liên quan |

---

# THỨ TỰ CHẠY

| Giai đoạn | Prompt | Output |
|---|---|---|
| Trước khi mở app | P1 | Kế hoạch ba phiên |
| Trong lúc khảo sát | P2 → P3 | Danh sách màn + danh sách còn thiếu |
| Sau khảo sát | P4 → P5 → P6 | Kiếm tiền, trạng thái, kỹ thuật |
| Chốt | P7 → P8 → P9 | Research brief đã soi |

App cỡ vừa: khoảng nửa ngày, chưa tính thời gian tự dùng app.
