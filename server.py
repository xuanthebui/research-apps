#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Local Intranet Web Server cho Kho Research & Đặc Tả App (Internal Company Network).
Chạy web server cục bộ, phục vụ đồng nghiệp trong mạng nội bộ công ty (LAN / Wi-Fi).

Hỗ trợ truy cập cả hai dạng:
    http://<IP>:8899/research-apps/
    http://<IP>:8899/

Cách chạy:
    python server.py                     # Khởi động server (cửa sổ tương tác, mở trình duyệt)
    python server.py --background        # Khởi động server chạy ngầm không hiện cửa sổ
    python server.py --status            # Kiểm tra trạng thái server đang chạy
    python server.py --stop              # Dừng server đang chạy
    python server.py --install-startup   # Cài đặt tự động bật khi mở máy (Windows Startup)
    python server.py --uninstall-startup # Gỡ bỏ tự động bật khi mở máy
"""

import argparse
import html
import http.server
import json
import mimetypes
import os
import re
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser

# Cấu hình mặc định
DEFAULT_PORT = 8899
BASE_PATH = "/research-apps"
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(ROOT_DIR, ".server.pid")
LOG_FILE = os.path.join(ROOT_DIR, "server.log")
STARTUP_DIR = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")
SHORTCUT_PATH = os.path.join(STARTUP_DIR, "AppSpecsPortal.lnk")

# Hỗ trợ chạy ngầm dưới pythonw (không có console window):
# Chuyển stdout và stderr sang server.log để không crash khi gọi print()
if sys.stdout is None or sys.stderr is None:
    try:
        _log_f = open(LOG_FILE, "a", encoding="utf-8", errors="replace", buffering=1)
        if sys.stdout is None:
            sys.stdout = _log_f
        if sys.stderr is None:
            sys.stderr = _log_f
    except Exception:
        pass

# Đảm bảo UTF-8 cho Windows console nếu có console
try:
    if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stderr is not None and hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Bổ sung MIME types chuẩn cho tài liệu kỹ thuật & mobile assets
MIME_MAP = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".ttf": "font/ttf",
    ".otf": "font/otf",
    ".apk": "application/vnd.android.package-archive",
    ".md": "text/markdown; charset=utf-8",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pdf": "application/pdf",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
}
for ext, mime in MIME_MAP.items():
    mimetypes.add_type(mime, ext)


def write_pid(port):
    """Ghi thông tin tiến trình hiện tại vào .server.pid."""
    try:
        with open(PID_FILE, "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "port": port, "start_time": time.time()}, f)
    except Exception:
        pass


def remove_pid():
    """Xoá file .server.pid khi server dừng."""
    try:
        if os.path.isfile(PID_FILE):
            os.remove(PID_FILE)
    except Exception:
        pass


def get_running_server_info(port=DEFAULT_PORT):
    """Kiểm tra server có đang hoạt động trên port không."""
    # 1. Thử HTTP ping /api/network hoặc /research-apps/api/network
    for ping_path in [f"{BASE_PATH}/api/network", "/api/network"]:
        try:
            import urllib.request
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{ping_path}", timeout=0.8) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    return data
        except Exception:
            pass

    # 2. Thử đọc .server.pid
    if os.path.isfile(PID_FILE):
        try:
            with open(PID_FILE, "r", encoding="utf-8") as f:
                info = json.load(f)
                return info
        except Exception:
            pass

    return None


def stop_server(port=DEFAULT_PORT):
    """Dừng server đang chạy trên cổng chỉ định."""
    stopped = False

    # 1. Kill PID từ file nếu có
    if os.path.isfile(PID_FILE):
        try:
            with open(PID_FILE, "r", encoding="utf-8") as f:
                pdata = json.load(f)
                pid = pdata.get("pid")
                if pid and pid != os.getpid():
                    subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
                    stopped = True
        except Exception:
            pass
        remove_pid()

    # 2. Tìm process đang chiếm port bằng PowerShell
    try:
        cmd = f'powershell -Command "Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique"'
        out = subprocess.check_output(cmd, shell=True, text=True).strip()
        for pid_str in out.splitlines():
            pid_str = pid_str.strip()
            if pid_str.isdigit():
                pid_int = int(pid_str)
                if pid_int > 0 and pid_int != os.getpid():
                    subprocess.run(f"taskkill /F /PID {pid_int}", shell=True, capture_output=True)
                    stopped = True
    except Exception:
        pass

    remove_pid()
    return stopped


def start_in_background(port=DEFAULT_PORT):
    """Khởi chạy server trong chế độ background hoàn toàn ngầm không hiện cửa sổ."""
    existing = get_running_server_info(port)
    if existing and existing.get("status") == "online":
        return True

    cmd = [sys.executable, os.path.abspath(__file__), "--port", str(port), "--no-browser"]
    CREATE_NO_WINDOW = 0x08000000
    DETACHED_PROCESS = 0x00000008

    try:
        subprocess.Popen(
            cmd,
            cwd=ROOT_DIR,
            creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
            close_fds=True
        )
        time.sleep(0.8)
        return True
    except Exception as e:
        print(f"❌ Không thể khởi động background server: {e}")
        return False


def install_startup():
    """Tạo shortcut trong thư mục Windows Startup để server tự động bật khi mở máy."""
    script_vbs = os.path.join(ROOT_DIR, "server", "start_hidden.vbs")
    ps_cmd = (
        '$ws = New-Object -ComObject WScript.Shell; '
        f'$s = $ws.CreateShortcut("{SHORTCUT_PATH}"); '
        '$s.TargetPath = "wscript.exe"; '
        f'$s.Arguments = \'"{script_vbs}"\'; '
        f'$s.WorkingDirectory = "{ROOT_DIR}"; '
        '$s.Description = "App Research & Specs Portal Server (LAN)"; '
        '$s.Save()'
    )
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True, capture_output=True)
        return True
    except Exception as e:
        print(f"❌ Lỗi tạo shortcut: {e}")
        return False


def uninstall_startup():
    """Gỡ bỏ shortcut khỏi thư mục Windows Startup."""
    if os.path.isfile(SHORTCUT_PATH):
        try:
            os.remove(SHORTCUT_PATH)
            return True
        except Exception:
            return False
    return True


def get_local_ip_addresses():
    """Tự động phát hiện các địa chỉ IPv4 nội bộ của máy (LAN/Wi-Fi công ty)."""
    ips = []
    # 1. Thử xác định IP của default route thông qua UDP socket
    for test_target in [("10.255.255.255", 1), ("192.168.255.255", 1), ("172.31.255.255", 1), ("8.8.8.8", 80)]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.3)
            s.connect(test_target)
            route_ip = s.getsockname()[0]
            s.close()
            if route_ip and route_ip not in ips and not route_ip.startswith("127."):
                ips.append(route_ip)
                break
        except Exception:
            pass

    # 2. Quét qua danh sách IP gắn với hostname
    try:
        hostname = socket.gethostname()
        _, _, host_ips = socket.gethostbyname_ex(hostname)
        for ip in host_ips:
            if ip not in ips and not ip.startswith("127.") and not ip.startswith("169.254."):
                ips.append(ip)
    except Exception:
        pass

    # 3. Fallback nếu không tìm thấy IP nào ngoài localhost
    if not ips:
        ips = ["127.0.0.1"]

    return ips


def get_apps_metadata():
    """Quét thư mục apps/ để cung cấp dữ liệu danh sách ứng dụng cho Portal."""
    apps_dir = os.path.join(ROOT_DIR, "apps")
    if not os.path.isdir(apps_dir):
        return []

    results = []
    for entry in sorted(os.listdir(apps_dir)):
        app_path = os.path.join(apps_dir, entry)
        if not os.path.isdir(app_path):
            continue

        has_spec = os.path.isfile(os.path.join(app_path, "index.html"))
        has_redesign = os.path.isfile(os.path.join(app_path, "redesign", "index.html"))
        has_evidence = os.path.isfile(os.path.join(app_path, "02-evidence", "evidence-pack.md"))
        has_brief = os.path.isfile(os.path.join(app_path, "04-brief", "research-brief.md"))

        summary_file = os.path.join(app_path, "02-evidence", "data", "summary.json")
        package_name = "?"
        app_name = entry
        if os.path.isfile(summary_file):
            try:
                with open(summary_file, "r", encoding="utf-8") as f:
                    sdata = json.load(f)
                    p2 = sdata.get("p02", {})
                    p5 = sdata.get("p05", {})
                    package_name = p2.get("package") or "?"
                    app_name = p5.get("app_name") or entry
            except Exception:
                pass

        results.append({
            "id": entry,
            "name": app_name,
            "package": package_name,
            "has_spec": has_spec,
            "has_redesign": has_redesign,
            "has_evidence": has_evidence,
            "has_brief": has_brief,
            "spec_url": f"{BASE_PATH}/apps/{entry}/index.html" if has_spec else None,
            "redesign_url": f"{BASE_PATH}/apps/{entry}/redesign/index.html" if has_redesign else None,
        })
    return results


class IntranetRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Handler phục vụ static files và các API endpoint nội bộ, có hỗ trợ Range Requests và alias /research-apps."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    def log_message(self, format, *args):
        # Log ngắn gọn: [GET] /path -> 200
        msg = f"[{self.log_date_time_string()}] {self.command} {self.path} -> {args[1]}\n"
        if sys.stderr:
            sys.stderr.write(msg)

    def end_headers(self):
        # Header CORS và Cache-Control cho môi trường nội bộ
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Range")
        self.send_header("Cache-Control", "no-cache, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        clean_path = parsed.path

        # 0. Hỗ trợ alias /research-apps (không có gạch chéo cuối -> redirect 301 sang /research-apps/)
        if clean_path == BASE_PATH:
            query = f"?{parsed.query}" if parsed.query else ""
            self.send_response(301)
            self.send_header("Location", f"{BASE_PATH}/{query}")
            self.end_headers()
            return

        # Nếu người dùng vào thẳng root '/', redirect 302 sang /research-apps/
        if clean_path == "/" or clean_path == "":
            query = f"?{parsed.query}" if parsed.query else ""
            self.send_response(302)
            self.send_header("Location", f"{BASE_PATH}/{query}")
            self.end_headers()
            return

        # Nếu đường dẫn bắt đầu bằng /research-apps/, loại bỏ prefix để map vào ROOT_DIR
        if clean_path.startswith(f"{BASE_PATH}/"):
            sub_path = clean_path[len(BASE_PATH):]
            if not sub_path:
                sub_path = "/"
            clean_path = sub_path
            self.path = sub_path + (f"?{parsed.query}" if parsed.query else "")

        # 1. API: Thông tin mạng nội bộ
        if clean_path == "/api/network":
            ips = get_local_ip_addresses()
            port = self.server.server_address[1]
            data = {
                "hostname": socket.gethostname(),
                "port": port,
                "base_path": BASE_PATH,
                "local_url": f"http://localhost:{port}{BASE_PATH}/",
                "lan_ips": ips,
                "lan_urls": [f"http://{ip}:{port}{BASE_PATH}/" for ip in ips],
                "apps_count": len(get_apps_metadata()),
                "status": "online"
            }
            body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        # 2. API: Danh sách ứng dụng
        if clean_path == "/api/apps":
            apps = get_apps_metadata()
            body = json.dumps(apps, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        # 3. Bảo vệ an toàn nội bộ: chặn truy cập thư mục nhạy cảm
        parts = clean_path.strip("/").split("/")
        sensitive_folders = {".git", ".env", ".github"}
        if any(part in sensitive_folders for part in parts):
            self.send_error(403, "Truy cap bi chan (Protected File)")
            return

        # 4. Phục vụ static files qua SimpleHTTPRequestHandler
        return super().do_GET()

    def guess_type(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext in MIME_MAP:
            return MIME_MAP[ext]
        return super().guess_type(path)


class ThreadedHTTPServer(socketserver.ThreadingTCPServer):
    """Server đa luồng cho phép nhiều đồng nghiệp truy cập cùng lúc."""
    allow_reuse_address = True
    daemon_threads = True


def find_available_port(start_port=DEFAULT_PORT, max_tries=20):
    """Tìm cổng còn trống nếu cổng mặc định đã bị chiếm."""
    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    return start_port


def print_banner(port, lan_ips):
    """In giao diện chào mừng đẹp mắt ra terminal."""
    hostname = socket.gethostname()
    line_w = 74
    print("=" * line_w)
    print(" 🚀 APP RESEARCH & SPECIFICATION PORTAL — NỘI BỘ CÔNG TY (LAN)")
    print("=" * line_w)
    print(f" [✓] Thư mục phục vụ:  {ROOT_DIR}")
    print(f" [✓] Máy chủ (Host):    {hostname}")
    print(f" [✓] Cổng lắng nghe:    {port} (0.0.0.0)")
    print("-" * line_w)
    print(" 🌐 TRUY CẬP TRÊN MÁY NÀY (Localhost):")
    print(f"    👉 http://localhost:{port}{BASE_PATH}/")
    print(f"       (hoặc: http://localhost:{port}/)")
    print()
    print(" 📱 ĐỒNG NGHIỆP TRUY CẬP TRONG MẠNG CÔNG TY (LAN / Wi-Fi):")
    for ip in lan_ips:
        print(f"    👉 http://{ip}:{port}{BASE_PATH}/")
    print("-" * line_w)
    print(" 💡 HƯỚNG DẪN DÀNH CHO TEAM:")
    print("    1. Máy tính / Điện thoại của đồng nghiệp kết nối cùng mạng Wi-Fi công ty.")
    print(f"    2. Gửi link http://{lan_ips[0]}:{port}{BASE_PATH}/ cho PO, Dev, QA.")
    print("    3. Trên thanh Header của trang web có nút 'Mạng Nội Bộ' hiển thị mã QR")
    print("       để quét mở ngay trên điện thoại Android/iOS kiểm thử.")
    print("    4. Nếu máy khác không kết nối được, hãy bấm 'Allow access' trên popup")
    print("       Windows Firewall hoặc chạy file server/allow_firewall.bat.")
    print("=" * line_w)
    print(" Nhấn Ctrl + C để dừng server bất cứ lúc nào.")
    print("=" * line_w)
    print()


def main():
    parser = argparse.ArgumentParser(description="Chạy Web Server Đặc Tả Ứng Dụng nội bộ trong công ty")
    parser.add_argument("--port", "-p", type=int, default=DEFAULT_PORT, help=f"Cổng chạy server (mặc định: {DEFAULT_PORT})")
    parser.add_argument("--no-browser", action="store_true", help="Không tự động mở trình duyệt khi khởi động")
    parser.add_argument("--background", action="store_true", help="Chạy ngầm hoàn toàn không hiện cửa sổ CMD")
    parser.add_argument("--status", action="store_true", help="Kiểm tra trạng thái server đang chạy")
    parser.add_argument("--stop", action="store_true", help="Dừng server đang chạy")
    parser.add_argument("--install-startup", action="store_true", help="Cài đặt tự động bật server cùng Windows (Startup)")
    parser.add_argument("--uninstall-startup", action="store_true", help="Gỡ bỏ tự động bật server cùng Windows")
    args = parser.parse_args()

    # 1. Cài đặt Startup Windows
    if args.install_startup:
        if install_startup():
            print(f"🟢 Đã cài đặt tự động khởi động server cùng Windows thành công!")
            print(f"   Vị trí shortcut: {SHORTCUT_PATH}")
            start_in_background(args.port)
            time.sleep(0.5)
            info = get_running_server_info(args.port)
            if info:
                print(f"   Server đã được khởi chạy ngầm tại cổng {args.port}:")
                print(f"   👉 Local: {info.get('local_url')}")
                for u in info.get("lan_urls", []):
                    print(f"   👉 LAN:   {u}")
        sys.exit(0)

    # 2. Gỡ bỏ Startup Windows
    if args.uninstall_startup:
        if uninstall_startup():
            print("🛑 Đã gỡ bỏ tự động bật server khỏi Windows Startup thành công.")
        else:
            print("ℹ️ Không tìm thấy shortcut trong thư mục Windows Startup.")
        sys.exit(0)

    # 3. Lệnh kiểm tra trạng thái (--status)
    if args.status:
        info = get_running_server_info(args.port)
        if info:
            print(f"🟢 Server ĐANG CHẠY tại cổng {info.get('port', args.port)}:")
            print(f"   Local URL: {info.get('local_url', f'http://localhost:{args.port}{BASE_PATH}/')}")
            for url in info.get("lan_urls", []):
                print(f"   LAN URL:   {url}")
            sys.exit(0)
        else:
            print(f"⚪ Server ĐANG TẮT (Không có dịch vụ nào chạy tại cổng {args.port}).")
            sys.exit(1)

    # 4. Lệnh dừng server (--stop)
    if args.stop:
        if stop_server(args.port):
            print(f"🛑 Đã dừng server tại cổng {args.port} thành công.")
        else:
            print(f"ℹ️ Không tìm thấy server nào đang chạy tại cổng {args.port}.")
        sys.exit(0)

    # 5. Khởi động background ngầm (--background)
    if args.background:
        if start_in_background(args.port):
            info = get_running_server_info(args.port)
            if info:
                print(f"🟢 Server đã chạy ngầm thành công tại cổng {args.port}:")
                for u in info.get("lan_urls", []):
                    print(f"   👉 {u}")
        sys.exit(0)

    # 6. Kiểm tra xem server đã đang chạy chưa khi chạy trực tiếp
    existing = get_running_server_info(args.port)
    if existing and existing.get("status") == "online":
        print(f"ℹ️ Server đã ĐANG CHẠY sẵn tại cổng {args.port}:")
        print(f"   👉 http://localhost:{args.port}{BASE_PATH}/")
        for u in existing.get("lan_urls", []):
            print(f"   👉 {u}")
        if not args.no_browser:
            webbrowser.open(f"http://localhost:{args.port}{BASE_PATH}/")
        sys.exit(0)

    port = find_available_port(args.port)
    if port != args.port:
        print(f"⚠️ Cổng {args.port} đang bận, tự động chuyển sang cổng: {port}")

    lan_ips = get_local_ip_addresses()

    try:
        httpd = ThreadedHTTPServer(("0.0.0.0", port), IntranetRequestHandler)
    except Exception as e:
        print(f"❌ Không thể khởi động server tại cổng {port}: {e}")
        sys.exit(1)

    # Ghi PID file
    write_pid(port)

    print_banner(port, lan_ips)

    # Tự động mở trình duyệt nếu không có cờ --no-browser
    if not args.no_browser:
        def open_browser():
            time.sleep(0.6)
            try:
                webbrowser.open(f"http://localhost:{port}{BASE_PATH}/")
            except Exception:
                pass
        threading.Thread(target=open_browser, daemon=True).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Đang dừng server nội bộ... Tạm biệt!")
    finally:
        remove_pid()
        httpd.server_close()
        sys.exit(0)


if __name__ == "__main__":
    main()
