# Template Research App — Chuẩn dùng chung

**Phiên bản:** 1.0 · **Người giữ:** [tên] · Dùng kèm `bo-prompt-research-app.md`

---

## CÁCH DÙNG

Hai mục đích, dùng đồng thời:

1. **Cho người** — khuôn chung để mọi bản research đọc được như nhau và so sánh được với nhau.
2. **Cho AI** — dán file này vào Skill / Project, kèm một brief mẫu đã duyệt. AI sẽ ra đúng cấu trúc ngay lần đầu.

Mỗi app khảo sát = một file theo khuôn này. Lưu ở nơi cả team tìm được, không để trong chat hay máy cá nhân.

---

# PHẦN 1 — PHIẾU KHẢO SÁT

Điền trong lúc dùng app. Đây là dữ liệu thô, không cần đẹp.

## 1.1 Thông tin chung

| | |
|---|---|
| App | |
| Package / bundle ID | |
| Nhà phát triển | |
| Lượt tải · Hạng · Category | |
| Điểm đánh giá · Số lượt | |
| Phiên bản khảo sát | |
| Ngày khảo sát · Người khảo sát | |
| Thiết bị · Hệ điều hành · Mạng | |

Ghi rõ thiết bị và mạng: app hiển thị khác nhau giữa máy mạnh và máy yếu, giữa Wi-Fi và 3G.

## 1.2 Kế hoạch ba phiên

| Phiên | Ghi lại gì | Lưu ý |
|---|---|---|
| **1 · Mở lần đầu** | Onboarding, xin quyền, ưu đãi người mới, popup ngày đầu, trạng thái rỗng khi chưa có dữ liệu | **Chỉ xem được một lần.** Bật quay màn hình trước khi mở app |
| **2 · Dùng bình thường** | Mọi màn, mọi nút, thứ tự vào ra | Đi hết luồng chính trước, luồng phụ sau |
| **3 · Cố tình phá** | Tắt mạng, mạng chậm, từ chối quyền, thoát giữa chừng, bấm liên tục, xoay màn hình, để app chạy nền lâu | Nguồn chính cho mục 1.5 |

## 1.3 Danh sách màn hình

| ID | Tên màn | Nhóm tính năng | Vào từ đâu | Đi ra đâu | Ghi chú |
|---|---|---|---|---|---|
| S1.1 | | | | | |

**Bảng phụ — màn chưa ghi nhận được**

| Màn app loại này thường có | Đã tìm chưa | Kết quả |
|---|---|---|
| Màn lỗi mạng | | |
| Màn lỗi server | | |
| Trạng thái rỗng | | |
| Cài đặt | | |
| Hết phiên đăng nhập | | |
| Quyền riêng tư / điều khoản | | |

Bảng phụ này thường dài hơn dự đoán. Điền được càng nhiều thì spec sau này càng ít thiếu.

## 1.4 Kiếm tiền

**Điểm chạm quảng cáo**

| Vị trí trong luồng | Định dạng | Điều kiện kích hoạt | User được gì | Mức khó chịu (1–5) |
|---|---|---|---|---|
| | | | | |

**Vật phẩm và giá**

| Tên | Giá | Kiếm free được không | Mất bao lâu | Quy đổi ra lượt xem ads |
|---|---|---|---|---|
| | | | | |

**Gói trả phí**

| Gói | Giá | Gỡ được gì | Có dùng thử không |
|---|---|---|---|
| | | | |

Cột *quy đổi ra lượt xem ads* hay bị bỏ, nhưng nó cho biết họ định giá gói trả phí dựa trên cái gì.

## 1.5 Trạng thái và lỗi

| Tình huống | App xử lý thế nào | Tốt hay tệ | Bên mình nên làm gì |
|---|---|---|---|
| Mất mạng khi tải lần đầu | | | |
| Mất mạng giữa chừng | | | |
| Mạng chậm | | | |
| Chưa có dữ liệu | | | |
| Từ chối quyền | | | |
| Thoát giữa chừng rồi quay lại | | | |
| Bấm liên tục một nút | | | |
| App vào nền lâu rồi mở lại | | | |

## 1.6 Thông tin kỹ thuật

| | |
|---|---|
| Dung lượng APK | |
| Android tối thiểu | |
| Quyền yêu cầu | |
| SDK / thư viện nhận diện được | |
| Mạng quảng cáo | |
| Data nằm trong app hay trên server | |

Suy luận từ mục này phải **tách rõ**: cái gì chắc chắn, cái gì đang đoán.

---

# PHẦN 2 — RESEARCH BRIEF

Đây là đầu ra chính. Người không tham gia khảo sát đọc phần này là đủ.

## 1 · App tham khảo
Tên, quy mô, vị thế trên chợ ứng dụng. 2–3 dòng.

## 2 · Bài toán họ giải cho user
Họ giúp user thoát khỏi việc gì. Không mô tả tính năng ở mục này.

## 3 · Danh sách tính năng

| Tính năng | Cốt lõi / Phụ trợ | Ghi chú |
|---|---|---|
| | | |

## 4 · Mô hình kiếm tiền
3–4 dòng. Nguồn doanh thu chính là gì, và **họ đánh đổi trải nghiệm ở chỗ nào** để có nguồn đó.

## 5 · Ba điều nên học

| # | Học cái gì | Vì sao hợp với user của mình |
|---|---|---|
| 1 | | |

Chỉ ghi ý tưởng và cách tiếp cận. Không đề xuất sao chép giao diện, nội dung, icon hay cách đặt chữ.

## 6 · Ba điều không nên bắt chước

| # | Cái gì | Vì sao không hợp bối cảnh mình |
|---|---|---|
| 1 | | |

Lý do phải nối về **user của mình**, không phải chê app kia.

## 7 · Ba khoảng trống

| # | Họ bỏ ngỏ chỗ nào | Mình khai thác được gì |
|---|---|---|
| 1 | | |

## 8 · Câu chưa trả lời được

| # | Câu hỏi | Vì sao khảo sát không ra | Cách tìm tiếp |
|---|---|---|---|
| Q1 | | | |

**Mục này rỗng nghĩa là chưa soi kỹ, không phải đã xong.**

---

# PHẦN 3 — CHECKLIST TRƯỚC KHI LƯU

**Dữ liệu**
- [ ] Đã ghi rõ phiên bản app, ngày khảo sát, thiết bị và mạng
- [ ] Bảng phụ "màn chưa ghi nhận được" đã điền kết quả từng dòng
- [ ] Mục 1.5 đã thử đủ tám tình huống
- [ ] Mọi con số trong brief đều truy được về một dòng ở Phần 1

**Chất lượng**
- [ ] Không có câu nào đúng với mọi app cùng loại
- [ ] Mục 5 mỗi dòng đều có lý do nối về user của mình
- [ ] Mục 6 lý do là "không hợp mình", không phải "app kia dở"
- [ ] Mục 4 có chỉ ra một đánh đổi cụ thể, ở màn cụ thể
- [ ] Mục 8 không rỗng

**Ranh giới**
- [ ] Không có đề xuất sao chép giao diện, nội dung hay cách đặt chữ
- [ ] Không đính kèm ảnh, âm thanh, hay chuỗi text lấy từ app đối thủ

**Lưu trữ**
- [ ] Đã lưu ở nơi cả team tìm được
- [ ] Đặt tên theo quy ước: `research-[tên app]-[YYYY-MM]`
- [ ] Ba tháng sau đọc lại vẫn hiểu — không viết tắt, không thiếu ngữ cảnh

---

# PHỤ LỤC — BÀI KIỂM TRA NHANH

Đọc từng câu trong brief và hỏi: **câu này có đúng với app khác cùng thể loại không?**

Nếu có → đó là nhận xét chung chung, không phải phát hiện. Bỏ hoặc viết lại cho cụ thể.

| Câu kém | Câu dùng được |
|---|---|
| App có UI hiện đại, dễ dùng | Toàn bộ điều hướng gói trong một thanh dưới 4 tab, không có menu ẩn |
| Họ kiếm tiền bằng quảng cáo | Rewarded ads là nguồn chính; ads xen kẽ chỉ xuất hiện sau màn kết thúc, không cắt ngang thao tác |
| Onboarding hơi dài | Onboarding 5 màn, không có nút bỏ qua, màn 3 xin quyền thông báo trước khi user thấy giá trị app |
| Nên học cách họ làm màn chủ | Nên học cách họ cho xem trước một phần nội dung khoá rồi mới chặn — user của mình cũng cần hiểu mình mất gì trước khi được mời xem ads |
