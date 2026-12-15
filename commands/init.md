---
description: Biến thư mục hiện tại thành workspace research (rules, knowledge, templates, assets, tools)
allowed-tools: Bash
---
Chạy lệnh sau để khởi tạo workspace ở thư mục hiện tại (không ghi đè file đã có):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/install.sh" --tool none --workspace "$(pwd)"
```

Sau đó báo người dùng đã tạo những gì, và gợi ý chạy `/research-apps:setup` rồi `/research-apps:apk-research`.
