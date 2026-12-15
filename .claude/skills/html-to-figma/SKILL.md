---
name: html-to-figma
description: Use when the team needs app spec artboards inside Figma — "import vào Figma", "designer cần file Figma", "xuất HTML cho html.to.design", or when a previous import came back wrong (ảnh mất, ảnh méo, ảnh nhảy vị trí, artboard chồng nhau). Also use before shipping any Figma export.
---

# HTML → Figma — xuất artboard spec sang Figma

Figma không nhập HTML trực tiếp. Plugin **html.to.design** (by divRIOTS) mới đọc, tab *File*
nhận `.html` rời, `.zip` nhiều trang, `.mhtml`. File spec build sẵn (`apps/<app>/index.html`)
**không nhập được** — mỗi artboard nằm trong một shadow root, plugin không thấy.

Chuẩn phải đạt: [`.claude/rules/html-to-figma.md`](../../rules/html-to-figma.md). Skill này là cách làm.

## 1. Xuất

```bash
python .claude/skills/html-to-figma/tools/export_figma_html.py apps/<app>
```

Nguồn: `03-design/spec.json` + `03-design/boards/*.dc.html` (cùng nguồn `clone-spec` dùng để build).
Ra `05-export/figma/`:

| File | Đưa PO/designer khi |
| :--- | :--- |
| `<app>-figma.html` | **mặc định** — một file, mọi artboard, chia nhóm theo luồng |
| `<app>-figma.zip` | dự phòng khi file gộp nhập lỗi — mỗi artboard một trang, ảnh vẫn là `<img>` thật |
| `boards/NN-Tên.html` | chỉ cần vài màn |

## 2. Khai nhóm trước khi xuất

`spec.json`:

```json
"figma_sections": [
  { "name": "Onboarding", "boards": ["Splash", "LanguageLoading", "Language"] },
  { "name": "Premium · quyền · mở lại app", "boards": ["Paywall", "PaywallReady"] }
]
```

Board chưa xếp nhóm → script in `! chưa xếp nhóm (spec.json → figma_sections): …` và dồn vào nhóm
*Khác*. Thấy dòng đó thì xếp cho đủ rồi xuất lại, **đừng giao file còn nhóm Khác**.

Bố cục cố định trong script, đổi thì đổi ở đó chứ đừng sửa file xuất: mỗi nhóm một `<section>`
**nền trong suốt** + `<h2>` *tên nhóm · số màn*; artboard xếp **lưới `COLS` cột** (mặc định 4),
cách nhau 72 × 88 px, nhóm cách nhóm 120 px. Không dùng `flex-wrap` — wrap ăn theo bề rộng cửa sổ
lúc plugin render nên mỗi lần nhập ra một kiểu.

## 3. Bốn phép biến đổi script làm, và vì sao

| Việc | Vì sao bắt buộc |
| :--- | :--- |
| Phẳng hoá shadow DOM: mỗi artboard một `<div>`, CSS từng board được `scope()` theo lớp | plugin không đọc được shadow root |
| WebP → **PNG** (có alpha) / **JPEG** (đặc), thu còn 2× cỡ hiển thị | **Figma không đọc WebP** — để nguyên là vỡ ảnh hàng loạt. Đổi cả `<img src>` lẫn `background-image:url(…)` viết thẳng trong `style=""` |
| Giải `{{biến}}` của board thành giá trị tĩnh | plugin không chạy JS của `DCLogic` |
| Gom ảnh trùng thành biến CSS `--imN` | 300+ lượt ảnh → ~70 ảnh thật, file nhẹ đi ~4× |

## 4. Gom ảnh — ba luật không được quên

Gom ảnh buộc phải đổi `<img>` thành `<span class="figimg">` mang `background-image`. Đổi thẻ mà
thiếu một trong ba luật này là **ảnh mất, méo, hoặc nhảy chỗ khi nhập Figma**:

| Luật | Thiếu thì hỏng kiểu gì |
| :--- | :--- |
| Kích thước gốc để ở class riêng `.fiN` **ưu tiên thấp**, không ghi vào `style=""` (style chỉ khai một chiều thì chiều kia suy từ `aspect-ratio`) | cờ ngôn ngữ 512 px đè luật `.lrow .fl img{width:32px}`, tràn ra ngoài thẻ, che hàng dưới |
| **Nhân đôi mọi selector có `img`** sang `.figimg` | `.sec img{24px}` · `.card img.st{74%}` hết tác dụng → ảnh về cỡ gốc |
| **Dịch `object-fit: contain/cover`** sang `background-size` | ảnh nền không hiểu `object-fit` → kéo giãn 100% × 100%, méo |

## 5. Nghiệm thu — so từng phần tử, không nhìn ảnh chụp

`boards/NN-*.html` giữ nguyên `<img>`, không qua phép gom ảnh → đó là **bản đối chứng**. Mở file
gộp trong browser pane, nạp từng board vào `<iframe>`, duyệt song song hai cây DOM:

```js
const rect = root => { const b = root.getBoundingClientRect();
  return [...root.querySelectorAll('*')].map(e => { const r = e.getBoundingClientRect();
    return [e.tagName, r.left - b.left, r.top - b.top, r.width, r.height].map(Math.round) }) };
// A = rect(iframe.contentDocument.body)  ⟷  B = rect(figure.lastElementChild)
// A.length === B.length, và mọi số lệch ≤ 2px
```

Chỉ được nói "xong" khi **mọi** artboard khớp số phần tử + lệch ≤ 2 px, `img` còn lại = 0, và
file không còn chuỗi `image/webp`. Lỗi loại này ảnh chụp không bắt được: cờ 512 px nằm dưới thẻ
khác, chụp lên trông vẫn bình thường, nhập Figma mới lòi ra.

## 6. Giao hàng

Chép file tới chỗ PO quen lấy (hỏi nếu chưa biết), rồi nói đúng hai phần:

- HTML đã khớp artboard gốc tuyệt đối — số phần tử + toạ độ, có số đo;
- kết quả nhập **phụ thuộc plugin chạy trong Figma, không kiểm được tại máy** → nhập thử một nhóm
  trước khi nhập cả file; cài font **Inter** trên máy trước khi nhập thì chữ mới khớp.

Không tuyên bố "nhập vào Figma là đúng".
