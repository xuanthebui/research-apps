# Rule: HTML → Figma (Chuẩn Xuất Artboard Sang Figma)

> **Áp dụng cho:** Claude Code khi xuất bất kỳ spec/artboard HTML nào sang Figma trong workspace này.
> **Kích hoạt tự động khi:** PO nói "nhập vào Figma", "designer cần file Figma", "xuất cho html.to.design",
> hoặc báo một lần nhập trước bị lỗi ảnh / lệch bố cục.
> **Quan hệ với rule khác:** rule này quy định **chuẩn của file xuất**. [`spec-standard.md`](./spec-standard.md)
> quy định **cách trình bày spec**; [`evidence-standard.md`](./evidence-standard.md) vẫn quyết định
> **cái gì được viết**. Cách chạy: skill [`html-to-figma`](../skills/html-to-figma/SKILL.md).

## 1. Không sửa tay file xuất, không dựng khung khác

File xuất sinh bằng `html-to-figma/tools/export_figma_html.py` từ nguồn `03-design/boards/`.
Sửa artboard ở nguồn rồi chạy lại. Vá tay trong `05-export/` = lần xuất sau mất sạch.

## 2. Năm điều kiện của một file xuất hợp lệ

| # | Điều kiện | Vì sao |
| :--- | :--- | :--- |
| 1 | **Phẳng, tự chứa**: không shadow DOM, không file ngoài, ảnh là data URI | plugin không đọc được shadow root, không theo được đường dẫn tương đối |
| 2 | **Không còn WebP** — PNG (có alpha) / JPEG (đặc) | **Figma không đọc WebP**; sót một ảnh là vỡ một ảnh |
| 3 | **Không còn `{{biến}}`** của board | plugin không chạy JS |
| 4 | **Khớp artboard gốc**: cùng số phần tử, mọi toạ độ lệch ≤ 2 px | mọi mẹo giảm dung lượng đều có thể làm ảnh nhảy chỗ |
| 5 | **Chia nhóm theo luồng**, mỗi nhóm một `<section>` nền trong suốt có tiêu đề | 78 frame rời trong Figma thì không dò được màn nào thuộc luồng nào |

## 3. Đổi `<img>` thành `<span>` thì phải trả đủ ba món

Gom ảnh trùng thành biến CSS là cách duy nhất giữ file đủ nhẹ, nhưng nó đổi thẻ — và đổi thẻ là
mất bố cục nếu không bù lại:

1. kích thước gốc đặt ở **class ưu tiên thấp**, không đặt trong `style=""`;
2. **nhân đôi mọi selector có `img`** sang class thay thế;
3. **dịch `object-fit` sang `background-size`**.

Từng món thiếu đều cho một kiểu lỗi riêng: ảnh phóng to đè hàng khác · ảnh mất cỡ · ảnh kéo méo.

## 4. Nghiệm thu bằng số, không bằng ảnh chụp

Bản "mỗi artboard một file" giữ nguyên `<img>` → là **bản đối chứng**. Duyệt song song hai bản,
so toạ độ từng phần tử trong browser pane. Chỉ được nói "xong" khi:

- số phần tử khớp trên **mọi** artboard,
- mọi `left/top/width/height` lệch ≤ 2 px,
- `img` còn lại = 0, `image/webp` còn lại = 0.

Nhìn ảnh chụp không bắt được lỗi này. Đã có tiền lệ: ảnh cờ 512 px nằm dưới thẻ khác, chụp lên
trông vẫn bình thường, nhập Figma mới lòi ra.

## 5. Nói thẳng giới hạn

Plugin chạy **trong Figma**, không kiểm được tại máy. Báo PO đúng hai phần: *HTML đã khớp artboard
gốc tuyệt đối* và *kết quả nhập phụ thuộc plugin — nhập thử một nhóm trước*. Không tuyên bố
"nhập vào Figma là đúng".
