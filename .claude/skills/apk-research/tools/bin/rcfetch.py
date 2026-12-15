#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rcfetch — lay Firebase Remote Config PRODUCTION cua mot APK.

    rcfetch.py ids     <workdir>              # chi doc 4 dinh danh tu APK
    rcfetch.py fetch   <workdir>              # doc dinh danh + goi Firebase REST API
    rcfetch.py adb     <workdir> [package]    # keo firebase_current.json tu may that

Bon dinh danh deu nam nguyen van trong res/values/strings.xml cua APK — day la
gia tri PUBLIC ma chinh app dung de goi Firebase, khong phai secret:
    google_api_key          -> api_key
    google_app_id           -> app_id
    project_id              -> project_id
    gcm_defaultSenderId     -> project_number

Ket qua ghi ra 02-evidence/data/remote-config-production.json, dung lam nguon
"production" cho Pass 9 cua apkr.py.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import date

try:  # Windows console mac dinh cp1252 -> vo khi in tieng Viet
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


KEYS = {
    "api_key": ("google_api_key", "google_crash_reporting_api_key"),
    "app_id": ("google_app_id",),
    "project_id": ("project_id", "google_storage_bucket"),
    "project_number": ("gcm_defaultSenderId",),
}


def rd(p, d=""):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return d


def wj(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)


def read_ids(workdir):
    """Doc 4 dinh danh Firebase tu strings.xml da giai ma."""
    sx = os.path.join(workdir, "01-extracted", "apktool", "res", "values", "strings.xml")
    raw = rd(sx)
    if not raw:
        return {}, "khong doc duoc res/values/strings.xml (chua chay `apkr.py extract`?)"
    items = dict(re.findall(r'<string name="([^"]+)"[^>]*>(.*?)</string>', raw, re.S))
    out = {}
    for field, names in KEYS.items():
        for n in names:
            if n in items:
                v = items[n].strip()
                if v:
                    out[field] = v
                    break
    if "project_id" not in out and "app_id" in out:
        # google_app_id dang "1:<project_number>:android:<hash>"
        parts = out["app_id"].split(":")
        if len(parts) > 1 and parts[1].isdigit():
            out.setdefault("project_number", parts[1])
    missing = [k for k in KEYS if k not in out]
    return out, ("thieu: " + ", ".join(missing) if missing else "")


def fetch(ids, timeout=12):
    """Hai buoc: dang ky Firebase Installation -> fetch Remote Config."""
    api_key, app_id = ids["api_key"], ids["app_id"]
    project_id, project_number = ids["project_id"], ids["project_number"]

    install_url = f"https://firebaseinstallations.googleapis.com/v1/projects/{project_id}/installations"
    payload = json.dumps({"appId": app_id, "authVersion": "FIS_v2",
                          "sdkVersion": "w:10.0.0"}).encode("utf-8")
    req = urllib.request.Request(install_url, data=payload,
                                 headers={"x-goog-api-key": api_key,
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        res = json.loads(r.read().decode("utf-8"))
    token = res.get("authToken", {}).get("token")
    fid = res.get("fid")
    if not token or not fid:
        raise RuntimeError("Firebase khong tra ve authToken/fid")

    fetch_url = (f"https://firebaseremoteconfig.googleapis.com/v1/projects/"
                 f"{project_number}/namespaces/firebase:fetch?key={api_key}")
    payload = json.dumps({"app_id": app_id, "app_instance_id": fid,
                          "app_instance_id_token": token}).encode("utf-8")
    req = urllib.request.Request(fetch_url, data=payload,
                                 headers={"x-goog-api-key": api_key,
                                          "x-goog-firebase-installations-auth": token,
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        cfg = json.loads(r.read().decode("utf-8"))

    entries = cfg.get("entries", {})
    parsed = {}
    for k, v in entries.items():
        try:
            parsed[k] = json.loads(v)
        except (json.JSONDecodeError, TypeError):
            parsed[k] = v
    return parsed, cfg.get("state", "?")


def adb_pull(workdir, package=None):
    """Duong khac: keo firebase_current.json app tu ghi ra the nho (chi app cua ben minh)."""
    def sh(args):
        return subprocess.run(["adb"] + args, capture_output=True, timeout=60)
    if not package:
        out = sh(["shell", "dumpsys", "activity", "activities"]).stdout.decode("utf-8", "replace")
        m = re.search(r"mResumedActivity.*?\{[^ ]+ [^ ]+ ([\w.]+)/", out) or \
            re.search(r"topResumedActivity.*?\{[^ ]+ [^ ]+ ([\w.]+)/", out)
        if not m:
            raise RuntimeError("khong do duoc package dang chay — truyen package vao tham so")
        package = m.group(1)
    remote = f"/sdcard/Android/data/{package}/files/firebase_current.json"
    tmp = os.path.join(workdir, "02-evidence", "data", "_firebase_current.json")
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    p = sh(["pull", remote, tmp])
    if p.returncode != 0 or not os.path.isfile(tmp):
        raise RuntimeError(
            f"khong keo duoc {remote}\n"
            "-> app chua ghi file nay. Chi app da tich hop code ghi firebase_current.json "
            "moi dung duoc duong nay; voi app doi thu hay dung `rcfetch.py fetch`.")
    data = json.loads(rd(tmp))
    os.remove(tmp)
    return data, package


SECRET_HINT = ("password", "passwd", "secret", "token", "private_key", "api_secret",
               "client_secret", "access_key", "credential", "smtp", "sender_email")


def warn_secrets(data):
    """Canh bao khoa NHIN NHU bi mat. Khong tu xoa — chi bao de nguoi quyet dinh."""
    hits = [k for k in data if any(h in k.lower() for h in SECRET_HINT)]
    if hits:
        print("\n!! CANH BAO BI MAT — %d khoa nhin nhu thong tin nhay cam:" % len(hits))
        for k in hits:
            print("   - %s" % k)
        print("   File JSON nay nam trong may, khong sao.")
        print("   NHUNG: tuyet doi khong dua gia tri cua chung vao brief / spec / slide,")
        print("   khong commit len git. Neu day la app CUA BEN MINH -> bao dev doi ngay,")
        print("   vi bat ky ai co file APK cung lay duoc bang dung cach nay.")
    return hits


def save(workdir, data, meta):
    out = os.path.join(workdir, "02-evidence", "data", "remote-config-production.json")
    wj(out, data)
    meta["secret_like_keys"] = warn_secrets(data)
    wj(os.path.join(workdir, "02-evidence", "data", "remote-config-meta.json"), meta)
    print("Da ghi %d khoa -> %s" % (len(data), out))
    print("Chay lai pass 9 de doi chieu voi defaults trong APK:")
    print('  python apkr.py passes "%s" "%s"' % (workdir, out))
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, workdir = sys.argv[1], os.path.abspath(sys.argv[2])

    if cmd == "ids":
        ids, warn = read_ids(workdir)
        for k in KEYS:
            v = ids.get(k)
            print("%-15s %s" % (k, v if v else "CAN XAC MINH — khong co trong strings.xml"))
        if warn:
            print("\n!! " + warn)
        return 0

    if cmd == "fetch":
        ids, warn = read_ids(workdir)
        if warn:
            print("!! " + warn)
            print("-> App nay khong nhung day du dinh danh Firebase trong strings.xml.")
            print("   Ket luan dung: app KHONG dung Firebase Remote Config, hoac cau hinh")
            print("   duoc nap bang co che khac. Ghi `CAN XAC MINH`, khong doan.")
            return 1
        print("Dinh danh doc duoc tu strings.xml:")
        for k in KEYS:
            print("  %-15s %s" % (k, ids[k][:48]))
        data, state = fetch(ids)
        print("\nFirebase tra ve state=%s, %d khoa" % (state, len(data)))
        return 0 if save(workdir, data, {
            "source": "firebase-rest-api", "state": state,
            "project_id": ids["project_id"], "fetched": date.today().isoformat(),
        }) else 1

    if cmd == "adb":
        pkg = sys.argv[3] if len(sys.argv) > 3 else None
        data, pkg = adb_pull(workdir, pkg)
        print("Keo tu may that, package=%s, %d khoa" % (pkg, len(data)))
        save(workdir, data, {"source": "adb-firebase_current.json", "package": pkg,
                             "fetched": date.today().isoformat()})
        return 0

    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("LOI: %s" % e)
        sys.exit(1)
