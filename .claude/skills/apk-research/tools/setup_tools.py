#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""setup_tools.py — Tự động cài đặt requirements và tải công cụ apktool + jadx.

Giúp giải quyết vấn đề folder tools quá nặng (~150MB, jadx-all.jar > 126MB)
không thể push lên GitHub/GitLab.

Cách sử dụng:
    python setup_tools.py            # Kiểm tra và tải các công cụ còn thiếu
    python setup_tools.py --force    # Tải lại toàn bộ (ghi đè file cũ)
    python setup_tools.py --no-pip   # Chỉ tải binary (apktool, jadx), bỏ qua pip
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

APKTOOL_VERSION = "2.11.1"
APKTOOL_URL = f"https://github.com/iBotPeaches/Apktool/releases/download/v{APKTOOL_VERSION}/apktool_{APKTOOL_VERSION}.jar"

JADX_VERSION = "1.5.1"
JADX_URL = f"https://github.com/skylot/jadx/releases/download/v{JADX_VERSION}/jadx-{JADX_VERSION}.zip"


def find_tools_dir(explicit_path=None):
    if explicit_path:
        return os.path.abspath(explicit_path)

    # 1. Thư mục hiện tại nếu script nằm trong tools/
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(script_dir) == "tools":
        return script_dir

    # 2. Tìm theo cấu trúc chuẩn của workspace
    candidates = [
        os.path.join(script_dir, ".claude", "skills", "apk-research", "tools"),
        os.path.join(script_dir, "app-research", ".claude", "skills", "apk-research", "tools"),
        os.path.join(os.getcwd(), ".claude", "skills", "apk-research", "tools"),
        os.path.join(os.getcwd(), "app-research", ".claude", "skills", "apk-research", "tools"),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return os.path.abspath(c)

    return os.path.abspath(candidates[0])


def download_with_progress(url, dest_path, description="Downloading"):
    print(f"[*] {description}: {url}")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ApkResearchSetup/1.0"},
    )

    tmp_path = dest_path + ".tmp"
    start_time = time.time()
    try:
        with urllib.request.urlopen(req) as resp, open(tmp_path, "wb") as out_file:
            total_size = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            block_size = 65536

            while True:
                chunk = resp.read(block_size)
                if not chunk:
                    break
                out_file.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = downloaded * 100 / total_size
                    mb_cur = downloaded / (1024 * 1024)
                    mb_tot = total_size / (1024 * 1024)
                    print(f"\r    -> {percent:5.1f}% ({mb_cur:6.1f} MB / {mb_tot:6.1f} MB)", end="", flush=True)
                else:
                    mb_cur = downloaded / (1024 * 1024)
                    print(f"\r    -> {mb_cur:6.1f} MB downloaded", end="", flush=True)

        print(f"\n    [OK] Đã tải xong trong {time.time() - start_time:.1f}s.")
        if os.path.exists(dest_path):
            if os.path.isdir(dest_path):
                shutil.rmtree(dest_path)
            else:
                os.remove(dest_path)
        shutil.move(tmp_path, dest_path)
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise RuntimeError(f"Lỗi khi tải từ {url}: {e}")


def install_python_requirements(tools_dir):
    print("\n--- [1/4] Kiểm tra thư viện Python ---")
    req_files = [
        os.path.join(tools_dir, "requirements.txt"),
        os.path.join(os.path.dirname(os.path.dirname(tools_dir)), "requirements.txt"),
        os.path.join(os.getcwd(), "requirements.txt"),
    ]
    req_file = next((f for f in req_files if os.path.isfile(f)), None)

    if req_file:
        print(f"[*] Cài đặt requirements từ: {req_file}")
        cmd = [sys.executable, "-m", "pip", "install", "-r", req_file]
        res = subprocess.run(cmd)
        if res.returncode == 0:
            print("    [OK] Cài đặt Python requirements thành công.")
        else:
            print("    [!] Lưu ý: 'pip install' trả về mã lỗi. Hãy kiểm tra lại môi trường pip.")
    else:
        print("[*] Không tìm thấy file requirements.txt, tự động cài: openpyxl")
        subprocess.run([sys.executable, "-m", "pip", "install", "openpyxl>=3.1.2"])


def setup_apktool(tools_dir, force=False):
    print("\n--- [2/4] Kiểm tra apktool.jar ---")
    apktool_jar = os.path.join(tools_dir, "apktool.jar")
    if os.path.isfile(apktool_jar) and not force:
        size_mb = os.path.getsize(apktool_jar) / (1024 * 1024)
        print(f"    [OK] apktool.jar đã có sẵn ({size_mb:.1f} MB). Bỏ qua (dùng --force nếu muốn tải lại).")
        return

    os.makedirs(tools_dir, exist_ok=True)
    download_with_progress(APKTOOL_URL, apktool_jar, f"Tải apktool v{APKTOOL_VERSION}")


def setup_jadx(tools_dir, force=False):
    print("\n--- [3/4] Kiểm tra jadx ---")
    jadx_dir = os.path.join(tools_dir, "jadx")
    jadx_bat = os.path.join(jadx_dir, "bin", "jadx.bat" if os.name == "nt" else "jadx")

    if os.path.isfile(jadx_bat) and not force:
        print(f"    [OK] jadx đã có sẵn tại {jadx_dir}. Bỏ qua (dùng --force nếu muốn tải lại).")
        return

    os.makedirs(tools_dir, exist_ok=True)
    zip_tmp = os.path.join(tools_dir, "jadx_temp.zip")

    download_with_progress(JADX_URL, zip_tmp, f"Tải jadx v{JADX_VERSION} (khoảng 33 MB nén)")

    print(f"[*] Giải nén jadx vào {jadx_dir} ...")
    if os.path.exists(jadx_dir):
        shutil.rmtree(jadx_dir, ignore_errors=True)
    os.makedirs(jadx_dir, exist_ok=True)

    with zipfile.ZipFile(zip_tmp, "r") as zf:
        zf.extractall(jadx_dir)

    if os.path.exists(zip_tmp):
        os.remove(zip_tmp)

    # Cấp quyền thực thi trên Linux/macOS
    if os.name != "nt":
        for root, _, files in os.walk(jadx_dir):
            for file in files:
                fpath = os.path.join(root, file)
                if os.path.splitext(file)[1] in ("", ".sh") and os.access(fpath, os.R_OK):
                    try:
                        os.chmod(fpath, 0o755)
                    except Exception:
                        pass

    print(f"    [OK] Giải nén jadx v{JADX_VERSION} thành công.")


def check_system_environment():
    print("\n--- [4/4] Kiểm tra môi trường hệ thống ---")
    # Check Java
    try:
        res = subprocess.run(["java", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        out = (res.stdout + res.stderr).splitlines()
        first_line = out[0] if out else "OK"
        print(f"    [OK] Java Runtime: {first_line}")
    except FileNotFoundError:
        print("    [!] CẢNH BÁO: Chưa tìm thấy 'java' trong PATH.")
        print("        apktool và jadx cần Java (JDK/JRE 11+ hoặc 17+) để chạy.")
        print("        Tải Java tại: https://adoptium.net/ hoặc qua winget: 'winget install EclipseAdoptium.Temurin.17.jre'")

    # Check aapt2
    aapt2 = shutil.which("aapt2") or shutil.which("aapt2.exe")
    if aapt2:
        print(f"    [OK] aapt2: {aapt2}")
    else:
        print("    [i] aapt2: Không tìm thấy trong PATH (apkr.py sẽ tự tìm từ Android SDK nếu có).")


def main():
    parser = argparse.ArgumentParser(description="Tự động cài đặt requirements và công cụ cho apk-research.")
    parser.add_argument("--force", action="store_true", help="Buộc tải lại apktool.jar và jadx dù đã tồn tại")
    parser.add_argument("--no-pip", action="store_true", help="Bỏ qua cài đặt pip requirements")
    parser.add_argument("--tools-dir", type=str, default=None, help="Đường dẫn tuỳ chỉnh tới folder tools")

    args = parser.parse_args()

    tools_dir = find_tools_dir(args.tools_dir)
    print("=" * 60)
    print(" APK-RESEARCH TOOL SETUP")
    print(f" Thư mục tools: {tools_dir}")
    print("=" * 60)

    if not args.no_pip:
        install_python_requirements(tools_dir)

    setup_apktool(tools_dir, force=args.force)
    setup_jadx(tools_dir, force=args.force)
    check_system_environment()

    print("\n" + "=" * 60)
    print(" HOÀN TẤT CÀI ĐẶT!")
    print(" Bây giờ bạn có thể chạy pipeline research apk bình thường:")
    print("   python .claude/skills/apk-research/tools/bin/apkr.py extract <app.apk> <workdir>")
    print("=" * 60)


if __name__ == "__main__":
    main()
