---
description: Cài thư viện Python + tải apktool/jadx, kiểm tra Java · ADB · Frida
allowed-tools: Bash
---
1. Nếu thư mục hiện tại chưa có `.claude/skills/apk-research/tools/bin/apkr.py` → chạy `/research-apps:init` trước.
2. Chạy: `python .claude/skills/apk-research/tools/setup_tools.py $ARGUMENTS`
3. Kiểm tra thêm và báo bảng ✅/❌: `java -version`, `adb version`, `frida --version` (frida/adb chỉ cần cho `runtime-probe`).
4. Thiếu gì thì đưa đúng một lệnh cài cho hệ điều hành đang dùng (Windows: `winget install EclipseAdoptium.Temurin.17.jre`, `winget install Google.PlatformTools`; macOS: `brew install --cask temurin android-platform-tools`; Linux: `sudo apt install openjdk-17-jre adb`; Frida: `pip install frida-tools`).
