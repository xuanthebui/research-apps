#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""crawlnav — tap roi CHO man on dinh truoc khi lam gi tiep.

    crawlnav.py <serial> <pkg> tap <x> <y> [--wait N]
    crawlnav.py <serial> <pkg> text "<chu>"
    crawlnav.py <serial> <pkg> swipe <x1> <y1> <x2> <y2> [ms]
    crawlnav.py <serial> <pkg> back
    crawlnav.py <serial> <pkg> settle [--wait N]

Van de no giai: app chen quang cao toan man ngay sau moi thao tac. Tap tiep
trong luc do = bam vao quang cao -> mo Play Store -> lac huong crawl.

Cach lam: sau thao tac, poll moi 3s cho toi khi activity KHONG con thuoc danh
sach quang cao, va giu nguyen 2 lan do lien tiep. In ra nhat ky cac activity
da di qua -> chinh no la bang chung "quang cao bung o dau".
"""
import re
import subprocess
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AD_MARKERS = (
    "AdActivity", "AppLovinFullscreenActivity", "AdsFullScreenActivity",
    "InterstitialActivity", "MraidActivity", "VideoPlayerActivity",
    "com.unity3d.ads", "com.vungle", "com.inmobi", "com.mbridge",
    "com.bytedance", "com.applovin", "AudienceNetworkActivity",
    "com.android.vending", "ldmnq.launcher3", "launcher3.Launcher",
)


def sh(serial, args):
    p = subprocess.run(["adb", "-s", serial] + args,
                       capture_output=True, timeout=120)
    return p.stdout.decode("utf-8", "replace")


def top(serial):
    out = sh(serial, ["shell", "dumpsys activity activities"])
    m = re.search(r"topResumedActivity.*?\{[^}]*? ([\w.]+/[\w.$]+)", out)
    return m.group(1) if m else "?"


def is_ad(act):
    return any(k in act for k in AD_MARKERS)


LAUNCHER = "com.tomo.makermusic.ui.firstopen.FirstOpenActivity"


def relaunch(serial, pkg):
    """Thoat khoi quang cao ket bang cach giet app roi mo lai.

    Trang thai onboarding nam trong SharedPreferences nen force-stop khong
    lam mat tien do crawl — chi mat man dang dung, phai dieu huong lai.
    """
    sh(serial, ["shell", "am", "force-stop", "com.android.vending"])
    sh(serial, ["shell", "am", "force-stop", pkg])
    time.sleep(2)
    sh(serial, ["shell", "am", "start", "-n", f"{pkg}/{LAUNCHER}"])
    time.sleep(10)


def skip_ad(serial):
    """Bam goc phai tren de vuot quang cao.

    Vi tri nut skip KHAC NHAU theo mang, va deu ve trong surface nen
    `uiautomator dump` KHONG thay — phai bam theo toa do:
      - AdMob  : goc PHAI tren — `Continue |>` (sang quang cao ke tiep trong
                 pod 3 cai) roi `X` (dong han)
      - AppLovin: goc TRAI tren — `|>`
    Bam nham goc = bam vao CTA quang cao -> bat sang Play Store / Chrome.
    """
    for x, y in ((1007, 71), (900, 71), (93, 80)):
        sh(serial, ["shell", "input", "tap", str(x), str(y)])
        time.sleep(1)


def settle(serial, pkg, budget=90, recover=True):
    seen, stable, last = [], 0, None
    t0 = time.time()
    recovered = False
    ad_since = None
    while True:
        if time.time() - t0 > budget:
            if recover and not recovered and is_ad(last or ""):
                seen.append(f"{int(time.time()-t0):>3}s !! KET QUANG CAO -> force-stop + mo lai")
                relaunch(serial, pkg)
                recovered, stable, last = True, 0, None
                t0 = time.time()
                continue
            break
        a = top(serial)
        if a != last:
            seen.append(f"{int(time.time()-t0):>3}s {a}")
            last, stable = a, 0
        if is_ad(a):
            stable = 0
            if ad_since is None:
                ad_since = time.time()
            elif time.time() - ad_since > 5 and "vending" not in a:
                skip_ad(serial)
        else:
            ad_since = None
            stable += 1
            if stable >= 2 and pkg in a and LAUNCHER not in a:
                break
        time.sleep(3)
    print("DUONG DI:")
    for s in seen:
        print("   ", s)
    print("CUOI CUNG:", last, "(QUANG CAO)" if is_ad(last or "") else "")
    print("DA PHUC HOI BANG FORCE-STOP" if recovered else "")
    return last


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    serial, pkg, cmd = sys.argv[1], sys.argv[2], sys.argv[3]
    rest = sys.argv[4:]
    wait = 90
    if "--wait" in rest:
        i = rest.index("--wait")
        wait = int(rest[i + 1])
        rest = rest[:i] + rest[i + 2:]

    if cmd == "tap":
        a = top(serial)
        if is_ad(a):
            print("!! DANG O MAN QUANG CAO:", a, "- khong tap, cho on dinh truoc")
            settle(serial, pkg, wait)
            return 0
        sh(serial, ["shell", "input", "tap", rest[0], rest[1]])
    elif cmd == "swipe":
        ms = rest[4] if len(rest) > 4 else "400"
        sh(serial, ["shell", "input", "swipe", *rest[:4], ms])
    elif cmd == "text":
        sh(serial, ["shell", "input", "text", rest[0].replace(" ", "%s")])
    elif cmd == "back":
        sh(serial, ["shell", "input", "keyevent", "KEYCODE_BACK"])
    elif cmd != "settle":
        print("lenh la:", cmd)
        return 1

    time.sleep(2)
    settle(serial, pkg, wait)
    return 0


if __name__ == "__main__":
    sys.exit(main())
