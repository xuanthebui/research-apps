#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""screens — boc tung man hinh tu layout XML + code da dich nguoc.

    screens.py map  <workdir>     Activity <-> layout <-> chuoi hien thi
    screens.py flow <workdir>     ban do dieu huong (can jadx da chay)
    screens.py all  <workdir>     ca hai -> 03-deep/

Nguyen tac: chi ghi cai doc duoc tu file. View khong co id, khong co text
-> khong bia cong dung cho no.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AND = "{http://schemas.android.com/apk/res/android}"
APP = "{http://schemas.android.com/apk/res-auto}"

CLICKABLE_CLS = ("Button", "ImageButton", "CheckBox", "RadioButton", "Switch",
                 "FloatingActionButton", "Chip", "MaterialButton", "ImageFilterView")
CLICK_ID = ("btn", "ib", "iv_back", "back", "close", "next", "continue", "submit",
            "cta", "action", "tab", "item", "card", "layout_btn", "click")
INPUT_CLS = ("EditText", "TextInputEditText", "AutoCompleteTextView", "SearchView")
LIST_CLS = ("RecyclerView", "ListView", "ViewPager", "ViewPager2", "GridView",
            "TabLayout", "NavigationView", "BottomNavigationView")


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


def w(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)


def md_table(headers, rows):
    if not rows:
        return "_(khong co)_\n"
    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join([":---"] * len(headers)) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    return "\n".join(out) + "\n"


def snake(camel):
    """PalmReaderActivity -> palm_reader"""
    s = re.sub(r"(Activity|Fragment|Dialog|BottomSheet)$", "", camel.split(".")[-1])
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", s)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return s.lower()


def load_strings(res):
    """Map @string/x -> chu hien thi that (ban mac dinh)."""
    out = {}
    for f in ("strings.xml", "strings2.xml"):
        raw = rd(os.path.join(res, "values", f))
        for k, v in re.findall(r'<string name="([^"]+)"[^>]*>(.*?)</string>', raw, re.S):
            out[k] = re.sub(r"\s+", " ", v).strip()
    return out


def resolve(val, strings):
    if not val:
        return ""
    m = re.fullmatch(r"@string/(\w+)", val)
    if m:
        return strings.get(m.group(1), "@string/" + m.group(1))
    return val if not val.startswith("@") else ""


def kind_of(tag, vid, attrs):
    short = tag.split(".")[-1]
    if any(c in short for c in INPUT_CLS):
        return "nhập liệu"
    if any(c in short for c in LIST_CLS):
        return "danh sách"
    if any(c in short for c in CLICKABLE_CLS):
        return "nút"
    if attrs.get(AND + "onClick") or attrs.get(AND + "clickable") == "true":
        return "nút"
    low = (vid or "").lower()
    if low.startswith(CLICK_ID) or any(k in low for k in ("btn", "button")):
        return "nút"
    if "TextView" in short:
        return "chữ"
    if "ImageView" in short or "Image" in short:
        return "ảnh"
    if "Lottie" in short:
        return "hoạt hình"
    if short in ("include",):
        return "include"
    return ""


def parse_layout(path, strings):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return None
    views, includes, customs, ads = [], [], Counter(), []
    for el in root.iter():
        tag = el.tag
        a = el.attrib
        vid = (a.get(AND + "id") or "").replace("@id/", "").replace("@+id/", "")
        if tag == "include":
            lay = (a.get("layout") or "").replace("@layout/", "")
            if lay:
                includes.append(lay)
            continue
        if "." in tag and not tag.startswith("{"):
            customs[tag] += 1
            low = tag.lower()
            if any(k in low for k in ("ads", "admob", "nativead", "banner", "adview",
                                      "templateview", "applovin", "maxad")):
                ads.append({"class": tag, "id": vid})
        text = resolve(a.get(AND + "text"), strings)
        hint = resolve(a.get(AND + "hint"), strings)
        cd = resolve(a.get(AND + "contentDescription"), strings)
        k = kind_of(tag, vid, a)
        if not (vid or text or hint):
            continue
        views.append({"id": vid, "class": tag.split(".")[-1], "kind": k,
                      "text": text or hint or cd,
                      "src": (a.get(AND + "src") or a.get(AND + "background") or "").replace("@drawable/", ""),
                      "gone": a.get(AND + "visibility") in ("gone", "invisible")})
    # Tach 3 nhom: widget cua app · view quang cao · thu vien chuan (bo qua)
    app_w = [(c, n) for c, n in customs.most_common()
             if not c.startswith(("androidx.", "com.google.android.material",
                                  "android.widget", "android.view"))
             and not any(k in c.lower() for k in ("ads", "nativead", "templateview"))]
    return {"views": views, "includes": includes, "custom": app_w[:8], "ads": ads,
            "root": root.tag.split(".")[-1]}


def cmd_map(workdir):
    workdir = os.path.abspath(workdir)
    apk = os.path.join(workdir, "01-extracted", "apktool")
    res = os.path.join(apk, "res")
    layout_dir = os.path.join(res, "layout")
    strings = load_strings(res)
    manifest = rd(os.path.join(apk, "AndroidManifest.xml"))

    acts = sorted(set(re.findall(r'<activity\b[^>]*?android:name="([^"]+)"', manifest, re.S)))
    pkg = (re.search(r'package="([^"]+)"', manifest) or [None, ""])[1]
    SDK = ("com.google.", "com.android.", "androidx.", "com.applovin", "com.unity3d",
           "com.vungle", "com.mbridge", "com.bytedance", "com.ironsource", "com.facebook",
           "com.chartboost", "com.inmobi", "com.fyber", "com.tapjoy", "com.adcolony",
           "com.pairip", "cat.ereza", "io.appmetrica", "com.squareup", "com.smaato")
    own = [a for a in acts if not a.startswith(SDK)]

    layouts = sorted(f[:-4] for f in os.listdir(layout_dir)) if os.path.isdir(layout_dir) else []
    lset = set(layouts)

    screens = OrderedDict()
    unmatched = []
    for a in own:
        base = snake(a)
        cand = ["activity_" + base, base, "activity_" + base.replace("_", "")]
        lay = next((c for c in cand if c in lset), None)
        if not lay:
            lay = next((l for l in layouts if l.startswith("activity_") and
                        base.split("_")[0] and base.split("_")[0] in l), None)
        if not lay:
            unmatched.append(a)
            continue
        info = parse_layout(os.path.join(layout_dir, lay + ".xml"), strings)
        if not info:
            unmatched.append(a)
            continue
        screens[a] = dict(info, layout=lay)

    # layout activity_* khong gan duoc voi Activity nao
    used = {v["layout"] for v in screens.values()}
    orphan_lay = [l for l in layouts if l.startswith("activity_") and l not in used]

    # dialog & bottom sheet
    dlg = [l for l in layouts if re.match(r"(dialog|layout_dialog|popup|bottom_sheet|sheet)_", l)]
    items = [l for l in layouts if re.match(r"(item|row|cell)_", l)]

    out = ["# Bóc màn hình — Activity ↔ layout ↔ chữ hiển thị\n",
           "Nguồn: `AndroidManifest.xml` + `res/layout/*.xml` + `res/values/strings.xml`.\n",
           "Mỗi dòng đều đọc thẳng từ file. View không có id và không có chữ thì bỏ qua, không đoán công dụng.\n",
           md_table(["Chỉ số", "Giá trị"], [
               ["Activity của app", len(own)],
               ["Khớp được layout", len(screens)],
               ["Chưa khớp layout", len(unmatched)],
               ["Layout `activity_*` không gắn Activity nào", len(orphan_lay)],
               ["Layout dialog / bottom sheet", len(dlg)],
               ["Layout item danh sách", len(items)],
               ["Tổng layout", len(layouts)],
           ]),
           "\n---\n"]

    for a, s in screens.items():
        btns = [v for v in s["views"] if v["kind"] == "nút"]
        texts = [v for v in s["views"] if v["kind"] == "chữ" and v["text"]]
        lists = [v for v in s["views"] if v["kind"] == "danh sách"]
        inputs = [v for v in s["views"] if v["kind"] == "nhập liệu"]
        out.append("\n## `%s`\n" % a.split(".")[-1])
        out.append("Layout: `%s.xml` · root `%s` · %d view có id\n"
                   % (s["layout"], s["root"], len(s["views"])))
        if btns:
            out.append("\n**Nút & vùng bấm**\n")
            out.append(md_table(["id", "Loại view", "Chữ hiển thị", "Icon/nền", "Ẩn sẵn"],
                                [["`%s`" % b["id"], b["class"], b["text"] or "—",
                                  ("`%s`" % b["src"]) if b["src"] else "—",
                                  "có" if b["gone"] else ""] for b in btns]))
        if inputs:
            out.append("\n**Ô nhập liệu**\n")
            out.append(md_table(["id", "Loại", "Gợi ý / nhãn"],
                                [["`%s`" % i["id"], i["class"], i["text"] or "—"] for i in inputs]))
        if lists:
            out.append("\n**Danh sách / tab**\n")
            out.append(md_table(["id", "Loại"], [["`%s`" % l["id"], l["class"]] for l in lists]))
        if texts:
            out.append("\n**Chữ tĩnh trên màn** (nguyên văn `strings.xml`)\n")
            out.append(md_table(["id", "Nội dung"],
                                [["`%s`" % t["id"], t["text"]] for t in texts[:25]]))
        if s["includes"]:
            out.append("\n**Nhúng layout khác:** " + ", ".join("`%s`" % x for x in s["includes"]) + "\n")
        if s["custom"]:
            out.append("\n**Custom view:** " + ", ".join("`%s` ×%d" % (c, n) for c, n in s["custom"]) + "\n")

    if unmatched:
        out.append("\n---\n\n## Activity chưa khớp được layout\n")
        out.append(md_table(["Activity", "Vì sao"],
                            [["`%s`" % u, "không tìm thấy `activity_%s.xml` — có thể là Compose, "
                              "hoặc đặt tên khác" % snake(u)] for u in unmatched]))
    if orphan_lay:
        out.append("\n## Layout `activity_*` không gắn Activity nào trong Manifest\n")
        out.append(md_table(["Layout", "Đọc ra"],
                            [["`%s`" % l, "màn đã gỡ, hoặc mở bằng cách khác"] for l in orphan_lay]))
    out.append("\n## Dialog & bottom sheet\n")
    out.append(md_table(["Layout"], [["`%s`" % x] for x in dlg]))

    w(os.path.join(workdir, "03-deep", "screens.md"), "\n".join(out))
    wj(os.path.join(workdir, "03-deep", "screens.json"),
       {"package": pkg, "screens": screens, "unmatched": unmatched,
        "orphan_layouts": orphan_lay, "dialogs": dlg, "items": items,
        "layout_total": len(layouts)})
    print("Da ghi 03-deep/screens.md — %d/%d Activity khop layout" % (len(screens), len(own)))
    return 0


# ------------------------------------------------------------- dieu huong

def cmd_flow(workdir):
    workdir = os.path.abspath(workdir)
    src = os.path.join(workdir, "01-extracted", "jadx", "sources")
    if not os.path.isdir(src):
        print("CAN XAC MINH: chua co ma nguon jadx.\n"
              "Chay: tools/jadx/bin/jadx.bat -d <workdir>/01-extracted/jadx --no-res <apk>")
        return 1
    data = json.loads(rd(os.path.join(workdir, "03-deep", "screens.json"), "{}") or "{}")
    # Chi quet thu muc ma nguon CUA APP — neu khong se dinh day canh cua SDK
    # quang cao (AppLovin, Pangle) va cac class da bi lam roi ten.
    pkg = data.get("package", "")
    for base in [p for p in (os.path.join(src, *pkg.split(".")[:i])
                             for i in (3, 2)) if os.path.isdir(p)]:
        src = base
        break
    app_acts = {a.split(".")[-1] for a in data.get("screens", {})} |                {a.split(".")[-1] for a in data.get("unmatched", [])}
    known = {a.split(".")[-1] for a in data.get("screens", {})} | set(data.get("unmatched", []))
    edges = Counter()
    setcv = {}
    files = 0
    for root, _, fs in os.walk(src):
        for f in fs:
            if not f.endswith(".java"):
                continue
            files += 1
            body = rd(os.path.join(root, f))
            cls = f[:-5]
            for m in re.finditer(r"R\.layout\.(\w+)", body):
                if "setContentView" in body[max(0, m.start() - 80):m.start()]:
                    setcv.setdefault(cls, m.group(1))
            # App dung helper kieu startActivity(X::class.java) nen bat moi
            # tham chieu "<X>Activity.class" trong file ma nguon cua app.
            for m in re.finditer(r"(\w+Activity)\.class", body):
                tgt = m.group(1)
                # Chi giu canh di toi mot Activity CUA APP
                if tgt != cls and (not app_acts or tgt in app_acts):
                    edges[(cls, tgt)] += 1
    rows = [[("`%s`" % a), ("`%s`" % b), n] for (a, b), n in edges.most_common(200)]
    out = ["# Bản đồ điều hướng — đọc từ mã nguồn đã dịch ngược\n",
           "Nguồn: `startActivity(new Intent(..., X.class))` trong %d file `.java` do jadx sinh.\n" % files,
           md_table(["Chỉ số", "Giá trị"], [
               ["File .java quét", files],
               ["Cặp điều hướng tìm thấy", len(edges)],
               ["Activity có `setContentView(R.layout.*)`", len(setcv)]]),
           "\n## Cạnh điều hướng (màn A → màn B)\n",
           md_table(["Từ", "Sang", "Số lần xuất hiện"], rows),
           "\n## Activity ↔ layout đọc thẳng từ code\n",
           md_table(["Activity", "Layout"],
                    [["`%s`" % k, "`%s`" % v] for k, v in sorted(setcv.items())]),
           "\n> Một cặp xuất hiện nhiều lần nghĩa là có nhiều đường vào màn đó.\n"
           "> R8 giữ nguyên tên Activity (hệ điều hành cần) nên bản đồ này đáng tin.\n"]
    w(os.path.join(workdir, "03-deep", "flow.md"), "\n".join(out))
    wj(os.path.join(workdir, "03-deep", "flow.json"),
       {"edges": [[a, b, n] for (a, b), n in edges.items()], "setContentView": setcv})
    print("Da ghi 03-deep/flow.md — %d canh, %d Activity co setContentView" % (len(edges), len(setcv)))
    return 0


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, wd = sys.argv[1], sys.argv[2]
    if cmd == "map":
        return cmd_map(wd)
    if cmd == "flow":
        return cmd_flow(wd)
    if cmd == "all":
        cmd_map(wd)
        return cmd_flow(wd)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
