#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fridaprobe — soi dong (runtime) mot app Android tren may DA ROOT. Tu chua, chi can
goi Python `frida` (16.x) + `adb`.

    fridaprobe.py doctor                       # kiem may/root/engine, liet ke app
    fridaprobe.py classes <pkg> [--filter kw]  # liet ke class cua app -> tim ten that
    fridaprobe.py api     <pkg> [--seconds 90] # bat API qua OkHttp + HttpURLConnection
    fridaprobe.py billing <pkg> [--seconds 120]# soi Play Billing: productId, gia, luong mua
    fridaprobe.py trace   <pkg> <class> [method] [--seconds 90]  # soi 1 class/ham cu the
    fridaprobe.py prefs   <pkg> [--seconds 60] # soi SharedPreferences doc/ghi

Tuy chon chung:
    --serial S     chon thiet bi (mac dinh: may duy nhat dang online)
    --out DIR      thu muc ghi log (mac dinh: ./runtime)
    --attach       gan vao app DANG chay thay vi khoi dong lai (mac dinh: spawn)

Dau ra moi lan chay: <out>/<pkg>-<recipe>-<thoigian>.jsonl (ban ghi tho) +
                     <out>/<pkg>-<recipe>-<thoigian>.md    (tom tat doc duoc).
Ma thoat: 0 ok, 1 loi moi truong (thieu frida/adb/may/root), 2 sai tham so.

frida-server tu tai tu GitHub release cua Frida (khop version goi Python + ABI may),
cache o ~/.cache/research-apps/frida-server/.

LUAT: moi con so / endpoint / productId lay tu day la BANG CHUNG TANG RUNTIME —
truy nguoc ve file .jsonl cu the. Khong bat duoc thi ghi CAN XAC MINH, dung doan.
Chi soi app noi bo hoac app duoc phep kiem thu.
"""
import argparse
import json
import lzma
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime

try:  # console Windows hay la cp1252 -> ep UTF-8
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BILLING_CLASSES = (
    "com.android.billingclient.api.BillingClientImpl",
    "com.android.billingclient.api.ProductDetails",
    "com.android.billingclient.api.SkuDetails",
    "com.android.billingclient.api.Purchase",
    "com.android.billingclient.api.BillingFlowParams",
)
ABI_TO_ARCH = {"arm64-v8a": "arm64", "armeabi-v7a": "arm", "armeabi": "arm",
               "x86_64": "x86_64", "x86": "x86"}
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "research-apps", "frida-server")


def _die(code, msg):
    print(msg, file=sys.stderr)
    sys.exit(code)


# ------------------------------------------------------------------ adb

ADB = shutil.which("adb") or "adb"


def adb(serial, *args, timeout=30):
    cmd = [ADB] + (["-s", serial] if serial else []) + list(args)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        _die(1, "Khong thay `adb`. Cai Android platform-tools roi them vao PATH.")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def sh(serial, command, timeout=30):
    return adb(serial, "shell", command, timeout=timeout)[1].strip()


def devices():
    _, out = adb(None, "devices", "-l")
    res = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            res.append((parts[0], parts[1], " ".join(parts[2:])))
    return res


def pick_serial(serial):
    online = [d for d in devices() if d[1] == "device"]
    if serial:
        if any(d[0] == serial for d in online):
            return serial
        _die(1, "Khong thay thiet bi online co serial %r." % serial)
    if not online:
        _die(1, "Chua co thiet bi online. Mo emulator da root hoac cam may roi `adb devices`.")
    if len(online) > 1:
        _die(1, "Co nhieu thiet bi — chon bang --serial:\n  " +
             "\n  ".join("%s %s" % (d[0], d[2]) for d in online))
    return online[0][0]


def su_root(serial):
    return "uid=0" in sh(serial, "su -c id", timeout=15)


def adbd_root(serial):
    return "uid=0" in sh(serial, "id", timeout=10)


def root_cmd(serial, command):
    """Lenh shell chay bang root: thang neu adbd da root, khong thi boc `su -c`."""
    if adbd_root(serial):
        return command
    return "su -c '%s'" % command.replace("'", "'\\''")


# ------------------------------------------------------------------ frida-server

def load_frida():
    try:
        import frida
    except Exception:
        _die(1, "Thieu goi Python 'frida' (dong 16.x).\n"
                "Cai: pip install \"frida>=16,<17\"  (Frida 17 bo cau noi Java, recipe se loi).")
    return frida


def download_server(arch, version):
    os.makedirs(CACHE, exist_ok=True)
    local = os.path.join(CACHE, "frida-server-%s-android-%s" % (version, arch))
    if os.path.isfile(local) and os.path.getsize(local) > 1_000_000:
        return local
    url = ("https://github.com/frida/frida/releases/download/%s/"
           "frida-server-%s-android-%s.xz" % (version, version, arch))
    print("  Tai %s" % url)
    req = urllib.request.Request(url, headers={"User-Agent": "fridaprobe"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    with open(local, "wb") as f:
        f.write(lzma.decompress(data))
    return local


def ensure_server(serial, frida):
    abi = sh(serial, "getprop ro.product.cpu.abi")
    arch = ABI_TO_ARCH.get(abi)
    if not arch:
        _die(1, "Khong ho tro kien truc CPU: %r" % abi)
    version = frida.__version__
    remote = "/data/local/tmp/frida-server-%s" % version
    if not sh(serial, "pidof frida-server-%s" % version):
        local = download_server(arch, version)
        rc, out = adb(serial, "push", local, remote, timeout=180)
        if rc != 0:
            _die(1, "Khong day duoc frida-server vao %s: %s" % (remote, out))
        sh(serial, root_cmd(serial, "chmod 755 %s" % remote))
        start = root_cmd(serial, "nohup %s -D >/dev/null 2>&1 &" % remote)
        subprocess.Popen([ADB, "-s", serial, "shell", start],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        time.sleep(0.5)
        try:
            frida.get_device(serial).enumerate_processes()
            print("  frida-server %s (%s) san sang." % (version, abi))
            return
        except Exception:
            continue
    _die(1, "Da khoi chay frida-server nhung chua ket noi duoc. Thu lai, "
            "hoac kiem SELinux / ban root (Magisk) cua may.")


# ------------------------------------------------------------------ recipes (JS)

JS_COMMON = r"""
var CTX = __CTX__;
function s(v) { try { return v === null || v === undefined ? String(v) : v.toString(); } catch (e) { return '<?>'; } }
function clip(t, n) { t = s(t); return t.length > n ? t.substring(0, n) + '...' : t; }
// Tim class o moi ClassLoader (app hay nap class qua loader rieng); thu lai toi khi class duoc nap.
function useClass(name, cb, tries) {
  if (tries === undefined) tries = 60;
  try { cb(Java.use(name)); return; } catch (e) {}
  var found = false;
  Java.enumerateClassLoaders({
    onMatch: function (l) {
      if (found) return;
      try { l.findClass(name); Java.classFactory.loader = l; cb(Java.use(name)); found = true; } catch (e) {}
    },
    onComplete: function () {}
  });
  if (!found) {
    if (tries > 0) setTimeout(function () { Java.perform(function () { useClass(name, cb, tries - 1); }); }, 1000);
    else send({t: 'WARN', m: 'Khong nap duoc class ' + name});
  }
}
function hookMethods(K, name, only) {
  var seen = {};
  K.class.getDeclaredMethods().forEach(function (m) {
    var mn = m.getName();
    if (seen[mn] || (only && mn !== only)) return;
    seen[mn] = true;
    var ov;
    try { ov = K[mn].overloads; } catch (e) { return; }
    ov.forEach(function (o) {
      o.implementation = function () {
        var args = [];
        for (var i = 0; i < arguments.length; i++) args.push(clip(arguments[i], 400));
        var ret = o.apply(this, arguments);
        send({t: 'HOOK', m: name + '.' + mn + '(' + args.join(', ') + ') -> ' + clip(ret, 600)});
        return ret;
      };
    });
  });
  send({t: 'INFO', m: 'Da hook ' + name + (only ? '.' + only : '')});
}
"""

JS = {
    "enumerate_classes": r"""
setTimeout(function () { Java.perform(function () {
  var skip = /^(android\.|androidx\.|java\.|javax\.|kotlin\.|kotlinx\.|com\.android\.internal|dalvik\.|sun\.|libcore\.|org\.apache\.|org\.json\.|org\.xml\.|org\.w3c\.)/;
  var n = 0;
  Java.enumerateLoadedClasses({
    onMatch: function (c) { if (!skip.test(c)) { send({t: 'CLASS', m: c}); n++; } },
    onComplete: function () { send({t: 'INFO', m: 'Tong ' + n + ' class (da nap sau ~6s)'}); }
  });
}); }, 6000);
""",
    "trace_class": r"""
Java.perform(function () { useClass(CTX.klass, function (K) { hookMethods(K, CTX.klass, null); }); });
""",
    "trace_method": r"""
Java.perform(function () { useClass(CTX.klass, function (K) { hookMethods(K, CTX.klass, CTX.method); }); });
""",
    "shared_prefs": r"""
Java.perform(function () {
  var P = Java.use('android.app.SharedPreferencesImpl');
  ['getString', 'getInt', 'getLong', 'getFloat', 'getBoolean', 'getStringSet'].forEach(function (mn) {
    P[mn].overloads.forEach(function (o) {
      o.implementation = function () {
        var r = o.apply(this, arguments);
        var file = '';
        try { file = s(this.mFile.value); } catch (e) {}
        send({t: 'PREF', m: 'GET ' + mn.substring(3) + ' ' + s(arguments[0]) + ' = ' + clip(r, 300) + (file ? '  [' + file + ']' : '')});
        return r;
      };
    });
  });
  var E = Java.use('android.app.SharedPreferencesImpl$EditorImpl');
  ['putString', 'putInt', 'putLong', 'putFloat', 'putBoolean', 'putStringSet', 'remove'].forEach(function (mn) {
    E[mn].overloads.forEach(function (o) {
      o.implementation = function () {
        send({t: 'PREF', m: 'SET ' + mn + ' ' + s(arguments[0]) + (arguments.length > 1 ? ' = ' + clip(arguments[1], 300) : '')});
        return o.apply(this, arguments);
      };
    });
  });
  send({t: 'INFO', m: 'Da hook SharedPreferences'});
});
""",
    "okhttp_url": r"""
function bodyOf(req) {
  try {
    var b = req.body();
    if (b === null) return '';
    var buf = Java.use('okio.Buffer').$new();
    b.writeTo(buf);
    return clip(buf.readUtf8(), 20000);
  } catch (e) { return '<khong doc duoc body: ' + e + '>'; }
}
function onResponse(resp) {
  try {
    var req = resp.request();
    var api = {method: s(req.method()), url: s(req.url()), code: resp.code(),
               req_headers: s(req.headers()), req_body: bodyOf(req),
               resp_headers: s(resp.headers())};
    try { api.resp_body = clip(resp.peekBody(262144).string(), 20000); }
    catch (e) { api.resp_body = '<khong doc duoc: ' + e + '>'; }
    send({t: 'API', api: api});
  } catch (e) { send({t: 'WARN', m: 'okhttp: ' + e}); }
}
Java.perform(function () {
  var hooked = false;
  // OkHttp 4.x (Kotlin, ham internal co hau to $okhttp) va OkHttp 3.x
  [['okhttp3.internal.connection.RealCall', 'getResponseWithInterceptorChain$okhttp'],
   ['okhttp3.RealCall', 'getResponseWithInterceptorChain']].forEach(function (pair) {
    try {
      var C = Java.use(pair[0]);
      var m = C[pair[1]];
      m.implementation = function () {
        var r = m.call(this);
        onResponse(r);
        return r;
      };
      hooked = true;
      send({t: 'INFO', m: 'Da hook ' + pair[0] + '.' + pair[1]});
    } catch (e) {}
  });
  if (!hooked) send({t: 'WARN', m: 'Khong thay OkHttp (bi R8 doi ten hoac app dung client khac) - chi con HttpURLConnection'});
  try {
    var U = Java.use('java.net.URL');
    U.openConnection.overload().implementation = function () {
      send({t: 'API', api: {method: '?', url: s(this), code: '', note: 'HttpURLConnection - chi co URL'}});
      return this.openConnection();
    };
  } catch (e) {}
});
""",
}


def build_script(recipe, ctx):
    return JS_COMMON.replace("__CTX__", json.dumps(ctx)) + JS[recipe]


# ------------------------------------------------------------------ session

def run_session(frida, dev, pkg, scripts, seconds, attach, out_base):
    records = []

    def on_message(message, data):
        rec = {"ts": round(time.time(), 3)}
        if message.get("type") == "send":
            rec["payload"] = message.get("payload")
        elif message.get("type") == "error":
            rec["error"] = message.get("description")
        else:
            rec["raw"] = message
        records.append(rec)
        p = rec.get("payload")
        if isinstance(p, dict) and p.get("t") == "API":
            api = p.get("api", {})
            print("  API %-4s %s [%s]" % (api.get("method", "?"),
                                          str(api.get("url", "?"))[:120], api.get("code", "")))
        elif isinstance(p, dict) and p.get("t") != "CLASS":
            print("  %-6s %s" % (p.get("t", ""), str(p.get("m", p))[:160]))
        elif "error" in rec:
            print("  [script-error] %s" % rec["error"])

    def running_pid():
        # Frida khop attach(<ten>) theo ten hien thi, khong theo package -> tim PID theo identifier
        for app in dev.enumerate_applications():
            if app.identifier == pkg and app.pid:
                return app.pid
        return None

    spawned = False
    if attach:
        pid = running_pid()
        if not pid:
            _die(1, "App %s chua chay — mo app tren may roi chay lai voi --attach." % pkg)
        session = dev.attach(pid)
    else:
        try:
            pid = dev.spawn([pkg])
            session = dev.attach(pid)
            spawned = True
        except Exception as e:
            print("  spawn that bai (%s) -> thu attach vao app dang chay..." % e)
            pid = running_pid()
            if not pid:
                _die(1, "Khong spawn duoc va app cung chua chay: %s" % e)
            session = dev.attach(pid)

    loaded = []
    for src in scripts:
        sc = session.create_script(src)
        sc.on("message", on_message)
        sc.load()
        loaded.append(sc)
    if spawned:
        dev.resume(pid)

    print("  Dang theo doi %ds — thao tac tren app bay gio (mo man, bam mua goi...)." % seconds)
    try:
        time.sleep(seconds)
    except KeyboardInterrupt:
        print("  Dung som theo yeu cau.")
    for sc in loaded:
        try:
            sc.unload()
        except Exception:
            pass
    try:
        session.detach()
    except Exception:
        pass

    jsonl = out_base + ".jsonl"
    with open(jsonl, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("\nDa ghi %d ban ghi -> %s" % (len(records), jsonl))
    return records, jsonl


def write_md(out_base, pkg, recipe, jsonl, records, note, filter_kw=""):
    md = out_base + ".md"
    payloads = [r["payload"] for r in records if isinstance(r.get("payload"), dict)]
    apis = [p["api"] for p in payloads if p.get("t") == "API" and isinstance(p.get("api"), dict)]
    by_tag = {}
    for p in payloads:
        t = p.get("t")
        if t and t != "API":
            by_tag.setdefault(t, []).append(str(p.get("m", "")))
    useful = bool(apis) or any(k in by_tag for k in ("CLASS", "HOOK", "PREF"))
    lines = [
        "# Runtime probe — %s" % pkg, "",
        "> Recipe: `%s` · %d ban ghi · %s" % (recipe, len(records), datetime.now().isoformat(" ", "seconds")),
        "> Nguon tho: `%s` — moi so lieu duoi day truy nguoc ve dong trong file nay." % os.path.basename(jsonl),
        "", note, "",
    ]
    if apis:
        lines += ["## API bat duoc (%d)" % len(apis), "",
                  "| # | Method | URL | Status |", "| :-- | :-- | :-- | :-- |"]
        seen = set()
        for i, a in enumerate(apis, 1):
            key = (a.get("method"), a.get("url"), a.get("code"))
            if key in seen:
                continue
            seen.add(key)
            lines.append("| %d | %s | %s | %s |" % (
                i, a.get("method", "?"), str(a.get("url", "?"))[:120], a.get("code", "")))
        lines += ["", "> Header, token va body day du nam trong `.jsonl`. "
                  "Dua ra ngoai team thi bo token va ad-unit ID that.", ""]
    if "CLASS" in by_tag:
        cls = sorted(set(by_tag["CLASS"]))
        if filter_kw:
            cls = [c for c in cls if filter_kw.lower() in c.lower()]
        lines += ["## Class cua app (%d%s)" % (len(cls), " — loc %r" % filter_kw if filter_kw else ""),
                  "", "```"] + cls[:400]
        if len(cls) > 400:
            lines.append("... (con %d, xem .jsonl)" % (len(cls) - 400))
        lines += ["```", "", "> Chon ten class o day lam dau vao cho "
                  "`fridaprobe.py trace <pkg> <class> [method]`.", ""]
    for tag in ("HOOK", "PREF", "WARN"):
        if tag in by_tag:
            rows = by_tag[tag]
            lines += ["## %s (%d)" % (tag, len(rows)), "", "```"] + rows[:300]
            if len(rows) > 300:
                lines.append("... (con %d, xem .jsonl)" % (len(rows) - 300))
            lines += ["```", ""]
    if not useful:
        lines += ["## Chua thay record co cau truc", "",
                  "> CAN XAC MINH — **Cai gi chua biet:** chua bat duoc API/record mong doi."
                  " **Vi sao:** app chua phat sinh hanh dong trong thoi gian theo doi, hoac hook chua"
                  " trung (OkHttp bi doi ten, Cronet, gRPC, body nhi phan)."
                  " **Ai tra loi:** chay lai, thao tac dung tinh nang can soi, tang `--seconds`,"
                  " hoac `classes --filter http` roi `trace` client that.", ""]
    with open(md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("Da ghi tom tat -> %s" % md)


NOTES = {
    "okhttp_url": "Bat API qua OkHttp 3/4 (request + response, body toi 256KB) va URL cua HttpURLConnection. "
                  "Khong bat: Cronet, gRPC, OkHttp bi R8 doi ten — khi do dung `classes` + `trace`.",
    "billing": "Moi dong HOOK = mot lan ham Play Billing duoc goi that, kem tham so. "
               "productId & gia nam o args/return cua ProductDetails/SkuDetails.",
    "trace_class": "Moi dong HOOK = mot lan ham duoc goi that, kem tham so va gia tri tra ve.",
    "trace_method": "Moi dong HOOK = mot lan ham duoc goi that, kem tham so va gia tri tra ve.",
    "shared_prefs": "Moi dong PREF = mot lan doc/ghi SharedPreferences that.",
    "enumerate_classes": "Danh sach class da nap cua app — dung de tim ten cho `trace`.",
}


def prep(a, frida):
    serial = pick_serial(a.serial)
    if not (su_root(serial) or adbd_root(serial)):
        _die(1, "May %s chua root. Chay `adb root` (emulator google_apis) hoac root bang Magisk." % serial)
    ensure_server(serial, frida)
    os.makedirs(a.out, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return frida.get_device(serial), os.path.join(a.out, "%s-%s-%s" % (a.pkg, a.recipe, stamp))


def cmd_recipe(a, frida, recipe, ctx_extra=None, classes=None):
    a.recipe = recipe
    dev, out_base = prep(a, frida)
    ctx = {"package": a.pkg}
    ctx.update(ctx_extra or {})
    if classes:
        scripts = [build_script("trace_class", dict(ctx, klass=k)) for k in classes]
    else:
        scripts = [build_script(recipe, ctx)]
    records, jsonl = run_session(frida, dev, a.pkg, scripts, a.seconds, a.attach, out_base)
    write_md(out_base, a.pkg, recipe, jsonl, records, NOTES.get(recipe, ""), a.filter)
    return 0


def cmd_doctor(a, frida):
    devs = devices()
    print("Thiet bi:")
    for d in devs:
        print("  - %s [%s] %s" % d)
    if not devs:
        print("  (khong co)")
        return 1
    serial = pick_serial(a.serial)
    r_su, r_adbd = su_root(serial), adbd_root(serial)
    print("\nMay chon: %s" % serial)
    print("Root qua su: %s" % ("CO" if r_su else "KHONG"))
    print("Root qua adbd (adb root): %s" % ("CO" if r_adbd else "KHONG"))
    print("ABI: %s" % sh(serial, "getprop ro.product.cpu.abi"))
    print("Frida (python): %s" % frida.__version__)
    if not (r_su or r_adbd):
        print("=> Chua co root. Chay `adb root` (emulator google_apis) hoac root bang Magisk.")
        return 1
    ensure_server(serial, frida)
    try:
        apps = frida.get_device(serial).enumerate_applications()
        print("\nApp (vai dong dau):")
        for app in apps[:25]:
            print("  %-45s %s" % (app.identifier, app.name))
    except Exception as e:
        print("Khong liet ke duoc app: %s" % e)
    return 0


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("cmd", nargs="?")
    ap.add_argument("pkg", nargs="?")
    ap.add_argument("klass", nargs="?")
    ap.add_argument("method", nargs="?")
    ap.add_argument("--filter", default="")
    ap.add_argument("--seconds", type=int, default=90)
    ap.add_argument("--serial")
    ap.add_argument("--out", default="runtime")
    ap.add_argument("--attach", action="store_true")
    ap.add_argument("-h", "--help", action="store_true")
    a = ap.parse_args()
    if a.help or not a.cmd:
        print(__doc__)
        return 0 if a.help else 2
    frida = load_frida()
    if a.cmd == "doctor":
        return cmd_doctor(a, frida)
    if not a.pkg:
        _die(2, "Thieu <pkg>. Chay `fridaprobe.py doctor` de lay package name.")
    if a.cmd == "classes":
        return cmd_recipe(a, frida, "enumerate_classes")
    if a.cmd == "api":
        return cmd_recipe(a, frida, "okhttp_url")
    if a.cmd == "prefs":
        return cmd_recipe(a, frida, "shared_prefs")
    if a.cmd == "billing":
        return cmd_recipe(a, frida, "billing", classes=BILLING_CLASSES)
    if a.cmd == "trace":
        if not a.klass:
            _die(2, "trace can <class>. Chay `classes <pkg> --filter kw` de tim ten class.")
        if a.method:
            return cmd_recipe(a, frida, "trace_method", {"klass": a.klass, "method": a.method})
        return cmd_recipe(a, frida, "trace_class", {"klass": a.klass})
    _die(2, "Lenh khong hop le: %r. Chay -h de xem huong dan." % a.cmd)


if __name__ == "__main__":
    sys.exit(main())
