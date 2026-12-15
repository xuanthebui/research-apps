#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""speccheck — soat spec 4 view truoc khi giao (rule .claude/rules/spec-standard.md).

    speccheck.py apps/<app-name>     -> kiem mot app
    speccheck.py --all               -> kiem moi app trong apps/ co index.html

Chi kiem nhung gi kiem duoc bang may: can tag, 4 view, module dung chung,
README ton tai, so nhan CAN XAC MINH, portal + INDEX co nhac app. Doc noi dung
co bia hay khong la viec cua brief-audit / Claude, script khong phan xu.
Ma thoat: 0 = khong loi, 1 = co loi (FAIL). WARN khong lam hong.
"""
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
VIEWS = ("all", "po", "dev", "tester")
TAGS = ("div", "table", "tr", "section", "script")


TABS8 = ("overview", "proto", "flow", "screens", "events", "ds", "ads", "dev")
# anchor JS cua spec CLONE 1 trang — khop build_clone_spec.py ANCHORS
ANCHORS8 = ("kpis", "protoList", "pBack", "pRestart", "pReplay", "protoPhone", "protoInfo",
            "flowSrc", "flowMmd", "scrIdx", "scrList", "evCount", "evFilter", "evTable",
            "dsHost", "adsHost")
DEV_H2 = ("Kiến trúc", "DDL", "API", "Trạng thái mỗi màn", "CẦN XÁC MINH")


def rd(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def check(app_dir):
    name = os.path.basename(os.path.normpath(app_dir))
    html = rd(os.path.join(app_dir, "index.html"))
    res = []  # (muc, "OK"|"WARN"|"FAIL", ghi chu)

    def add(item, ok, note="", warn=False):
        res.append((item, "OK" if ok else ("WARN" if warn else "FAIL"), note))

    if not html:
        add("index.html", False, "khong co file")
        return name, res
    body = re.sub(r"<script\b[^>]*>.*?</script>", "<script></script>", html, flags=re.S | re.I)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    for t in TAGS:
        o = len(re.findall(r"<%s[\s>]" % t, body, re.I))
        c = len(re.findall(r"</%s>" % t, body, re.I))
        add("can tag <%s>" % t, o == c, "%d mo / %d dong" % (o, c))

    if 'id="folio-data"' in html:   # spec CLONE 1 trang 8 tab (suon spec-body.skeleton.html)
        miss = [t for t in TABS8 if not re.search(r'<section[^>]*id="%s"' % t, html)]
        add("8 tab", not miss, "thieu: " + ", ".join(miss) if miss else "du " + "/".join(TABS8))
        ids = set(re.findall(r'\bid="([^"]+)"', html))
        miss = [a for a in ANCHORS8 if a not in ids]
        add("anchor JS", not miss, "thieu: " + ", ".join(miss) if miss else "du %d anchor" % len(ANCHORS8))
        dev = html[html.find('id="dev"'):] if 'id="dev"' in html else ""
        h2 = [re.sub(r"<[^>]+>", "", m).strip() for m in re.findall(r"<h2[^>]*>(.*?)</h2>", dev, re.S)]
        miss = [n for n in DEV_H2 if not any(t.startswith(n) for t in h2)]
        add("tab Dev du muc", not miss, "thieu h2: " + ", ".join(miss) if miss else "du 5 muc")
        ok = "clone-of:" in html
        add("khai bao clone-of", ok, "co" if ok else "header thieu clone-of: <app-mau>")
    else:
        miss = [v for v in VIEWS if not re.search(r'id="view-%s(-container)?"' % v, html)]
        add("4 view", not miss, "thieu: " + ", ".join(miss) if miss else "du all/po/dev/tester")

        for js in ("spec-export.js", "spec-prototype.js"):
            m = re.search(r'<script[^>]*src="[^"]*%s"[^>]*>' % re.escape(js), html)
            if not m:
                add(js, False, "chua nhung")
            else:
                add(js, not re.search(r"\b(defer|async)\b", m.group(0)), "khong duoc defer/async")
        add("spec-theme.css", "assets/spec-theme" in html, "chua link theme", warn=True)

    mm = re.search(r"mermaid\.initialize\(\s*\{[^}]*\}", html)
    if "mermaid" in html:
        add("Mermaid startOnLoad:false", bool(mm and re.search(r"startOnLoad\s*:\s*false", mm.group(0))),
            "de true se render 0x0 trong view an", warn=True)

    readme = rd(os.path.join(app_dir, "README.md"))
    add("README.md dong bo", bool(readme), "khong co README.md" if not readme else "co file (noi dung can doc tay)")
    n = html.count("CẦN XÁC MINH") + readme.count("CẦN XÁC MINH")
    add("CẦN XÁC MINH", n > 0, "%d nhan — bang 0 nghia la chua soi ky" % n, warn=True)

    add("portal index.html", ("apps/%s/" % name) in rd(os.path.join(ROOT, "index.html")),
        "chua co the app trong portal", warn=True)
    add("INDEX.md", ("apps/%s/" % name) in rd(os.path.join(ROOT, "INDEX.md")), "chua co dong trong INDEX.md")
    check_mode(app_dir, html, add)
    return name, res


def spec_mode(app_dir, html):
    """research | clone | None (spec cu chua khai bao loai) — xem spec-standard.md §0."""
    try:
        m = json.loads(rd(os.path.join(app_dir, "_state.json")) or "{}").get("spec_mode")
    except ValueError:
        m = None
    if m in ("research", "clone"):
        return m
    if "clone-of" in html or os.path.isfile(os.path.join(app_dir, "00-input", "clone-delta.md")):
        return "clone"
    return None


def check_mode(app_dir, html, add):
    mode = spec_mode(app_dir, html)
    add("spec_mode", mode is not None, mode or "chua khai bao trong _state.json (research|clone)", warn=True)
    if mode == "clone":
        figma = rd(os.path.join(app_dir, "00-input", "figma.md"))
        design = figma + rd(os.path.join(app_dir, "00-input", "design.md"))
        # Claude Design co 2 kieu: artifact ngoai (link claude.ai/artifact/) hoac
        # board .dc.html nam ngay trong repo (versioned, build lai duoc) — nhan ca hai.
        bdir = os.path.join(app_dir, "03-design", "boards")
        nboards = len([f for f in os.listdir(bdir) if f.endswith(".dc.html")]) if os.path.isdir(bdir) else 0
        claude_design = "claude.ai/artifact/" in design or nboards > 0
        add("design link", "figma.com/" in figma or claude_design,
            "00-input/figma.md (Figma) hoac 00-input/design.md (Claude Design) chua co link")
        add("clone-delta.md", os.path.isfile(os.path.join(app_dir, "00-input", "clone-delta.md")),
            "thieu bang khac biet voi app mau")
        fmap = rd(os.path.join(app_dir, "03-design", "frame-map.md"))
        rows = [l for l in fmap.splitlines() if l.startswith("|") and not re.match(r"\|\s*:?-", l)][1:]
        miss = sum(1 for l in rows if "CẦN XÁC MINH" in l)
        add("frame-map.md", bool(rows), "thieu 03-design/frame-map.md" if not rows else
            "%d man, %d chua co frame" % (len(rows), miss))
        if rows:
            add("man thieu frame", miss == 0, "%d man chua co frame Figma" % miss, warn=True)
        frames = os.path.join(app_dir, "03-design", "frames")
        n = len([f for f in os.listdir(frames) if f.endswith(".png")]) if os.path.isdir(frames) else 0
        add("anh frame Figma", n > 0 or claude_design,
            ("Claude Design: %d board .dc.html trong repo" % nboards) if nboards else
            ("Claude Design: artboard nam trong artifact" if claude_design
             else "%d anh trong 03-design/frames/" % n))
        add("prototype", os.path.isfile(os.path.join(app_dir, "03-design", "prototype.html"))
            or "data-goto" in html or claude_design, "chua co prototype (03-design/prototype.html hoac data-goto)")
    else:
        cat = rd(os.path.join(app_dir, "03-survey", "screen-catalog.md"))
        rows = [l for l in cat.splitlines() if l.startswith("|") and not re.match(r"\|\s*:?-", l)][1:]
        # research khai bao ro -> FAIL; spec cu chua khai bao -> chi WARN
        add("screen-catalog.md", bool(rows), "thieu 03-survey/screen-catalog.md (capture emulator)" if not rows
            else "%d man/trang thai" % len(rows), warn=mode is None)
        if rows:
            todo = sum(1 for l in rows if "CHƯA CHỤP" in l)
            add("CHƯA CHỤP", todo == 0, "%d man chua chup — can PO chap nhan" % todo, warn=mode is None)
            shots = os.path.join(app_dir, "03-survey", "screens")
            # dem de quy: anh crawl nam trong cay thu muc theo tinh nang (feedback-log 2026-10-29)
            n = sum(1 for _, _, fs in os.walk(shots) for f in fs
                    if f.lower().endswith((".png", ".jpg", ".webp", ".secure.txt")))
            add("screenshot", n >= len(rows) - todo, "%d anh / %d dong da chup" % (n, len(rows) - todo), warn=True)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args[0] == "--all":
        base = os.path.join(ROOT, "apps")
        dirs = [os.path.join(base, d) for d in sorted(os.listdir(base))
                if os.path.isfile(os.path.join(base, d, "index.html"))]
    else:
        dirs = args
    bad = 0
    for d in dirs:
        name, res = check(d)
        fails = sum(1 for r in res if r[1] == "FAIL")
        bad += fails
        print("\n## %s — %s" % (name, "FAIL %d" % fails if fails else "OK"))
        print("| Muc | Ket qua | Ghi chu |\n| :--- | :--- | :--- |")
        for item, st, note in res:
            print("| %s | %s | %s |" % (item, st, note))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
