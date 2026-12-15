#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""specgen — sinh spec 4 view `index.html` cho mot app tu evidence pack.

    specgen.py app   <workdir>          -> <workdir>/index.html
    specgen.py index <workspace-root>   -> <root>/research-index.html  (trang liet ke moi app)
    them --force de ghi de mot index.html viet tay (khong co dau specgen).

Nguyen tac: script chi dien nhung o CO BANG CHUNG (pass 1-12 + remote config production).
Cac section can doc hieu (wireframe, phan ra tinh nang, test case) de o trang thai
`CAN VIET TIEP` kem ghi chu — Claude viet tiep, KHONG bia san.
"""
import html
import json
import os
import sys
from collections import OrderedDict
from datetime import date

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

MARK = "<!-- generated-by: specgen -->"
VIEWS = [("all", "Tổng quan"), ("po", "Product Owner"), ("dev", "Developer"), ("tester", "Tester QA")]
SECRET = ("access_key", "secret", "password", "passwd", "token", "private_key", "credential")


def rd(p, d=""):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return d


def rj(p, d=None):
    try:
        return json.loads(rd(p) or "null") or d
    except json.JSONDecodeError:
        return d


class Raw(str):
    """Chuoi da la HTML."""


def e(x):
    return html.escape(str(x if x is not None else ""))


def code(x):
    return Raw("<code>%s</code>" % e(x))


def table(headers, rows, cls=""):
    if not rows:
        return '<p class="muted">Không có dữ liệu đọc được từ bản build.</p>'
    h = "".join("<th>%s</th>" % e(x) for x in headers)
    b = "".join("<tr>%s</tr>" % "".join(
        "<td>%s</td>" % (c if isinstance(c, Raw) else e(c)) for c in r) for r in rows)
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, h, b)


def pending(what, why, who):
    return ('<div class="pending-block"><div class="pending-tag">CẦN VIẾT TIẾP</div>'
            '<p><b>Phần này cần:</b> %s</p><p><b>Vì sao script không sinh được:</b> %s</p>'
            '<p><b>Ai lấp được:</b> %s</p></div>' % (e(what), e(why), e(who)))


def verify(what, why, who):
    return ('<div class="verify-block"><span class="badge badge-amber">CẦN XÁC MINH</span> '
            '<b>%s</b><br><span class="muted">Vì sao: %s · Ai trả lời: %s</span></div>'
            % (e(what), e(why), e(who)))


def section(sid, title, body, note=""):
    n = '<p class="section-note">%s</p>' % e(note) if note else ""
    return ('<section id="%s" class="spec-section"><h2>%s</h2>%s%s</section>'
            % (sid, e(title), n, body))


def short(v, n=120):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + "…"


def is_secret(k):
    return any(h in k.lower() for h in SECRET)


# ------------------------------------------------- doc hieu remote config

def rc_buckets(rc):
    b = OrderedDict((k, []) for k in ("Kiếm tiền & Paywall", "Quảng cáo", "Ngưỡng & tham số", "Khác"))
    for k, v in sorted(rc.items()):
        kl = k.lower()
        if is_secret(k):
            b["Khác"].append((k, "<ẩn — khoá bí mật>"))
        elif kl.startswith(("data_", "product_detail_")) or isinstance(v, bool):
            continue
        elif any(x in kl for x in ("paywall", "subscription", "premium", "flash_deal",
                                   "unlock_video", "gift_code", "coin", "product")):
            b["Kiếm tiền & Paywall"].append((k, short(v)))
        elif "ads" in kl or "reward" in kl:
            b["Quảng cáo"].append((k, short(v)))
        elif isinstance(v, (int, float)) or "time_" in kl or "count" in kl or "interval" in kl:
            b["Ngưỡng & tham số"].append((k, short(v, 60)))
        else:
            b["Khác"].append((k, short(v)))
    return b


def rc_catalog(rc):
    rows = []
    for k, v in sorted(rc.items()):
        if not k.lower().startswith(("data_", "product_detail_")):
            continue
        if isinstance(v, list):
            sample = ""
            if v and isinstance(v[0], dict):
                for f in ("name", "title", "type", "en"):
                    if f in v[0]:
                        sample = ", ".join(str(x.get(f, "")) for x in v[:4] if isinstance(x, dict))
                        break
            rows.append([code(k), len(v), sample[:70]])
        elif isinstance(v, dict):
            rows.append([code(k), "%d nhóm" % len(v), ", ".join(list(v)[:6])])
    return rows


def rc_flags(rc):
    on, off = [], []
    for k, v in sorted(rc.items()):
        if isinstance(v, bool):
            (on if v else off).append(k)
    return on, off


def rc_paywall(rc):
    rows = []
    for k, v in rc.items():
        if not isinstance(v, dict):
            continue
        if not any(x in k.lower() for x in ("paywall", "flash_deal", "unlock_video", "subscription")):
            continue
        prods = v.get("products") or v.get("product") or {}
        if isinstance(prods, dict) and "google_store_id" in prods:
            prods = {"(mặc định)": prods}
        if isinstance(prods, dict):
            for pk, pv in prods.items():
                if isinstance(pv, dict):
                    rows.append([code(k), pk, code(pv.get("google_store_id", pv.get("id", "?"))),
                                 short(pv.get("qonversion_id", ""), 30),
                                 "bật" if v.get("enabled", True) else "tắt"])
                else:
                    rows.append([code(k), pk, code(pv), "", "bật" if v.get("enabled", True) else "tắt"])
    return rows


# ------------------------------------------------------------- build app

def load(w):
    ev = os.path.join(w, "02-evidence")
    return {
        "s": rj(os.path.join(ev, "data", "summary.json"), {}) or {},
        "registry": rj(os.path.join(ev, "data", "registry.json"), {}) or {},
        "rc": rj(os.path.join(ev, "data", "remote-config-production.json"), {}) or {},
        "play": rj(os.path.join(w, "00-input", "play-info.json"), {}) or {},
    }


def build_app(w):
    w = os.path.abspath(w)
    d = load(w)
    s = d["s"]
    p1, p2, p3 = s.get("p01", {}), s.get("p02", {}), s.get("p03", {})
    p5, p6, p7 = s.get("p05", {}), s.get("p06", {}), s.get("p07", {})
    p8, p10, p11 = s.get("p08", {}), s.get("p10", {}), s.get("p11", {})
    rc, play = d["rc"], d["play"]
    screens = s.get("p04", {}).get("screen_list") or []
    has_reg = len(screens) >= 3
    name = p5.get("app_name") or play.get("title") or p2.get("package") or os.path.basename(w)

    kpi = table(["Chỉ số", "Giá trị", "Nguồn"], [
        ["Tên app", p5.get("app_name") or "?", code("strings.xml → app_name")],
        ["Nhà phát triển", play.get("developer") or "—", "Google Play"],
        ["Package", code(p2.get("package", "?")), code("AndroidManifest.xml")],
        ["Phiên bản", "%s (code %s)" % (p2.get("versionName", "?"), p2.get("versionCode", "?")), "aapt2 badging"],
        ["minSdk / targetSdk", "%s / %s" % (p2.get("minSdk", "?"), p2.get("targetSdk", "?")), "aapt2 badging"],
        ["Dung lượng APK", "%s MB · %s file" % (p1.get("size_mb", "?"), p1.get("entry_count", "?")), "zip entries"],
        ["Activity của app", len(p2.get("activities_own", [])),
         "Manifest (đã lọc %d component SDK)" % p2.get("sdk_component_count", 0)],
        ["Chuỗi giao diện", p5.get("app_strings", 0), code("res/values/strings.xml")],
        ["Ngôn ngữ", p11.get("langs", 0), code("res/values-*")],
        ["Dialog (layout XML)", p6.get("dialog_layouts", 0), code("res/layout/dialog_*")],
        ["Endpoint backend", p7.get("endpoints", 0), "string pool .dex"],
        ["Bảng CSDL", len(p8.get("app_tables", [])), "DDL trong string pool"],
        ["Khoá Remote Config production", len(rc) if rc else Raw(verify(
            "cấu hình đang chạy", "chưa chạy skill remote-config", "rcfetch.py fetch")),
         "Firebase REST API"],
        ["Mạng quảng cáo", ", ".join(p10.get("networks", [])) or "không rõ", "Manifest + file trong APK"],
        ["Màn hình (analytics)", (len(screens) if has_reg else Raw(verify(
            "danh sách màn hình", "app không dùng quy ước `*_scr` / `*_click` của Firebase",
            "khảo sát tay — skill app-survey"))), "registry analytics"],
    ], "kpi-table")

    cat = rc_catalog(rc)
    on, off = rc_flags(rc)
    flags = table(["Trạng thái", "Khoá"], [
        [Raw('<span class="badge badge-ok">BẬT</span>'),
         Raw(" ".join("<code>%s</code>" % e(k) for k in on) or "—")],
        [Raw('<span class="badge badge-off">TẮT</span>'),
         Raw(" ".join("<code>%s</code>" % e(k) for k in off) or "—")],
    ]) if (on or off) else '<p class="muted">Chưa có remote config production.</p>'

    view_all = "".join([
        section("sec-summary", "Executive Summary", kpi,
                "Mọi dòng trích trực tiếp từ bản build hoặc Remote Config production."),
        section("sec-content", "Quy mô nội dung — số đếm thật",
                table(["Khoá config", "Số mục", "Mẫu"], cat) if cat else
                verify("quy mô nội dung", "chưa lấy được remote config production", "rcfetch.py fetch"),
                "Đây là con số hay bị ước lượng nhất. Lấy từ chính catalog app đang chạy."),
        section("sec-flags", "Tính năng đang bật / đang tắt", flags,
                "Tính năng có trong build nhưng TẮT ở production = thứ họ đang thử hoặc đã bỏ."),
        section("sec-feature-blocks", "Khối tính năng theo số chuỗi giao diện",
                table(["Tiền tố", "Số chuỗi", "Đọc ra"],
                      [[code(k + "_*"), n, "khối tính năng lớn" if n >= 30 else ""]
                       for k, n in (p5.get("top_prefix") or [])])),
        section("sec-flow", "Screen Flow & Sitemap",
                table(["Màn hình", "Sự kiện click"],
                      [[code(x), Raw("<br>".join("<code>%s</code>" % e(c) for c in
                                                 d["registry"].get("by_screen", {}).get(x, [])[:10]))]
                       for x in screens]) if has_reg else
                verify("luồng điều hướng giữa các màn",
                       "app dùng SDK analytics khác, không theo quy ước Firebase `*_scr`",
                       "khảo sát tay — skill app-survey; tạm đọc danh sách Activity ở view Dev")),
    ])

    b = rc_buckets(rc)
    view_po = "".join([
        section("sec-features", "Phân rã tính năng",
                pending("bảng 3 cột Tính Năng · Phân Hệ · Mô Tả & Quy Tắc Nghiệp Vụ",
                        "phân rã là việc đọc hiểu; script chỉ đếm được chuỗi và catalog",
                        "Claude đọc mục Quy mô nội dung + Khối tính năng rồi viết")),
        section("sec-paywall", "Paywall & gói trả phí",
                table(["Khoá", "Gói", "Product ID (Google Play)", "Qonversion", "Trạng thái"], rc_paywall(rc)),
                "Product ID lấy nguyên văn từ Remote Config production — đây là gói thật đang bán."),
        section("sec-monetization", "Toàn bộ khoá kiếm tiền",
                table(["Khoá", "Giá trị production"],
                      [[code(k), Raw("<code>%s</code>" % e(v))] for k, v in b["Kiếm tiền & Paywall"]])),
        section("sec-ads", "Quảng cáo",
                table(["Khoá", "Giá trị production"],
                      [[code(k), Raw("<code>%s</code>" % e(v))] for k, v in b["Quảng cáo"]]) +
                "<h3>Tên vị trí quảng cáo đọc từ code</h3>" +
                table(["Vị trí"], [[code(x)] for x in p10.get("positions", [])[:60]]),
                "Chỉ ghi TÊN vị trí. Không đưa ad-unit ID thật vào tài liệu chia sẻ."),
        section("sec-thresholds", "Ngưỡng & tham số",
                table(["Khoá", "Giá trị"], [[code(k), v] for k, v in b["Ngưỡng & tham số"]]),
                "Những con số này quyết định trải nghiệm: bao lâu hiện quảng cáo, bao nhiêu gợi ý miễn phí…"),
        section("sec-dialogs", "Dialog & bottom sheet",
                table(["Nhóm chuỗi", "Tiêu đề", "Nội dung"],
                      [[code(k), v.get("title", ""), short(v.get("message", v.get("content", "")), 90)]
                       for k, v in (p6.get("dialogs") or {}).items()]) +
                "<h3>Dialog dựng bằng XML</h3>" +
                table(["File layout"], [[code(x)] for x in (p6.get("layout_files") or [])[:60]])),
        section("sec-wireframe", "Wireframe từng màn",
                pending("phone mockup CSS thuần cho mỗi FEAT, kèm bảng Buttons & Actions và bảng Dialogs",
                        "cần ghép tên màn với chữ hiển thị thật và bố cục quan sát được trên máy",
                        "Claude vẽ sau khi PO khảo sát tay; chữ lấy nguyên văn strings.xml")),
    ])

    view_dev = "".join([
        section("sec-components", "Thành phần ứng dụng",
                table(["Loại", "Class"], [
                    ["Activity", Raw("<br>".join("<code>%s</code>" % e(x) for x in p2.get("activities_own", [])) or "—")],
                    ["Service", Raw("<br>".join("<code>%s</code>" % e(x) for x in p2.get("services_own", [])) or "—")],
                    ["Provider", Raw("<br>".join("<code>%s</code>" % e(x) for x in p2.get("providers_own", [])) or "—")]]),
                "Namespace code có thể khác applicationId — dự án base / white-label thường vậy."),
        section("sec-perms", "Quyền yêu cầu",
                table(["Quyền"], [[code(x)] for x in p2.get("permissions", [])])),
        section("sec-libs", "Thư viện & phiên bản",
                table(["Thư viện", "Version"], [[code(a), x] for a, x in (p3.get("libs") or [])]) +
                (("<p class='muted'>Google Play Billing: <code>%s</code></p>" % e(p3["billing"]))
                 if p3.get("billing") else "") +
                verify("phiên bản Kotlin, Compose, Hilt, Room, Retrofit",
                       "các thư viện này không phát hành file .properties",
                       "dev của app đó — xin libs.versions.toml")),
        section("sec-api", "Backend API",
                table(["Host", "Số lần xuất hiện"], p7.get("host_counts", [])[:15]) +
                "<h3>Endpoint</h3>" +
                table(["Đường dẫn"], [[code(x)] for x in (p7.get("endpoint_list") or [])]) +
                "<h3>Nhánh endpoint</h3>" +
                table(["Nhánh", "Số endpoint"], p7.get("branches", [])[:20])),
        section("sec-ddl", "Room SQLite DDL",
                table(["Bảng", "DDL"],
                      [[code(n), Raw("<code>%s</code>" % e(short(ddl, 220)))]
                       for n, ddl in (p8.get("app_ddl") or [])[:40]]) +
                ("<p class='muted'>Bảng của thư viện đã tách riêng: %s</p>"
                 % e(", ".join(p8.get("lib_tables", [])[:20])))),
        section("sec-res", "Tài nguyên",
                table(["Nhóm", "Số lượng"], [
                    ["res/raw", p11.get("raw", 0)], ["Font", p11.get("fonts", 0)],
                    ["File cấu hình res/xml", len(p11.get("xml_list") or [])],
                    ["Ngôn ngữ", p11.get("langs", 0)],
                    ["ABI", ", ".join(p1.get("abis") or []) or "không có"],
                    ["File .so", p1.get("so_count", 0)], ["assets/", p1.get("asset_count", 0)]]) +
                "<h3>res/raw</h3>" + table(["File"], [[code(x)] for x in (p11.get("raw_list") or [])]) +
                "<h3>Ngôn ngữ hỗ trợ</h3>" +
                ('<p><code>%s</code></p>' % e(", ".join(p11.get("lang_list") or [])))),
        section("sec-size", "Phân bố dung lượng", table(["Thư mục", "MB"], p1.get("buckets", []))),
    ])

    view_tester = "".join([
        section("sec-qa", "Master Test Cases",
                pending("25–35 test case TC-01… phân mức P0/P1/P2 và kịch bản Gherkin",
                        "test case bám luồng nghiệp vụ, phải có phân rã tính năng trước",
                        "Claude viết sau khi mục Phân rã tính năng hoàn tất")),
        section("sec-toggle-test", "Ma trận kiểm thử theo cờ Remote Config",
                table(["Khoá", "Production", "Cần kiểm"],
                      [[code(k), "BẬT" if k in on else "TẮT",
                        "đổi cờ → app phải xử lý được cả hai trạng thái"] for k in (on + off)[:40]]),
                "Mỗi cờ là một nhánh giao diện. Tester phải thử cả hai chiều, không chỉ trạng thái hiện tại."),
        section("sec-resiliency", "Resiliency & Edge Cases",
                pending("ma trận mất mạng · process death · từ chối quyền · xoay màn · bộ nhớ đầy",
                        "hành vi thật khi lỗi chỉ quan sát được trên máy thật",
                        "PO khảo sát phiên 3 — skill app-survey")),
        section("sec-evidence", "Vùng mù — tổng hợp CẦN XÁC MINH", blind(has_reg, rc)),
    ])

    return render(name, p2.get("package", ""), play,
                  {"all": view_all, "po": view_po, "dev": view_dev, "tester": view_tester})


def blind(has_reg, rc):
    rows = []
    if not has_reg:
        rows.append(["Danh sách màn hình và nút bấm",
                     "app không dùng quy ước analytics `*_scr` / `*_click` của Firebase",
                     "khảo sát tay — skill app-survey"])
    if not rc:
        rows.append(["Giá trị Remote Config production", "chưa chạy skill remote-config",
                     "chạy rcfetch.py fetch"])
    rows += [
        ["Logic điều kiện — khi nào bung dialog, thứ tự ưu tiên, công thức",
         "nằm trong bytecode đã bị R8 làm rối tên", "PO / dev của app"],
        ["Nội dung UI Compose hardcode (không qua strings.xml)",
         "chuỗi còn nhưng không biết thuộc màn nào", "khảo sát tay"],
        ["Giá tiền thật của từng gói",
         "Google Play trả về lúc chạy; config chỉ có product ID", "mở màn paywall trên máy thật"],
        ["Mức độ khó chịu của quảng cáo, tần suất thật",
         "chỉ đọc được vị trí và ngưỡng, không đọc được trải nghiệm", "khảo sát tay — phiên 2"],
        ["Tỷ lệ chuyển đổi, doanh thu", "không có trong bất kỳ artifact nào", "không lấy được — đừng đoán"],
    ]
    return table(["Cái chưa biết", "Vì sao không đọc được", "Ai trả lời"], rows, "blind-table")


CSS = """
.spec-section{margin:0 0 2.5rem}.spec-section h2{border-bottom:1px solid #334155;padding-bottom:.5rem}
.spec-section h3{margin:1.5rem 0 .5rem;font-size:1rem;color:#cbd5e1}
.section-note{color:#94a3b8;font-size:.9rem;margin:.25rem 0 1rem}
.pending-block{border:1px dashed #6366f1;border-radius:10px;padding:1rem 1.25rem;background:rgba(99,102,241,.07)}
.pending-tag{font-size:.72rem;letter-spacing:.08em;color:#818cf8;font-weight:700;margin-bottom:.5rem}
.verify-block{border-left:3px solid #f59e0b;padding:.6rem .9rem;margin:.6rem 0;background:rgba(245,158,11,.08);border-radius:0 8px 8px 0}
.muted{color:#94a3b8}.hidden{display:none}
table{width:100%;border-collapse:collapse;margin:.75rem 0;font-size:.9rem}
th,td{text-align:left;padding:.5rem .7rem;border-bottom:1px solid rgba(148,163,184,.18);vertical-align:top}
th{color:#94a3b8;font-size:.78rem;text-transform:uppercase;letter-spacing:.04em}
.mode-switch{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1.1rem}
.mode-btn{display:inline-flex;align-items:center;white-space:nowrap;background:transparent;border:1px solid rgba(148,163,184,.3);color:#94a3b8;padding:.5rem 1.1rem;border-radius:999px;cursor:pointer;font-size:.9rem}
.mode-btn.active{background:#6366f1;color:#fff;border-color:transparent}
.wrap{max-width:1240px;margin:0 auto;padding:2rem 1.25rem 5rem}
.doc-head{margin-bottom:1.5rem}.doc-head h1{margin:0 0 .35rem}
.badge{display:inline-block;padding:.15rem .6rem;border-radius:999px;font-size:.75rem;font-weight:600}
.badge-amber{background:rgba(245,158,11,.18);color:#fbbf24}
.badge-ok{background:rgba(16,185,129,.18);color:#34d399}
.badge-off{background:rgba(148,163,184,.18);color:#94a3b8}
body{background:#090d16;color:#f8fafc;font-family:Inter,system-ui,sans-serif;margin:0}
code{background:rgba(148,163,184,.14);padding:.1rem .35rem;border-radius:4px;font-size:.86em;word-break:break-word}
a{color:#818cf8}
"""


def render(name, package, play, bodies):
    nav = "".join('<button class="mode-btn%s" data-view="%s">%s</button>'
                  % (" active" if k == "all" else "", k, e(t)) for k, t in VIEWS)
    views = "".join('<div class="view-container%s" id="view-%s-container">%s</div>'
                    % ("" if k == "all" else " hidden", k, bodies[k]) for k, _ in VIEWS)
    sub = []
    if play.get("developer"):
        sub.append(e(play["developer"]))
    if play.get("play_url"):
        sub.append('<a href="%s" target="_blank">Google Play</a>' % e(play["play_url"]))
    return """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s — Đặc tả sản phẩm</title><style>%s</style></head><body><div class="wrap">
<div class="doc-head"><h1>%s</h1>
<p class="muted"><code>%s</code> · %s · sinh ngày %s</p>
<p class="muted">Mọi số liệu truy ngược được về một artifact trong bản build hoặc Remote Config production.
Ô <span class="badge badge-amber">CẦN XÁC MINH</span> là vùng mù — không được đoán.</p>
<nav class="mode-switch">%s</nav></div>
%s</div>
<script>
document.querySelectorAll('.mode-btn').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.mode-btn').forEach(function(x){x.classList.remove('active');});
b.classList.add('active');var v=b.dataset.view;
document.querySelectorAll('.view-container').forEach(function(c){
c.classList.toggle('hidden',c.id!=='view-'+v+'-container');});window.scrollTo(0,0);});});
</script></body></html>""" % (e(name), CSS, e(name), e(package),
                              " · ".join(sub) or "—", date.today().isoformat(), nav, views)


def build_index(root):
    root = os.path.abspath(root)
    apps = os.path.join(root, "apps")
    rows = []
    for a in sorted(os.listdir(apps)) if os.path.isdir(apps) else []:
        w = os.path.join(apps, a)
        if not os.path.isdir(w):
            continue
        s = rj(os.path.join(w, "02-evidence", "data", "summary.json"), {}) or {}
        rc = rj(os.path.join(w, "02-evidence", "data", "remote-config-production.json"), {}) or {}
        play = rj(os.path.join(w, "00-input", "play-info.json"), {}) or {}
        p2, p5 = s.get("p02", {}), s.get("p05", {})

        def ok(*p):
            return "✓" if os.path.isfile(os.path.join(w, *p)) else "—"

        rows.append([Raw('<a href="apps/%s/index.html">%s</a>' % (e(a), e(p5.get("app_name") or a))),
                     play.get("developer") or "—", code(p2.get("package", "?")),
                     p2.get("versionName", "?"), len(rc) or "—",
                     ok("02-evidence", "evidence-pack.md"), ok("04-brief", "research-brief.md"),
                     ok("index.html")])
    body = section("sec-apps", "App đã research",
                   table(["App", "Nhà phát triển", "Package", "Version", "Khoá config",
                          "Evidence", "Brief", "Spec"], rows),
                   "Bấm tên app để mở spec 4 view.")
    return render("App Research Workspace", "%d app" % len(rows), {}, {k: body for k, _ in VIEWS})


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, target = sys.argv[1], sys.argv[2]
    force = "--force" in sys.argv[3:]
    # index.html o goc la portal viet tay -> trang sinh tu dong ghi sang file rieng
    name = "research-index.html" if cmd == "index" else "index.html"
    out = os.path.join(os.path.abspath(target), name)
    if cmd == "app":
        doc = build_app(target)
    elif cmd == "index":
        doc = build_index(target)
    else:
        print(__doc__)
        return 2
    # khong ghi de spec viet tay: chi ghi de file do chinh specgen sinh ra
    if os.path.isfile(out) and not force and MARK not in rd(out):
        print("Bo qua %s: file viet tay (khong co dau specgen). Them --force neu chac chan." % out)
        return 1
    open(out, "w", encoding="utf-8", newline="\n").write(doc + "\n" + MARK + "\n")
    print("Da ghi %s (%.0f KB)" % (out, os.path.getsize(out) / 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
