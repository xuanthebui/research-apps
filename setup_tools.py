#!/usr/bin/env python3
"""Lối tắt: chạy bản chuẩn ở .claude/skills/apk-research/tools/setup_tools.py (giữ một bản duy nhất)."""
import os, runpy, sys
target = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".claude", "skills", "apk-research", "tools", "setup_tools.py")
sys.argv[0] = target
runpy.run_path(target, run_name="__main__")
