# Rule: Knowledge Base (Chuẩn Kho Kiến Thức)

> **Áp dụng cho:** Claude Code khi làm việc trong workspace này.
> **Kích hoạt tự động khi:** bắt đầu bất kỳ phiên làm việc nào, và khi kết thúc một app.
> **Quan hệ với rule khác:** rule này quy định **cách tích luỹ**. [`research-workflow.md`](./research-workflow.md) quy định **trình tự**. [`evidence-standard.md`](./evidence-standard.md) quy định **cách tìm ra sự thật**.

---

## 1. Đọc trước khi hỏi — không thương lượng

Trước khi trả lời câu đầu tiên, trước khi chạy skill, trước khi hỏi PO bất cứ điều gì:

| File | Lấy gì | Hệ quả nếu bỏ qua |
| :--- | :--- | :--- |
| [`knowledge/po-profile.md`](../../knowledge/po-profile.md) | Bên mình là ai, user là ai, PO ưu tiên gì | Hỏi lại thứ PO đã trả lời → PO mất niềm tin |
| [`knowledge/feedback-log.md`](../../knowledge/feedback-log.md) | PO đã sửa lưng ở đâu | **Lặp lại lỗi cũ — lỗi nặng hơn lần đầu mắc** |
| [`knowledge/decisions.md`](../../knowledge/decisions.md) | Đã chốt học gì / bỏ gì | Đề xuất lại ý tưởng đã bị bác |
| [`INDEX.md`](../../INDEX.md) | Đã research app nào | Làm lại app đã có |
| `knowledge/patterns/*.md` | Mẫu thấy ở ≥2 app | Đặt câu hỏi cùn |
| `knowledge/categories/<loại>.md` | Đặc thù thể loại | Bỏ sót đúng chỗ người khác bỏ sót |

Sau khi đọc, **nói với PO bạn đã biết gì** rồi mới hỏi phần còn thiếu.

---

## 2. Ghi sau khi xong một app — năm chỗ

### 2.1 `INDEX.md`
Một dòng: app · package · thể loại · ngày · thư mục · có brief · có spec · rút ra mẫu gì.

### 2.2 `knowledge/feedback-log.md`
Mọi lần PO sửa lưng → một dòng. **Ghi luật, không ghi nhật ký.**

| Ghi kém | Ghi dùng được |
| :--- | :--- |
| PO bảo brief dài quá | Brief mục 3 tối đa 12 dòng tính năng; tính năng phụ gom một dòng |
| PO bảo sai số màn | Số màn lấy từ pass 4; không nhận diện được quy ước thì ghi `CẦN XÁC MINH`, không ước lượng |

### 2.3 `knowledge/patterns/<pattern-name>.md` — phần giá trị nhất

> **Một app là quan sát. Hai app mới là mẫu.**

Mỗi mẫu bắt buộc có đủ năm phần: **thấy ở app nào** · **cơ chế** · **bằng chứng** · **đánh đổi họ chấp nhận** · **với user của mình thì sao**.

Thiếu phần cuối thì mẫu chỉ là kiến thức suông. Khuôn: [`knowledge/patterns/_template.md`](../../knowledge/patterns/_template.md).

### 2.4 `knowledge/categories/<category>.md`
Đặc thù thể loại và **chỗ người khảo sát hay bỏ sót** — lần sau `app-survey` dùng luôn để ra kế hoạch sắc hơn.

### 2.5 `knowledge/po-profile.md`
Chỉ sửa khi phiên này làm lộ ra điều mới về user hoặc ưu tiên của PO. **Hỏi PO trước khi sửa file này** — đây là file gốc, không tự ý đổi.

---

## 3. Năm luật ghi nhớ

1. **Ghi luật, đừng ghi nhật ký.** Dòng nào không đổi được cách làm lần sau thì đừng ghi.
2. **Một app là quan sát, hai app mới là mẫu.** Đừng tổng quát hoá từ một app.
3. **Mẫu phải kèm bằng chứng** — app nào, pass nào, hoặc dòng khảo sát nào.
4. **Kiến thức sai còn tệ hơn không có.** Phát hiện dòng cũ sai → sửa và ghi rõ đã sửa, đừng để hai dòng mâu thuẫn.
5. **Không chép nội dung app đối thủ vào kho.** Mẫu mô tả **cơ chế**, không chứa chữ hiển thị, icon hay ảnh của họ.

---

## 4. So sánh chéo

PO hỏi *"mấy app này khác nhau chỗ nào"* → dựng bảng trong `comparisons/<chủ-đề>-comparison.md`: một cột một app, hàng là tiêu chí.

Chỉ dùng số đã có trong evidence pack của từng app. Thiếu ô nào → `CẦN XÁC MINH`. **Không lấy app này suy ra app kia.**
