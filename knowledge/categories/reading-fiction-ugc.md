# Thể loại: Đọc / viết truyện do người dùng đăng (UGC fiction)

**Số app đã research:** 1 — `inkitt-books` (Inkitt 5.6.1, 2026-10-29). Một app là quan sát: mọi dòng dưới đây là **điểm cần kiểm ở app sau**, chưa phải mẫu.

## Màn hình thể loại này gần như luôn có
| Màn | Vì sao cần | App nào có |
|---|---|---|
| Story Info (trang truyện) trước trình đọc | Quyết định đọc hay không: số chương, trạng thái hoàn thành, review, nhãn cảnh báo | inkitt (R01–R02) |
| Trình đọc + panel giao diện (font, nền, cỡ chữ, cuộn/lật trang) | Phiên đọc dài, cần tuỳ chỉnh | inkitt (R05–R06) |
| Ngăn mục lục chương trong trình đọc | Nhảy chương | inkitt (R07) |
| Khối cuối chương / cuối truyện (phản ứng, bình luận, review, gợi ý) | Điểm giữ chân và phản hồi tác giả | inkitt (R09, R26) |
| Library: đang đọc / list / lịch sử | Quay lại truyện đang đọc | inkitt (B06–B07) |
| Trang khoá nội dung trả phí | Điểm chuyển đổi doanh thu | inkitt (R16) |
| Phía tác giả: tạo truyện, editor chương, lịch đăng, analytics | Nguồn cung nội dung | inkitt (W01–W13) |
| Cài đặt nhãn cảnh báo nội dung / lọc nội dung | Truyện người lớn, nhiều chủ đề nhạy cảm | inkitt (T03, R03) |

## Chỗ người khảo sát hay bỏ sót
| Chỗ | Vì sao dễ sót |
|---|---|
| **Trình đọc bật FLAG_SECURE** | screencap trả 0 byte, ảnh đen — tưởng lỗi máy. Kiểm `dumpsys window` (`fl=… SECURE`), ghi bằng cây view `.secure.txt`; không vượt cơ chế chặn. Trang chặn trả phí và bình luận có thể **không** secure → chụp được |
| **Khối cuối truyện** | Phải đọc tới trang cuối của cả truyện; chọn truyện **ngắn** (≤ 5 chương) để tới đáy nhanh. Khối có thể nằm ngoài cây accessibility ở truyện này nhưng hiện ở truyện khác |
| **Nội dung trả phí theo tác giả** | Không tìm được bằng từ khoá "patron/premium". Lối vào thật: mục gói trên Story Info / nút Subscribe trên profile tác giả. Tìm qua chủ đề thịnh hành romance/werewolf ra nhanh hơn |
| **Chương mẫu → chương khoá** | Mục lục có thể không đánh dấu khoá; phải mở chương cuối mới thấy trang chặn. Dừng trước nút trả tiền cuối |
| **Hành vi offline** | Danh sách thư viện hiện từ cache nhưng mở truyện có thể không đọc được — phải mở hẳn một truyện đã lưu khi mất mạng, không chỉ nhìn danh sách |
| **Dialog khi thoát trình đọc** | Chỉ bung khi truyện chưa lưu — truyện đã lưu thì không bao giờ thấy |
| **Rate Us giữa lúc đọc** | Bung theo thời gian phiên đầu (~10 phút ở inkitt), không theo thao tác — crawl nhanh quá thì không gặp |
| **Phía tác giả** | Tạo truyện là hành động ghi lên tài khoản thật — xin PO duyệt trước; xoá truyện/chương có thể không làm được trong app (inkitt: không xoá được) → báo PO trước khi tạo |
| **App React Native / Expo** | apkr pass 4/7/8/10 gần như trống; tên màn, event, endpoint, DDL nằm trong `index.android.bundle` (Hermes) — xem `feedback-log` 2026-10-30 |

## Mô hình kiếm tiền phổ biến
| Mô hình | App nào dùng | Đánh đổi |
|---|---|---|
| Không ads; subscription do **từng tác giả** đặt bậc + giá, thanh toán ngoài Play (suy luận); chương mẫu free rồi khoá | inkitt | Không có doanh thu từ người đọc không theo tác giả nào; user chỉ gặp cổng sau khi đã đọc vài chương, không được báo trước chương nào khoá |
| Dẫn người đọc sang app/kênh khác cùng công ty (Galatea) | inkitt (build có, UI chưa thấy) | `CẦN XÁC MINH` |

## Câu hỏi nên hỏi ngay từ đầu khi research app thể loại này
1. App kiếm tiền ở phía **người đọc** (gói nền tảng / mở chương / ads) hay phía **tác giả bán cho fan**? Hai mô hình cho hai luồng màn rất khác.
2. Có chế độ khách không — đọc được gì trước khi đăng nhập?
3. Đọc offline thật sự được tới đâu (chương đã mở / truyện đã tải / không)?
4. Trình đọc có chặn chụp màn hình không → chuẩn bị ghi bằng cây view từ đầu.
5. PO có cho tạo nội dung thử (truyện nháp) trên tài khoản không, và xoá bằng cách nào?
