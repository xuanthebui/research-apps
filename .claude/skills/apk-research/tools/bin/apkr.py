#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apkr — engine tinh chiet bang chung tu APK cho bo skill apk-research.

Subcommands:
    apkr.py extract <apk> <workdir>     giai nen: zip + aapt2 badging + apktool (+ jadx neu co)
    apkr.py passes  <workdir>           chay pass 1-12, xuat 02-evidence/
    apkr.py state   <workdir>           in _state.json

Nguyen tac: chi ghi cai doc duoc. Khong suy dien trong script.
Moi dong bang chung deu kem nguon (file / artifact).
"""
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import date

try:  # Windows console mac dinh cp1252 -> vo khi in tieng Viet
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../tools
APKTOOL = os.path.join(HERE, "apktool.jar")
JADX = os.path.join(HERE, "jadx", "bin", "jadx.bat" if os.name == "nt" else "jadx")


# ---------------------------------------------------------------- tien ich

def log(msg):
    print(msg, flush=True)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def wj(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def rd(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return default


def find_aapt2():
    for base in (
        os.path.expanduser("~/AppData/Local/Android/Sdk/build-tools"),
        os.path.expanduser("~/Android/Sdk/build-tools"),
        "/usr/local/lib/android/sdk/build-tools",
    ):
        if os.path.isdir(base):
            for v in sorted(os.listdir(base), reverse=True):
                for name in ("aapt2.exe", "aapt2"):
                    p = os.path.join(base, v, name)
                    if os.path.isfile(p):
                        return p
    return shutil.which("aapt2")


def run(cmd, cwd=None, timeout=1800):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return -9, "", "TIMEOUT sau %ds" % timeout
    except OSError as e:
        return -1, "", str(e)


def md_table(headers, rows):
    if not rows:
        return "_(khong co du lieu)_\n"
    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join([":---"] * len(headers)) + " |"]
    for r in rows:
        cells = [str(c).replace("|", "\\|").replace("\n", " ") for c in r]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


# ------------------------------------------------------- DEX string pool

def uleb128(buf, off):
    result = 0
    shift = 0
    while True:
        b = buf[off]
        off += 1
        result |= (b & 0x7F) << shift
        if not b & 0x80:
            return result, off
        shift += 7


def dex_strings(data):
    """Tra ve toan bo string literal trong mot file .dex.

    R8 lam roi TEN class/method/field nhung KHONG ma hoa chuoi ->
    string pool giu nguyen ten su kien analytics, endpoint, DDL SQL, khoa config.
    """
    out = []
    if data[:8] not in (b"dex\n035\x00", b"dex\n036\x00", b"dex\n037\x00",
                        b"dex\n038\x00", b"dex\n039\x00", b"dex\n040\x00"):
        if data[:3] != b"dex":
            return out
    try:
        count, off = struct.unpack_from("<II", data, 0x38)
    except struct.error:
        return out
    if count > 4_000_000:
        return out
    for i in range(count):
        try:
            soff = struct.unpack_from("<I", data, off + i * 4)[0]
            _n, p = uleb128(data, soff)
            end = data.index(b"\x00", p)
            out.append(data[p:end].decode("utf-8", "replace"))
        except (struct.error, ValueError, IndexError):
            continue
    return out


def collect_dex_strings(apk_path):
    strings = []
    with zipfile.ZipFile(apk_path) as z:
        dexes = [n for n in z.namelist() if n.endswith(".dex")]
        for n in sorted(dexes):
            strings.extend(dex_strings(z.read(n)))
    return dexes, strings


# ------------------------------------------------------------- extract

SDK_PKG_HINTS = (
    "com.google.", "com.android.", "androidx.", "com.applovin", "com.unity3d",
    "com.vungle", "com.mbridge", "com.bytedance", "com.pangle", "com.ironsource",
    "com.facebook", "com.adjust", "com.appsflyer", "io.branch", "com.onesignal",
    "com.chartboost", "com.inmobi", "com.fyber", "com.tapjoy", "com.smaato",
    "com.amazon", "com.revenuecat", "com.qonversion", "com.adcolony",
)


def cmd_extract(apk, workdir):
    workdir = os.path.abspath(workdir)
    inp = os.path.join(workdir, "00-input")
    ext = os.path.join(workdir, "01-extracted")
    os.makedirs(inp, exist_ok=True)
    os.makedirs(ext, exist_ok=True)

    apk = os.path.abspath(apk)
    target = os.path.join(inp, os.path.basename(apk))
    if os.path.abspath(apk) != os.path.abspath(target):
        shutil.copy2(apk, target)
    apk = target

    # .xapk / .apks / .apkm la zip chua nhieu split APK -> lay base.apk
    if apk.lower().endswith((".xapk", ".apks", ".apkm")):
        with zipfile.ZipFile(apk) as z:
            names = z.namelist()
            base = next((n for n in names if n.lower().endswith("base.apk")), None) or                    next((n for n in names if n.lower().endswith(".apk") and "config." not in n.lower()), None)
            if not base:
                raise RuntimeError("khong tim thay base.apk trong %s" % os.path.basename(apk))
            splits = [n for n in names if n.lower().endswith(".apk") and n != base]
            log("-- %s chua %d APK, lay '%s'" % (os.path.splitext(apk)[1], len(names), base))
            if splits:
                log("   (bo qua %d split: %s)" % (len(splits), ", ".join(os.path.basename(x) for x in splits[:6])))
            out_apk = os.path.join(inp, "base.apk")
            with open(out_apk, "wb") as f:
                f.write(z.read(base))
        apk = out_apk

    state = {"apk": apk, "workdir": workdir, "date": date.today().isoformat(), "steps": {}}
    log("== APK: %s (%.1f MB)" % (os.path.basename(apk), os.path.getsize(apk) / 1e6))

    # --- aapt2 badging (danh tinh nhanh, khong can giai nen)
    aapt2 = find_aapt2()
    badging = ""
    if aapt2:
        rc, out, err = run([aapt2, "dump", "badging", apk], timeout=300)
        badging = out if rc == 0 else ("LOI aapt2: " + err)
        state["steps"]["aapt2"] = "ok" if rc == 0 else "loi"
    else:
        badging = "CAN XAC MINH: khong tim thay aapt2 tren may."
        state["steps"]["aapt2"] = "thieu"
    w(os.path.join(ext, "aapt2-badging.txt"), badging)

    # --- dex string pool (luon chay, nhanh, khong phu thuoc cong cu ngoai)
    log("-- doc DEX string pool ...")
    dexes, strings = collect_dex_strings(apk)
    wj(os.path.join(ext, "dex-strings.json"),
       {"dex_files": dexes, "count": len(strings), "strings": strings})
    log("   %d file dex, %d chuoi" % (len(dexes), len(strings)))
    state["steps"]["dex_strings"] = {"dex": len(dexes), "strings": len(strings)}

    # --- danh sach entry trong zip (tai nguyen, .so, assets)
    with zipfile.ZipFile(apk) as z:
        entries = [{"name": i.filename, "size": i.file_size} for i in z.infolist()]
        # file .properties nam o goc APK -> phien ban thu vien (Pass 3)
        props = {}
        for i in z.infolist():
            if i.filename.endswith(".properties") and i.filename.count("/") <= 1:
                try:
                    body = z.read(i.filename).decode("utf-8", "replace")
                except Exception:
                    continue
                kv = dict(re.findall(r"^([\w.\-]+)=(.*)$", body, re.M))
                if kv:
                    props[i.filename] = kv
    wj(os.path.join(ext, "zip-entries.json"), entries)
    wj(os.path.join(ext, "lib-properties.json"), props)

    # --- apktool: giai ma res/ + AndroidManifest.xml ve dang text
    apktool_out = os.path.join(ext, "apktool")
    if os.path.isfile(APKTOOL):
        if os.path.isdir(apktool_out):
            shutil.rmtree(apktool_out, ignore_errors=True)
        log("-- apktool d ... (co the vai phut)")
        rc, out, err = run(["java", "-jar", APKTOOL, "d", "-f", "-s", "-o", apktool_out, apk],
                           timeout=2400)
        state["steps"]["apktool"] = "ok" if rc == 0 else ("loi: " + err[-400:])
        log("   apktool: %s" % state["steps"]["apktool"])
    else:
        state["steps"]["apktool"] = "thieu apktool.jar"

    # --- jadx: tuy chon, chi de doc sau (annotation Retrofit, ngu canh class)
    state["steps"]["jadx"] = "bo qua (dung dex string pool thay the)"

    wj(os.path.join(workdir, "_state.json"), state)
    log("== xong extract -> %s" % ext)
    return 0


# --------------------------------------------------------------- passes

SDK_STR_PREFIX = (
    "abc_", "mtrl_", "m3_", "androidx_", "common_google", "gcm_", "fcm_",
    "applovin", "al_", "mbridge", "tt_", "pangle", "vungle", "ironsource",
    "exo_", "material_", "search_menu", "status_bar_notification",
    "call_notification", "bottom_sheet", "character_counter", "clear_text",
    "error_icon", "expand_button", "password_toggle", "icon_content",
    "item_view_role", "on_off", "path_password", "range_", "side_sheet",
    "summary_collapsed", "switch_role", "tab_role", "template_percent",
    "default_", "fallback_menu", "google_play", "play_console", "chartboost",
    "inmobi", "unity", "fyber", "facebook", "com_facebook",
    "m3c_", "mraid", "bottomsheet_", "appbar_", "cronet", "Cronet", "app_name_",
    "ads_app_id", "admob", "gnt_", "offline_notification", "s1", "s2", "s3",
    "navigation_menu", "nav_app_bar", "not_selected", "selected", "in_progress",
    "indeterminate", "copy_toast", "close_drawer", "close_sheet", "androidx",
)

AD_DOMAINS = ("googleads", "doubleclick", "applovin", "mbridge", "vungle",
              "unity3d", "ironsrc", "adjust.com", "appsflyer", "facebook.com",
              "crashlytics", "firebaseio", "googleapis", "gstatic", "android.com",
              "google.com", "schemas.android", "w3.org", "apache.org", "github.com",
              "bytedance", "pangle", "tiktok", "onesignal", "branch.io", "sentry.io")

WORKMANAGER_TABLES = ("WorkSpec", "WorkTag", "SystemIdInfo", "WorkName",
                      "WorkProgress", "Preference", "Dependency", "room_master_table",
                      "android_metadata", "sqlite_sequence")


def load(workdir):
    ext = os.path.join(workdir, "01-extracted")
    d = {"workdir": workdir, "ext": ext}
    d["strings_pool"] = json.loads(rd(os.path.join(ext, "dex-strings.json"), "{}") or "{}").get("strings", [])
    d["entries"] = json.loads(rd(os.path.join(ext, "zip-entries.json"), "[]") or "[]")
    d["props"] = json.loads(rd(os.path.join(ext, "lib-properties.json"), "{}") or "{}")
    d["badging"] = rd(os.path.join(ext, "aapt2-badging.txt"))
    d["apktool"] = os.path.join(ext, "apktool")
    d["res"] = os.path.join(d["apktool"], "res")
    d["manifest"] = rd(os.path.join(d["apktool"], "AndroidManifest.xml"))
    return d


def p01_inventory(d, ev):
    entries = d["entries"]
    total = sum(e["size"] for e in entries)
    buckets = Counter()
    for e in entries:
        top = e["name"].split("/")[0]
        buckets[top] += e["size"]
    so = sorted({e["name"] for e in entries if e["name"].endswith(".so")})
    abis = sorted({n.split("/")[1] for n in so if n.count("/") >= 2})
    assets = [e for e in entries if e["name"].startswith("assets/")]
    body = ["# Pass 1 — Dinh vi nguon\n",
            "Nguon: chinh file APK (zip entries).\n",
            md_table(["Chi so", "Gia tri"], [
                ["So entry trong APK", len(entries)],
                ["Tong dung luong giai nen", "%.1f MB" % (total / 1e6)],
                ["So file .so", len(so)],
                ["ABI", ", ".join(abis) or "khong co native lib"],
                ["So file trong assets/", len(assets)],
            ]),
            "\n## Phan bo dung luong theo thu muc goc\n",
            md_table(["Thu muc", "MB"],
                     [[k, "%.1f" % (v / 1e6)] for k, v in buckets.most_common(12)]),
            "\n## Native library\n",
            md_table(["File .so"], [[n] for n in so[:60]]) if so else "_khong co_\n"]
    w(os.path.join(ev, "pass01-inventory.md"), "\n".join(body))
    return {"size_mb": round(total / 1e6, 1), "abis": abis, "so_count": len(so),
            "so_list": so[:60], "buckets": [[k, round(v / 1e6, 1)] for k, v in buckets.most_common(12)],
            "entry_count": len(entries), "asset_count": len(assets)}


def p02_manifest(d, ev):
    m = d["manifest"]
    if not m:
        w(os.path.join(ev, "pass02-manifest.md"),
          "# Pass 2 — Manifest\n\n`CAN XAC MINH`: apktool chua giai ma duoc AndroidManifest.xml.\n"
          "- **Cai chua biet:** component, quyen, meta-data\n"
          "- **Vi sao:** apktool.jar thieu hoac chay loi\n"
          "- **Ai tra loi:** chay lai `apkr.py extract` sau khi cai apktool\n")
        return {}
    pkg = (re.search(r'package="([^"]+)"', m) or [None, "CAN XAC MINH"])[1]
    vname = (re.search(r'versionName="([^"]+)"', m) or [None, "?"])[1]
    vcode = (re.search(r'versionCode="([^"]+)"', m) or [None, "?"])[1]
    mins = (re.search(r'minSdkVersion="([^"]+)"', m) or [None, "?"])[1]
    tgts = (re.search(r'targetSdkVersion="([^"]+)"', m) or [None, "?"])[1]
    # apktool go version/minSdk ra apktool.yml chu khong de lai trong manifest
    y = rd(os.path.join(d["apktool"], "apktool.yml"))
    if y:
        vname = (re.search(r"versionName:\s*['\"]?([^'\"\n]+)", y) or [None, vname])[1].strip()
        vcode = (re.search(r"versionCode:\s*['\"]?([^'\"\n]+)", y) or [None, vcode])[1].strip()
        mins = (re.search(r"minSdkVersion:\s*['\"]?(\d+)", y) or [None, mins])[1]
        tgts = (re.search(r"targetSdkVersion:\s*['\"]?(\d+)", y) or [None, tgts])[1]
    b = d["badging"]  # aapt2 badging la nguon chac chan nhat
    vname = (re.search(r"versionName='([^']*)'", b) or [None, vname])[1]
    vcode = (re.search(r"versionCode='([^']*)'", b) or [None, vcode])[1]
    mins = (re.search(r"sdkVersion:'(\d+)'", b) or [None, mins])[1]
    tgts = (re.search(r"targetSdkVersion:'(\d+)'", b) or [None, tgts])[1]
    prefix = ".".join(pkg.split(".")[:2]) if pkg else ""

    def comps(tag):
        names = re.findall(r"<%s\b[^>]*?android:name=\"([^\"]+)\"" % tag, m, re.S)
        own, sdk = [], []
        for n in names:
            if n.startswith(".") or (prefix and n.startswith(prefix)):
                own.append(n)
            elif n.startswith(SDK_PKG_HINTS):
                sdk.append(n)
            else:
                own.append(n)   # namespace la khac applicationId -> van la cua app
        return sorted(set(own)), sorted(set(sdk))

    act_own, act_sdk = comps("activity")
    svc_own, svc_sdk = comps("service")
    rcv_own, rcv_sdk = comps("receiver")
    prv_own, prv_sdk = comps("provider")
    perms = sorted(set(re.findall(r'<uses-permission[^>]*android:name="([^"]+)"', m)))
    metas = sorted(set(re.findall(r'<meta-data[^>]*android:name="([^"]+)"[^>]*android:value="([^"]*)"', m)))
    sdk_all = act_sdk + svc_sdk + rcv_sdk + prv_sdk
    vendors = sorted({h.rstrip(".") for h in SDK_PKG_HINTS
                      for n in sdk_all if n.startswith(h)})

    ns = Counter()
    for n in act_own + svc_own + rcv_own + prv_own:
        if not n.startswith("."):
            ns[".".join(n.split(".")[:3])] += 1

    body = ["# Pass 2 — Danh tinh & thanh phan\n",
            "Nguon: nguyen van `AndroidManifest.xml` (apktool giai ma).\n",
            md_table(["Truong", "Gia tri"], [
                ["package", "`%s`" % pkg], ["versionName", "`%s`" % vname],
                ["versionCode", "`%s`" % vcode], ["minSdkVersion", mins],
                ["targetSdkVersion", tgts]]),
            "\n## Component CUA APP (da loc bo component SDK)\n",
            md_table(["Loai", "So luong", "Ten class"], [
                ["Activity", len(act_own), "<br>".join("`%s`" % x for x in act_own) or "-"],
                ["Service", len(svc_own), "<br>".join("`%s`" % x for x in svc_own) or "-"],
                ["Receiver", len(rcv_own), "<br>".join("`%s`" % x for x in rcv_own) or "-"],
                ["Provider", len(prv_own), "<br>".join("`%s`" % x for x in prv_own) or "-"]]),
            "\n> Da loc bo **%d** component thuoc SDK (quang cao, analytics, androidx).\n" % len(sdk_all),
            "\n## Namespace code that su cua app\n",
            md_table(["Namespace", "So component"], [["`%s`" % k, v] for k, v in ns.most_common(10)]),
            "> Namespace khac `package` la binh thuong — du an base / white-label thuong dat ma "
            "nguon o mot namespace chung roi doi `applicationId` cho tung app.\n",
            "\n## Quyen yeu cau\n",
            md_table(["Quyen"], [["`%s`" % p] for p in perms]),
            "\n## SDK nhan dien qua component (Tang B — suy luan co can cu)\n",
            md_table(["Ho SDK"], [["`%s`" % v] for v in vendors]),
            "\n## meta-data\n",
            md_table(["Khoa", "Gia tri"], [["`%s`" % k, "`%s`" % v] for k, v in metas[:60]])]
    w(os.path.join(ev, "pass02-manifest.md"), "\n".join(body))
    return {"package": pkg, "versionName": vname, "versionCode": vcode,
            "minSdk": mins, "targetSdk": tgts, "permissions": perms,
            "activities_own": act_own, "sdk_vendors": vendors,
            "sdk_component_count": len(sdk_all),
            "services_own": svc_own, "receivers_own": rcv_own, "providers_own": prv_own,
            "meta_data": metas[:60]}


def p03_libs(d, ev):
    rows = []
    for fn, kv in sorted(d["props"].items()):
        rows.append([fn, kv.get("version", kv.get("client", "?")),
                     ", ".join("%s=%s" % (k, v) for k, v in list(kv.items())[:3])])
    billing = re.findall(r'name="com\.google\.android\.play\.billingclient\.version"[^>]*value="([^"]+)"',
                         d["manifest"])
    body = ["# Pass 3 — Phien ban thu vien\n",
            "Nguon: file `*.properties` dong goi kem trong APK — R8 khong dung toi.\n",
            md_table(["File .properties", "version", "Noi dung"], rows),
            "\n" + (("Billing Client: `%s` (meta-data trong Manifest)\n" % billing[0]) if billing else ""),
            "\n> `CAN XAC MINH`: thu vien khong phat hanh `.properties` (Kotlin, Compose, Hilt, "
            "Room, Retrofit, Media3...) khong doc duoc phien ban tu APK.\n"
            "> - **Vi sao:** khong co artifact chua so phien ban\n"
            "> - **Ai tra loi:** dev cua app do — xin `libs.versions.toml`\n"]
    w(os.path.join(ev, "pass03-libraries.md"), "\n".join(body))
    return {"properties_count": len(rows), "billing": billing[0] if billing else None,
            "libs": [[r[0].replace(".properties", ""), r[1]] for r in rows][:60]}


# Moi ho quy uoc dat ten mot kieu. Chay ca hai nhom roi CHON HO CHIEM UU THE,
# neu khong se bat nham chuoi nhu "list_view", "page_show" cua thu vien.
SCREEN_PRIMARY = [r"^([a-z0-9][a-z0-9_]{2,44}_scr)$", r"^(scr_[a-z0-9_]{2,44})$",
                  r"^([a-z0-9][a-z0-9_]{2,44}_screen)$"]
SCREEN_FALLBACK = [r"^([a-z0-9][a-z0-9_]{2,44}_page)$", r"^([a-z0-9][a-z0-9_]{2,44}_view)$",
                   r"^([a-z0-9][a-z0-9_]{2,44}_show)$"]
CLICK_PRIMARY = [r"^([a-z0-9][a-z0-9_]{2,54}_click)$", r"^([a-z0-9][a-z0-9_]{2,54}_clicked)$",
                 r"^([a-z0-9][a-z0-9_]{2,54}_tap)$"]
CLICK_FALLBACK = [r"^(click_[a-z0-9_]{2,54})$", r"^([a-z0-9][a-z0-9_]{2,54}_btn)$",
                  r"^([a-z0-9][a-z0-9_]{2,54}_select)$"]

# Chuoi cua SDK deo lot vao registry -> phai loc, neu khong se bao cao man hinh
# cua LeakCanary / Firebase / mang quang cao nhu la man hinh cua app.
NOISE = ("leak_canary", "firebase", "ga_", "tt_", "admob", "mbridge", "applovin",
         "unity", "ironsource", "vungle", "pangle", "bytedance", "chartboost",
         "inmobi", "fyber", "tapjoy", "adcolony", "smaato", "facebook", "fb_",
         "gms_", "play_", "androidx", "material", "leakcanary", "sentry",
         "onesignal", "branch", "appsflyer", "adjust", "amplitude", "mintegral",
         "bigo", "yandex", "liftoff", "moloco", "ogury", "verve", "startapp")
NOISE_WORD = ("lock_screen", "full_screen", "split_screen", "previous_screen",
              "screen_on", "screen_off", "screen_size", "screen_name",
              "click_area", "click_count", "click_cnt", "click_url", "click_id",
              "click_time", "click_type", "click_tracking", "click_through",
              "auto_click", "bait_click", "click_coordinates")


def _is_noise(s):
    return s.startswith(NOISE) or any(w in s for w in NOISE_WORD)


def _match(pool, pats):
    out = set()
    for s in pool:
        if 3 < len(s) < 64 and " " not in s and "/" not in s and not _is_noise(s):
            for p in pats:
                if re.match(p, s):
                    out.add(s)
    return out


def p04_registry(d, ev):
    pool = set(d["strings_pool"])
    screens = _match(pool, SCREEN_PRIMARY)
    clicks = _match(pool, CLICK_PRIMARY)
    # Mau phu CHI la ung vien — khong bao gio tu dong thanh danh sach man hinh,
    # vi "_view" / "_page" / "_show" trung voi hang nghin chuoi noi bo cua thu vien.
    cand_screens = sorted(_match(pool, SCREEN_FALLBACK) - screens)
    cand_clicks = sorted(_match(pool, CLICK_FALLBACK) - clicks)
    convention = "_scr / _screen + _click (chuan pho bien)" if len(screens) >= 3 \
        else "KHONG NHAN DIEN DUOC"
    # gom su kien click theo man
    by_screen = defaultdict(list)
    orphan = []
    keys = sorted(screens, key=len, reverse=True)
    for c in sorted(clicks):
        hit = None
        for s in keys:
            stem = re.sub(r"_(scr|screen|view|page|show)$", "", s)
            if c.startswith(stem + "_") or c.startswith(s + "_"):
                hit = s
                break
        (by_screen[hit].append(c) if hit else orphan.append(c))
    silent = sorted(s for s in screens if not by_screen.get(s))

    rows = [[("`%s`" % s), len(by_screen.get(s, [])),
             "<br>".join("`%s`" % c for c in by_screen.get(s, [])[:14]) or "**0 su kien — vung mu analytics**"]
            for s in sorted(screens)]
    warn = ""
    if len(screens) < 3:
        warn = ("\n> ⚠️ **`CAN XAC MINH` — khong nhan dien duoc quy uoc dat ten analytics cua app nay.**\n"
                "> - **Cai chua biet:** danh sach man hinh va nut bam\n"
                "> - **Vi sao:** app khong dung mau `_scr` / `_screen` / `_page`; hoac ban build la "
                "debug/dev chua gan analytics; hoac ho dat ten theo mau rieng\n"
                "> - **Ai tra loi:** mo `01-extracted/dex-strings.json`, tim chuoi `snake_case` lap lai "
                "nhieu lan de doan mau; hoac khao sat tay bang skill `app-survey`\n"
                ">\n"
                "> **Tuyet doi khong lay bang duoi lam danh sach man hinh cua app** — con lai chu yeu la "
                "nhieu cua SDK.\n")

    body = ["# Pass 4 — Registry analytics ⭐ (pass cho nhieu thong tin nhat)\n",
            "Nguon: string pool cua cac file `.dex`. R8 lam roi ten class nhung **khong ma hoa chuoi** "
            "-> ten su kien analytics con nguyen ven.\n",
            "Da loc bo chuoi cua SDK (LeakCanary, Firebase, cac mang quang cao).\n",
            warn,
            md_table(["Chi so", "Gia tri"], [
                ["Man hinh nhan dien duoc", len(screens)],
                ["Su kien click", len(clicks)],
                ["Man co 0 su kien click (vung mu)", len(silent)],
                ["Su kien khong gan duoc vao man nao", len(orphan)],
                ["Quy uoc dat ten", convention],
                ["Ung vien mau phu (_page/_view/_show, CHUA xac minh)", len(cand_screens)]]),
            "\n## Man hinh va nut bam\n", md_table(["Man hinh", "So nut", "Su kien click"], rows),
            "\n## Man hinh KHONG co su kien click nao\n",
            md_table(["Man hinh"], [["`%s`" % s] for s in silent]),
            "\n> Man co trong registry nhung 0 su kien click = **vung mu analytics cua chinh app do**. "
            "Day la phat hien co gia tri, phai neu ro trong brief, khong duoc bo qua.\n",
            "\n## Su kien chua gan duoc vao man\n",
            md_table(["Su kien"], [["`%s`" % c] for c in orphan[:120]]),
            "\n## Ung vien mau phu — **CHUA xac minh, khong duoc dung lam danh sach man**\n",
            md_table(["Chuoi", "Loai"],
                     [["`%s`" % s, "co the la man"] for s in cand_screens[:60]] +
                     [["`%s`" % c, "co the la su kien"] for c in cand_clicks[:60]])]
    w(os.path.join(ev, "pass04-registry.md"), "\n".join(body))
    wj(os.path.join(ev, "data", "registry.json"),
       {"screens": sorted(screens), "clicks": sorted(clicks),
        "by_screen": {k: v for k, v in by_screen.items() if k}, "silent": silent, "orphan": orphan})
    return {"screens": len(screens), "clicks": len(clicks), "silent": silent,
            "screen_list": sorted(screens)}


def p05_strings(d, ev):
    path = os.path.join(d["res"], "values", "strings.xml")
    raw = rd(path)
    if not raw:
        w(os.path.join(ev, "pass05-strings.md"),
          "# Pass 5 — Chuoi giao dien\n\n`CAN XAC MINH`: khong doc duoc `res/values/strings.xml`.\n")
        return {}
    items = re.findall(r'<string name="([^"]+)"[^>]*>(.*?)</string>', raw, re.S)
    app, sdk = {}, {}
    for k, v in items:
        v = re.sub(r"\s+", " ", v).strip()
        (sdk if k.startswith(SDK_STR_PREFIX) else app)[k] = v
    pref = Counter()
    for k in app:
        pref[k.split("_")[0]] += 1
    langs = sorted({d2[len("values-"):] for d2 in (os.listdir(d["res"]) if os.path.isdir(d["res"]) else [])
                    if d2.startswith("values-") and
                    re.fullmatch(r"values-[a-z]{2}(-r[A-Z]{2})?", d2)})
    body = ["# Pass 5 — Toan bo chuoi giao dien\n",
            "Nguon: nguyen van `res/values/strings.xml`.\n",
            md_table(["Chi so", "Gia tri"], [
                ["Chuoi cua app", len(app)],
                ["Chuoi cua SDK (da loc bo)", len(sdk)],
                ["Ngon ngu (`res/values-*`)", "%d — %s" % (len(langs), ", ".join(langs) or "chi mac dinh")]]),
            "\n## Khoi tinh nang lon nhat — dem chuoi theo tien to\n",
            md_table(["Tien to", "So chuoi", "Doc ra"],
                     [["`%s_*`" % p, n, "khoi tinh nang lon" if n >= 30 else ""] for p, n in pref.most_common(25)]),
            "\n> Tien to nao nhieu chuoi nhat = khoi tinh nang **lon nhat** cua app. "
            "Vi du 338 chuoi `photo_editor_*` = mot trinh chinh anh day du, khong phai bo filter don gian.\n",
            "\n## app_name va cac chuoi danh tinh\n",
            md_table(["Khoa", "Gia tri"],
                     [["`%s`" % k, v] for k, v in app.items()
                      if k in ("app_name", "app_full_name", "application_name")])]
    w(os.path.join(ev, "pass05-strings.md"), "\n".join(body))
    wj(os.path.join(ev, "data", "strings-app.json"), app)
    return {"app_strings": len(app), "langs": langs, "top_prefix": pref.most_common(10),
            "app_name": app.get("app_name")}


def p06_dialogs(d, ev):
    layout = os.path.join(d["res"], "layout")
    files = sorted(f for f in (os.listdir(layout) if os.path.isdir(layout) else [])
                   if re.search(r"(dialog|popup|alert|sheet)", f))
    app = json.loads(rd(os.path.join(ev, "data", "strings-app.json"), "{}") or "{}")
    groups = defaultdict(dict)
    for k, v in app.items():
        m = re.match(r"^(.*?)_(title|message|content|desc|confirm|cancel|ok|yes|no)$", k)
        if m:
            groups[m.group(1)][m.group(2)] = v
    dlg = {k: v for k, v in groups.items() if "title" in v and len(v) >= 2}
    body = ["# Pass 6 — Dialog & bottom sheet\n",
            "Hai nguon ghep lai: file layout XML + nhom chuoi `*_title` / `*_message` / `*_confirm`.\n",
            "\n## Dialog dung bang XML (`res/layout/`)\n",
            md_table(["File layout"], [["`%s`" % f] for f in files]),
            "\n## Dialog nhan qua nhom chuoi (co the dung Compose)\n",
            md_table(["Nhom", "title", "message", "Nut"],
                     [["`%s`" % k, v.get("title", ""), v.get("message", v.get("content", ""))[:90],
                       " / ".join(x for x in (v.get("confirm"), v.get("cancel"), v.get("ok")) if x)]
                      for k, v in sorted(dlg.items())[:60]])]
    w(os.path.join(ev, "pass06-dialogs.md"), "\n".join(body))
    return {"dialog_layouts": len(files), "dialog_groups": len(dlg),
            "layout_files": files[:80],
            "dialogs": {k: v for k, v in sorted(dlg.items())[:80]}}


def p07_api(d, ev):
    pool = d["strings_pool"]
    urls = Counter()
    paths = Counter()
    for s in pool:
        for u in re.findall(r"https?://[^\s\"'<>]{6,120}", s):
            host = re.sub(r"^https?://", "", u).split("/")[0]
            if not any(a in host for a in AD_DOMAINS):
                urls[u.rstrip("/")] += 1
        if re.fullmatch(r"/?(?:api|v1|v2|v3)/[A-Za-z0-9/_\-{}.]{2,70}", s):
            paths[s] += 1
    hosts = Counter(re.sub(r"^https?://", "", u).split("/")[0] for u in urls)
    branches = Counter(p.strip("/").split("/")[2] for p in paths
                       if len(p.strip("/").split("/")) > 2)
    body = ["# Pass 7 — Backend API\n",
            "Nguon: string pool `.dex` (URL va duong dan endpoint la chuoi, R8 khong ma hoa).\n"
            "Da loc bo domain cua SDK quang cao / analytics.\n",
            "\n## Host\n", md_table(["Host", "So lan xuat hien"], hosts.most_common(20)),
            "\n## Endpoint\n", md_table(["Duong dan"], [["`%s`" % p] for p in sorted(paths)[:150]]),
            "\n## Nhanh endpoint — thuong lo ra nha cung cap\n",
            md_table(["Nhanh", "So endpoint"], branches.most_common(25)),
            "\n> Ten nhanh endpoint (vi du `/api/v1/runware/`, `/api/v1/ailab/`) thuong lo ra "
            "**vendor AI** ma app dang goi. Day la Tang B — suy luan co can cu, phai ghi ro la suy luan.\n"]
    w(os.path.join(ev, "pass07-api.md"), "\n".join(body))
    return {"hosts": [h for h, _ in hosts.most_common(10)], "endpoints": len(paths),
            "host_counts": hosts.most_common(20), "endpoint_list": sorted(paths)[:200],
            "branches": branches.most_common(25)}


def p08_db(d, ev):
    ddl = sorted({s for s in d["strings_pool"]
                  if re.match(r"\s*CREATE (TABLE|UNIQUE INDEX|INDEX)", s, re.I) and len(s) < 2500})
    app_t, lib_t = [], []
    for s in ddl:
        m = re.search(r"CREATE (?:TABLE|UNIQUE INDEX|INDEX)(?: IF NOT EXISTS)? [`\"']?(\w+)", s, re.I)
        name = m.group(1) if m else "?"
        (lib_t if name in WORKMANAGER_TABLES or name.startswith("index_") else app_t).append((name, s))
    body = ["# Pass 8 — Room / CSDL\n",
            "Nguon: cau lenh `CREATE TABLE` nam nguyen van trong string pool `.dex`.\n",
            "\n## Bang CUA APP\n",
            md_table(["Bang", "DDL"], [[("`%s`" % n), "`%s`" % s[:300]] for n, s in app_t]),
            "\n## Bang cua THU VIEN (WorkManager / Room noi bo) — khong dua vao ERD san pham\n",
            md_table(["Bang"], [["`%s`" % n] for n, _ in lib_t])]
    w(os.path.join(ev, "pass08-database.md"), "\n".join(body))
    return {"app_tables": [n for n, _ in app_t], "lib_tables": [n for n, _ in lib_t],
            "app_ddl": [[n, d] for n, d in app_t]}


def p09_remote_config(d, ev, prod_json=None):
    p = os.path.join(d["res"], "xml", "remote_config_defaults.xml")
    raw = rd(p)
    defaults = {}
    if raw:
        # Tach theo <entry> truoc: co entry dung <value /> tu dong -> regex gop
        # se nuot sang entry ke tiep va lam hong ten khoa.
        for blk in re.findall(r"<entry>(.*?)</entry>", raw, re.S):
            mk = re.search(r"<key>(.*?)</key>", blk, re.S)
            if not mk:
                continue
            mv = re.search(r"<value>(.*?)</value>", blk, re.S)
            empty = re.search(r"<value\s*/>", blk)
            val = re.sub(r"\s+", " ", mv.group(1)).strip() if mv else ("" if empty else "")
            defaults[mk.group(1).strip()] = val
    # doan them: khoa config nam trong string pool theo mau quen thuoc
    guessed = sorted({s for s in d["strings_pool"]
                      if re.fullmatch(r"[a-z][a-z0-9_]{4,48}", s) and
                      re.search(r"(ads?|premium|paywall|config|enable|show|inter|native|banner|"
                                r"reward|open_app|credit|limit|version|force|update|onboard|"
                                r"distance|time|freq)", s)})
    prod = {}
    if prod_json and os.path.isfile(prod_json):
        try:
            prod = json.loads(rd(prod_json))
        except json.JSONDecodeError:
            prod = {}
    rows = []
    for k in sorted(set(defaults) | set(prod)):
        dv, pv = defaults.get(k), prod.get(k)
        note = ""
        if k in defaults and k not in prod and prod:
            note = "**chi co o defaults -> app dang chay bang gia tri mac dinh**"
        elif k in prod and k not in defaults:
            note = "chi co o production"
        elif dv is not None and pv is not None and str(dv) != str(pv):
            note = "**lech gia tri**"
        rows.append(["`%s`" % k, dv if dv is not None else "-",
                     (json.dumps(pv, ensure_ascii=False) if pv is not None else "-"), note])
    body = ["# Pass 9 — Remote Config\n",
            "Nguon 1: `res/xml/remote_config_defaults.xml` (gia tri **dong goi**).\n"
            "Nguon 2: file config production do nguoi dung cung cap (gia tri **dang chay**).\n",
            md_table(["Khoa", "Default trong APK", "Production", "Ghi chu"], rows) if rows
            else "_khong tim thay `remote_config_defaults.xml`_\n",
            "\n> Khoa co o defaults nhung **khong** co o production -> app dang chay bang gia tri mac dinh. "
            "Day la cach tim ra nguong \"tuong nhu khong ton tai\".\n",
            "\n## Ung vien khoa config nhan tu string pool (Tang B — can doi chieu)\n",
            md_table(["Chuoi"], [["`%s`" % g] for g in guessed[:150]])]
    w(os.path.join(ev, "pass09-remote-config.md"), "\n".join(body))
    return {"defaults": len(defaults), "production": len(prod)}


def p10_ads(d, ev):
    pool = d["strings_pool"]
    unit_ids = sorted({s for s in pool if re.fullmatch(r"ca-app-pub-\d{10,}[/~]\d{6,}", s)})
    # Nguon tot nhat la file cau hinh ads (unitName that su cua app).
    ads_xml = ""
    for fn in ("ads_config_defaults.xml", "remote_config_defaults.xml"):
        ads_xml += rd(os.path.join(d["res"], "xml", fn))
    # Config production (neu da chay skill remote-config) la nguon chuan xac nhat
    ads_xml += rd(os.path.join(d["workdir"], "02-evidence", "data",
                               "remote-config-production.json"))
    positions = sorted(set(re.findall(r'"unitName"\s*:\s*"([a-z0-9_]{3,48})"', ads_xml)))
    src_pos = "res/xml/*ads*config* (unitName)"
    if len(positions) < 3:
        # Lui ve string pool, NHUNG phai loc chuoi noi bo cua SDK
        NOISE_POS = ("native_heap", "native_lib", "native_crash", "native_memory",
                     "open_search", "open_drawer", "open_menu", "open_url", "open_link",
                     "banner_ad_view", "inter_polate", "reward_video_view")
        positions = sorted({s for s in pool if re.fullmatch(
            r"(native|inter|banner|reward|open|appopen|collapsible|mrec)_[a-z0-9_]{2,44}", s)
            and not s.startswith(NOISE_POS)})
        src_pos = "string pool .dex (CAN XAC MINH — chua doi chieu voi file cau hinh ads)"
    # Bang chung phai la component trong Manifest hoac file trong APK — quet substring
    # trong string pool cho ra ca chuc "mang" thuc te khong he duoc nhung.
    man = d["manifest"].lower()
    entries = " ".join(x["name"].lower() for x in d["entries"])
    nets = sorted({label for label, key in (
        ("AdMob", "com.google.android.gms.ads"), ("AppLovin", "applovin"),
        ("Mintegral", "mbridge"), ("Vungle/Liftoff", "vungle"), ("Unity Ads", "unity3d"),
        ("ironSource", "ironsource"), ("Pangle", "pangle"), ("ByteDance", "bytedance"),
        ("Chartboost", "chartboost"), ("InMobi", "inmobi"), ("Fyber", "fyber"),
        ("Tapjoy", "tapjoy"), ("AdColony", "adcolony"), ("Smaato", "smaato"),
        ("Yandex", "yandex"), ("Meta Audience", "facebook.ads"))
        if key in man or key in entries})
    body = ["# Pass 10 — Ban do ad-unit\n",
            "Nguon: string pool `.dex` + Manifest.\n"
            "> Khong dua ad-unit ID that vao spec cong khai — chi ghi **ten vi tri**.\n",
            md_table(["Chi so", "Gia tri"], [
                ["So ad-unit ID tim thay", len(unit_ids)],
                ["So ten vi tri quang cao", len(positions)],
                ["Nguon ten vi tri", src_pos],
                ["Mang quang cao nhan dien duoc", ", ".join(nets) or "khong ro"]]),
            "\n## Ten vi tri quang cao — chi tiet hon bang bat/tat\n",
            md_table(["Vi tri"], [["`%s`" % p] for p in positions[:150]]),
            "\n> Ten vi tri thuong **lo ra luong an**: vi du `native_uni_question` / `_confirm` / "
            "`_thankyou` -> luong go app co 3 buoc. Day la Tang B, ghi ro la suy luan.\n"]
    w(os.path.join(ev, "pass10-ads.md"), "\n".join(body))
    return {"ad_unit_ids": len(unit_ids), "positions": positions, "networks": nets,
            "position_count": len(positions)}


def p11_resources(d, ev):
    res = d["res"]
    def ls(sub):
        p = os.path.join(res, sub)
        return sorted(os.listdir(p)) if os.path.isdir(p) else []
    raw, font, xml = ls("raw"), ls("font"), ls("xml")
    kinds = Counter(os.path.splitext(f)[1].lower() or "(khong duoi)" for f in raw)
    # Dem thu muc values-* la SAI: phan lon do SDK sinh ra. Chi tinh locale
    # co that su chua chuoi giao dien CUA APP.
    # Dem thu muc values-* la SAI: phan lon do SDK sinh ra. Mot ngon ngu chi
    # duoc tinh khi no dich >=50% khoi chuoi LOI cua app.
    app_keys = set(json.loads(rd(os.path.join(ev, "data", "strings-app.json"), "{}") or "{}"))
    need = max(10, int(len(app_keys) * 0.5))
    langs, langs_sdk_only = [], []
    for x in (os.listdir(res) if os.path.isdir(res) else []):
        if not re.fullmatch(r"values-[a-z]{2}(-r[A-Z]{2})?", x):
            continue
        keys = set(re.findall(r'<string name="([^"]+)"',
                              rd(os.path.join(res, x, "strings.xml"))))
        (langs if len(keys & app_keys) >= need else langs_sdk_only).append(x)
    lang_unsure = len(app_keys) < 20
    body = ["# Pass 11 — Kho tai nguyen\n",
            "Nguon: `res/raw`, `res/font`, `res/xml`, `res/values-*`.\n",
            md_table(["Nhom", "So luong"], [
                ["File trong `res/raw`", len(raw)], ["Font", len(font)],
                ["File cau hinh `res/xml`", len(xml)], ["Ngon ngu", len(langs)]]),
            "\n## `res/raw` theo dinh dang — **so dem that**, thay cho uoc luong \"70+\"\n",
            md_table(["Duoi file", "So luong", "Thuong la"],
                     [[k, v, {".glsl": "shader hieu ung", ".json": "Lottie / cau hinh",
                              ".mp4": "video onboarding", ".ttf": "font", ".otf": "font",
                              ".webp": "anh", ".lottie": "Lottie"}.get(k, "")]
                      for k, v in kinds.most_common()]),
            "\n## File cau hinh trong `res/xml`\n",
            md_table(["File"], [["`%s`" % f] for f in xml]),
            "\n## Font\n", md_table(["Font"], [["`%s`" % f] for f in font[:60]])]
    w(os.path.join(ev, "pass11-resources.md"), "\n".join(body))
    return {"raw": len(raw), "raw_kinds": dict(kinds), "fonts": len(font), "langs": len(langs),
            "lang_list": sorted(x[len("values-"):] for x in langs),
            "raw_list": raw[:120], "font_list": font[:60], "xml_list": xml}


def p12_crosscheck(d, ev, r):
    reg = json.loads(rd(os.path.join(ev, "data", "registry.json"), "{}") or "{}")
    app_strings = json.loads(rd(os.path.join(ev, "data", "strings-app.json"), "{}") or "{}")
    screens = reg.get("screens", [])
    silent = reg.get("silent", [])
    skeys = " ".join(app_strings.keys())
    no_string = [s for s in screens
                 if re.sub(r"_(scr|screen|view|page|show)$", "", s) not in skeys]
    rows = [
        ["Man hinh ↔ su kien click", "%d/%d man co 0 su kien" % (len(silent), len(screens)),
         "Vung mu analytics cua app do — neu ro, khong doan noi dung man"],
        ["Man hinh ↔ chuoi `strings.xml`", "%d man khong khop tien to chuoi nao" % len(no_string),
         "UI hardcode trong Compose, hoac man da chet"],
        ["Endpoint ↔ man hinh", "%d endpoint / %d man" % (r.get("p07", {}).get("endpoints", 0), len(screens)),
         "API khong co man tuong ung -> tinh nang sap ra hoac da go"],
        ["Bang Room ↔ tinh nang", ", ".join(r.get("p08", {}).get("app_tables", [])) or "khong co bang app",
         "Thieu cot -> tinh nang nao do khong the lam duoc"],
        ["Ngon ngu ↔ thi truong", "%d ngon ngu" % r.get("p11", {}).get("langs", 0),
         "Cho biet thi truong muc tieu that su"],
    ]
    blind = [
        ["Logic dieu kien (khi nao bung dialog, thu tu uu tien, cong thuc)",
         "Nam trong bytecode da bi R8 lam roi ten", "PO / dev cua app"],
        ["Noi dung UI Compose hardcode (khong qua `strings.xml`)",
         "Chuoi con nhung khong biet thuoc man nao", "Khao sat tay — chay skill `app-survey`"],
        ["Nguong hard-code khong qua Remote Config",
         "Chi la so nguyen trong bytecode, khong phan biet duoc", "PO / dev"],
        ["Bo cuc va thu tu man Compose", "Khong co file layout de doc", "Khao sat tay"],
        ["Muc do kho chiu cua quang cao, tan suat that",
         "Chi doc duoc vi tri, khong doc duoc trai nghiem", "Khao sat tay — phien 2"],
        ["Gia goi tra phi thuc te tren cho",
         "Gia do Google Play tra ve luc chay, khong nam trong APK", "Khao sat tay — mo man paywall"],
    ]
    body = ["# Pass 12 — Doi soat cheo & bang vung mu\n",
            "\n## Doi soat cheo\n", md_table(["Kiem tra", "Ket qua", "Y nghia"], rows),
            "\n## Man hinh KHONG co su kien click (nhac lai — day la phat hien)\n",
            md_table(["Man hinh"], [["`%s`" % s] for s in silent]),
            "\n## BANG VUNG MU — moi dong deu la `CAN XAC MINH`\n",
            md_table(["Cai chua biet", "Vi sao khong doc duoc", "Ai tra loi"], blind),
            "\n> Tang C = **khong duoc doan**. Moi dong tren phai xuat hien lai o muc 8 cua research brief.\n"]
    w(os.path.join(ev, "pass12-crosscheck.md"), "\n".join(body))
    return {"screens_no_string": no_string, "blind_spots": len(blind)}


def cmd_passes(workdir, prod_json=None):
    workdir = os.path.abspath(workdir)
    d = load(workdir)
    ev = os.path.join(workdir, "02-evidence")
    os.makedirs(ev, exist_ok=True)
    r = {}
    for name, fn in [("p01", p01_inventory), ("p02", p02_manifest), ("p03", p03_libs),
                     ("p04", p04_registry), ("p05", p05_strings), ("p06", p06_dialogs),
                     ("p07", p07_api), ("p08", p08_db), ("p10", p10_ads), ("p11", p11_resources)]:
        log("-- %s ..." % name)
        r[name] = fn(d, ev)
    log("-- p09 ...")
    r["p09"] = p09_remote_config(d, ev, prod_json)
    log("-- p12 ...")
    r["p12"] = p12_crosscheck(d, ev, r)

    p2, p4, p5 = r.get("p02", {}), r.get("p04", {}), r.get("p05", {})
    summary = [
        "# Evidence Pack — %s\n" % (p5.get("app_name") or p2.get("package") or "app"),
        "Sinh tu APK ngay %s bang `apkr.py`. **Moi dong deu truy nguoc duoc ve mot artifact trong ban build.**\n" % date.today().isoformat(),
        md_table(["Chi so doc duoc tu ban build", "Gia tri"], [
            ["Ten app (`app_name`)", p5.get("app_name") or "CAN XAC MINH"],
            ["package", "`%s`" % p2.get("package", "?")],
            ["Phien ban", "%s (code %s)" % (p2.get("versionName", "?"), p2.get("versionCode", "?"))],
            ["minSdk / targetSdk", "%s / %s" % (p2.get("minSdk", "?"), p2.get("targetSdk", "?"))],
            ["Dung luong", "%s MB" % r.get("p01", {}).get("size_mb", "?")],
            ["Activity cua app", len(p2.get("activities_own", []))],
            ["Component SDK da loc bo", p2.get("sdk_component_count", 0)],
            ["**Man hinh (registry analytics)**", p4.get("screens", 0) if p4.get("screens", 0) >= 3 else "CAN XAC MINH — khong nhan dien duoc quy uoc dat ten"],
            ["**Su kien click**", p4.get("clicks", 0)],
            ["Man co 0 su kien click", len(p4.get("silent", []))],
            ["Chuoi giao dien cua app", p5.get("app_strings", 0)],
            ["Ngon ngu", r.get("p11", {}).get("langs", 0)],
            ["Endpoint backend", r.get("p07", {}).get("endpoints", 0)],
            ["Bang CSDL cua app", len(r.get("p08", {}).get("app_tables", []))],
            ["Vi tri quang cao", len(r.get("p10", {}).get("positions", []))],
            ["Mang quang cao", ", ".join(r.get("p10", {}).get("networks", [])) or "khong ro"],
            ["File `res/raw`", r.get("p11", {}).get("raw", 0)],
        ]),
        "\n## Muc luc 12 pass\n",
        md_table(["Pass", "File", "Doc ra"], [
            [1, "`pass01-inventory.md`", "dung luong, ABI, native lib"],
            [2, "`pass02-manifest.md`", "package, component cua app, quyen, SDK"],
            [3, "`pass03-libraries.md`", "phien ban thu vien chinh xac"],
            [4, "`pass04-registry.md`", "⭐ toan bo man hinh va nut bam"],
            [5, "`pass05-strings.md`", "chu hien thi + khoi tinh nang lon nhat"],
            [6, "`pass06-dialogs.md`", "dialog & bottom sheet"],
            [7, "`pass07-api.md`", "backend, endpoint, vendor"],
            [8, "`pass08-database.md`", "bang Room cua app"],
            [9, "`pass09-remote-config.md`", "khoa cau hinh + nguong"],
            [10, "`pass10-ads.md`", "ban do vi tri quang cao"],
            [11, "`pass11-resources.md`", "so dem that: shader, font, ngon ngu"],
            [12, "`pass12-crosscheck.md`", "mau thuan + **bang vung mu**"],
        ]),
        "\n## Top khoi tinh nang (theo so chuoi)\n",
        md_table(["Tien to", "So chuoi"], p5.get("top_prefix", [])),
        "\n## Man hinh doc duoc\n",
        md_table(["Man hinh"], [["`%s`" % s] for s in p4.get("screen_list", [])]),
        "\n---\n\n**Buoc tiep theo:** chay skill `app-survey` de lay ke hoach khao sat tay — "
        "no se dung chinh danh sach man o tren de chi ra ban con thieu nhung man nao.\n",
    ]
    w(os.path.join(ev, "evidence-pack.md"), "\n".join(summary))
    wj(os.path.join(ev, "data", "summary.json"), r)

    st_path = os.path.join(workdir, "_state.json")
    st = json.loads(rd(st_path, "{}") or "{}")
    st["passes_done"] = True
    st["summary"] = {"screens": p4.get("screens", 0), "clicks": p4.get("clicks", 0),
                     "package": p2.get("package"), "app_name": p5.get("app_name")}
    wj(st_path, st)
    log("== xong 12 pass -> %s" % ev)
    return 0


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    if cmd == "extract":
        return cmd_extract(sys.argv[2], sys.argv[3])
    if cmd == "passes":
        return cmd_passes(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    if cmd == "state":
        print(rd(os.path.join(sys.argv[2], "_state.json"), "{}"))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
