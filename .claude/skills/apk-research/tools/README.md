# APK Research Tools

Thư mục chứa các công cụ trích xuất và phân tích file APK cho skill `apk-research`.

## 1. Cấu trúc thư mục

- `bin/`: Chứa các script Python cốt lõi (**được commit lên Git**):
  - `apkr.py`: Engine quét 12 pass trích xuất bằng chứng (evidence pack).
  - `apkget.py`: Tải APK tự động từ ADB / APKCombo / APKPure / Aptoide.
  - `screens.py`: Bóc tách màn hình, view hierarchy và navigation flow.
  - `rcfetch.py`: Đọc Firebase Remote Config production.
  - `specgen.py`: Sinh giao diện 4-view spec HTML.
  - `md2xlsx.py`: Chuyển đổi bảng markdown sang file Excel `.xlsx`.
- `requirements.txt`: Danh sách thư viện Python cần thiết (`openpyxl`).
- `setup_tools.py`: Script tự động cài requirements và tải `apktool.jar` + `jadx`.
- `apktool.jar` & `jadx/`: **Không commit lên Git** (do file `jadx-1.5.1-all.jar` nặng > 126MB vượt hạn mức 100MB của GitHub).

---

## 2. Cách cài đặt lại khi clone repo mới

Chỉ cần chạy 1 lệnh từ thư mục gốc hoặc trong thư mục này:

```bash
# Cách 1: Tự động chạy tất cả (cài pip package + tải apktool + jadx)
python setup_tools.py

# Cách 2: Nếu chỉ cài Python package
pip install -r requirements.txt
```

Hoặc trên Windows: click đúp file `setup_tools.bat`.

---

## 3. Yêu cầu môi trường

- **Python**: 3.9+ (đã test tương thích tốt với Python 3.10 – 3.14).
- **Java**: JRE hoặc JDK 11+ / 17+ / 21+ (để chạy `apktool.jar` và `jadx`).
- **aapt2**: Đi kèm Android SDK build-tools (tuỳ chọn, `apkr.py` tự dò tìm).
