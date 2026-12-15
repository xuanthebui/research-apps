#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apkget — tai file APK/XAPK theo package name hoac link Google Play.

    apkget.py info <package|play-url>
    apkget.py auto <package|play-url> <thu-muc-luu>   <- DUNG CAI NAY
    apkget.py get  <package|play-url> <thu-muc-luu>   (chi thu nguon online)

Nguon thu lan luot:
    1. May that qua ADB (chinh xac nhat — khong qua mirror nao)
    2. APKCombo   3. APKPure CDN   4. Aptoide API
Het ca 4 -> in huong dan de nguoi dung tu cung cap file.

CHI TAI DE PHAN TICH TINH. Khong cai, khong chay file tai ve.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import shutil
import subprocess
import ssl
try:
    ssl._create_default_https_context = ssl._create_unverified_context
except Exception:
    pass

try:  # Windows console mac dinh cp1252 -> vo khi in tieng Viet
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def pkg_of(s):
    s = s.strip()
    m = re.search(r"[?&]id=([\w.]+)", s)
    if m:
        return m.group(1)
    m = re.search(r"/([\w]+(?:\.[\w]+){2,})", s)
    if m:
        return m.group(1)
    return s


def dl_headers(url, referer=""):
    """Moi mirror doi mot Referer rieng — thieu no la bi 403 hoac tra ve HTML."""
    h = {"User-Agent": UA,
         "Accept": "application/vnd.android.package-archive,application/zip,"
                   "application/octet-stream,*/*",
         "Accept-Language": "en-US,en;q=0.9", "Connection": "keep-alive"}
    host = urllib.parse.urlparse(url).netloc.lower()
    if referer:
        h["Referer"] = referer
    elif "apkpure" in host or "winudf" in host:
        h["Referer"] = "https://apkpure.com/"
        h["Origin"] = "https://apkpure.com"
    elif "aptoide" in host or "pool.apk" in host:
        h["Referer"] = "https://en.aptoide.com/"
    elif "apkcombo" in host:
        h["Referer"] = "https://apkcombo.com/"
    return h


def http(url, timeout=45, headers=None):
    h = dl_headers(url)
    h["Accept-Language"] = "vi,en;q=0.8"
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout)


def play_info(pkg):
    """Metadata tu trang Google Play (the og:* + regex)."""
    url = "https://play.google.com/store/apps/details?id=%s&hl=vi" % pkg
    try:
        html = http(url).read().decode("utf-8", "replace")
    except Exception as e:
        return {"package": pkg, "error": str(e)}
    def og(p):
        m = re.search(r'<meta property="og:%s" content="([^"]*)"' % p, html)
        return m.group(1) if m else None
    title = (og("title") or "").replace(" - Apps on Google Play", "").replace(" – Ứng dụng trên Google Play", "")
    dev = re.search(r'href="/store/apps/dev(?:eloper)?\?id=[^"]*"[^>]*>(?:<[^>]*>)*([^<]{2,60})', html)
    installs = re.search(r'>([\d.,]+[KMB]?\+)</div><div[^>]*>Lượt tải xuống|>([\d.,]+[KMB]?\+)</div><div[^>]*>Downloads', html)
    rating = re.search(r'>(\d[.,]\d)</div><div[^>]*>[^<]*(?:sao|star)', html)
    return {"package": pkg, "title": title, "developer": dev.group(1).strip() if dev else None,
            "installs": (installs.group(1) or installs.group(2)) if installs else None,
            "rating": rating.group(1) if rating else None,
            "icon": og("image"), "play_url": url}



# ───────────────────────────────── nguon 0: may that qua ADB (tot nhat)

def find_adb():
    for c in (shutil.which("adb"),
              os.path.expanduser("~/AppData/Local/Android/Sdk/platform-tools/adb.exe"),
              os.path.expanduser("~/Android/Sdk/platform-tools/adb")):
        if c and os.path.isfile(c):
            return c
    return None


def adb_devices(adb):
    try:
        out = subprocess.run([adb, "devices"], capture_output=True, timeout=30)
        return [l.split("	")[0] for l in out.stdout.decode("utf-8", "replace").splitlines()[1:]
                if l.strip().endswith("device")]
    except Exception:
        return []


def src_adb(pkg, outdir):
    """Keo APK tu may that dang cam. Dung nhat, khong qua mirror nao."""
    adb = find_adb()
    if not adb:
        return None, "khong tim thay adb tren may"
    devs = adb_devices(adb)
    if not devs:
        return None, "khong co thiet bi nao dang ket noi (kiem tra USB debugging)"
    try:
        out = subprocess.run([adb, "shell", "pm", "path", pkg],
                             capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
    except Exception as ex:
        return None, "loi adb: %s" % ex
    paths = re.findall(r"package:(\S+)", out)
    if not paths:
        return None, "app '%s' chua duoc cai tren thiet bi" % pkg
    base = next((p for p in paths if p.endswith("base.apk")), paths[0])
    dst = os.path.join(outdir, "base.apk")
    os.makedirs(outdir, exist_ok=True)
    r = subprocess.run([adb, "pull", base, dst], capture_output=True, timeout=600)
    if r.returncode != 0 or not os.path.isfile(dst):
        return None, "adb pull that bai: " + r.stderr.decode("utf-8", "replace")[-200:]
    if len(paths) > 1:
        print("   (thiet bi co %d split apk, chi lay base.apk)" % len(paths))
    return dst, None


LAST_ERR = {}


def src_apkcombo(pkg):
    """APKCombo dat link that sau /r2? hoac /d?u= — phai resolve redirect.
    Luu y: APKCombo bat bot protection, request khong phai trinh duyet that
    thuong bi 403. Van giu trong chuoi vi co luc qua duoc."""
    for url in ("https://apkcombo.com/vi/app/%s/download/apk" % pkg,
                "https://apkcombo.com/app/%s/download/apk" % pkg,
                "https://apkcombo.com/downloader/?package=%s" % pkg):
        try:
            html = http(url).read().decode("utf-8", "replace")
        except Exception as ex:
            LAST_ERR["APKCombo"] = str(ex)
            continue
        for pat in (r'href="([^"]*?(?:/r2\?|/d\?u=)[^"]*)"',
                    r'href="(https://[^"]*?apkcombo[^"]*?\.(?:apk|xapk)[^"]*)"',
                    r'"(https://download\.apkcombo\.com/[^"]+)"'):
            m = re.search(pat, html)
            if not m:
                continue
            link = m.group(1).replace("&amp;", "&")
            if link.startswith("//"):
                link = "https:" + link
            elif link.startswith("/"):
                link = "https://apkcombo.com" + link
            return link
    return None


def src_apkpure(pkg):
    return "https://d.apkpure.com/b/XAPK/%s?version=latest" % pkg


def src_aptoide(pkg):
    try:
        u = "https://ws75.aptoide.com/api/7/app/get/package_name=%s" % pkg
        d = json.loads(http(u, 30).read().decode("utf-8", "replace"))
        path = d.get("nodes", {}).get("meta", {}).get("data", {}).get("file", {}).get("path")
        if path:
            return path
    except Exception:
        pass
    # Lui ve trang chi tiet: link that nam trong __NEXT_DATA__
    try:
        html = http("https://en.aptoide.com/app/market/%s" % pkg.replace(".", "-"), 30)             .read().decode("utf-8", "replace")
        m = re.search(r'"path(?:_alt)?"\s*:\s*"(https://[^"]+\.apk)"', html)
        if m:
            return m.group(1).replace("\u002F", "/")
    except Exception:
        pass
    return None


def refresh_apkpure(url):
    """Link CDN cua APKPure het han nhanh -> xin link moi."""
    m = re.search(r"/b/(?:XAPK|APK)/([\w.]+)", url) or re.search(r"[?&]package=([\w.]+)", url)
    pkg = m.group(1) if m else None
    if not pkg:
        return ""
    for kind in ("XAPK", "APK"):
        c = "https://d.apkpure.com/b/%s/%s?version=latest" % (kind, pkg)
        try:
            with urllib.request.urlopen(urllib.request.Request(c, headers=dl_headers(c)),
                                        timeout=20) as r:
                return r.url
        except Exception:
            continue
    return ""


def download(url, out_path, referer=""):
    try:
        return _download(url, out_path, referer)
    except urllib.error.HTTPError as ex:
        if ex.code != 403:
            raise
        fresh = refresh_apkpure(url)
        if not fresh:
            raise
        print("   403 -> xin link CDN moi ...")
        return _download(fresh, out_path, referer)


def _download(url, out_path, referer=""):
    req = urllib.request.Request(url, headers=dl_headers(url, referer))
    with urllib.request.urlopen(req, timeout=120) as r:
        total = int(r.headers.get("Content-Length") or 0)
        ct = (r.headers.get("Content-Type") or "").lower()
        if "text/html" in ct:
            raise RuntimeError("nguon tra ve HTML chu khong phai file")
        done = 0
        with open(out_path, "wb") as f:
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if total and done % (1 << 22) < (1 << 16):
                    print("  ... %.0f%% (%.1f/%.1f MB)" % (done * 100 / total, done / 1e6, total / 1e6),
                          flush=True)
    return done


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, target = sys.argv[1], sys.argv[2]
    pkg = pkg_of(target)

    if cmd == "info":
        print(json.dumps(play_info(pkg), ensure_ascii=False, indent=2))
        return 0

    if cmd == "auto":
        outdir = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else ".")
        os.makedirs(outdir, exist_ok=True)
        info = play_info(pkg)
        print("App: %s · %s" % (info.get("title") or "?", info.get("developer") or "?"))
        print("\n[1/4] May that qua ADB ...")
        f, err = src_adb(pkg, outdir)
        if f:
            print("OK: %s (%.1f MB) — keo tu thiet bi dang cam" % (f, os.path.getsize(f) / 1e6))
            with open(os.path.join(outdir, "play-info.json"), "w", encoding="utf-8") as fh:
                json.dump(dict(info, source="adb-device", file=f), fh, ensure_ascii=False, indent=2)
            return 0
        print("   khong duoc: %s" % err)

        for i, (name, fn) in enumerate((("APKCombo", src_apkcombo), ("APKPure", src_apkpure),
                                        ("Aptoide", src_aptoide)), start=2):
            print("\n[%d/4] %s ..." % (i, name))
            url = fn(pkg)
            if not url:
                why = LAST_ERR.get(name, "")
                print("   khong lay duoc link" + (" (%s)" % why if why else ""))
                continue
            ext = ".xapk" if "XAPK" in url.upper() else ".apk"
            out = os.path.join(outdir, pkg + ext)
            try:
                n = download(url, out, referer="https://%s/" % name.lower())
            except Exception as ex:
                print("   that bai: %s" % ex)
                if os.path.isfile(out):
                    os.remove(out)
                continue
            if n < 1_000_000:
                print("   file qua nho (%d byte), bo qua" % n)
                os.remove(out)
                continue
            print("OK: %s (%.1f MB) tu %s" % (out, n / 1e6, name))
            with open(os.path.join(outdir, "play-info.json"), "w", encoding="utf-8") as fh:
                json.dump(dict(info, source=name, file=out, size=n), fh, ensure_ascii=False, indent=2)
            return 0

        print("\n" + "=" * 68)
        print("KHONG TAI DUOC APK — can ban cung cap file.")
        print("=" * 68)
        print("Ba cach, chon cach nao tien nhat:")
        print("  1. Cam may Android da cai app, bat USB debugging, roi chay lai lenh nay.")
        print("  2. Tai tay tu apkcombo.com / apkpure.com / aptoide.com,")
        print("     bo file .apk hoac .xapk vao:  %s" % outdir)
        print("  3. Xin file APK truc tiep tu dev cua app do.")
        print("\nSau khi co file, chay tiep:")
        print("  python apkr.py extract \"%s/<ten-file>.apk\" \"%s\"" % (outdir, os.path.dirname(outdir)))
        return 1
    if cmd == "get":
        outdir = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else ".")
        os.makedirs(outdir, exist_ok=True)
        info = play_info(pkg)
        print("App: %s · %s · %s luot tai" % (info.get("title") or "?",
                                              info.get("developer") or "?",
                                              info.get("installs") or "?"))
        for name, fn in (("APKCombo", src_apkcombo), ("APKPure", src_apkpure), ("Aptoide", src_aptoide)):
            url = fn(pkg)
            if not url:
                print("- %s: khong lay duoc link" % name)
                continue
            ext = ".xapk" if "XAPK" in url.upper() else ".apk"
            out = os.path.join(outdir, pkg + ext)
            print("- %s: dang tai ..." % name)
            try:
                n = download(url, out, referer="https://%s/" % name.lower())
            except Exception as e:
                print("  that bai: %s" % e)
                if os.path.isfile(out):
                    os.remove(out)
                continue
            if n < 1_000_000:
                print("  file qua nho (%d byte), bo qua" % n)
                os.remove(out)
                continue
            print("OK: %s (%.1f MB) tu %s" % (out, n / 1e6, name))
            meta = dict(info, source=name, file=out, size=n)
            with open(os.path.join(outdir, "play-info.json"), "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)
            return 0
        print("Tat ca nguon deu that bai — tai tay roi dat vao %s" % outdir)
        return 1

    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
