#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""crawlstep — chup man + doc cay view cua mot buoc crawl.

    crawlstep.py <serial> <outdir> <name>            # chup + dump
    crawlstep.py <serial> <outdir> <name> --no-shot  # chi dump

In ra danh sach phan tu goi gon: text | resource-id | bounds | co bam duoc khong.
Dung thay cho viec doc tung anh PNG — re hon nhieu lan ve token.
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def sh(serial, args, binary=False):
    p = subprocess.run(["adb", "-s", serial] + args,
                       capture_output=True, timeout=120)
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def center(bounds):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds or "")
    if not m:
        return None
    x1, y1, x2, y2 = map(int, m.groups())
    return (x1 + x2) // 2, (y1 + y2) // 2, (x2 - x1), (y2 - y1)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    serial, outdir, name = sys.argv[1], sys.argv[2], sys.argv[3]
    shot = "--no-shot" not in sys.argv

    act = sh(serial, ["shell", "dumpsys activity activities"])
    m = re.search(r"topResumedActivity.*?\{[^}]*? ([\w.]+/[\w.$]+)", act)
    print("ACTIVITY:", m.group(1) if m else "?")

    if shot:
        png = sh(serial, ["exec-out", "screencap", "-p"], binary=True)
        path = f"{outdir}/{name}.png"
        with open(path, "wb") as f:
            f.write(png)
        print("SHOT:", path, f"({len(png)//1024} KB)")

    sh(serial, ["shell", "uiautomator dump /sdcard/_ui.xml"])
    xml = sh(serial, ["shell", "cat /sdcard/_ui.xml"])
    start = xml.find("<?xml")
    if start < 0:
        print("!! khong dump duoc cay view")
        return 0
    try:
        root = ET.fromstring(xml[start:])
    except ET.ParseError as e:
        print("!! loi parse:", e)
        return 0

    rows = []
    for n in root.iter("node"):
        a = n.attrib
        txt = (a.get("text") or "").strip()
        desc = (a.get("content-desc") or "").strip()
        rid = (a.get("resource-id") or "").split("/")[-1]
        c = center(a.get("bounds"))
        if not c:
            continue
        x, y, w, h = c
        if w < 2 or h < 2:
            continue
        clickable = a.get("clickable") == "true"
        scrollable = a.get("scrollable") == "true"
        checked = a.get("checked") == "true"
        label = txt or (f"({desc})" if desc else "")
        if not label and not rid and not clickable and not scrollable:
            continue
        flags = "".join([
            "T" if clickable else " ",
            "S" if scrollable else " ",
            "V" if checked else " ",
        ])
        rows.append(f"  {flags} {x:>4},{y:<5} {w:>4}x{h:<4} {rid[:28]:<28} {label[:60]}")

    print(f"ELEMENTS ({len(rows)})   [T=tap duoc  S=cuon duoc  V=dang chon]")
    for r in rows:
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
